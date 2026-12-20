// Entry point for `bun run api-impact run ...` (CONTRACT.md §1).
import { runApiImpact } from "./run";
import type { RunOptions } from "./types";

const USAGE = `usage: bun run api-impact run --repo <dir> --old-spec <file> --new-spec <file>
                              [--replay <dir>] [--dry-run] [--keep] [--auto-defer]
                              [--runs-dir <dir>] [--run-id <id>]`;

export function parseRunArgs(argv: string[]): RunOptions {
  if (argv[0] !== "run") throw new Error(USAGE);
  const opts: Partial<RunOptions> = {};
  const value = (i: number, flag: string) => {
    const v = argv[i + 1];
    if (v === undefined || v.startsWith("--")) throw new Error(`${flag} needs a value\n${USAGE}`);
    return v;
  };
  for (let i = 1; i < argv.length; i++) {
    const flag = argv[i];
    switch (flag) {
      case "--repo":
        opts.repo = value(i++, flag);
        break;
      case "--old-spec":
        opts.oldSpec = value(i++, flag);
        break;
      case "--new-spec":
        opts.newSpec = value(i++, flag);
        break;
      case "--replay":
        opts.replay = value(i++, flag);
        break;
      case "--runs-dir":
        opts.runsDir = value(i++, flag);
        break;
      case "--run-id":
        opts.runId = value(i++, flag);
        break;
      case "--dry-run":
        opts.dryRun = true;
        break;
      case "--keep":
        opts.keep = true;
        break;
      case "--auto-defer":
        opts.autoDefer = true;
        break;
      default:
        throw new Error(`unknown argument ${flag}\n${USAGE}`);
    }
  }
  if (!opts.repo || !opts.oldSpec || !opts.newSpec) throw new Error(`--repo, --old-spec and --new-spec are required\n${USAGE}`);
  return opts as RunOptions;
}

if (import.meta.main) {
  try {
    const result = await runApiImpact(parseRunArgs(process.argv.slice(2)));
    console.log(`\nrun ${result.runId}: status ${result.status}, decision ${result.decision}, model calls ${result.modelCalls}`);
    console.log(`run folder: ${result.runDir.replace(process.cwd() + "/", "")}`);
  } catch (error) {
    console.error((error as Error).message);
    process.exit(1);
  }
}
