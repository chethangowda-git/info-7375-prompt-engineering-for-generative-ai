// One full run: diff, scan, fix loop, checks, gate, publish (CONTRACT.md §1 to §9).
import { randomBytes } from "node:crypto";
import { cpSync, existsSync, mkdtempSync, readFileSync, realpathSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, relative, resolve, sep } from "node:path";
import { parse } from "yaml";
import { MAX_ATTEMPTS_PER_LOCATION, MAX_MODEL_CALLS_PER_RUN, runFixLoop } from "./agent";
import { realChecks } from "./checks";
import { loadConfig } from "./config";
import { runDiff } from "./diff";
import { realExec } from "./exec";
import { diffSha256, publish, runGate } from "./gate";
import { createLiveModel, createReplayModel } from "./model";
import { scan } from "./scanner";
import { diffSpecs } from "./spec-diff";
import { RunRecorder } from "./state";
import { decideStatus } from "./status";
import type { Ask, RunOptions, RunResult } from "./types";
import { askOnStdin } from "./prompt";

export const PROJECT_ROOT = resolve(import.meta.dir, "..");

export function makeRunId(now = new Date()): string {
  const stamp = now.toISOString().replace(/[-:]/g, "").replace("T", "-").slice(0, 15);
  return `${stamp}-${randomBytes(2).toString("hex")}`;
}

/** A scratch copy of the target in the OS temp folder; node_modules is linked, not copied. */
function makeScratch(repo: string, runId: string): string {
  const scratch = mkdtempSync(join(tmpdir(), `api-impact-scratch-${runId}-`));
  cpSync(repo, scratch, {
    recursive: true,
    filter: (src) => {
      const parts = relative(repo, src).split(sep);
      return !parts.includes("node_modules") && !parts.includes(".git");
    },
  });
  if (existsSync(join(repo, "node_modules"))) symlinkSync(join(realpathSync(repo), "node_modules"), join(scratch, "node_modules"));
  return scratch;
}

