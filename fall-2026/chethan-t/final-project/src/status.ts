import type { RunStatus } from "./types";
import { notImplemented } from "./not-implemented";

/** R6.1, R6.2: code, not the model, decides how the run ends. */
export function decideStatus(input: {
  remainingFixLocations: number;
  tscOk: boolean;
  testsOk: boolean;
  refused: number;
}): RunStatus {
  return notImplemented("decideStatus");
}
