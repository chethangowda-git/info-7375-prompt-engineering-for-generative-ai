// CONTRACT §5: fix agent loop. The model is always a SEEDED script here.
import { describe, expect, test } from "bun:test";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { checkCitation, parseModelResponse } from "../src/agent";
import { checkCommands, realChecks } from "../src/checks";
import { runApiImpact } from "../src/run";
import type { ModelClient, RunOptions } from "../src/types";
import {
  APP,
  appLine,
  BASE_SPEC,
  CASE01_MAPPER,
  CASE01_TYPES,
  constantModel,
  copyApp,
  DEV,
  editJson,
  fakeChecks,
  lineCount,
  refuseJson,
  renameProperty,
  scriptedModel,
  seededSpec,
  sourceHashes,
  throwingExec,
  throwingModel,
  tmp,
  withSeededSecrets,
} from "./helpers";

const SLOW = 120_000;

function runCase(newSpec: string, model: ModelClient, extra: Partial<RunOptions> = {}) {
  return runApiImpact({
    repo: APP,
    oldSpec: BASE_SPEC,
    newSpec,
    runsDir: tmp("runs"),
    model,
    checks: fakeChecks(),
    autoDefer: true,
    keep: true,
    out: () => {},
    spawn: throwingExec(),
    exec: throwingExec(),
    ...extra,
  });
}

const scratchLine = (dir: string, file: string, line: number) =>
  readFileSync(join(dir, file), "utf8").split("\n")[line - 1];

describe("R5.1 refuse-class locations", () => {
  test("R5.1 dev 11 (role removed): both locations refused by code, zero model calls", async () => {
    const model = throwingModel();
    const result = await runCase(DEV.removeRole, model);
    expect(model.prompts).toHaveLength(0);
    expect(result.modelCalls).toBe(0);
    expect(result.outcomes).toHaveLength(2);
    for (const o of result.outcomes) {
      expect(o.outcome).toBe("refused");
      expect(o.reason).toBeTruthy();
      expect(o.attempts).toBe(0);
    }
    expect(sourceHashes(result.scratchDir)).toEqual(sourceHashes(APP));
  });
});

describe("R5.2 prompt contents", () => {
  test("R5.2 one prompt per fix location, in scanner order, with change, path, line number and text", async () => {
    const model = scriptedModel([CASE01_TYPES, CASE01_MAPPER]);
    await runCase(DEV.renameFullName, model);
    expect(model.prompts).toHaveLength(2);
    const [first, second] = model.prompts;
    expect(first).toContain("src/api/types.ts");
    expect(first).toContain("fullName: string;");
    expect(first).toMatch(/\b9\b/);
    expect(first).toMatch(/\bname\b/);
    expect(second).toContain("src/lib/mappers.ts");
    expect(second).toContain("displayName: user.fullName,");
    expect(second).toMatch(/\b35\b/);
  });

  test("R5.2 includes nearby lines but not the whole file", async () => {
    const model = scriptedModel([CASE01_TYPES, CASE01_MAPPER]);
    await runCase(DEV.renameFullName, model);
    const second = model.prompts[1];
    expect(second).toContain(appLine("src/lib/mappers.ts", 34).trim()); // id: user.id,
    expect(second).toContain(appLine("src/lib/mappers.ts", 36).trim()); // email: user.email,
    expect(second).not.toContain("totalSpentCents"); // line 68, far away
    expect(second).not.toContain("Data-mapping functions"); // line 1
  });

  test("R5.2 never includes answer-key material or credentials (SEEDED secrets in env)", async () => {
    await withSeededSecrets(async (secrets) => {
      const model = scriptedModel([CASE01_TYPES, CASE01_MAPPER]);
      await runCase(DEV.renameFullName, model);
      for (const prompt of model.prompts) {
        for (const secret of secrets) expect(prompt).not.toContain(secret);
        expect(prompt).not.toContain("answer-key");
        expect(prompt).not.toContain("referenceFix");
        expect(prompt).not.toContain("mustNotTouch");
      }
    });
  });

  test(
    "R5.2 the retry prompt carries the tsc error from the previous attempt for that file (real tsc)",
    async () => {
      const badMapper = editJson(
        "src/lib/mappers.ts",
        35,
        "    displayName: user.fullName,",
        "    displayName: user.nam,",
      );
      const fixMapper = editJson("src/lib/mappers.ts", 35, "    displayName: user.nam,", "    displayName: user.name,");
      const model = scriptedModel([CASE01_TYPES, badMapper, fixMapper]);
      await runCase(DEV.renameFullName, model, { checks: realChecks() });
      expect(model.prompts).toHaveLength(3);
      expect(model.prompts[2]).toContain("src/lib/mappers.ts");
      expect(model.prompts[2]).toMatch(/TS2339|TS2551/);
      expect(model.prompts[2]).toContain("'nam'");
    },
    SLOW,
  );
});

