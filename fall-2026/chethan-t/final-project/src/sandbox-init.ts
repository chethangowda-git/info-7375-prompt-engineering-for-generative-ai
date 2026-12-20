// Entry point for `bun run sandbox-init` (R10.1). Not implemented yet.
import type { Ask, Exec, TargetConfig } from "./types";
import { notImplemented } from "./not-implemented";

export async function sandboxInit(opts: {
  config: TargetConfig;
  appDir: string;
  ask: Ask;
  exec: Exec;
  out?: (text: string) => void;
}): Promise<{ created: boolean; commands: string[] }> {
  return notImplemented("sandboxInit");
}

if (import.meta.main) notImplemented("sandbox-init CLI");
