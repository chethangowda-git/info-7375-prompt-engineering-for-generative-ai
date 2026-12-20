import type { RunOptions, RunResult } from "./types";
import { notImplemented } from "./not-implemented";

/** One full run: diff, scan, fix loop, checks, gate, publish (CONTRACT.md §1 to §9). */
export async function runApiImpact(opts: RunOptions): Promise<RunResult> {
  return notImplemented("runApiImpact");
}
