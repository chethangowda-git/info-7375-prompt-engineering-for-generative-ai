// CONTRACT §9: state and logs.
import { describe, expect, test } from "bun:test";
import { readFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import { runApiImpact } from "../src/run";
import { redactHome } from "../src/state";
import {
  APP,
  BASE_SPEC,
  CASE01_MAPPER,
  CASE01_TYPES,
  DEV,
  fakeChecks,
  scriptedModel,
  throwingExec,
  tmp,
} from "./helpers";

async function runCase01() {
  return runApiImpact({
    repo: APP,
    oldSpec: BASE_SPEC,
    newSpec: DEV.renameFullName,
    runsDir: tmp("runs"),
    model: scriptedModel([CASE01_TYPES, CASE01_MAPPER]),
    checks: fakeChecks(),
    autoDefer: true,
    out: () => {},
    spawn: throwingExec(),
    exec: throwingExec(),
  });
}

describe("R9.1 state.json and log.txt", () => {
  test("R9.1 state.json holds changes, locations, attempts, outcomes and budget used", async () => {
    const result = await runCase01();
    const state = JSON.parse(readFileSync(join(result.runDir, "state.json"), "utf8"));
    for (const key of ["changes", "locations", "attempts", "outcomes", "budgetUsed"]) {
      expect(state).toHaveProperty(key);
    }
    expect(state.changes).toHaveLength(1);
    expect(state.locations).toHaveLength(2);
    expect(state.outcomes).toHaveLength(2);
    expect(state.budgetUsed.modelCalls).toBe(2);
  });

  test("R9.1 log.txt is written", async () => {
    const result = await runCase01();
    expect(readFileSync(join(result.runDir, "log.txt"), "utf8").length).toBeGreaterThan(0);
  });

  test("R9.1 no path under the home folder is written in full", async () => {
    const result = await runCase01();
    const home = homedir();
    const state = readFileSync(join(result.runDir, "state.json"), "utf8");
    const log = readFileSync(join(result.runDir, "log.txt"), "utf8");
    expect(state).not.toContain(home);
    expect(log).not.toContain(home);
    if (APP.startsWith(home + "/")) expect(log).toContain("~/");
  });

  test("R9.1 redactHome replaces the home prefix with ~ only on a path boundary", () => {
    expect(redactHome("/Users/seeded/a/b", "/Users/seeded")).toBe("~/a/b");
    expect(redactHome("repo /Users/seeded/a and /Users/seeded/b", "/Users/seeded")).toBe("repo ~/a and ~/b");
    expect(redactHome("/Users/seeded", "/Users/seeded")).toBe("~");
    expect(redactHome("/Users/seededother/a", "/Users/seeded")).toBe("/Users/seededother/a");
    expect(redactHome("/tmp/x", "/Users/seeded")).toBe("/tmp/x");
  });
});
