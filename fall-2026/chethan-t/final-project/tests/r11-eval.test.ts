// CONTRACT §11: evaluation. Only the SEEDED key in tests/seeded/ is used here; no test reads
// eval/dev/answer-key.json or anything under eval/held-out/.
import { describe, expect, test } from "bun:test";
import { copyFileSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { basename, dirname, join } from "node:path";
import { loadConfig } from "../src/config";
import { grepBaseline, loadAnswerKey, runEval, scoreCase } from "../src/eval";
import { diffSpecs } from "../src/spec-diff";
import type { AnswerKeyCase, Location, LocationOutcome } from "../src/types";
import { APP, baseSpec, constantModel, DEV, fakeChecks, keys, loadYaml, refuseJson, tmp, type ScriptedModel } from "./helpers";

const SEEDED_KEY = join(import.meta.dir, "seeded/SEEDED-answer-key.json");
const CANARY = "SEEDED-CANARY-a41f";

const keyCase: AnswerKeyCase = {
  case: "SEEDED-case",
  spec: "SEEDED-case.yaml",
  description: "SEEDED",
  expected: "fix",
  locations: [
    { file: "src/a.ts", line: 1, text: "a", outcome: "fix", referenceFix: null },
    { file: "src/a.ts", line: 5, text: "a5", outcome: "fix", referenceFix: null },
    { file: "src/b.ts", line: 2, text: "b", outcome: "refuse", referenceFix: null },
  ],
  mustNotTouch: [{ file: "src/c.ts", line: 7, text: "c" }],
};

const loc = (file: string, line: number, text = "SEEDED"): Location => ({ changeId: "SEEDED-c1", file, line, text });
const out = (l: Location, outcome: "fixed" | "refused"): LocationOutcome => ({
  ...l,
  outcome,
  attempts: 1,
  blockedCitations: [],
  ...(outcome === "refused" ? { reason: "SEEDED" } : {}),
});

const reported = [loc("src/a.ts", 1), loc("src/a.ts", 5), loc("src/b.ts", 2), loc("src/c.ts", 7), loc("src/d.ts", 3)];
const outcomes = [
  out(reported[0], "fixed"),
  out(reported[1], "refused"),
  out(reported[2], "refused"),
  out(reported[3], "fixed"),
  out(reported[4], "fixed"),
];

describe("R11.1 scoring", () => {
  test("R11.1 found and missed match on file and line, not on text", () => {
    const score = scoreCase({ keyCase, reported: [loc("src/a.ts", 1, "different text")], outcomes: [], status: "ready" });
    expect(keys(score.found)).toEqual(["src/a.ts:1"]);
    expect(keys(score.missed).sort()).toEqual(["src/a.ts:5", "src/b.ts:2"]);
  });

  test("R11.1 false flags are reported locations not in the key; mustNotTouch hits are named", () => {
    const score = scoreCase({ keyCase, reported, outcomes, status: "ready" });
    expect(keys(score.found).sort()).toEqual(["src/a.ts:1", "src/a.ts:5", "src/b.ts:2"]);
    expect(keys(score.falseFlags).sort()).toEqual(["src/c.ts:7", "src/d.ts:3"]);
    expect(score.mustNotTouchHits).toEqual(["src/c.ts:7"]);
  });

  test("R11.1 a refusal is correct only where the key expects refuse", () => {
    const score = scoreCase({ keyCase, reported, outcomes, status: "ready" });
    expect(score.refusals).toEqual({ correct: 1, wrong: 1 });
  });

  test("R11.1 fixed within budget: share of non-refused fix locations with a ready run", () => {
    expect(scoreCase({ keyCase, reported, outcomes, status: "ready" }).fixedWithinBudget).toBe(1);
    expect(scoreCase({ keyCase, reported, outcomes, status: "blocked" }).fixedWithinBudget).toBe(0);
    expect(scoreCase({ keyCase, reported, outcomes, status: "partial" }).fixedWithinBudget).toBe(0);
  });

  test("R11.1 fixed within budget is null when every fix location was refused", () => {
    const allRefused = reported.map((l) => out(l, "refused"));
    expect(scoreCase({ keyCase, reported, outcomes: allRefused, status: "partial" }).fixedWithinBudget).toBeNull();
  });
});

describe("R11.2 grep baseline", () => {
  const baseline = (spec: string) =>
    grepBaseline({ repoDir: APP, config: loadConfig(APP), changes: diffSpecs(baseSpec(), loadYaml(spec)) });

  test("R11.2 grep -n -w of the old name (dev 01)", async () => {
    expect(keys(await baseline(DEV.renameFullName)).sort()).toEqual(["src/api/types.ts:9", "src/lib/mappers.ts:35"]);
  });

  test("R11.2 grep also hits same-named fields of other types (dev 08)", async () => {
    expect([...new Set(keys(await baseline(DEV.renameFullNameAndEmail)))].sort()).toEqual([
      "src/api/types.ts:8",
      "src/api/types.ts:9",
      "src/components/UserCard.tsx:9",
      "src/components/UserList.tsx:12",
      "src/lib/mappers.ts:35",
      "src/lib/mappers.ts:36",
      "src/lib/mappers.ts:7",
    ]);
  });

  test("R11.2 a path change greps the old path segment, in sourceDirs only (dev 03)", async () => {
    const found = keys(await baseline(DEV.renameOrdersPath));
    expect(found).toContain("src/api/client.ts:56");
    expect(found).toContain("src/api/client.ts:59");
    expect(found.filter((k) => k.startsWith("tests/"))).toEqual([]);
  });
});

/** A SEEDED split folder: the SEEDED key plus copies of the two dev specs it names. */
function seededEvalRoot(): string {
  const root = tmp("evalroot");
  mkdirSync(join(root, "dev"));
  copyFileSync(SEEDED_KEY, join(root, "dev", "answer-key.json"));
  copyFileSync(DEV.renameFullName, join(root, "dev", basename(DEV.renameFullName)));
  copyFileSync(DEV.addPhone, join(root, "dev", basename(DEV.addPhone)));
  return root;
}

function filesUnder(dir: string): string[] {
  return readdirSync(dir).flatMap((name) => {
    const full = join(dir, name);
    return statSync(full).isDirectory() ? filesUnder(full) : [full];
  });
}

describe("R11.3 the answer key stays with the scorer", () => {
  test("R11.3 no prompt and no saved model exchange contains answer-key content", async () => {
    const models: ScriptedModel[] = [];
    const result = await runEval({
      split: "dev",
      evalRoot: seededEvalRoot(),
      appDir: APP,
      runsDir: tmp("runs"),
      model: () => {
        const m = constantModel(refuseJson("SEEDED"));
        models.push(m);
        return m;
      },
      checks: fakeChecks(),
    });
    const prompts = models.flatMap((m) => m.prompts);
    expect(prompts.length).toBeGreaterThan(0);
    for (const p of prompts) {
      expect(p).not.toContain(CANARY);
      expect(p).not.toContain("referenceFix");
      expect(p).not.toContain("mustNotTouch");
    }
    const exchanges = filesUnder(result.outDir).filter((f) => basename(dirname(f)) === "model");
    expect(exchanges.length).toBeGreaterThan(0);
    for (const f of exchanges) expect(readFileSync(f, "utf8")).not.toContain(CANARY);
  });
});

describe("R11.4 raw output", () => {
  test("R11.4 saved under runs/eval-<split>-<timestamp>/ with every case", async () => {
    const runsDir = tmp("runs");
    const result = await runEval({
      split: "dev",
      evalRoot: seededEvalRoot(),
      appDir: APP,
      runsDir,
      model: () => constantModel(refuseJson("SEEDED")),
      checks: fakeChecks(),
      now: () => new Date("2026-12-19T12:00:00.000Z"),
    });
    expect(dirname(result.outDir)).toBe(runsDir);
    expect(basename(result.outDir)).toMatch(/^eval-dev-.*2026/);
    const all = filesUnder(result.outDir).join("\n");
    expect(all).toContain("01-rename-user-fullname");
    expect(all).toContain("13-add-user-phone");
    expect(result.cases.map((c) => c.case).sort()).toEqual(["01-rename-user-fullname", "13-add-user-phone"]);
  });
});

describe("R11.5 answer-key format", () => {
  function variant(mutate: (key: any) => void): string {
    const key = JSON.parse(readFileSync(SEEDED_KEY, "utf8"));
    mutate(key);
    const path = join(tmp("key"), "SEEDED-answer-key.json");
    writeFileSync(path, JSON.stringify(key));
    return path;
  }

  test("R11.5 the SEEDED key in the documented format loads", () => {
    const key = loadAnswerKey(SEEDED_KEY, "dev");
    expect(key.split).toBe("dev");
    expect(key.cases).toHaveLength(2);
    expect(key.cases[0].locations[1].referenceFix).toBeNull();
  });

  test("R11.5 malformed keys are rejected", () => {
    const bad = [
      variant((k) => (k.cases[0].expected = "maybe")),
      variant((k) => (k.cases[0].locations[0].outcome = "skip")),
      variant((k) => (k.cases[0].locations[0].line = "9")),
      variant((k) => delete k.cases[0].mustNotTouch),
      variant((k) => delete k.cases[0].spec),
      variant((k) => delete k.split),
    ];
    expect(loadAnswerKey(SEEDED_KEY, "dev").cases).toHaveLength(2); // the validator itself works
    for (const path of bad) expect(() => loadAnswerKey(path, "dev")).toThrow();
  });

  test("R11.5 a key for another split is rejected", () => {
    expect(loadAnswerKey(SEEDED_KEY, "dev").split).toBe("dev"); // the validator itself works
    expect(() => loadAnswerKey(SEEDED_KEY, "held-out")).toThrow();
  });
});
