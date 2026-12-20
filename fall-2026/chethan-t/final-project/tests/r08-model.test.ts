// CONTRACT §8: model calls. No test here calls Claude; the process call is a SEEDED recorder.
import { describe, expect, test } from "bun:test";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { claudeCommand, createLiveModel } from "../src/model";
import { runApiImpact } from "../src/run";
import {
  APP,
  BASE_SPEC,
  CASE01_MAPPER,
  CASE01_TYPES,
  DEV,
  fakeChecks,
  recordingExec,
  scriptedModel,
  throwingExec,
  tmp,
} from "./helpers";

describe("R8.1 live calls", () => {
  test("R8.1 the command is claude -p with every built-in tool and MCP server disabled", () => {
    const argv = claudeCommand();
    expect(argv[0]).toBe("claude");
    expect(argv).toContain("-p");
    expect(argv.indexOf("--tools")).toBeGreaterThan(0);
    expect(argv[argv.indexOf("--tools") + 1]).toBe("");
    expect(argv).toContain("--strict-mcp-config");
    for (const risky of ["--dangerously-skip-permissions", "--allowedTools", "--allowed-tools", "--mcp-config"]) {
      expect(argv).not.toContain(risky);
    }
  });

  test("R8.1 the exact command is shown and confirmed before first use, only once", async () => {
    const asked: string[] = [];
    const spawn = recordingExec(() => ({ code: 0, stdout: "SEEDED answer\n", stderr: "" }));
    const model = createLiveModel({
      confirm: async (command) => {
        asked.push(command);
        return true;
      },
      spawn,
      out: () => {},
    });
    const first = await model.complete("SEEDED prompt one");
    await model.complete("SEEDED prompt two");
    expect(asked).toHaveLength(1);
    expect(asked[0]).toContain("claude");
    expect(asked[0]).toContain("-p");
    expect(asked[0]).toContain("--tools");
    expect(spawn.calls).toHaveLength(2);
    expect(spawn.calls[0].argv).toEqual(claudeCommand());
    expect(spawn.calls[0].input).toBe("SEEDED prompt one");
    expect(first).toContain("SEEDED answer");
  });

  test("R8.1 without confirmation nothing is sent", async () => {
    const spawn = recordingExec();
    const model = createLiveModel({ confirm: async () => false, spawn, out: () => {} });
    await expect(model.complete("SEEDED prompt")).rejects.toThrow();
    expect(spawn.calls).toEqual([]);
  });
});

describe("R8.2 saved exchanges", () => {
  test("R8.2 every prompt and response is saved to runs/<runId>/model/<n>.json with its date", async () => {
    const model = scriptedModel([CASE01_TYPES, CASE01_MAPPER]);
    const result = await runApiImpact({
      repo: APP,
      oldSpec: BASE_SPEC,
      newSpec: DEV.renameFullName,
      runsDir: tmp("runs"),
      model,
      checks: fakeChecks(),
      autoDefer: true,
      out: () => {},
      spawn: throwingExec(),
      exec: throwingExec(),
    });
    const responses = [CASE01_TYPES, CASE01_MAPPER];
    for (const n of [1, 2]) {
      const saved = JSON.parse(readFileSync(join(result.runDir, "model", `${n}.json`), "utf8"));
      expect(saved.prompt).toBe(model.prompts[n - 1]);
      expect(saved.response).toBe(responses[n - 1]);
      expect(Number.isNaN(Date.parse(saved.date))).toBe(false);
    }
    expect(existsSync(join(result.runDir, "model", "3.json"))).toBe(false);
  });
});

describe("R8.3 replay", () => {
  function seededReplayDir(responses: string[]): string {
    const dir = tmp("replay");
    mkdirSync(join(dir, "model"));
    responses.forEach((response, i) =>
      writeFileSync(
        join(dir, "model", `${i + 1}.json`),
        JSON.stringify({ prompt: "SEEDED", response, date: "2026-12-19T00:00:00.000Z" }),
      ),
    );
    return dir;
  }

  const replayRun = (replay: string) =>
    runApiImpact({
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

  test("R8.3 reads saved responses in order and makes no model call", async () => {
    const result = await replayRun(seededReplayDir([CASE01_TYPES, CASE01_MAPPER]));
    expect(result.outcomes.map((o) => o.outcome)).toEqual(["fixed", "fixed"]);
    const mappers = readFileSync(join(result.scratchDir, "src/lib/mappers.ts"), "utf8").split("\n");
    expect(mappers[34]).toBe("    displayName: user.name,");
  });

  test("R8.3 a missing response stops the run", async () => {
    await expect(replayRun(seededReplayDir([CASE01_TYPES]))).rejects.toThrow(/replay/i);
  });
});