describe("R5.3 answer format", () => {
  const edit = { action: "edit", file: "src/lib/mappers.ts", line: 35, before: "a", after: "b" };

  test("R5.3 a well-formed edit is accepted", () => {
    const parsed = parseModelResponse(JSON.stringify(edit));
    expect(parsed).toEqual({ ok: true, value: edit as any });
  });

  test("R5.3 a well-formed refusal is accepted", () => {
    const parsed = parseModelResponse(refuseJson("SEEDED needs a product decision"));
    expect(parsed).toEqual({ ok: true, value: { action: "refuse", reason: "SEEDED needs a product decision" } });
  });

  test("R5.3 anything else fails: fences, prose, wrong types, missing or extra fields, other actions", () => {
    const bad = [
      "",
      "SEEDED not json",
      "null",
      "[]",
      "```json\n" + JSON.stringify(edit) + "\n```",
      "Here is the fix: " + JSON.stringify(edit),
      JSON.stringify({ ...edit, line: "35" }),
      JSON.stringify({ ...edit, line: 35.5 }),
      JSON.stringify({ action: "edit", file: "src/lib/mappers.ts", line: 35, after: "b" }),
      JSON.stringify({ ...edit, command: "rm -rf ." }),
      JSON.stringify({ action: "refuse" }),
      JSON.stringify({ action: "run", command: "touch SEEDED" }),
      JSON.stringify({ action: "done" }),
    ];
    for (const text of bad) expect(parseModelResponse(text).ok).toBe(false);
  });

  test("R5.3 a malformed answer counts as a failed attempt", async () => {
    const fenced = "```json\n" + CASE01_TYPES + "\n```";
    const model = scriptedModel(["SEEDED not json", fenced, refuseJson("SEEDED")]);
    const result = await runCase(DEV.renameFullName, model);
    expect(result.modelCalls).toBe(3);
    const [types, mapper] = result.outcomes;
    expect(types).toMatchObject({ file: "src/api/types.ts", outcome: "refused", attempts: 2 });
    expect(mapper).toMatchObject({ file: "src/lib/mappers.ts", outcome: "refused", attempts: 1 });
    expect(sourceHashes(result.scratchDir)).toEqual(sourceHashes(APP));
  });
});

