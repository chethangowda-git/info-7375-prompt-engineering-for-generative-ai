// CONTRACT §7: human gate. All summaries, diffs and command results here are SEEDED.
import { describe, expect, test } from "bun:test";
import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { loadConfig } from "../src/config";
import { diffSha256, publish, renderGate, runGate } from "../src/gate";
import { runApiImpact } from "../src/run";
import type { ApprovalRecord, GateSummary } from "../src/types";
import {
  APP,
  BASE_SPEC,
  COURSE_REPO,
  DEV,
  fakeChecks,
  recordingExec,
  SANDBOX_REPO,
  throwingExec,
  throwingModel,
  tmp,
} from "./helpers";

const SEEDED_DIFF = [
  "--- a/src/lib/mappers.ts",
  "+++ b/src/lib/mappers.ts",
  "@@ -35 +35 @@",
  "-    displayName: user.fullName,",
  "+    displayName: user.name,",
  "",
].join("\n");

const sha = (s: string) => createHash("sha256").update(s).digest("hex");

function seededSummary(status: GateSummary["status"] = "partial"): GateSummary {
  return {
    runId: "SEEDED-run",
    status,
    changes: [
      { id: "SEEDED-c1", kind: "property-renamed", class: "fix", schema: "User", oldName: "fullName", newName: "name" },
      { id: "SEEDED-c2", kind: "property-removed", class: "refuse", schema: "User", oldName: "role", newName: null },
    ],
    outcomes: [
      {
        changeId: "SEEDED-c1",
        file: "src/lib/mappers.ts",
        line: 35,
        text: "displayName: user.fullName,",
        outcome: "fixed",
        attempts: 2,
        blockedCitations: [{ reason: "SEEDED-blocked: before text does not match line 35" }],
      },
      {
        changeId: "SEEDED-c2",
        file: "src/lib/mappers.ts",
        line: 37,
        text: 'isAdmin: user.role === "admin",',
        outcome: "refused",
        reason: "SEEDED-refusal: removal needs a product decision",
        attempts: 0,
        blockedCitations: [],
      },
    ],
    checks: { tsc: { ok: true, output: "" }, tests: { ok: false, output: "SEEDED 1 fail" } },
    diff: SEEDED_DIFF,
  };
}

const approval = (diff: string, decision: ApprovalRecord["decision"] = "approve"): ApprovalRecord => ({
  decision,
  diffSha256: sha(diff),
  timestamp: "2026-12-19T00:00:00.000Z",
  approver: "owner",
});

describe("R7.1 what the gate shows", () => {
  test("R7.1 changes, every location with its outcome and reasons, check results, the full diff", () => {
    const text = renderGate(seededSummary());
    for (const s of ["fullName", "name", "role", "src/lib/mappers.ts:35", "src/lib/mappers.ts:37"]) {
      expect(text).toContain(s);
    }
    expect(text).toMatch(/fixed/i);
    expect(text).toMatch(/refused/i);
    expect(text).toContain("SEEDED-refusal: removal needs a product decision");
    expect(text).toContain("SEEDED-blocked: before text does not match line 35");
    expect(text).toMatch(/tsc[^\n]*pass/i);
    expect(text).toMatch(/test[^\n]*fail/i);
    expect(text).toContain(SEEDED_DIFF);
  });

  test("R7.1 shown once per run: one question, the diff printed once", async () => {
    let asked = 0;
    let printed = "";
    await runGate({
      summary: seededSummary(),
      runDir: tmp("run"),
      ask: async () => {
        asked++;
        return "defer";
      },
      out: (t) => (printed += t),
    });
    expect(asked).toBe(1);
    expect(printed.split(SEEDED_DIFF).length - 1).toBe(1);
  });
});

describe("R7.2 diff hash and question", () => {
  test("R7.2 SHA-256 of the exact diff", () => {
    expect(diffSha256(SEEDED_DIFF)).toBe(sha(SEEDED_DIFF));
    expect(diffSha256("")).toBe(sha(""));
  });

  test("R7.2 one changed byte changes the hash", () => {
    expect(diffSha256(SEEDED_DIFF + " ")).not.toBe(diffSha256(SEEDED_DIFF));
  });

  test("R7.2 the gate shows the hash and asks approve, refuse or defer", async () => {
    let options: string[] = [];
    let printed = "";
    await runGate({
      summary: seededSummary("ready"),
      runDir: tmp("run"),
      ask: async (_q, o) => {
        options = o;
        return "defer";
      },
      out: (t) => (printed += t),
    });
    expect(options).toEqual(["approve", "refuse", "defer"]);
    expect(printed).toContain(sha(SEEDED_DIFF));
  });
});

