import type { CheckRunner } from "./types";
import { notImplemented } from "./not-implemented";

/** R5.5: the fixed allowlist of check commands, run in the scratch copy. */
export function checkCommands(): { tsc: string[]; tests: string[] } {
  return notImplemented("checkCommands");
}

export function realChecks(): CheckRunner {
  return notImplemented("realChecks");
}