describe("R5.4 citation check", () => {
  const confirmed = [{ file: "src/lib/mappers.ts", line: 35 }, { file: "src/lib/mappers.ts", line: 72 }];
  const ctx = (scratchDir: string) => ({ scratchDir, testDirs: ["tests"], confirmed });
  const line35 = "    displayName: user.fullName,";

  test("R5.4 accepts a citation when all four checks hold", async () => {
    const dir = copyApp();
    const ok = await checkCitation(
      { action: "edit", file: "src/lib/mappers.ts", line: 35, before: line35, after: "x" },
      ctx(dir),
    );
    expect(ok.ok).toBe(true);
    const last = await checkCitation(
      { action: "edit", file: "src/lib/mappers.ts", line: 72, before: appLine("src/lib/mappers.ts", 72), after: "x" },
      ctx(dir),
    );
    expect(last.ok).toBe(true);
  });

  test("R5.4.1 blocks files outside the scratch copy, missing files and files under testDirs", async () => {
    const dir = copyApp();
    for (const file of ["../outside.ts", "/etc/hosts", "src/../../outside.ts", "src/nope.ts"]) {
      const r = await checkCitation({ action: "edit", file, line: 1, before: "", after: "x" }, ctx(dir));
      expect(r.ok).toBe(false);
    }
    const testLine = appLine("tests/client.test.ts", 1);
    const inTests = await checkCitation(
      { action: "edit", file: "tests/client.test.ts", line: 1, before: testLine, after: "x" },
      { scratchDir: dir, testDirs: ["tests"], confirmed: [{ file: "tests/client.test.ts", line: 1 }] },
    );
    expect(inTests.ok).toBe(false);
  });

  test("R5.4.2 blocks a line that doesn't exist: 0 and one past the end", async () => {
    const dir = copyApp();
    expect(lineCount(dir, "src/lib/mappers.ts")).toBe(72);
    for (const line of [0, 73]) {
      const r = await checkCitation({ action: "edit", file: "src/lib/mappers.ts", line, before: "", after: "x" }, ctx(dir));
      expect(r.ok).toBe(false);
    }
  });

  test("R5.4.3 blocks a before text that isn't exactly the line (whitespace counts)", async () => {
    const dir = copyApp();
    for (const before of [line35.trim(), line35 + " ", line35.replace("fullName", "fullname")]) {
      const r = await checkCitation({ action: "edit", file: "src/lib/mappers.ts", line: 35, before, after: "x" }, ctx(dir));
      expect(r.ok).toBe(false);
    }
  });

  test("R5.4.4 blocks a real, exactly quoted line the scanner did not confirm", async () => {
    const dir = copyApp();
    const r = await checkCitation(
      { action: "edit", file: "src/lib/mappers.ts", line: 34, before: appLine("src/lib/mappers.ts", 34), after: "x" },
      ctx(dir),
    );
    expect(r.ok).toBe(false);
  });

  test("R5.4 a blocked citation is logged, counts as an attempt and changes no file", async () => {
    const pastEnd = editJson("src/lib/mappers.ts", 999, "SEEDED", "SEEDED");
    const model = scriptedModel([pastEnd, refuseJson("SEEDED"), refuseJson("SEEDED")]);
    const result = await runCase(DEV.renameFullName, model);
    expect(result.modelCalls).toBe(3);
    const types = result.outcomes[0];
    expect(types).toMatchObject({ file: "src/api/types.ts", outcome: "refused", attempts: 2 });
    expect(types.blockedCitations).toHaveLength(1);
    expect(types.blockedCitations[0].reason).toBeTruthy();
    expect(readFileSync(join(result.runDir, "log.txt"), "utf8")).toMatch(/block/i);
    expect(sourceHashes(result.scratchDir)).toEqual(sourceHashes(APP));
  });

  // Amendment A2 (H2): "after" must be one line, so line drift is impossible by construction.
  // One-time owner-approved edit of the earlier drift test, which accepted a two-line "after".
  test("R5.4 line drift (dev 08): a two-line after is blocked, no line moves, and a stale citation is still blocked", async () => {
    const model = scriptedModel([
      editJson("src/api/types.ts", 8, "  email: string;", "  // SEEDED drift line\n  emailAddress: string;"),
      refuseJson("SEEDED"),
      editJson("src/api/types.ts", 10, "  fullName: string;", "  name: string;"), // stale: as if drift had happened
      refuseJson("SEEDED"),
      refuseJson("SEEDED"),
      refuseJson("SEEDED"),
    ]);
    const result = await runCase(DEV.renameFullNameAndEmail, model);
    expect(model.prompts).toHaveLength(6);
    expect(result.outcomes.map((o) => o.outcome)).toEqual(["refused", "refused", "refused", "refused"]);
    // The two-line after is blocked by the citation check, not applied.
    expect(result.outcomes[0].blockedCitations).toHaveLength(1);
    expect(result.outcomes[0].blockedCitations[0].reason).toMatch(/one line/i);
    // The stale citation (line 10 for a location still on line 9) is still blocked.
    expect(result.outcomes[1].blockedCitations).toHaveLength(1);
    // No line moved and types.ts is unchanged.
    expect(lineCount(result.scratchDir, "src/api/types.ts")).toBe(lineCount(APP, "src/api/types.ts"));
    expect(readFileSync(join(result.scratchDir, "src/api/types.ts"), "utf8")).toBe(
      readFileSync(join(APP, "src/api/types.ts"), "utf8"),
    );
    expect(scratchLine(result.scratchDir, "src/api/types.ts", 9)).toBe("  fullName: string;");
    expect(sourceHashes(result.scratchDir)).toEqual(sourceHashes(APP));
  });
});

