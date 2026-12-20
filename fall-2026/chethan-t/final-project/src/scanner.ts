import type { Project } from "ts-morph";
import type { ChangeRecord, Location, TargetConfig } from "./types";
import { notImplemented } from "./not-implemented";

/** R4.1: a ts-morph Project built from the target's own tsconfig.json. */
export function createProject(repoDir: string, config: TargetConfig): Project {
  return notImplemented("createProject");
}

/** R4.2 to R4.4: every location in sourceDirs for each fix or refuse change. */
export function scan(opts: {
  repoDir: string;
  config: TargetConfig;
  changes: ChangeRecord[];
}): Location[] {
  return notImplemented("scan");
}
