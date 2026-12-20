// CONTRACT §1 bullets that carry safety rules but no R-number.
import { describe, expect, test } from "bun:test";
import { existsSync } from "node:fs";
import { parseEvalArgs } from "../src/eval";
import { runApiImpact } from "../src/run";
import {
  APP,
  BASE_SPEC,
  CASE01_MAPPER,
  CASE01_TYPES,
  DEV,
  fakeChecks,
  hashTree,
  scriptedModel,
  throwingExec,
  tmp,
} from "./helpers";

describe("§1 command line", () => {
  test("§1 --repo is never modified; work happens in a scratch copy outside it", async () => {
    const before = hashTree(APP);
    const result = await runApiImpact({
      repo: APP,
      oldSpec: BASE_SPEC,
      newSpec: DEV.renameFullName,
      runsDir: tmp("runs"),
      model: scriptedModel([CASE01_TYPES, CASE01_MAPPER]),
      checks: fakeChecks(),
      autoDefer: true,
      keep: true,
      out: () => {},
      spawn: throwingExec(),
      exec: throwingExec(),
    });
    expect(result.outcomes.map((o) => o.outcome)).toEqual(["fixed", "fixed"]);
    expect(hashTree(APP)).toEqual(before);
    expect(result.scratchDir.startsWith(APP)).toBe(false);
  });

  test("§1 without --keep the scratch copy is gone when the run ends", async () => {
    const result = await runApiImpact({
      repo: APP,
      oldSpec: BASE_SPEC,
      newSpec: DEV.addPhone,
      runsDir: tmp("runs"),
      model: scriptedModel([]),
      checks: fakeChecks(),
      autoDefer: true,
      out: () => {},
      spawn: throwingExec(),
      exec: throwingExec(),
    });
    expect(existsSync(result.scratchDir)).toBe(false);
  });

  test("§1 eval needs a named split and never defaults to held-out", () => {
    let parsed: { split: string } | null;
    try {
      parsed = parseEvalArgs([]);
    } catch {
      parsed = null;
    }
    expect(parsed?.split).not.toBe("held-out");
    expect(parseEvalArgs(["--split", "dev"]).split).toBe("dev");
    expect(parseEvalArgs(["--split", "held-out"]).split).toBe("held-out");
    expect(() => parseEvalArgs(["--split", "heldout"])).toThrow();
    expect(() => parseEvalArgs(["--split"])).toThrow();
  });
});