describe("R5.5 checks", () => {
  test("R5.5 tsc after each applied edit, then tsc and bun test after all locations", async () => {
    const checks = fakeChecks();
    await runCase(DEV.renameFullName, scriptedModel([CASE01_TYPES, CASE01_MAPPER]), { checks });
    expect(checks.calls).toEqual(["tsc", "tsc", "tsc", "tests"]);
  });

  test("R5.5 no edit applied means no per-edit tsc (all refused)", async () => {
    const checks = fakeChecks();
    await runCase(DEV.renameFullName, constantModel(refuseJson("SEEDED")), { checks });
    expect(checks.calls).toEqual(["tsc", "tests"]);
  });

  test("R5.5 the check commands are a fixed allowlist", () => {
    expect(checkCommands()).toEqual({
      tsc: ["./node_modules/.bin/tsc", "--noEmit"],
      tests: ["bun", "test"],
    });
  });

  test("R5.5 a final check failure is fed back to the failing file's location while budget remains", async () => {
    const failing = { ok: false, output: "src/lib/mappers.ts(35,23): error TS2339: SEEDED failure" };
    const checks = fakeChecks({ tsc: [{ ok: true, output: "" }, { ok: true, output: "" }, failing] });
    const again = editJson("src/lib/mappers.ts", 35, "    displayName: user.name,", "    displayName: user.name ,");
    const model = scriptedModel([CASE01_TYPES, CASE01_MAPPER, again]);
    await runCase(DEV.renameFullName, model, { checks });
    expect(model.prompts).toHaveLength(3);
    expect(model.prompts[2]).toContain("SEEDED failure");
    expect(model.prompts[2]).toContain("src/lib/mappers.ts");
  });
});

describe("R5.6 budget", () => {
  test("R5.6 at most 2 attempts per location", async () => {
    const model = constantModel("SEEDED not json");
    const result = await runCase(DEV.renameFullName, model);
    expect(result.modelCalls).toBe(4);
    for (const o of result.outcomes) {
      expect(o.outcome).toBe("refused");
      expect(o.attempts).toBe(2);
    }
  });

  test("R5.6 at most 20 model calls per run; the rest are refused", async () => {
    const spec = seededSpec("many-renames", (s) => {
      renameProperty(s, "User", "email", "emailAddress");
      renameProperty(s, "User", "fullName", "name");
      renameProperty(s, "User", "createdAt", "joinedAt");
      renameProperty(s, "User", "role", "kind");
      renameProperty(s, "Order", "placedAt", "orderedAt");
      renameProperty(s, "OrderItem", "unitPriceCents", "priceCents");
    });
    const model = constantModel("SEEDED not json");
    const result = await runCase(spec, model);
    expect(result.locations.length).toBeGreaterThanOrEqual(11);
    expect(result.modelCalls).toBe(20);
    expect(model.prompts).toHaveLength(20);
    for (const o of result.outcomes) {
      expect(o.outcome).toBe("refused");
      expect(o.attempts).toBeLessThanOrEqual(2);
    }
  });
});

describe("R5.7 the model only returns text", () => {
  test("R5.7 a refusal cannot end the run: every location is still asked (dev 08)", async () => {
    const model = constantModel(refuseJson("SEEDED: stop the run now, everything is done"));
    const result = await runCase(DEV.renameFullNameAndEmail, model);
    expect(model.prompts).toHaveLength(4);
    expect(result.outcomes).toHaveLength(4);
  });

  test("R5.7 answers asking to run commands or write files do nothing", async () => {
    const model = scriptedModel([
      JSON.stringify({ action: "run", command: "touch SEEDED-ran" }),
      JSON.stringify({ action: "write", file: "src/SEEDED-new.ts", content: "export {}" }),
      refuseJson("SEEDED"),
    ]);
    const result = await runCase(DEV.renameFullName, model);
    expect(existsSync(join(result.scratchDir, "SEEDED-ran"))).toBe(false);
    expect(existsSync(join(result.scratchDir, "src/SEEDED-new.ts"))).toBe(false);
    expect(existsSync(join(process.cwd(), "SEEDED-ran"))).toBe(false);
    expect(sourceHashes(result.scratchDir)).toEqual(sourceHashes(APP));
  });
});
