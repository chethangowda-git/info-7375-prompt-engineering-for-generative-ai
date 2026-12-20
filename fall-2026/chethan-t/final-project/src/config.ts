import type { TargetConfig } from "./types";
import { notImplemented } from "./not-implemented";

/** §2: reads `api-impact.config.json` at the target's root. */
export function loadConfig(repoDir: string): TargetConfig {
  return notImplemented("loadConfig");
}
