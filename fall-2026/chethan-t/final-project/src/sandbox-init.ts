// Entry point for `bun run sandbox-init` (R10.1). Creates the PRIVATE sandbox repo once and
// pushes the SYNTHETIC app's base code as its first commit. Prints the exact commands and runs
// them only after the owner types `yes`.
import { cpSync, mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, relative, resolve, sep } from "node:path";
import { loadConfig } from "./config";
import { realExec, shellQuote } from "./exec";
import { askOnStdin } from "./prompt";
import type { Ask, Exec, TargetConfig } from "./types";

export async function sandboxInit(opts: {
  config: TargetConfig;
  appDir: string;
  ask: Ask;
  exec: Exec;
  out?: (text: string) => void;
}): Promise<{ created: boolean; commands: string[] }> {
  const out = opts.out ?? ((t: string) => process.stdout.write(t));
  const repo = opts.config.sandboxRepo;
  const base = opts.config.baseBranch;

  // Read-only check first: never touch a repo that already exists.
  const view = await opts.exec(["gh", "repo", "view", repo]);
  if (view.code === 0) {
    out(`Refusing: ${repo} already exists. sandbox-init only creates it once; nothing was run.\n`);
    return { created: false, commands: [] };
  }

  const work = mkdtempSync(join(tmpdir(), "api-impact-sandbox-init-"));
  const src = join(work, "api-impact-sandbox");
  const steps: string[][] = [
    ["gh", "repo", "create", repo, "--private", "--description", "SYNTHETIC app used by API Impact (INFO 7375 final project)"],
    ["git", "-C", src, "init", "-b", base],
    ["git", "-C", src, "add", "-A"],
    ["git", "-C", src, "commit", "-m", "SYNTHETIC Shop app: base code for API Impact"],
    ["git", "-C", src, "remote", "add", "origin", `https://github.com/${repo}.git`],
    ["git", "-C", src, "push", "-u", "origin", base],
  ];
  const commands = steps.map(shellQuote);
  out(
    [
      `sandbox-init will create the PRIVATE repo ${repo} and push the SYNTHETIC app as its first commit on ${base}.`,
      `It first copies ${opts.appDir} (without node_modules, .git or dist) to ${src}, then runs exactly:`,
      ...commands.map((c) => `  ${c}`),
      "",
    ].join("\n"),
  );
  const answer = (await opts.ask("Type yes to run these commands: ", ["yes", "no"])).trim();
  if (answer !== "yes") {
    out("Not confirmed; nothing was run.\n");
    rmSync(work, { recursive: true, force: true });
    return { created: false, commands };
  }

  const appDir = resolve(opts.appDir);
  cpSync(appDir, src, {
    recursive: true,
    filter: (p) => {
      const parts = relative(appDir, p).split(sep);
      return !parts.includes("node_modules") && !parts.includes(".git") && !parts.includes("dist");
    },
  });
  for (const argv of steps) {
    out(`$ ${shellQuote(argv)}\n`);
    const r = await opts.exec(argv, { cwd: work });
    if (r.stdout.trim()) out(r.stdout.trim() + "\n");
    if (r.code !== 0) {
      out(`STOP: command failed (${r.code}): ${r.stderr.trim()}\n`);
      return { created: false, commands };
    }
  }
  out(`Created private ${repo} and pushed ${base}.\n`);
  return { created: true, commands };
}

if (import.meta.main) {
  const appDir = resolve(import.meta.dir, "..", "fixtures/app");
  const result = await sandboxInit({
    config: loadConfig(appDir),
    appDir,
    ask: askOnStdin as Ask,
    exec: realExec,
  });
  process.exit(result.created ? 0 : 1);
}
