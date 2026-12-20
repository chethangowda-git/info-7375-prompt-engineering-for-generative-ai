// R5.5: the fixed allowlist of check commands. The model can neither choose nor change them.
import { realExec } from "./exec";
import type { CheckRunner, Exec } from "./types";

export function checkCommands(): { tsc: string[]; tests: string[] } {
  return { tsc: ["./node_modules/.bin/tsc", "--noEmit"], tests: ["bun", "test"] };
}

export function realChecks(exec: Exec = realExec): CheckRunner {
  const run = async (argv: string[], dir: string) => {
    try {
      const r = await exec(argv, { cwd: dir });
      return { ok: r.code === 0, output: (r.stdout + (r.stderr ? "\n" + r.stderr : "")).trim() };
    } catch (error) {
      return { ok: false, output: `could not run ${argv.join(" ")}: ${(error as Error).message}` };
    }
  };
  return {
    tsc: (dir) => run(checkCommands().tsc, dir),
    tests: (dir) => run(checkCommands().tests, dir),
  };
}
