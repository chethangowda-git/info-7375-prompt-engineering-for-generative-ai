// Entry point for `bun run eval --split dev|held-out` (R11). Not implemented yet.
import type {
  AnswerKey,
  AnswerKeyCase,
  CaseScore,
  ChangeRecord,
  CheckRunner,
  Location,
  LocationOutcome,
  ModelClient,
  RunStatus,
  TargetConfig,
} from "./types";
import { notImplemented } from "./not-implemented";

/** §1: the split must be named; held-out only when passed explicitly. */
export function parseEvalArgs(argv: string[]): { split: "dev" | "held-out"; replay?: string } {
  return notImplemented("parseEvalArgs");
}

/** R11.5 */
export function loadAnswerKey(path: string, expectedSplit?: string): AnswerKey {
  return notImplemented("loadAnswerKey");
}

/** R11.1 */
export function scoreCase(opts: {
  keyCase: AnswerKeyCase;
  reported: Location[];
  outcomes: LocationOutcome[];
  status: RunStatus;
}): CaseScore {
  return notImplemented("scoreCase");
}

/** R11.2: `grep -n -w` of each old name (or old path segment) across sourceDirs. */
export function grepBaseline(opts: {
  repoDir: string;
  config: TargetConfig;
  changes: ChangeRecord[];
}): Location[] {
  return notImplemented("grepBaseline");
}

/** R11.1, R11.3, R11.4 */
export async function runEval(opts: {
  split: "dev" | "held-out";
  /** Folder holding `<split>/answer-key.json` and the case specs. Default: this project's eval/. */
  evalRoot?: string;
  appDir?: string;
  runsDir?: string;
  replay?: string;
  /** Test seam: a model per case. */
  model?: (caseName: string) => ModelClient;
  checks?: CheckRunner;
  now?: () => Date;
}): Promise<{ outDir: string; cases: Array<{ case: string; score: CaseScore }> }> {
  return notImplemented("runEval");
}

if (import.meta.main) notImplemented("eval CLI");
