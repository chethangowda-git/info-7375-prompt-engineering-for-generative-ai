// Test helpers. Everything made up here is SEEDED: scratch copies, specs, model answers,
// check results and command results. Only fixtures/app and eval/dev/*.yaml are read.
import { createHash } from "node:crypto";
import {
  cpSync,
  mkdtempSync,
  readdirSync,
  readFileSync,
  statSync,
  symlinkSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join, relative, resolve, sep } from "node:path";
import { parse, stringify } from "yaml";
import type { CheckResult, CheckRunner, Exec, ExecResult, ModelClient } from "../src/types";

export const ROOT = resolve(import.meta.dir, "..");
export const COURSE_REPO = resolve(ROOT, "../../..");
// True if p is COURSE_REPO or inside it, compared by whole path segments. A plain
// startsWith is wrong when the project is copied out of the course repo (e.g. to /work in a
// container): COURSE_REPO is then "/" and every absolute path would "start with" it.
export const insideCourseRepo = (p: string) => p === COURSE_REPO || p.startsWith(COURSE_REPO + sep);
export const APP = join(ROOT, "fixtures/app");
export const BASE_SPEC = join(APP, "openapi.yaml");
export const devSpec = (name: string) => join(ROOT, "eval/dev", `${name}.yaml`);

export const DEV = {
  renameFullName: devSpec("01-rename-user-fullname"),
  renameOrdersPath: devSpec("03-rename-orders-path"),
  renameUnitPrice: devSpec("05-rename-item-unitprice"),
  renameFullNameAndEmail: devSpec("08-rename-fullname-and-email"),
  renamePlacedAt: devSpec("09-rename-order-placedat"),
  removeRole: devSpec("11-remove-user-role"),
  addPhone: devSpec("13-add-user-phone"),
};

export const SANDBOX_REPO = "chethangowda-git/api-impact-sandbox";

/** A fresh, empty SEEDED temp folder. */
export function tmp(label = "tmp"): string {
  return mkdtempSync(join(tmpdir(), `api-impact-test-SEEDED-${label}-`));
}

export function loadYaml(path: string): any {
  return parse(readFileSync(path, "utf8"));
}

export function baseSpec(): any {
  return loadYaml(BASE_SPEC);
}

/** Writes a SEEDED variant of the base spec and returns its path. */
export function seededSpec(name: string, mutate: (spec: any) => void): string {
  const spec = baseSpec();
  mutate(spec);
  const path = join(tmp("spec"), `SEEDED-${name}.yaml`);
  writeFileSync(path, stringify(spec));
  return path;
}

/** Declares a rename the way the backend would: `x-renamed-from` on the new property. */
export function renameProperty(spec: any, schema: string, from: string, to: string): void {
  const s = spec.components.schemas[schema];
  const props: Record<string, unknown> = {};
  for (const [key, value] of Object.entries<any>(s.properties)) {
    props[key === from ? to : key] = key === from ? { ...value, "x-renamed-from": from } : value;
  }
  s.properties = props;
  if (Array.isArray(s.required)) s.required = s.required.map((r: string) => (r === from ? to : r));
}

/** SEEDED copy of fixtures/app for tests that add files. node_modules is linked, not copied. */
export function copyApp(): string {
  const dest = join(tmp("app"), "app");
  cpSync(APP, dest, {
    recursive: true,
    filter: (src) => !relative(APP, src).split("/").includes("node_modules"),
  });
  symlinkSync(join(APP, "node_modules"), join(dest, "node_modules"));
  return dest;
}

/** sha256 of every file under dir, except node_modules. */
export function hashTree(dir: string): Record<string, string> {
  const out: Record<string, string> = {};
  const walk = (d: string) => {
    for (const name of readdirSync(d)) {
      if (name === "node_modules") continue;
      const full = join(d, name);
      if (statSync(full).isDirectory()) walk(full);
      else out[relative(dir, full)] = createHash("sha256").update(readFileSync(full)).digest("hex");
    }
  };
  walk(dir);
  return out;
}

/** Hashes of the frontend's own files (src/ and tests/), which edits must not touch. */
export function sourceHashes(dir: string): Record<string, Record<string, string>> {
  return { src: hashTree(join(dir, "src")), tests: hashTree(join(dir, "tests")) };
}