export async function runApiImpact(opts: RunOptions): Promise<RunResult> {
  const out = opts.out ?? ((t: string) => process.stdout.write(t));
  const runId = opts.runId ?? makeRunId();
  const runsDir = resolve(opts.runsDir ?? join(PROJECT_ROOT, "runs"));
  const runDir = join(runsDir, runId);
  if (existsSync(join(runDir, "state.json"))) throw new Error(`run ${runId} already exists in ${runsDir}`);
  const rec = new RunRecorder(runDir, undefined, (line) => out(line + "\n"));
  const repo = resolve(opts.repo);

  rec.log(`run ${runId}`);
  rec.log(`repo: ${repo} (never modified; all work is in a scratch copy)`);
  rec.log(`old spec: ${resolve(opts.oldSpec)}`);
  rec.log(`new spec: ${resolve(opts.newSpec)}`);
  // Amendment A2 (M11): name the model source; a live model passed in (as the evaluation does) says live.
  rec.log(`model: ${opts.replay ? `replay from ${resolve(opts.replay)}` : opts.model ? (opts.model.label ?? "injected") : "live claude -p"}`);

  let scratchDir = "";
  let scratchRemoved = false;
  const removeScratch = (why: string) => {
    if (scratchDir && !scratchRemoved && existsSync(scratchDir)) {
      rmSync(scratchDir, { recursive: true, force: true });
      rec.log(`scratch copy removed (${why})`);
    }
    scratchRemoved = true;
  };

  try {
    // §3: spec diff (code).
    const newSpecText = readFileSync(opts.newSpec, "utf8");
    const changes = diffSpecs(parse(readFileSync(opts.oldSpec, "utf8")), parse(newSpecText));
    rec.log(`spec diff: ${changes.length} change(s)`);
    for (const c of changes) rec.log(`  [${c.class}] ${c.id}${c.detail ? ` — ${c.detail}` : ""}`);

    // Scratch copy. If the old spec lives in the repo, the new spec takes its place there so the
    // target's own tests run against the new API. The spec is never part of the diff.
    const config = loadConfig(repo);
    scratchDir = makeScratch(repo, runId);
    rec.log(`scratch copy: ${scratchDir}`);
    const specRel = relative(repo, resolve(opts.oldSpec));
    if (!specRel.startsWith("..") && !specRel.startsWith(sep)) {
      writeFileSync(join(scratchDir, specRel), newSpecText);
      rec.log(`new spec placed at ${specRel.split(sep).join("/")} in the scratch copy (input for the checks; not part of the diff)`);
    }

    // §4: scanner (code).
    const locations = scan({ repoDir: scratchDir, config, changes });
    rec.log(`scanner: ${locations.length} location(s)`);
    for (const l of locations) rec.log(`  ${l.file}:${l.line} [${l.changeId}] ${l.text.trim()}`);

    // §5: fix loop.
    const model = opts.replay
      ? createReplayModel(opts.replay)
      : opts.model ??
        createLiveModel({
          confirm: opts.confirm ?? (async () => (await askOnStdin("Run this command for each model call? Type yes to confirm: ")).trim() === "yes"),
          spawn: opts.spawn ?? realExec,
          out,
        });
    const checks = opts.checks ?? realChecks();
    const loop = await runFixLoop({
      scratchDir,
      config,
      changes,
      locations,
      model,
      checks,
      log: (l) => rec.log(l),
      saveExchange: (p, r) => rec.saveExchange(p, r),
    });

    // §6: stop condition (code).
    const fixIds = new Set(changes.filter((c) => c.class === "fix").map((c) => c.id));
    const rescan = scan({ repoDir: scratchDir, config, changes }).filter((l) => fixIds.has(l.changeId));
    // Amendment A2 (H3): every refuse-class change counts, even one with no scanned location.
    const refusedChanges = changes.filter((c) => c.class === "refuse");
    const unlocatedRefusals = refusedChanges.filter((c) => !locations.some((l) => l.changeId === c.id)).length;
    const refused = loop.outcomes.filter((o) => o.outcome === "refused").length + unlocatedRefusals;
    const refusedFix = loop.outcomes.filter((o) => o.outcome === "refused" && fixIds.has(o.changeId)).length;
    const remainingFixLocations = Math.max(0, rescan.length - refusedFix);
    const status = decideStatus({
      remainingFixLocations,
      tscOk: loop.checks.tsc.ok,
      testsOk: loop.checks.tests.ok,
      refused,
    });
    rec.log(
      `stop condition: rescan finds ${rescan.length} fix-class location(s) (${refusedFix} refused), tsc ${loop.checks.tsc.ok ? "pass" : "FAIL"}, tests ${loop.checks.tests.ok ? "pass" : "FAIL"} -> ${status}`,
    );

    const diff = runDiff(repo, scratchDir, loop.editedFiles);
    const state = {
      runId,
      repo,
      changes,
      locations,
      attempts: Object.fromEntries(loop.outcomes.map((o) => [`${o.file}:${o.line}:${o.changeId}`, o.attempts])),
      outcomes: loop.outcomes,
      refusedChanges: refusedChanges.map((c) => c.id),
      budgetUsed: {
        modelCalls: loop.modelCalls,
        maxModelCalls: MAX_MODEL_CALLS_PER_RUN,
        maxAttemptsPerLocation: MAX_ATTEMPTS_PER_LOCATION,
      },
      rescanRemaining: rescan,
      checks: loop.checks,
      status,
      diffSha256: diffSha256(diff),
      decision: null as string | null,
    };
    rec.writeJson("state.json", state);
    rec.writeText("diff.patch", diff);

    // §7: the gate, once.
    const approval = await runGate({
      summary: { runId, status, changes, outcomes: loop.outcomes, checks: loop.checks, diff },
      runDir,
      ask: opts.ask ?? (askOnStdin as Ask),
      // Amendment A2 (M5): answers read from the real stdin can approve only at an interactive terminal.
      requireInteractive: opts.ask === undefined,
      autoDefer: opts.autoDefer,
      out,
    });
    rec.log(`gate: ${approval.decision} (diff SHA-256 ${approval.diffSha256})`);

    if (approval.decision === "approve") {
      // R7.4: recompute the diff from the scratch copy and compare before any GitHub call.
      const current = runDiff(repo, scratchDir, loop.editedFiles);
      const result = await publish({
        runId,
        config,
        diff: current,
        approval,
        dryRun: !!opts.dryRun,
        exec: opts.exec ?? realExec,
        out,
      });
      rec.log(`publish: ${result.published ? "draft PR opened" : `not published (${result.reason})`}`);
    } else if (approval.decision === "refuse") {
      removeScratch("owner refused");
    } else {
      rec.log("deferred: run stopped; log and state kept");
    }

    state.decision = approval.decision;
    rec.writeJson("state.json", state);
    if (!opts.keep) removeScratch("run ended without --keep");
    else if (!scratchRemoved) rec.log(`scratch copy kept (--keep): ${scratchDir}`);

    return {
      runId,
      runDir,
      scratchDir,
      status,
      changes,
      locations,
      outcomes: loop.outcomes,
      modelCalls: loop.modelCalls,
      diff,
      decision: approval.decision,
      checks: loop.checks,
    };
  } catch (error) {
    rec.log(`run stopped: ${(error as Error).message}`);
    if (!opts.keep) removeScratch("run stopped");
    throw error;
  }
}
