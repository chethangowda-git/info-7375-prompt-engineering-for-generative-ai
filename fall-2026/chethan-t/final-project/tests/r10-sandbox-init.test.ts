// CONTRACT §10: sandbox setup. Every gh/git command is recorded, never run.
import { describe, expect, test } from "bun:test";
import { loadConfig } from "../src/config";
import { sandboxInit } from "../src/sandbox-init";
import { APP, COURSE_REPO, recordingExec, SANDBOX_REPO } from "./helpers";

const isReadOnly = (argv: string[]) =>
  (argv[0] === "gh" && argv[1] === "repo" && argv[2] === "view") ||
  (argv[0] === "gh" && argv[1] === "auth" && argv[2] === "status");

/** SEEDED gh: `gh repo view` fails (no such repo) unless `exists`. */
const seededGh = (exists: boolean) =>
  recordingExec((argv) =>
    argv[0] === "gh" && argv[1] === "repo" && argv[2] === "view"
      ? { code: exists ? 0 : 1, stdout: "", stderr: exists ? "" : "SEEDED: not found" }
      : undefined,
  );

function init(answer: string, exists = false) {
  const exec = seededGh(exists);
  let printed = "";
  let asked = 0;
  const run = sandboxInit({
    config: loadConfig(APP),
    appDir: APP,
    ask: async () => {
      asked++;
      return answer;
    },
    exec,
    out: (t) => (printed += t),
  });
  return run.then((result) => ({ result, exec, printed, asked: () => asked }));
}

describe("R10.1 sandbox-init", () => {
  test("R10.1 prints the exact gh commands for a private sandbox repo before asking", async () => {
    const { result, printed, asked } = await init("no");
    expect(asked()).toBe(1);
    expect(printed).toContain(`gh repo create ${SANDBOX_REPO}`);
    expect(printed).toContain("--private");
    expect(printed).not.toContain("--public");
    for (const command of result.commands) expect(printed).toContain(command);
  });

  test("R10.1 runs nothing that changes anything unless the owner types yes", async () => {
    for (const answer of ["no", "y", "", "yes please"]) {
      const { result, exec } = await init(answer);
      expect(result.created).toBe(false);
      expect(exec.calls.filter((c) => !isReadOnly(c.argv))).toEqual([]);
    }
  });

  test("R10.1 on yes: creates the private sandbox repo and pushes main", async () => {
    const { result, exec } = await init("yes");
    expect(result.created).toBe(true);
    const joined = exec.calls.map((c) => c.argv.join(" "));
    const create = exec.calls.find((c) => c.argv[0] === "gh" && c.argv[1] === "repo" && c.argv[2] === "create");
    expect(create).toBeDefined();
    expect(create!.argv[3]).toBe(SANDBOX_REPO);
    expect(create!.argv).toContain("--private");
    expect(joined.some((j) => j.includes("push"))).toBe(true);
    expect(joined.some((j) => /\bmain\b/.test(j))).toBe(true);
    expect(joined.some((j) => j.includes("--public"))).toBe(false);
  });

  test("R10.1 never touches another repo or the course repo's own git", async () => {
    const { exec } = await init("yes");
    for (const c of exec.calls) {
      for (const arg of c.argv) {
        if (arg.includes("chethangowda-git/") || arg.includes("github.com")) expect(arg).toContain("api-impact-sandbox");
      }
      if (c.cwd) expect(c.cwd.startsWith(COURSE_REPO)).toBe(false);
    }
  });

  test("R10.1 refuses if the sandbox repo already exists, without asking", async () => {
    const { result, exec, asked } = await init("yes", true);
    expect(result.created).toBe(false);
    expect(asked()).toBe(0);
    expect(exec.calls.filter((c) => !isReadOnly(c.argv))).toEqual([]);
  });
});
