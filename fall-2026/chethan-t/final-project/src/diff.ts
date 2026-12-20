// A small unified diff (git apply compatible) of the files the run edited.
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

type Op = { kind: " " | "-" | "+"; text: string };

function split(text: string): { lines: string[]; finalNewline: boolean } {
  const finalNewline = text.endsWith("\n");
  const lines = text.split("\n");
  if (finalNewline) lines.pop();
  return { lines, finalNewline };
}

function ops(a: string[], b: string[]): Op[] {
  const n = a.length;
  const m = b.length;
  const lcs: number[][] = Array.from({ length: n + 1 }, () => new Array<number>(m + 1).fill(0));
  for (let i = n - 1; i >= 0; i--) {
    for (let j = m - 1; j >= 0; j--) {
      lcs[i][j] = a[i] === b[j] ? lcs[i + 1][j + 1] + 1 : Math.max(lcs[i + 1][j], lcs[i][j + 1]);
    }
  }
  const out: Op[] = [];
  let i = 0;
  let j = 0;
  while (i < n || j < m) {
    if (i < n && j < m && a[i] === b[j]) {
      out.push({ kind: " ", text: a[i++] });
      j++;
    } else if (j < m && (i >= n || lcs[i][j + 1] >= lcs[i + 1][j])) {
      out.push({ kind: "+", text: b[j++] });
    } else {
      out.push({ kind: "-", text: a[i++] });
    }
  }
  return out;
}

export function unifiedDiff(file: string, before: string, after: string, context = 3): string {
  if (before === after) return "";
  const a = split(before);
  const b = split(after);
  // Mark a missing final newline on the last line so it shows up as a change.
  const aLines = a.lines.map((l, i) => (i === a.lines.length - 1 && !a.finalNewline ? l + "\u0000" : l));
  const bLines = b.lines.map((l, i) => (i === b.lines.length - 1 && !b.finalNewline ? l + "\u0000" : l));
  const all = ops(aLines, bLines);
  const changed = all.map((o, k) => (o.kind !== " " ? k : -1)).filter((k) => k >= 0);
  const hunks: Array<[number, number]> = [];
  for (const k of changed) {
    const start = Math.max(0, k - context);
    const end = Math.min(all.length - 1, k + context);
    const last = hunks[hunks.length - 1];
    if (last && start <= last[1] + 1) last[1] = Math.max(last[1], end);
    else hunks.push([start, end]);
  }
  const out = [`diff --git a/${file} b/${file}`, `--- a/${file}`, `+++ b/${file}`];
  for (const [start, end] of hunks) {
    let aStart = 1;
    let bStart = 1;
    for (let k = 0; k < start; k++) {
      if (all[k].kind !== "+") aStart++;
      if (all[k].kind !== "-") bStart++;
    }
    const body = all.slice(start, end + 1);
    const aLen = body.filter((o) => o.kind !== "+").length;
    const bLen = body.filter((o) => o.kind !== "-").length;
    out.push(`@@ -${aLen === 0 ? aStart - 1 : aStart},${aLen} +${bLen === 0 ? bStart - 1 : bStart},${bLen} @@`);
    for (const o of body) {
      if (o.text.endsWith("\u0000")) out.push(o.kind + o.text.slice(0, -1), "\\ No newline at end of file");
      else out.push(o.kind + o.text);
    }
  }
  return out.join("\n") + "\n";
}

/** The run's full diff: every edited file, original repo against scratch copy, sorted by path. */
export function runDiff(repoDir: string, scratchDir: string, files: string[]): string {
  return [...files]
    .sort()
    .map((f) => {
      const before = existsSync(join(repoDir, f)) ? readFileSync(join(repoDir, f), "utf8") : "";
      const after = existsSync(join(scratchDir, f)) ? readFileSync(join(scratchDir, f), "utf8") : "";
      return unifiedDiff(f, before, after);
    })
    .join("");
}
