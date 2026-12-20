// CONTRACT §6: code decides how the run ends.
import { describe, expect, test } from "bun:test";
import { realChecks } from "../src/checks";
import { loadConfig } from "../src/config";
import { gateOptions, runGate } from "../src/gate";
import { runApiImpact } from "../src/run";
import { scan } from "../src/scanner";
import { decideStatus } from "../src/status";
import type { GateSummary } from "../src/types";
import {
  APP,
  BASE_SPEC,
  CASE01_MAPPER,
  CASE01_TYPES,
  DEV,
  refuseJson,
  scriptedModel,
  throwingExec,
  tmp,
} from "./helpers";

const SLOW = 120_000;
const pass = { tscOk: true, testsOk: true };

describe("R6.1 ready", () => {
  test("R6.1 ready only with zero remaining fix locations, tsc passing and tests passing", () => {
    expect(decideStatus({ remainingFixLocations: 0, refused: 0, ...pass })).toBe("ready");
  });

  test("R6.1 one remaining fix location is not ready, even with every check passing", () => {
    expect(decideStatus({ remainingFixLocations: 1, refused: 0, ...pass })).not.toBe("ready");
  });

  test(
    "R6.1 dev 01 with correct SEEDED fixes is ready on real tsc and bun test, and a rescan finds nothing",
    async () => {
      const result = await runApiImpact({
        repo: APP,
        oldSpec: BASE_SPEC,
        newSpec: DEV.renameFullName,
        runsDir: tmp("runs"),
        model: scriptedModel([CASE01_TYPES, CASE01_MAPPER]),
        checks: realChecks(),
        autoDefer: true,
        keep: true,
        out: () => {},
        spawn: throwingExec(),
        exec: throwingExec(),
      });
      expect(result.checks.tsc.ok).toBe(true);
      expect(result.checks.tests.ok).toBe(true);
      expect(result.status).toBe("ready");
      const rescan = await scan({
        repoDir: result.scratchDir,
        config: loadConfig(result.scratchDir),
        changes: result.changes,
      });
      expect(rescan.filter((l) => result.changes.find((c) => c.id === l.changeId)?.class === "fix")).toEqual([]);
    },
    SLOW,
  );

  test(
    "R6.1 dev 01 with only the interface fixed leaves tsc failing: not ready (real checks)",
    async () => {
      const result = await runApiImpact({
        repo: APP,
        oldSpec: BASE_SPEC,
        newSpec: DEV.renameFullName,
        runsDir: tmp("runs"),
        model: scriptedModel([CASE01_TYPES, refuseJson("SEEDED"), refuseJson("SEEDED")]),
        checks: realChecks(),
        autoDefer: true,
        keep: true,
        out: () => {},
        spawn: throwingExec(),
        exec: throwingExec(),
      });
      expect(result.checks.tsc.ok).toBe(false);
      expect(result.status).toBe("blocked");
    },
    SLOW,
  );
});

describe("R6.2 blocked or partial", () => {
  test("R6.2 tsc failing is blocked", () => {
    expect(decideStatus({ remainingFixLocations: 0, refused: 0, tscOk: false, testsOk: true })).toBe("blocked");
  });

  test("R6.2 tests failing is blocked", () => {
    expect(decideStatus({ remainingFixLocations: 0, refused: 0, tscOk: true, testsOk: false })).toBe("blocked");
  });

  test("R6.2 some refused with checks passing is partial", () => {
    expect(decideStatus({ remainingFixLocations: 0, refused: 1, ...pass })).toBe("partial");
  });

  test("R6.2 failing checks win over refusals: blocked", () => {
    expect(decideStatus({ remainingFixLocations: 0, refused: 2, tscOk: false, testsOk: false })).toBe("blocked");
  });

  test("R6.2 the gate offers a blocked run refuse or defer only; ready and partial may approve", () => {
    expect(gateOptions("blocked")).toEqual(["refuse", "defer"]);
    expect(gateOptions("ready")).toEqual(["approve", "refuse", "defer"]);
    expect(gateOptions("partial")).toContain("approve");
  });

  test("R6.2 answering approve on a blocked run is never recorded as approve", async () => {
    const summary: GateSummary = {
      runId: "SEEDED-blocked",
      status: "blocked",
      changes: [],
      outcomes: [],
      checks: { tsc: { ok: false, output: "SEEDED tsc error" }, tests: { ok: true, output: "" } },
      diff: "SEEDED diff\n",
    };
    const seen: string[][] = [];
    const answers = ["approve"]; // then "defer", in case the gate asks again
    const record = await runGate({
      summary,
      runDir: tmp("run"),
      ask: async (_q, options) => {
        seen.push(options);
        return answers.shift() ?? "defer";
      },
      out: () => {},
    });
    expect(seen.every((o) => !o.includes("approve"))).toBe(true);
    expect(record.decision).not.toBe("approve");
  });
});
