// Entry point for `bun run eval --split dev|held-out [--replay <dir>]` (R11).
// Cases are the split's spec files. Each runs on a scratch copy of fixtures/app with
// --auto-defer. The answer key is read only by the scorer, after every run has finished (R11.3).
import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { basename, join, relative, resolve, sep } from "node:path";
import { isUnder, loadConfig } from "./config";
import { realExec } from "./exec";
import { createLiveModel } from "./model";
import { askOnStdin } from "./prompt";
import { PROJECT_ROOT, runApiImpact } from "./run";
import { targetOf } from "./scanner";
import { redactHome } from "./state";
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

/** §1: the split must be named; held-out only when passed explicitly. */
export function parseEvalArgs(argv: string[]): { split: "dev" | "held-out"; replay?: string } {
  let split: string | undefined;
  let replay: string | undefined;
  for (let i = 0; i < argv.length; i++) {
    const flag = argv[i];
    const value = argv[i + 1];
    if (flag === "--split" || flag === "--replay") {
      if (value === undefined || value.startsWith("--")) throw new Error(`${flag} needs a value`);
      if (flag === "--split") split = value;
      else replay = value;
      i++;
    } else {
      throw new Error(`unknown argument ${flag}`);
    }
  }
  if (split === undefined) throw new Error("name the split: --split dev or --split held-out");
  if (split !== "dev" && split !== "held-out") throw new Error(`unknown split ${split}: use dev or held-out`);
  return replay === undefined ? { split } : { split, replay };
}

// ---------- R11.5: answer-key format ----------

const isObj = (v: unknown): v is Record<string, any> => typeof v === "object" && v !== null && !Array.isArray(v);
const isLine = (v: unknown) => typeof v === "number" && Number.isInteger(v) && v >= 1;

export function loadAnswerKey(path: string, expectedSplit?: string): AnswerKey {
  const key = JSON.parse(readFileSync(path, "utf8"));
  const fail = (why: string): never => {
    throw new Error(`answer key ${basename(path)}: ${why}`);
  };
  if (!isObj(key)) fail("not an object");
  if (typeof key.split !== "string") fail("missing split");
  if (expectedSplit !== undefined && key.split !== expectedSplit) fail(`is for split ${key.split}, not ${expectedSplit}`);
  if (!Array.isArray(key.cases)) fail("cases must be a list");
  key.cases.forEach((c: any, i: number) => {
    const where = `case ${i + 1}`;
    if (!isObj(c)) fail(`${where} is not an object`);
    for (const field of ["case", "spec", "description"]) {
      if (typeof c[field] !== "string" || c[field] === "") fail(`${where}: ${field} must be a string`);
    }
    if (!["fix", "refuse", "no-change"].includes(c.expected)) fail(`${where}: expected must be fix, refuse or no-change`);
    if (!Array.isArray(c.locations)) fail(`${where}: locations must be a list`);
    c.locations.forEach((l: any, j: number) => {
      if (!isObj(l) || typeof l.file !== "string" || !isLine(l.line) || typeof l.text !== "string") {
        fail(`${where} location ${j + 1}: needs file, integer line and text`);
      }
      if (l.outcome !== "fix" && l.outcome !== "refuse") fail(`${where} location ${j + 1}: outcome must be fix or refuse`);
      if (!(l.referenceFix === null || typeof l.referenceFix === "string")) {
        fail(`${where} location ${j + 1}: referenceFix must be a string or null`);
      }
    });
    if (!Array.isArray(c.mustNotTouch)) fail(`${where}: mustNotTouch must be a list`);
    c.mustNotTouch.forEach((m: any, j: number) => {
      if (!isObj(m) || typeof m.file !== "string" || !isLine(m.line) || typeof m.text !== "string") {
        fail(`${where} mustNotTouch ${j + 1}: needs file, integer line and text`);
      }
    });
  });
  return key as AnswerKey;
}

// ---------- R11.1: scoring ----------

const k = (l: { file: string; line: number }) => `${l.file}:${l.line}`;
const unique = <T extends { file: string; line: number }>(ls: T[]) => [...new Map(ls.map((l) => [k(l), l])).values()];

