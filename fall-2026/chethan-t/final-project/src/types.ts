// Shared types for API Impact (CONTRACT.md). Types only, no logic.

export type ChangeClass = "fix" | "refuse" | "ignore";

export type ChangeKind =
  | "property-renamed"
  | "path-renamed"
  | "parameter-renamed"
  | "enum-value-renamed"
  | "property-removed"
  | "type-changed"
  | "property-added-optional"
  | "other";

/** R3.1: one record per difference between the old and new spec. */
export interface ChangeRecord {
  id: string;
  kind: ChangeKind;
  class: ChangeClass;
  /** Schema name for property and enum changes (`User`, `OrderStatus`). */
  schema?: string;
  /** Old name (property, path template, parameter or enum value); null when added. */
  oldName: string | null;
  /** New name; null when removed. */
  newName: string | null;
  /** What the scanner looks for: a schema property, a path template, a query parameter or an enum value. */
  target?: "property" | "path" | "parameter" | "enum";
  /** Human-readable note on what changed, for the gate and logs. */
  detail?: string;
}

/** §2: `api-impact.config.json` at the target's root. */
export interface TargetConfig {
  typesFile: string;
  sourceDirs: string[];
  testDirs: string[];
  sandboxRepo: string;
  baseBranch: string;
  /** Amendment A1: schema name -> interface or type alias name, when they differ. */
  schemaMap?: Record<string, string>;
}

/** R4.2: a scanner-confirmed location. `file` is relative to the repo, with `/`. */
export interface Location {
  changeId: string;
  file: string;
  line: number;
  text: string;
}

export interface BlockedCitation {
  reason: string;
  file?: string;
  line?: number;
}

export interface LocationOutcome extends Location {
  outcome: "fixed" | "refused";
  reason?: string;
  attempts: number;
  blockedCitations: BlockedCitation[];
  /** Amendment A2 (H5): a refusal given on a retry after this location was already fixed. */
  refusalAfterFix?: string;
}

export interface CheckResult {
  ok: boolean;
  output: string;
}

/** R5.5: runs the fixed allowlist of checks in a scratch copy. */
export interface CheckRunner {
  tsc(dir: string): Promise<CheckResult>;
  tests(dir: string): Promise<CheckResult>;
}

/** The fix agent's only channel: text in, text out. */
export interface ModelClient {
  complete(prompt: string): Promise<string>;
  /** Amendment A2 (M11): where answers come from, for the run log ("live claude -p", "replay ..."). */
  label?: string;
}

export interface ExecResult {
  code: number;
  stdout: string;
  stderr: string;
}

export type Exec = (
  argv: string[],
  opts?: { cwd?: string; input?: string },
) => Promise<ExecResult>;

export type Ask = (question: string, options: string[]) => Promise<string>;

export type RunStatus = "ready" | "blocked" | "partial";

export type Decision = "approve" | "refuse" | "defer";

/** R5.3 */
export interface EditAction {
  action: "edit";
  file: string;
  line: number;
  before: string;
  after: string;
}

export interface RefuseAction {
  action: "refuse";
  reason: string;
}

export type ModelAction = EditAction | RefuseAction;

export type ParseResult = { ok: true; value: ModelAction } | { ok: false; error: string };

/** R5.4 */
export interface CitationContext {
  scratchDir: string;
  testDirs: string[];
  /** Scanner-confirmed locations, with line numbers as they are now. */
  confirmed: Array<{ file: string; line: number }>;
}

export type CitationResult = { ok: true } | { ok: false; reason: string };

/** R7.1: what the gate shows. */
export interface GateSummary {
  runId: string;
  status: RunStatus;
  changes: ChangeRecord[];
  outcomes: LocationOutcome[];
  checks: { tsc: CheckResult; tests: CheckResult };
  diff: string;
}

/** R7.3 */
export interface ApprovalRecord {
  decision: Decision;
  diffSha256: string;
  timestamp: string;
  approver: "owner";
}

export interface RunOptions {
  repo: string;
  oldSpec: string;
  newSpec: string;
  replay?: string;
  dryRun?: boolean;
  keep?: boolean;
  autoDefer?: boolean;
  /** Where `runs/` lives. Default: this project's `runs/`. */
  runsDir?: string;
  runId?: string;
  /** Test seam; default is live `claude -p`, or replay when `replay` is set. */
  model?: ModelClient;
  /** Test seam for the live model's process call. */
  spawn?: Exec;
  /** R8.1: confirms the exact `claude -p` command before first use. */
  confirm?: (command: string) => Promise<boolean>;
  /** Test seam; default runs tsc and bun test. */
  checks?: CheckRunner;
  ask?: Ask;
  /** Test seam for git and gh. */
  exec?: Exec;
  out?: (text: string) => void;
}

export interface RunResult {
  runId: string;
  runDir: string;
  scratchDir: string;
  status: RunStatus;
  changes: ChangeRecord[];
  locations: Location[];
  outcomes: LocationOutcome[];
  modelCalls: number;
  diff: string;
  decision: Decision;
  checks: { tsc: CheckResult; tests: CheckResult };
}

/** R11.5 */
export interface AnswerKeyLocation {
  file: string;
  line: number;
  text: string;
  outcome: "fix" | "refuse";
  referenceFix: string | null;
}

export interface AnswerKeyCase {
  case: string;
  spec: string;
  description: string;
  expected: "fix" | "refuse" | "no-change";
  locations: AnswerKeyLocation[];
  mustNotTouch: Array<{ file: string; line: number; text: string }>;
}

export interface AnswerKey {
  split: string;
  cases: AnswerKeyCase[];
}

/** R11.1 */
export interface CaseScore {
  found: Array<{ file: string; line: number }>;
  missed: Array<{ file: string; line: number }>;
  falseFlags: Array<{ file: string; line: number }>;
  /** Each mustNotTouch hit as `file:line`. */
  mustNotTouchHits: string[];
  refusals: { correct: number; wrong: number };
  /** Share of non-refused fix locations with a `ready` run; null when there are none. */
  fixedWithinBudget: number | null;
}
