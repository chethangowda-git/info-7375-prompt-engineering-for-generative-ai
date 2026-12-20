import type { RunStatus } from "./types";

/**
 * R6.1, R6.2: code, not the model, decides how the run ends.
 * `remainingFixLocations` counts fix-class locations the rescan still finds that are not
 * accounted for by a refusal. Ready needs zero of them, zero refusals and both checks passing.
 */
export function decideStatus(input: {
  remainingFixLocations: number;
  tscOk: boolean;
  testsOk: boolean;
  refused: number;
}): RunStatus {
  if (!input.tscOk || !input.testsOk) return "blocked";
  if (input.remainingFixLocations > 0) return "blocked";
  if (input.refused > 0) return "partial";
  return "ready";
}