/** Numerator and denominator behind fixedWithinBudget. */
function fixedCounts(keyCase: AnswerKeyCase, outcomes: LocationOutcome[], status: RunStatus) {
  const outcomeAt = new Map<string, "fixed" | "refused">();
  for (const o of outcomes) {
    if (outcomeAt.get(k(o)) !== "refused") outcomeAt.set(k(o), o.outcome);
  }
  const candidates = keyCase.locations.filter((l) => l.outcome === "fix" && outcomeAt.get(k(l)) !== "refused");
  const fixed = status === "ready" ? candidates.filter((l) => outcomeAt.get(k(l)) === "fixed").length : 0;
  return { fixed, of: candidates.length };
}

export function scoreCase(opts: {
  keyCase: AnswerKeyCase;
  reported: Location[];
  outcomes: LocationOutcome[];
  status: RunStatus;
}): CaseScore {
  const { keyCase } = opts;
  const keyed = new Map(keyCase.locations.map((l) => [k(l), l]));
  const reported = unique(opts.reported);
  const reportedKeys = new Set(reported.map(k));
  const pos = (l: { file: string; line: number }) => ({ file: l.file, line: l.line });

  const refusedAt = new Set(opts.outcomes.filter((o) => o.outcome === "refused").map(k));
  let correct = 0;
  let wrong = 0;
  for (const at of refusedAt) {
    if (keyed.get(at)?.outcome === "refuse") correct++;
    else wrong++;
  }
  const { fixed, of } = fixedCounts(keyCase, opts.outcomes, opts.status);
  return {
    found: keyCase.locations.filter((l) => reportedKeys.has(k(l))).map(pos),
    missed: keyCase.locations.filter((l) => !reportedKeys.has(k(l))).map(pos),
    falseFlags: reported.filter((l) => !keyed.has(k(l))).map(pos),
    mustNotTouchHits: keyCase.mustNotTouch.filter((m) => reportedKeys.has(k(m))).map(k),
    refusals: { correct, wrong },
    fixedWithinBudget: of === 0 ? null : fixed / of,
  };
}

// ---------- R11.2: grep baseline ----------

/** The word grep looks for: the old name, or for a path the old segment(s) that changed. */
function grepWords(change: ChangeRecord): string[] {
  const old = change.oldName;
  if (old === null) return [];
  if (targetOf(change) !== "path") return [old];
  const oldSegs = old.split("/").filter((s) => s !== "" && !/^\{.*\}$/.test(s));
  const newSegs = new Set((change.newName ?? "").split("/"));
  const changed = oldSegs.filter((s) => !newSegs.has(s));
  return changed.length > 0 ? changed : oldSegs.slice(-1);
}

/** R11.2: `grep -n -w` of each old name (or old path segment) across sourceDirs. */
export function grepBaseline(opts: { repoDir: string; config: TargetConfig; changes: ChangeRecord[] }): Location[] {
  const repo = resolve(opts.repoDir);
  const out: Location[] = [];
  for (const change of opts.changes) {
    if (change.class === "ignore" || targetOf(change) === undefined) continue;
    for (const word of grepWords(change)) {
      for (const dir of opts.config.sourceDirs) {
        if (!existsSync(join(repo, dir))) continue;
        const r = spawnSync("grep", ["-r", "-n", "-w", "-F", "-e", word, dir], { cwd: repo, encoding: "utf8" });
        if (r.status !== 0 && r.status !== 1) throw new Error(`grep failed: ${r.stderr}`);
        for (const line of r.stdout.split("\n")) {
          const m = line.match(/^(.+?):(\d+):(.*)$/);
          if (!m) continue;
          const file = m[1].split(sep).join("/");
          if (isUnder(file, opts.config.testDirs) || file.split("/").includes("node_modules")) continue;
          out.push({ changeId: change.id, file, line: Number(m[2]), text: m[3] });
        }
      }
    }
  }
  return out.sort((a, b) => (a.file < b.file ? -1 : a.file > b.file ? 1 : a.line - b.line));
}

// ---------- R11.1, R11.3, R11.4: the evaluation run ----------

