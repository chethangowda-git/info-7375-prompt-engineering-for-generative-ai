import type { Exec, ModelClient } from "./types";
import { notImplemented } from "./not-implemented";

/** R8.1: the exact `claude -p` argv, with all of Claude Code's tools disabled. */
export function claudeCommand(): string[] {
  return notImplemented("claudeCommand");
}

/** R8.1: live model; shows the command and asks once before first use. */
export function createLiveModel(opts: {
  confirm: (command: string) => Promise<boolean>;
  spawn: Exec;
  out?: (text: string) => void;
}): ModelClient {
  return notImplemented("createLiveModel");
}

/** R8.3: reads `<dir>/model/<n>.json` in order; never calls the model. */
export function createReplayModel(dir: string): ModelClient {
  return notImplemented("createReplayModel");
}
