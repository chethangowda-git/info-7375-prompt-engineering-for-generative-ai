import type {
  ApprovalRecord,
  Ask,
  Decision,
  Exec,
  GateSummary,
  RunStatus,
  TargetConfig,
} from "./types";
import { notImplemented } from "./not-implemented";

/** R7.1 */
export function renderGate(summary: GateSummary): string {
  return notImplemented("renderGate");
}

/** R7.2 */
export function diffSha256(diff: string): string {
  return notImplemented("diffSha256");
}

/** R6.2: the choices the gate offers for a run status. */
export function gateOptions(status: RunStatus): Decision[] {
  return notImplemented("gateOptions");
}

/** R7.1 to R7.3: shows the run once, asks once, records the decision. */
export async function runGate(opts: {
  summary: GateSummary;
  runDir: string;
  ask?: Ask;
  autoDefer?: boolean;
  out?: (text: string) => void;
  now?: () => Date;
}): Promise<ApprovalRecord> {
  return notImplemented("runGate");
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
  return notImplemented("publish");
}
