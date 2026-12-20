import { readFileSync } from "node:fs";
import { join } from "node:path";
import type { TargetConfig } from "./types";

const isStringArray = (v: unknown): v is string[] => Array.isArray(v) && v.every((s) => typeof s === "string");

/** §2: reads `api-impact.config.json` at the target's root. */
export function loadConfig(repoDir: string): TargetConfig {
  const path = join(repoDir, "api-impact.config.json");
  const raw = JSON.parse(readFileSync(path, "utf8"));
  const problems: string[] = [];
  if (typeof raw?.typesFile !== "string" || raw.typesFile === "") problems.push("typesFile must be a path");
  if (!isStringArray(raw?.sourceDirs) || raw.sourceDirs.length === 0) problems.push("sourceDirs must list folders");
  if (!isStringArray(raw?.testDirs)) problems.push("testDirs must be a list");
  if (typeof raw?.sandboxRepo !== "string" || !/^[\w.-]+\/[\w.-]+$/.test(raw.sandboxRepo)) {
    problems.push("sandboxRepo must be owner/name");
  }
  if (typeof raw?.baseBranch !== "string" || raw.baseBranch === "") problems.push("baseBranch must be a branch");
  const map = raw?.schemaMap;
  if (map !== undefined) {
    const ok =
      typeof map === "object" && map !== null && !Array.isArray(map) &&
      Object.entries(map).every(([k, v]) => k !== "" && typeof v === "string" && /^[A-Za-z_$][\w$]*$/.test(v));
    if (!ok) problems.push("schemaMap must map schema names to TypeScript type names");
  }
  if (problems.length > 0) throw new Error(`${path}: ${problems.join("; ")}`);
  const clean = (d: string) => d.replace(/\\/g, "/").replace(/^\.\//, "").replace(/\/+$/, "");
  return {
    typesFile: clean(raw.typesFile),
    sourceDirs: raw.sourceDirs.map(clean),
    testDirs: raw.testDirs.map(clean),
    sandboxRepo: raw.sandboxRepo,
    baseBranch: raw.baseBranch,
    ...(map !== undefined ? { schemaMap: { ...map } } : {}),
  };
}

/** True when a repo-relative path is inside one of the folders. */
export function isUnder(file: string, dirs: string[]): boolean {
  return dirs.some((d) => d === "" || d === "." || file === d || file.startsWith(d + "/"));
}

/** Amendment A1: the TypeScript name for a schema; the same name unless schemaMap lists it. */
export function typeNameFor(schema: string, config: TargetConfig): string {
  return config.schemaMap?.[schema] ?? schema;
}