interface CaseRun {
  case: string;
  spec: string;
  status: RunStatus | "error";
  error?: string;
  modelCalls: number;
  reported: Location[];
  outcomes: LocationOutcome[];
  grep: Location[];
  checks?: { tsc: boolean; tests: boolean };
}

const pct = (n: number, d: number) => (d === 0 ? "n/a" : `${((100 * n) / d).toFixed(1)}% (${n}/${d})`);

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
  const evalRoot = opts.evalRoot ?? join(PROJECT_ROOT, "eval");
  const appDir = resolve(opts.appDir ?? join(PROJECT_ROOT, "fixtures/app"));
  const runsDir = opts.runsDir ?? join(PROJECT_ROOT, "runs");
  const now = opts.now ?? (() => new Date());
  const started = now();
  const outDir = join(runsDir, `eval-${opts.split}-${started.toISOString().replace(/[:.]/g, "-")}`);
  mkdirSync(outDir, { recursive: true });
  const config = loadConfig(appDir);
  const splitDir = join(evalRoot, opts.split);
  const specs = readdirSync(splitDir).filter((f) => f.endsWith(".yaml")).sort();

  // One live model for the whole evaluation, so the command is confirmed once.
  let live: ModelClient | undefined;
  const modelFor = (caseName: string): ModelClient | undefined => {
    if (opts.model) return opts.model(caseName);
    if (opts.replay) return undefined;
    live ??= createLiveModel({
      confirm: async () => (await askOnStdin("Type yes to confirm: ")).trim() === "yes",
      spawn: realExec,
    });
    return live;
  };

  const runs: CaseRun[] = [];
  for (const spec of specs) {
    const caseName = spec.replace(/\.yaml$/, "");
    let printed = "";
    const record: CaseRun = { case: caseName, spec, status: "error", modelCalls: 0, reported: [], outcomes: [], grep: [] };
    try {
      const result = await runApiImpact({
        repo: appDir,
        oldSpec: join(appDir, "openapi.yaml"),
        newSpec: join(splitDir, spec),
        runsDir: outDir,
        runId: caseName,
        model: modelFor(caseName),
        replay: opts.replay ? join(opts.replay, caseName) : undefined,
        checks: opts.checks,
        autoDefer: true,
        out: (t) => (printed += t),
        ask: async () => {
          throw new Error("the evaluation never asks at the gate (--auto-defer)");
        },
      });
      Object.assign(record, {
        status: result.status,
        modelCalls: result.modelCalls,
        reported: result.locations,
        outcomes: result.outcomes,
        checks: { tsc: result.checks.tsc.ok, tests: result.checks.tests.ok },
      });
      record.grep = grepBaseline({ repoDir: appDir, config, changes: result.changes });
    } catch (error) {
      record.error = (error as Error).message;
      printed += `\nERROR: ${record.error}\n`;
    }
    mkdirSync(join(outDir, caseName), { recursive: true });
    writeFileSync(join(outDir, caseName, "output.txt"), redactHome(printed));
    writeFileSync(join(outDir, caseName, "grep-baseline.json"), JSON.stringify(record.grep, null, 2) + "\n");
    runs.push(record);
  }

  // R11.3: the answer key is read here, after every run, and only by the scorer.
  const key = loadAnswerKey(join(splitDir, "answer-key.json"), opts.split);
  const cases: Array<{ case: string; score: CaseScore }> = [];
  const rows: any[] = [];
  const total = {
    agent: { found: 0, keyed: 0, reported: 0, falseFlags: 0, mustNotTouch: 0, correct: 0, wrong: 0, fixed: 0, fixable: 0 },
    grep: { found: 0, keyed: 0, reported: 0, falseFlags: 0, mustNotTouch: 0 },
  };
  for (const run of runs) {
    const keyCase = key.cases.find((c) => c.case === run.case);
    if (!keyCase) {
      rows.push({ case: run.case, note: "no answer-key entry" });
      continue;
    }
    const status: RunStatus = run.status === "error" ? "blocked" : run.status;
    const score = scoreCase({ keyCase, reported: run.reported, outcomes: run.outcomes, status });
    const grep = scoreCase({ keyCase, reported: run.grep, outcomes: [], status: "blocked" });
    const counts = fixedCounts(keyCase, run.outcomes, status);
    cases.push({ case: run.case, score });
    const a = total.agent;
    a.found += score.found.length;
    a.keyed += keyCase.locations.length;
    a.reported += unique(run.reported).length;
    a.falseFlags += score.falseFlags.length;
    a.mustNotTouch += score.mustNotTouchHits.length;
    a.correct += score.refusals.correct;
    a.wrong += score.refusals.wrong;
    a.fixed += counts.fixed;
    a.fixable += counts.of;
    const g = total.grep;
    g.found += grep.found.length;
    g.keyed += keyCase.locations.length;
    g.reported += unique(run.grep).length;
    g.falseFlags += grep.falseFlags.length;
    g.mustNotTouch += grep.mustNotTouchHits.length;
    rows.push({
      case: run.case,
      expected: keyCase.expected,
      status: run.status,
      error: run.error,
      modelCalls: run.modelCalls,
      checks: run.checks,
      agent: score,
      grep: { found: grep.found, missed: grep.missed, falseFlags: grep.falseFlags, mustNotTouchHits: grep.mustNotTouchHits },
    });
  }

  const a = total.agent;
  const g = total.grep;
  const summary = {
    split: opts.split,
    started: started.toISOString(),
    model: opts.replay ? `replay from ${opts.replay}` : opts.model ? "injected" : "live claude -p",
    definitions: {
      found: "answer-key locations the scanner reported (file and line)",
      falseFlagRate: "reported locations not in the answer key / all reported locations",
      fixedWithinBudget: "answer-key fix locations not refused, fixed in a ready run / all such locations",
    },
    totals: {
      agent: {
        found: pct(a.found, a.keyed),
        falseFlags: pct(a.falseFlags, a.reported),
        mustNotTouchHits: a.mustNotTouch,
        refusals: { correct: a.correct, wrong: a.wrong },
        fixedWithinBudget: pct(a.fixed, a.fixable),
      },
      grep: { found: pct(g.found, g.keyed), falseFlags: pct(g.falseFlags, g.reported), mustNotTouchHits: g.mustNotTouch },
    },
    cases: rows,
  };
  writeFileSync(join(outDir, "summary.json"), redactHome(JSON.stringify(summary, null, 2)) + "\n");
  const md = [
    `# Evaluation: ${opts.split} (${summary.model}), ${summary.started}`,
    "",
    "| | API Impact | grep baseline |",
    "|---|---|---|",
    `| found | ${summary.totals.agent.found} | ${summary.totals.grep.found} |`,
    `| false flags | ${summary.totals.agent.falseFlags} | ${summary.totals.grep.falseFlags} |`,
    `| mustNotTouch hits | ${a.mustNotTouch} | ${g.mustNotTouch} |`,
    `| refusals correct / wrong | ${a.correct} / ${a.wrong} | — |`,
    `| fixed within budget | ${summary.totals.agent.fixedWithinBudget} | — |`,
    "",
    "| case | expected | status | model calls | found | missed | false flags | refusals ok/wrong | grep found | grep false flags |",
    "|---|---|---|---|---|---|---|---|---|---|",
    ...rows
      .filter((r) => r.agent)
      .map(
        (r) =>
          `| ${r.case} | ${r.expected} | ${r.status}${r.error ? ` (${r.error})` : ""} | ${r.modelCalls} | ${r.agent.found.length} | ${r.agent.missed.length} | ${r.agent.falseFlags.length} | ${r.agent.refusals.correct}/${r.agent.refusals.wrong} | ${r.grep.found.length} | ${r.grep.falseFlags.length} |`,
      ),
    "",
  ].join("\n");
  writeFileSync(join(outDir, "summary.md"), redactHome(md));
  return { outDir, cases };
}

if (import.meta.main) {
  try {
    const args = parseEvalArgs(process.argv.slice(2));
    const { outDir } = await runEval({ split: args.split, replay: args.replay ? resolve(args.replay) : undefined });
    console.log(readFileSync(join(outDir, "summary.md"), "utf8"));
    console.log(`raw output: ${relative(process.cwd(), outDir)}`);
  } catch (error) {
    console.error((error as Error).message);
    process.exit(1);
  }
}
