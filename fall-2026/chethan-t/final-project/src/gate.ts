// CONTRACT §7: the human gate. Shown once per run, one decision, bound to the diff's SHA-256.
import { createHash } from "node:crypto";
import { mkdirSync, mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { shellQuote } from "./exec";
import type { ApprovalRecord, Ask, Decision, Exec, GateSummary, RunStatus, TargetConfig } from "./types";

const tail = (text: string, lines = 15) => text.trim().split("\n").slice(-lines).map((l) => `      ${l}`).join("\n");

/** R7.1 */
export function renderGate(summary: GateSummary): string {
  const hash = diffSha256(summary.diff);
  const out: string[] = [];
  out.push("", "=".repeat(72), `API Impact gate — run ${summary.runId}`, `Status: ${summary.status}`, "=".repeat(72), "");
  out.push(`Changes (${summary.changes.length}):`);
  for (const c of summary.changes) {
    const scope = c.schema ? `${c.schema}.` : "";
    out.push(`  [${c.class}] ${c.kind}: ${scope}${c.oldName ?? "(none)"} -> ${c.newName ?? "(none)"}   id=${c.id}`);
    if (c.detail) out.push(`         ${c.detail}`);
  }
  if (summary.changes.length === 0) out.push("  (none)");
  out.push("", `Locations (${summary.outcomes.length}):`);
  for (const o of summary.outcomes) {
    const what = o.outcome === "fixed" ? "FIXED" : "REFUSED";
    out.push(`  ${o.file}:${o.line}  ${what}  attempts=${o.attempts}  change=${o.changeId}`);
    out.push(`      line: ${o.text.trim()}`);
    if (o.reason) out.push(`      refused: ${o.reason}`);
    if (o.refusalAfterFix) out.push(`      refused after fix (the earlier edit stays): ${o.refusalAfterFix}`);
    for (const b of o.blockedCitations) {
      out.push(`      blocked citation${b.file ? ` ${b.file}:${b.line}` : ""}: ${b.reason}`);
    }
  }
  if (summary.outcomes.length === 0) out.push("  (none)");
  for (const o of summary.outcomes) {
    if (o.refusalAfterFix) out.push(`  NOTE ${o.file}:${o.line}: refused after fix: ${o.refusalAfterFix}`);
  }
  // Amendment A2 (H3): refuse-class changes the scanner found no location for are still shown.
  const unlocated = summary.changes.filter(
    (c) => c.class === "refuse" && !summary.outcomes.some((o) => o.changeId === c.id),
  );
  if (unlocated.length > 0) {
    out.push("", `Refused changes with no location (${unlocated.length}); each keeps the run at best partial:`);
    for (const c of unlocated) out.push(`  ${c.id}${c.detail ? ` — ${c.detail}` : ""}`);
  }
  out.push("", "Checks:");
  out.push(`  tsc --noEmit: ${summary.checks.tsc.ok ? "pass" : "FAIL"}`);
  if (!summary.checks.tsc.ok) out.push(tail(summary.checks.tsc.output));
  out.push(`  bun test: ${summary.checks.tests.ok ? "pass" : "FAIL"}`);
  if (!summary.checks.tests.ok) out.push(tail(summary.checks.tests.output));
  out.push("", `Diff (SHA-256 ${hash}):`);
  out.push(summary.diff === "" ? "(empty: no file changed)" : summary.diff);
  return out.join("\n") + "\n";
}

/** R7.2 */
export function diffSha256(diff: string): string {
  return createHash("sha256").update(diff, "utf8").digest("hex");
}

/** R6.2: the choices the gate offers for a run status. */
export function gateOptions(status: RunStatus): Decision[] {
  return status === "blocked" ? ["refuse", "defer"] : ["approve", "refuse", "defer"];
}

/** R7.1 to R7.3: shows the run once, asks once, records the decision. */
export async function runGate(opts: {
  summary: GateSummary;
  runDir: string;
  ask?: Ask;
  autoDefer?: boolean;
  /** Amendment A2 (M5): when true, approve is offered only if `isInteractive()` holds. */
  requireInteractive?: boolean;
  isInteractive?: () => boolean;
  out?: (text: string) => void;
  now?: () => Date;
}): Promise<ApprovalRecord> {
  const out = opts.out ?? ((t: string) => process.stdout.write(t));
  const now = opts.now ?? (() => new Date());
  const hash = diffSha256(opts.summary.diff);
  out(renderGate(opts.summary));

  let options = gateOptions(opts.summary.status);
  const interactive = !opts.requireInteractive || (opts.isInteractive ?? (() => !!process.stdin.isTTY))();
  if (!interactive && !opts.autoDefer) {
    options = options.filter((o) => o !== "approve");
    out("stdin is not an interactive terminal: approve is not offered (amendment A2); refuse or defer only.\n");
  }
  let decision: Decision = "defer";
  if (opts.autoDefer) {
    out("--auto-defer: recording defer without asking.\n");
  } else {
    if (!opts.ask) throw new Error("the gate needs a way to ask the owner");
    const question = `Decision for run ${opts.summary.runId} (diff SHA-256 ${hash}) [${options.join("/")}]: `;
    let answer = (await opts.ask(question, options)).trim().toLowerCase();
    // An answer outside the offered choices is never recorded as given (approve on a blocked run).
    for (let tries = 1; !options.includes(answer as Decision) && tries < (interactive ? 3 : 1); tries++) {
      out(`"${answer}" is not one of: ${options.join(", ")}\n`);
      answer = (await opts.ask(question, options)).trim().toLowerCase();
    }
    decision = options.includes(answer as Decision) ? (answer as Decision) : "defer";
  }

  const record: ApprovalRecord = { decision, diffSha256: hash, timestamp: now().toISOString(), approver: "owner" };
  mkdirSync(opts.runDir, { recursive: true });
  writeFileSync(join(opts.runDir, "approval.json"), JSON.stringify(record, null, 2) + "\n");
  out(`Recorded ${decision} for diff ${hash} in approval.json.\n`);
  return record;
}

export function prText(runId: string, diff: string): { branch: string; title: string; body: string } {
  const files = [...diff.matchAll(/^\+\+\+ b\/(.+)$/gm)].map((m) => m[1]);
  return {
    branch: `api-impact/${runId}`,
    title: `API Impact: update frontend for API spec change (run ${runId})`,
    body: [
      `Opened by API Impact after the owner approved the exact diff at the gate (run ${runId}).`,
      "",
      `Diff SHA-256: ${diffSha256(diff)}`,
      `Files: ${files.join(", ") || "(none)"}`,
      "",
      "Every edited line was confirmed by the scanner, checked by code before the edit, and",
      "type-checked with tsc. This is a draft for review by a person.",
    ].join("\n"),
  };
}

/** R7.4: after approval, dry-run print or draft PR in the sandbox repo. */
export async function publish(opts: {
  runId: string;
  config: TargetConfig;
  diff: string;
  approval: ApprovalRecord;
  dryRun: boolean;
  exec: Exec;
  out?: (text: string) => void;
}): Promise<{ published: boolean; reason?: string }> {
  const out = opts.out ?? ((t: string) => process.stdout.write(t));
  if (opts.approval.decision !== "approve") {
    return { published: false, reason: `decision was ${opts.approval.decision}; nothing is pushed` };
  }
  const hash = diffSha256(opts.diff);
  if (hash !== opts.approval.diffSha256) {
    out(`STOP: the diff now hashes to ${hash}, not the approved ${opts.approval.diffSha256}. No GitHub call made.\n`);
    return { published: false, reason: "diff hash differs from the approved hash" };
  }
  if (opts.diff === "") return { published: false, reason: "empty diff; nothing to push" };

  const { branch, title, body } = prText(opts.runId, opts.diff);
  const repo = opts.config.sandboxRepo;
  const base = opts.config.baseBranch;
  if (branch === base) return { published: false, reason: "refusing to push to the base branch" };

  if (opts.dryRun) {
    out(
      [
        "",
        "--dry-run: approved, but no GitHub call is made. This is what would be pushed:",
        `Repo:   ${repo} (base ${base})`,
        `Branch: ${branch}`,
        `PR title: ${title}`,
        "PR body:",
        body,
        "Diff:",
        opts.diff,
      ].join("\n"),
    );
    return { published: false, reason: "dry-run" };
  }

  const work = mkdtempSync(join(tmpdir(), "api-impact-publish-"));
  const clone = join(work, "sandbox");
  const steps: Array<{ argv: string[]; cwd: string; input?: string }> = [
    { argv: ["gh", "repo", "clone", repo, clone], cwd: work },
    { argv: ["git", "-C", clone, "checkout", "-b", branch, `origin/${base}`], cwd: work },
    { argv: ["git", "-C", clone, "apply", "--index", "-"], cwd: work, input: opts.diff },
    { argv: ["git", "-C", clone, "commit", "-m", title], cwd: work },
    { argv: ["git", "-C", clone, "push", "origin", branch], cwd: work },
    {
      argv: ["gh", "pr", "create", "--draft", "--repo", repo, "--base", base, "--head", branch, "--title", title, "--body", body],
      cwd: clone,
    },
  ];
  for (const step of steps) {
    out(`$ ${shellQuote(step.argv)}\n`);
    const r = await opts.exec(step.argv, { cwd: step.cwd, input: step.input });
    if (r.stdout.trim()) out(r.stdout.trim() + "\n");
    if (r.code !== 0) {
      out(`STOP: command failed (${r.code}): ${r.stderr.trim()}\n`);
      return { published: false, reason: `${step.argv.slice(0, 3).join(" ")} failed` };
    }
  }
  return { published: true };
}