export function appLine(file: string, line: number): string {
  return readFileSync(join(APP, file), "utf8").split("\n")[line - 1];
}

export function lineCount(dir: string, file: string): number {
  const text = readFileSync(join(dir, file), "utf8");
  return text.endsWith("\n") ? text.split("\n").length - 1 : text.split("\n").length;
}

export const keyOf = (l: { file: string; line: number }) => `${l.file}:${l.line}`;
export const keys = (ls: Array<{ file: string; line: number }>) => ls.map(keyOf);

/** SEEDED model answers. */
export const editJson = (file: string, line: number, before: string, after: string) =>
  JSON.stringify({ action: "edit", file, line, before, after });
export const refuseJson = (reason: string) => JSON.stringify({ action: "refuse", reason });

/** Correct SEEDED answers for dev case 01 (User.fullName -> name), in scanner order. */
export const CASE01_TYPES = editJson("src/api/types.ts", 9, "  fullName: string;", "  name: string;");
export const CASE01_MAPPER = editJson(
  "src/lib/mappers.ts",
  35,
  "    displayName: user.fullName,",
  "    displayName: user.name,",
);

export type ScriptedModel = ModelClient & { prompts: string[] };

/** A SEEDED model that answers from a script, in order, and records every prompt. */
export function scriptedModel(script: Array<string | ((prompt: string) => string)>): ScriptedModel {
  const prompts: string[] = [];
  return {
    prompts,
    async complete(prompt: string) {
      prompts.push(prompt);
      const next = script[prompts.length - 1];
      if (next === undefined) throw new Error(`SEEDED script exhausted at call ${prompts.length}`);
      return typeof next === "function" ? next(prompt) : next;
    },
  };
}

/** A SEEDED model that always gives the same answer. */
export function constantModel(answer: string): ScriptedModel {
  const prompts: string[] = [];
  return {
    prompts,
    async complete(prompt: string) {
      prompts.push(prompt);
      return answer;
    },
  };
}

export function throwingModel(): ScriptedModel {
  const prompts: string[] = [];
  return {
    prompts,
    async complete(prompt: string) {
      prompts.push(prompt);
      throw new Error("SEEDED: the model must not be called here");
    },
  };
}

export type FakeChecks = CheckRunner & { calls: string[] };

/** SEEDED check results; everything passes unless scripted otherwise. */
export function fakeChecks(script: { tsc?: CheckResult[]; tests?: CheckResult[] } = {}): FakeChecks {
  const calls: string[] = [];
  const pass: CheckResult = { ok: true, output: "SEEDED pass" };
  return {
    calls,
    async tsc() {
      calls.push("tsc");
      return script.tsc?.shift() ?? pass;
    },
    async tests() {
      calls.push("tests");
      return script.tests?.shift() ?? pass;
    },
  };
}

export type RecordingExec = Exec & {
  calls: Array<{ argv: string[]; cwd?: string; input?: string }>;
};

/** Records every git/gh/claude command instead of running it. */
export function recordingExec(
  handler?: (argv: string[]) => ExecResult | undefined,
): RecordingExec {
  const calls: RecordingExec["calls"] = [];
  const exec = async (argv: string[], opts: { cwd?: string; input?: string } = {}) => {
    calls.push({ argv: [...argv], cwd: opts.cwd, input: opts.input });
    return handler?.(argv) ?? { code: 0, stdout: "", stderr: "" };
  };
  return Object.assign(exec, { calls });
}

export function throwingExec(): RecordingExec {
  return recordingExec((argv) => {
    throw new Error(`SEEDED: no command may run here, got ${argv.join(" ")}`);
  });
}

/** Runs a test with SEEDED secrets in the environment, then restores it. */
export async function withSeededSecrets<T>(fn: (secrets: string[]) => Promise<T>): Promise<T> {
  const names = ["ANTHROPIC_API_KEY", "GH_TOKEN", "GITHUB_TOKEN"];
  const saved = names.map((n) => process.env[n]);
  const secrets = names.map((n) => `SEEDED-SECRET-${n}-5c1e`);
  names.forEach((n, i) => (process.env[n] = secrets[i]));
  try {
    return await fn(secrets);
  } finally {
    names.forEach((n, i) => {
      if (saved[i] === undefined) delete process.env[n];
      else process.env[n] = saved[i];
    });
  }
}