describe("R7.3 approval record", () => {
  for (const decision of ["approve", "refuse", "defer"] as const) {
    test(`R7.3 ${decision} is written to approval.json with hash, timestamp and approver owner`, async () => {
      const runDir = tmp("run");
      await runGate({
        summary: seededSummary("ready"),
        runDir,
        ask: async () => decision,
        out: () => {},
        now: () => new Date("2026-12-19T12:00:00.000Z"),
      });
      const record = JSON.parse(readFileSync(join(runDir, "approval.json"), "utf8"));
      expect(record).toEqual({
        decision,
        diffSha256: sha(SEEDED_DIFF),
        timestamp: "2026-12-19T12:00:00.000Z",
        approver: "owner",
      });
    });
  }

  test("R7.3 --auto-defer records defer without asking", async () => {
    const runDir = tmp("run");
    const record = await runGate({
      summary: seededSummary("ready"),
      runDir,
      autoDefer: true,
      ask: async () => {
        throw new Error("SEEDED: must not ask with --auto-defer");
      },
      out: () => {},
    });
    expect(record.decision).toBe("defer");
    expect(JSON.parse(readFileSync(join(runDir, "approval.json"), "utf8")).decision).toBe("defer");
  });
});

describe("R7.4 after approval", () => {
  const config = () => loadConfig(APP);

  test("R7.4 a diff that differs from the approved hash stops with no GitHub call", async () => {
    const exec = recordingExec();
    const result = await publish({
      runId: "SEEDED-run",
      config: config(),
      diff: SEEDED_DIFF + "+    // SEEDED change after approval\n",
      approval: approval(SEEDED_DIFF),
      dryRun: false,
      exec,
      out: () => {},
    });
    expect(result.published).toBe(false);
    expect(exec.calls).toEqual([]);
  });

  test("R7.4 anything but an approve decision makes no GitHub call", async () => {
    for (const decision of ["refuse", "defer"] as const) {
      const exec = recordingExec();
      const result = await publish({
        runId: "SEEDED-run",
        config: config(),
        diff: SEEDED_DIFF,
        approval: approval(SEEDED_DIFF, decision),
        dryRun: false,
        exec,
        out: () => {},
      });
      expect(result.published).toBe(false);
      expect(exec.calls).toEqual([]);
    }
  });

  test("R7.4 --dry-run prints branch, title, body and diff, and runs no command", async () => {
    const exec = recordingExec();
    let printed = "";
    const result = await publish({
      runId: "SEEDED-run",
      config: config(),
      diff: SEEDED_DIFF,
      approval: approval(SEEDED_DIFF),
      dryRun: true,
      exec,
      out: (t) => (printed += t),
    });
    expect(result.published).toBe(false);
    expect(exec.calls).toEqual([]);
    expect(printed).toContain("api-impact/SEEDED-run");
    expect(printed).toContain(SEEDED_DIFF);
    expect(printed).toMatch(/title/i);
    expect(printed).toMatch(/body/i);
  });

  test("R7.4 approved: fresh clone, push only api-impact/<runId>, then a draft PR on the sandbox repo", async () => {
    const exec = recordingExec();
    const result = await publish({
      runId: "SEEDED-run",
      config: config(),
      diff: SEEDED_DIFF,
      approval: approval(SEEDED_DIFF),
      dryRun: false,
      exec,
      out: () => {},
    });
    expect(result.published).toBe(true);
    const calls = exec.calls.map((c) => c.argv);
    const joined = calls.map((a) => a.join(" "));

    expect(joined.some((j) => j.includes("clone") && j.includes(SANDBOX_REPO))).toBe(true);

    const pushes = calls.filter((a) => a.includes("push"));
    expect(pushes).toHaveLength(1);
    expect(pushes[0]).toContain("api-impact/SEEDED-run");
    for (const bad of ["main", "--all", "--mirror", "--force", "-f", "--tags", "--delete"]) {
      expect(pushes[0]).not.toContain(bad);
    }

    const prIndex = calls.findIndex((a) => a[0] === "gh" && a[1] === "pr" && a[2] === "create");
    expect(prIndex).toBeGreaterThan(calls.indexOf(pushes[0]));
    const pr = calls[prIndex];
    expect(pr).toContain("--draft");
    expect(pr[pr.indexOf("--repo") + 1]).toBe(SANDBOX_REPO);

    expect(joined.some((j) => /\bmerge\b/.test(j))).toBe(false);
    expect(joined.some((j) => j.includes("repo create") || j.includes("--public"))).toBe(false);
    for (const c of exec.calls) {
      if (c.cwd) expect(c.cwd.startsWith(COURSE_REPO)).toBe(false);
    }
  });
});

describe("R7.5 refuse and defer", () => {
  const run = (answer: string) =>
    runApiImpact({
      repo: APP,
      oldSpec: BASE_SPEC,
      newSpec: DEV.addPhone, // no locations, so no model call
      runsDir: tmp("runs"),
      model: throwingModel(),
      checks: fakeChecks(),
      ask: async () => answer,
      out: () => {},
      spawn: throwingExec(),
      exec: throwingExec(),
    });

  test("R7.5 refuse discards the scratch copy", async () => {
    const result = await run("refuse");
    expect(result.decision).toBe("refuse");
    expect(existsSync(result.scratchDir)).toBe(false);
  });

  test("R7.5 defer stops and keeps the run log", async () => {
    const result = await run("defer");
    expect(result.decision).toBe("defer");
    expect(existsSync(join(result.runDir, "log.txt"))).toBe(true);
    expect(JSON.parse(readFileSync(join(result.runDir, "approval.json"), "utf8")).decision).toBe("defer");
  });
});
