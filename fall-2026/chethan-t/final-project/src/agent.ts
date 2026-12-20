// CONTRACT §5: the fix agent loop. The model proposes; code parses, checks the citation,
// applies one line, runs the fixed checks, and decides what happens next.
import { existsSync, readFileSync, realpathSync, statSync, writeFileSync } from "node:fs";
import { isAbsolute, join, relative, resolve, sep } from "node:path";
import { isUnder } from "./config";
import type {
  BlockedCitation,
  ChangeRecord,
  CheckResult,
  CheckRunner,
  CitationContext,
  CitationResult,
  EditAction,
  Location,
  LocationOutcome,
  ModelClient,
  ParseResult,
  TargetConfig,
} from "./types";

export const MAX_ATTEMPTS_PER_LOCATION = 2;
export const MAX_MODEL_CALLS_PER_RUN = 20;
const CONTEXT_LINES = 5;

// ---------- R5.3: answer format ----------

const isObject = (v: unknown): v is Record<string, unknown> => typeof v === "object" && v !== null && !Array.isArray(v);
const hasExactly = (o: Record<string, unknown>, keys: string[]) =>
  Object.keys(o).length === keys.length && keys.every((k) => k in o);

/** R5.3: the model's answer must be one JSON object of a known shape. */
export function parseModelResponse(text: string): ParseResult {
  let value: unknown;
  try {
    value = JSON.parse(text.trim());
  } catch {
    return { ok: false, error: "not a single JSON object (no prose or code fences allowed)" };
  }
  if (!isObject(value)) return { ok: false, error: "the answer must be a JSON object" };
  if (value.action === "edit") {
    if (!hasExactly(value, ["action", "file", "line", "before", "after"])) {
      return { ok: false, error: 'an edit has exactly the fields "action", "file", "line", "before", "after"' };
    }
    const { file, line, before, after } = value;
    if (typeof file !== "string" || file === "") return { ok: false, error: '"file" must be a non-empty string' };
    if (typeof line !== "number" || !Number.isInteger(line)) return { ok: false, error: '"line" must be an integer' };
    if (typeof before !== "string" || typeof after !== "string") {
      return { ok: false, error: '"before" and "after" must be strings' };
    }
    return { ok: true, value: { action: "edit", file, line, before, after } };
  }
  if (value.action === "refuse") {
    if (!hasExactly(value, ["action", "reason"])) return { ok: false, error: 'a refusal has exactly "action" and "reason"' };
    if (typeof value.reason !== "string" || value.reason.trim() === "") {
      return { ok: false, error: '"reason" must be a non-empty string' };
    }
    return { ok: true, value: { action: "refuse", reason: value.reason } };
  }
  return { ok: false, error: 'the only actions are "edit" and "refuse"' };
}

// ---------- R5.4: citation check ----------

/** Lines of a file, without a phantom empty line after the final newline. */
export function fileLines(text: string): string[] {
  const lines = text.split("\n");
  if (text.endsWith("\n")) lines.pop();
  return lines;
}

const toPosix = (p: string) => p.split(sep).join("/");

/** R5.4: code checks a citation before any edit. */
export function checkCitation(edit: EditAction, ctx: CitationContext): CitationResult {
  // 1. Inside the scratch copy, an existing file, not under testDirs (or node_modules).
  if (isAbsolute(edit.file)) return { ok: false, reason: `file ${edit.file} is an absolute path, outside the scratch copy` };
  const scratch = realpathSync(ctx.scratchDir);
  const full = resolve(scratch, edit.file);
  const rel = toPosix(relative(scratch, full));
  if (rel === "" || rel.startsWith("..") || isAbsolute(rel)) {
    return { ok: false, reason: `file ${edit.file} is outside the scratch copy` };
  }
  if (!existsSync(full) || !statSync(full).isFile()) return { ok: false, reason: `file ${edit.file} does not exist` };
  const real = toPosix(relative(scratch, realpathSync(full)));
  if (real.startsWith("..") || isAbsolute(real) || real.split("/").includes("node_modules")) {
    return { ok: false, reason: `file ${edit.file} resolves outside the editable scratch copy` };
  }
  if (isUnder(rel, ctx.testDirs)) return { ok: false, reason: `file ${rel} is under testDirs; test files are never edited` };

  // 2. The line exists in the file as it is now.
  const lines = fileLines(readFileSync(full, "utf8"));
  if (edit.line < 1 || edit.line > lines.length) {
    return { ok: false, reason: `line ${edit.line} does not exist in ${rel} (it has ${lines.length} lines)` };
  }

  // 3. The quoted text is exactly that line.
  if (edit.before !== lines[edit.line - 1]) {
    return {
      ok: false,
      reason: `before text does not match line ${edit.line} of ${rel}: quoted ${JSON.stringify(edit.before)}, actual ${JSON.stringify(lines[edit.line - 1])}`,
    };
  }

  // 4. A scanner-confirmed location, with current line numbers.
  if (!ctx.confirmed.some((c) => c.file === rel && c.line === edit.line)) {
    return { ok: false, reason: `${rel}:${edit.line} is not a scanner-confirmed location for this prompt` };
  }
  return { ok: true };
}

