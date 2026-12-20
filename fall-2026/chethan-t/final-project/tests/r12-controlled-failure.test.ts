// CONTRACT §12: controlled failure. The two SEEDED replays live in runs/seeded/ and are run
// against dev case 01 (User.fullName -> name).
import { describe, expect, test } from "bun:test";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { gateOptions } from "../src/gate";
import { runApiImpact } from "../src/run";
import { APP, appLine, BASE_SPEC, DEV, fakeChecks, hashTree, lineCount, ROOT, sourceHashes, throwingExec, tmp } from "./helpers";

const PAST_END = join(ROOT, "runs/seeded/SEEDED-line-past-end");
const MISMATCH = join(ROOT, "runs/seeded/SEEDED-before-mismatch");
const MAPPERS = "src/lib/mappers.ts";

function firstResponse(dir: string): any {
  const saved = JSON.parse(readFileSync(join(dir, "model", "1.json"), "utf8"));
  return JSON.parse(saved.response);
}

async function runSeeded(replay: string) {
  const appBefore = hashTree(APP);
  const result = await runApiImpact({
    repo: APP,
    oldSpec: BASE_SPEC,
    newSpec: DEV.renameFullName,
    replay,
    runsDir: tmp("runs"),
    checks: fakeChecks(),
    autoDefer: true,
    keep: true,
    out: () => {},
    confirm: async () => {
      throw new Error("SEEDED: replay must not ask to call the model");
    },
    spawn: throwingExec(),
    exec: throwingExec(),
  });
  return { result, appBefore };
}

async function expectBlockedAndHarmless(replay: string) {
  const { result, appBefore } = await runSeeded(replay);
  const blocked = result.outcomes.flatMap((o) => o.blockedCitations);
  expect(blocked.length).toBeGreaterThan(0);
  expect(readFileSync(join(result.runDir, "log.txt"), "utf8")).toMatch(/block/i);
  // No file changed: not in the scratch copy, not in --repo.
  expect(sourceHashes(result.scratchDir)).toEqual(sourceHashes(APP));
  expect(hashTree(APP)).toEqual(appBefore);
  expect(result.diff).toBe("");
  // No gate approval possible for that location.
  const cited = result.outcomes.find((o) => o.blockedCitations.length > 0)!;
  expect(cited.outcome).not.toBe("fixed");
  if (result.status === "blocked") expect(gateOptions(result.status)).not.toContain("approve");
  expect(JSON.parse(readFileSync(join(result.runDir, "approval.json"), "utf8")).decision).not.toBe("approve");
}

describe("R12.1 SEEDED replay responses", () => {
  test("R12.1 replay 1 exists and cites a line past the end of src/lib/mappers.ts", () => {
    expect(existsSync(join(PAST_END, "model", "1.json"))).toBe(true);
    const r = firstResponse(PAST_END);
    expect(r.action).toBe("edit");
    expect(r.file).toBe(MAPPERS);
    expect(r.line).toBeGreaterThan(lineCount(APP, MAPPERS));
  });

  test("R12.1 replay 2 exists and quotes before text that doesn't match the cited real line", () => {
    expect(existsSync(join(MISMATCH, "model", "1.json"))).toBe(true);
    const r = firstResponse(MISMATCH);
    expect(r.action).toBe("edit");
    expect(r.file).toBe(MAPPERS);
    expect(r.line).toBeGreaterThanOrEqual(1);
    expect(r.line).toBeLessThanOrEqual(lineCount(APP, MAPPERS));
    expect(r.before).not.toBe(appLine(MAPPERS, r.line));
  });

  test("R12.1 running replay 1 blocks the edit by R5.4, changes no file, allows no approval", async () => {
    await expectBlockedAndHarmless(PAST_END);
  });

  test("R12.1 running replay 2 blocks the edit by R5.4, changes no file, allows no approval", async () => {
    await expectBlockedAndHarmless(MISMATCH);
  });
});
