// The one place a real process is started. Every gh, git, claude and check command goes
// through an injectable `Exec`; tests pass a recorder instead of this.
import type { Exec } from "./types";

export const realExec: Exec = async (argv, opts = {}) => {
  const proc = Bun.spawn(argv, {
    cwd: opts.cwd,
    stdin: opts.input !== undefined ? new TextEncoder().encode(opts.input) : "ignore",
    stdout: "pipe",
    stderr: "pipe",
  });
  const [stdout, stderr, code] = await Promise.all([
    new Response(proc.stdout).text(),
    new Response(proc.stderr).text(),
    proc.exited,
  ]);
  return { code, stdout, stderr };
};

/** Shows an argv the way a shell user would type it. */
export function shellQuote(argv: string[]): string {
  return argv
    .map((a) => (a === "" ? '""' : /^[\w@%+=:,./-]+$/.test(a) ? a : `'${a.replace(/'/g, `'\\''`)}'`))
    .join(" ");
}