// ---------- check output parsing ----------

export interface ErrorRef {
  file: string;
  line: number;
  text: string;
}

/** tsc errors (`file(line,col): error TS...`) and stack/locator lines (`file:line`) in check output. */
export function errorRefs(output: string, scratchDir: string): ErrorRef[] {
  let text = output;
  for (const prefix of new Set([scratchDir, safeRealpath(scratchDir)])) text = text.split(prefix + "/").join("");
  const refs: ErrorRef[] = [];
  for (const raw of text.split("\n")) {
    const line = raw.replace(/\x1b\[[0-9;]*m/g, "");
    const tsc = line.match(/^\s*([^\s()]+\.[cm]?[jt]sx?)\((\d+),\d+\): error /);
    if (tsc) {
      refs.push({ file: tsc[1], line: Number(tsc[2]), text: line.trim() });
      continue;
    }
    for (const m of line.matchAll(/(?:^|[\s(])\.?\/?([\w./-]+\.[cm]?[jt]sx?):(\d+)(?::\d+)?/g)) {
      refs.push({ file: m[1], line: Number(m[2]), text: line.trim() });
    }
  }
  return refs;
}

function safeRealpath(p: string): string {
  try {
    return realpathSync(p);
  } catch {
    return p;
  }
}

// ---------- the loop ----------

interface LocationState {
  index: number;
  location: Location;
  change: ChangeRecord;
  /** Current line number in the scratch copy. */
  line: number;
  /** How many lines the location spans now (an edit may have split it). */
  span: number;
  outcome: "pending" | "fixed" | "refused";
  reason?: string;
  attempts: number;
  blocked: BlockedCitation[];
  feedback?: string;
}

export interface FixLoopOptions {
  scratchDir: string;
  config: TargetConfig;
  changes: ChangeRecord[];
  locations: Location[];
  model: ModelClient;
  checks: CheckRunner;
  /** Reruns the scanner on the scratch copy (R5.4, after a line-count change). */
  rescan: () => Location[];
  log: (line: string) => void;
  saveExchange: (prompt: string, response: string) => void;
}

export interface FixLoopResult {
  outcomes: LocationOutcome[];
  modelCalls: number;
  editedFiles: string[];
  checks: { tsc: CheckResult; tests: CheckResult };
}

function buildPrompt(st: LocationState, scratchDir: string): string {
  const lines = fileLines(readFileSync(join(scratchDir, st.location.file), "utf8"));
  const from = Math.max(1, st.line - CONTEXT_LINES);
  const to = Math.min(lines.length, st.line + st.span - 1 + CONTEXT_LINES);
  const nearby: string[] = [];
  for (let n = from; n <= to; n++) {
    const marker = n >= st.line && n < st.line + st.span ? ">" : " ";
    nearby.push(`${marker} ${String(n).padStart(4)} | ${lines[n - 1]}`);
  }
  const { id, kind, schema, oldName, newName, detail } = st.change;
  const change = { id, kind, schema, oldName, newName, detail };
  const parts = [
    "You are fixing one line of a TypeScript frontend after its backend changed its OpenAPI spec.",
    "",
    "Answer with exactly one JSON object and nothing else: no prose, no markdown, no code fences.",
    "Either an edit of the cited line:",
    '{"action":"edit","file":"<file path as given>","line":<line number>,"before":"<the exact current text of that line>","after":"<the replacement line>"}',
    "or a refusal:",
    '{"action":"refuse","reason":"<why this line cannot be fixed safely>"}',
    "",
    "Rules: edit only the cited line. \"before\" must equal the current line exactly, including leading spaces.",
    "Keep the line's indentation and style. Refuse if the change would need a product decision.",
    "",
    "Change record (from the spec diff):",
    JSON.stringify(change, null, 2),
    "",
    `File: ${st.location.file}`,
    `Line ${st.line}, current text:`,
    lines.slice(st.line - 1, st.line - 1 + st.span).join("\n"),
    "",
    `Nearby lines (${st.location.file}):`,
    ...nearby,
  ];
  if (st.feedback) parts.push("", "Errors from your previous attempt for this file:", st.feedback);
  return parts.join("\n") + "\n";
}

/** R5.1 to R5.7: one pass over the locations, then the final checks with feedback. */
export async function runFixLoop(opts: FixLoopOptions): Promise<FixLoopResult> {
  const { scratchDir, config, model, checks, log } = opts;
  const byId = new Map(opts.changes.map((c) => [c.id, c]));
  const states: LocationState[] = opts.locations.map((location, index) => ({
    index,
    location,
    change: byId.get(location.changeId)!,
    line: location.line,
    span: 1,
    outcome: "pending",
    attempts: 0,
    blocked: [],
  }));
  const editedFiles = new Set<string>();
  let modelCalls = 0;
  const label = (st: LocationState) => `${st.location.file}:${st.line} [${st.change.id}]`;

  /** Keeps every later location in the same file on its current line after an edit changed the count. */
  function shiftAfter(st: LocationState, delta: number) {
    for (const other of states) {
      if (other !== st && other.location.file === st.location.file && other.line > st.line) other.line += delta;
    }
    const rescanned = opts.rescan();
    log(`line count of ${st.location.file} changed by ${delta}; scanner rerun found ${rescanned.length} location(s)`);
    for (const other of states) {
      if (other.outcome !== "pending" || other.location.file !== st.location.file) continue;
      const confirmed = rescanned.some((l) => l.changeId === other.change.id && l.file === other.location.file && l.line === other.line);
      log(`  ${label(other)}: ${confirmed ? "confirmed by the rescan" : "WARNING: not confirmed by the rescan"}`);
    }
  }

  async function attempt(st: LocationState): Promise<void> {
    while (st.attempts < MAX_ATTEMPTS_PER_LOCATION) {
      if (modelCalls >= MAX_MODEL_CALLS_PER_RUN) {
        log(`${label(st)}: run budget of ${MAX_MODEL_CALLS_PER_RUN} model calls used`);
        break;
      }
      const prompt = buildPrompt(st, scratchDir);
      const response = await model.complete(prompt);
      modelCalls++;
      st.attempts++;
      opts.saveExchange(prompt, response);

      const parsed = parseModelResponse(response);
      if (!parsed.ok) {
        log(`${label(st)}: attempt ${st.attempts} failed: malformed answer (${parsed.error})`);
        st.feedback = `Your previous answer was rejected: ${parsed.error}. Answer with one JSON object only.`;
        continue;
      }
      if (parsed.value.action === "refuse") {
        log(`${label(st)}: attempt ${st.attempts}: model refused: ${parsed.value.reason}`);
        if (st.outcome === "pending") {
          st.outcome = "refused";
          st.reason = `model refused: ${parsed.value.reason}`;
        }
        return;
      }
      const edit = parsed.value;
      const citation = checkCitation(edit, {
        scratchDir,
        testDirs: config.testDirs,
        confirmed: [{ file: st.location.file, line: st.line }],
      });
      if (!citation.ok) {
        st.blocked.push({ reason: citation.reason, file: edit.file, line: edit.line });
        log(`${label(st)}: attempt ${st.attempts}: BLOCKED citation ${edit.file}:${edit.line}: ${citation.reason}; no file changed`);
        st.feedback = `Your previous edit was blocked: ${citation.reason}. Cite line ${st.line} of ${st.location.file} with its exact current text.`;
        continue;
      }

      // Apply: one cited line replaced by the answer's text.
      const path = join(scratchDir, st.location.file);
      const text = readFileSync(path, "utf8");
      const lines = fileLines(text);
      const replacement = edit.after.split("\n");
      lines.splice(edit.line - 1, 1, ...replacement);
      writeFileSync(path, lines.join("\n") + (text.endsWith("\n") ? "\n" : ""));
      editedFiles.add(st.location.file);
      // If the location had spanned several lines after an earlier split, only the cited line changed.
      const delta = replacement.length - 1;
      st.span = Math.max(1, st.span + delta);
      st.outcome = "fixed";
      st.reason = undefined;
      log(`${label(st)}: attempt ${st.attempts}: applied ${JSON.stringify(edit.before)} -> ${JSON.stringify(edit.after)}`);
      if (delta !== 0) shiftAfter(st, delta);

      // R5.5: tsc after each applied edit; errors on this location's lines go back to the model.
      const tsc = await checks.tsc(scratchDir);
      const mine = errorRefs(tsc.output, scratchDir).filter(
        (e) => e.file === st.location.file && e.line >= st.line && e.line < st.line + st.span,
      );
      log(`${label(st)}: tsc after edit: ${tsc.ok ? "pass" : `fail (${mine.length} error(s) on this location)`}`);
      if (!tsc.ok && mine.length > 0 && st.attempts < MAX_ATTEMPTS_PER_LOCATION) {
        st.feedback = mine.map((e) => e.text).join("\n");
        continue;
      }
      return;
    }
    if (st.outcome === "pending") {
      st.outcome = "refused";
      st.reason =
        st.attempts >= MAX_ATTEMPTS_PER_LOCATION
          ? `no accepted edit within ${MAX_ATTEMPTS_PER_LOCATION} attempts`
          : `run budget of ${MAX_MODEL_CALLS_PER_RUN} model calls used`;
    }
  }

  // First pass, in scanner order.
  for (const st of states) {
    if (st.change.class === "refuse") {
      st.outcome = "refused";
      st.reason = `refused by rule (R5.1): ${st.change.kind}${st.change.detail ? ` — ${st.change.detail}` : ""}; needs a product decision`;
      log(`${label(st)}: ${st.reason}`);
      continue;
    }
    await attempt(st);
  }

  // Final checks; failures go back to locations in the failing files while budget remains.
  const finalChecks = async () => {
    const tsc = await checks.tsc(scratchDir);
    const tests = await checks.tests(scratchDir);
    log(`final checks: tsc ${tsc.ok ? "pass" : "FAIL"}, tests ${tests.ok ? "pass" : "FAIL"}`);
    return { tsc, tests };
  };
  let final = await finalChecks();
  while (!(final.tsc.ok && final.tests.ok) && modelCalls < MAX_MODEL_CALLS_PER_RUN) {
    const refs = [
      ...(final.tsc.ok ? [] : errorRefs(final.tsc.output, scratchDir)),
      ...(final.tests.ok ? [] : errorRefs(final.tests.output, scratchDir)),
    ];
    const eligible = states.filter(
      (st) => st.change.class === "fix" && st.outcome === "fixed" && st.attempts < MAX_ATTEMPTS_PER_LOCATION,
    );
    const targets: Array<{ st: LocationState; errors: ErrorRef[] }> = [];
    for (const st of eligible) {
      const inFile = refs.filter((r) => r.file === st.location.file);
      if (inFile.length === 0) continue;
      const onLine = inFile.filter((r) => r.line >= st.line && r.line < st.line + st.span);
      const anyLocationLine = inFile.some((r) =>
        states.some((o) => o.location.file === r.file && r.line >= o.line && r.line < o.line + o.span),
      );
      // Errors on this location's line, or file-level errors that no location's line explains.
      if (onLine.length > 0) targets.push({ st, errors: onLine });
      else if (!anyLocationLine) targets.push({ st, errors: inFile });
    }
    if (targets.length === 0) break;
    for (const { st, errors } of targets) {
      if (modelCalls >= MAX_MODEL_CALLS_PER_RUN) break;
      st.feedback = [...new Set(errors.map((e) => e.text))].join("\n").slice(0, 4000);
      log(`${label(st)}: final checks failed in this file; feeding errors back`);
      await attempt(st);
    }
    final = await finalChecks();
  }

  const outcomes: LocationOutcome[] = states.map((st) => {
    const o: LocationOutcome = {
      ...st.location,
      outcome: st.outcome === "fixed" ? "fixed" : "refused",
      attempts: st.attempts,
      blockedCitations: st.blocked,
    };
    if (st.outcome !== "fixed") o.reason = st.reason ?? "not attempted";
    return o;
  });
  return { outcomes, modelCalls, editedFiles: [...editedFiles].sort(), checks: final };
}
