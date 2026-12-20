// CONTRACT Amendment A2 (post-audit): fixes for review findings H2, H3, H5, M5, M11.
// Every model, check result, spec and replay here is SEEDED. No test calls Claude or GitHub.
import { describe, expect, test } from "bun:test";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { checkCitation } from "../src/agent";
import { gateOptions, runGate } from "../src/gate";
import { createLiveModel } from "../src/model";
import { runApiImpact } from "../src/run";
import type { GateSummary, RunOptions } from "../src/types";
import {
  APP,
  BASE_SPEC,
  CASE01_MAPPER,
  CASE01_TYPES,
  copyApp,
  DEV,
  editJson,
  fakeChecks,
  lineCount,
  recordingExec,
  refuseJson,
  ROOT,
  scriptedModel,
  seededSpec,
  throwingExec,
  throwingModel,
  tmp,
} from "./helpers";

const SLOW = 120_000;

// A2 adds `requireInteractive`/`isInteractive` to runGate and `refusalAfterFix` to outcomes; the
// casts keep this file type-checking before they exist.
const gate = runGate as (opts: Record<string, unknown>) => ReturnType<typeof runGate>;

function run(newSpec: string, extra: Partial<RunOptions> = {}) {
  let printed = "";
  const result = runApiImpact({
    repo: APP,
    oldSpec: BASE_SPEC,
    newSpec,
    runsDir: tmp("runs"),
    checks: fakeChecks(),
    autoDefer: true,
    keep: true,
    out: (t) => (printed += t),
    spawn: throwingExec(),
    exec: throwingExec(),
    ...extra,
  });
  return result.then((r) => ({ result: r, printed }));
}

describe("A2 H2: after must be one line", () => {
  test("A2 H2 the citation check blocks a multi-line after, whatever the line break", () => {
    const dir = copyApp();
    const ctx = { scratchDir: dir, testDirs: ["tests"], confirmed: [{ file: "src/lib/mappers.ts", line: 35 }] };
    const before = "    displayName: user.fullName,";
    for (const after of ["    displayName: user.name,\n    // SEEDED", "a\r\nb", "a\rb"]) {
      const r = checkCitation({ action: "edit", file: "src/lib/mappers.ts", line: 35, before, after }, ctx);
      expect(r.ok).toBe(false);
      if (!r.ok) expect(r.reason).toMatch(/one line/i);
    }
    const ok = checkCitation(
      { action: "edit", file: "src/lib/mappers.ts", line: 35, before, after: "    displayName: user.name," },
      ctx,
    );
    expect(ok.ok).toBe(true);
  });

  test("A2 H2 in a run, a two-line after changes no file and no line count (dev 01)", async () => {
    const twoLines = editJson("src/api/types.ts", 9, "  fullName: string;", "  name: string;\n  // SEEDED extra");
    const { result } = await run(DEV.renameFullName, {
      model: scriptedModel([twoLines, refuseJson("SEEDED"), refuseJson("SEEDED")]),
    });
    expect(result.outcomes[0].outcome).toBe("refused");
    expect(result.outcomes[0].blockedCitations[0].reason).toMatch(/one line/i);
    expect(lineCount(result.scratchDir, "src/api/types.ts")).toBe(lineCount(APP, "src/api/types.ts"));
    expect(result.diff).toBe("");
  });
});

describe("A2 H3: refuse-class changes make the run partial, even with no locations", () => {
  const requiredTenant = () =>
    seededSpec("required-tenant", (spec) => {
      spec.components.schemas.User.properties.tenantId = { type: "string" };
      spec.components.schemas.User.required.push("tenantId");
    });

  test("A2 H3 a new required property (no scanned location) gives partial, not ready", async () => {
    const { result } = await run(requiredTenant(), { model: throwingModel() });
    expect(result.locations).toEqual([]);
    expect(result.modelCalls).toBe(0);
    expect(result.status).toBe("partial");
  });

  test("A2 H3 the gate shows refused changes that have no location, and state.json records them", async () => {
    const { result, printed } = await run(requiredTenant(), { model: throwingModel() });
    const refusedId = result.changes.find((c) => c.class === "refuse")!.id;
    expect(printed).toMatch(/refused change[^\n]*no location/i);
    expect(printed).toContain(refusedId);
    const state = JSON.parse(readFileSync(join(result.runDir, "state.json"), "utf8"));
    expect(state.refusedChanges).toContain(refusedId);
  });
});

describe("A2 H5: a refusal after a fix is recorded and shown", () => {
  test("A2 H5 the refusal on a retry of a fixed location is kept on the outcome and shown at the gate", async () => {
    const badMapper = editJson("src/lib/mappers.ts", 35, "    displayName: user.fullName,", "    displayName: user.nam,");
    const checks = fakeChecks({
      tsc: [
        { ok: true, output: "" },
        { ok: false, output: "src/lib/mappers.ts(35,23): error TS2551: SEEDED Property 'nam' does not exist" },
      ],
    });
    const { result, printed } = await run(DEV.renameFullName, {
      model: scriptedModel([CASE01_TYPES, badMapper, refuseJson("SEEDED cannot fix this safely")]),
      checks,
    });
    const mapper = result.outcomes[1];
    expect(mapper.outcome).toBe("fixed"); // the first edit is still in the file
    expect((mapper as { refusalAfterFix?: string }).refusalAfterFix).toBe("SEEDED cannot fix this safely");
    expect(printed).toContain("SEEDED cannot fix this safely");
    const state = JSON.parse(readFileSync(join(result.runDir, "state.json"), "utf8"));
    expect(state.outcomes[1].refusalAfterFix).toBe("SEEDED cannot fix this safely");
  });
});

describe("A2 M5: approve needs an interactive terminal", () => {
  const summary: GateSummary = {
    runId: "SEEDED-run",
    status: "ready",
    changes: [],
    outcomes: [],
    checks: { tsc: { ok: true, output: "" }, tests: { ok: true, output: "" } },
    diff: "SEEDED diff\n",
  };

  test("A2 M5 without a terminal, approve is not offered and an approve answer is not recorded", async () => {
    const seen: string[][] = [];
    const record = await gate({
      summary,
      runDir: tmp("run"),
      ask: async (_q: string, options: string[]) => {
        seen.push(options);
        return "approve";
      },
      requireInteractive: true,
      isInteractive: () => false,
      out: () => {},
    });
    expect(seen.every((o) => !o.includes("approve"))).toBe(true);
    expect(record.decision).not.toBe("approve");
    expect(gateOptions("ready")).toContain("approve"); // the status itself still allows it
  });

  test("A2 M5 at an interactive terminal, approve is recorded", async () => {
    const record = await gate({
      summary,
      runDir: tmp("run"),
      ask: async () => "approve",
      requireInteractive: true,
      isInteractive: () => true,
      out: () => {},
    });
    expect(record.decision).toBe("approve");
  });

  test(
    "A2 M5 the CLI with approve piped on stdin does not approve (SEEDED replay, --dry-run)",
    async () => {
      const replay = tmp("replay");
      mkdirSync(join(replay, "model"));
      [CASE01_TYPES, CASE01_MAPPER].forEach((response, i) =>
        writeFileSync(
          join(replay, "model", `${i + 1}.json`),
          JSON.stringify({ prompt: "SEEDED", response, date: "2026-12-20T00:00:00.000Z" }),
        ),
      );
      const runsDir = tmp("runs");
      const proc = Bun.spawn(
        [
          "bun", "run", join(ROOT, "src/cli.ts"), "run",
          "--repo", APP, "--old-spec", BASE_SPEC, "--new-spec", DEV.renameFullName,
          "--replay", replay, "--dry-run", "--runs-dir", runsDir, "--run-id", "SEEDED-piped",
        ],
        { stdin: new TextEncoder().encode("approve\n"), stdout: "pipe", stderr: "pipe" },
      );
      const output = (await new Response(proc.stdout).text()) + (await new Response(proc.stderr).text());
      await proc.exited;
      const approval = JSON.parse(readFileSync(join(runsDir, "SEEDED-piped", "approval.json"), "utf8"));
      expect(approval.decision).not.toBe("approve");
      expect(output).not.toContain("--dry-run: approved");
    },
    SLOW,
  );
});

describe("A2 M11: logs say live for live runs", () => {
  test("A2 M11 a live model passed in (as the evaluation does) is logged as live, not injected", async () => {
    const answers = [CASE01_TYPES, CASE01_MAPPER];
    let n = 0;
    const spawn = recordingExec(() => ({ code: 0, stdout: answers[n++] + "\n", stderr: "" }));
    const model = createLiveModel({ confirm: async () => true, spawn, out: () => {} });
    const { result } = await run(DEV.renameFullName, { model });
    const log = readFileSync(join(result.runDir, "log.txt"), "utf8");
    expect(log).toMatch(/model: live/);
    expect(log).not.toMatch(/model: injected/);
    expect(spawn.calls).toHaveLength(2);
  });
});
