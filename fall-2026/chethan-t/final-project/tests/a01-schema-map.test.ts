// CONTRACT Amendment A1: §2 gains an optional schemaMap. Schemas map to interfaces of the same
// name unless listed there. The fixture maps the Error schema to ApiErrorBody.
// Every spec here is a SEEDED variant of fixtures/app/openapi.yaml.
import { describe, expect, test } from "bun:test";
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { loadConfig } from "../src/config";
import { scan } from "../src/scanner";
import { diffSpecs } from "../src/spec-diff";
import { APP, baseSpec, copyApp, keys, loadYaml, renameProperty, seededSpec } from "./helpers";

const SEEDED_ERROR_MESSAGE = () =>
  seededSpec("error-message-to-detail", (spec) => renameProperty(spec, "Error", "message", "detail"));

function scanWith(repoDir: string, specPath: string) {
  const changes = diffSpecs(baseSpec(), loadYaml(specPath));
  return scan({ repoDir, config: loadConfig(repoDir), changes });
}

/** SEEDED copy of the app whose config is rewritten by `edit`. */
function appWithConfig(edit: (config: any) => void): string {
  const dir = copyApp();
  const path = join(dir, "api-impact.config.json");
  const config = JSON.parse(readFileSync(path, "utf8"));
  edit(config);
  writeFileSync(path, JSON.stringify(config, null, 2));
  return dir;
}

describe("A1 schemaMap", () => {
  test("A1 loadConfig reads the fixture's schemaMap", () => {
    expect(loadConfig(APP)).toMatchObject({ schemaMap: { Error: "ApiErrorBody" } });
  });

  test("A1 a mapped schema is scanned through its interface (SEEDED Error.message -> detail)", async () => {
    const locations = await scanWith(APP, SEEDED_ERROR_MESSAGE());
    expect(keys(locations)).toEqual(["src/api/client.ts:18", "src/api/types.ts:55"]);
  });

  test("A1 the built-in Error.message is still never reported", async () => {
    const found = keys(await scanWith(APP, SEEDED_ERROR_MESSAGE()));
    expect(found).not.toContain("src/components/NewOrderForm.tsx:14");
  });

  test("A1 without a schemaMap entry, schemas map to interfaces of the same name only", async () => {
    const dir = appWithConfig((c) => delete c.schemaMap);
    expect(await scanWith(dir, SEEDED_ERROR_MESSAGE())).toEqual([]);
  });

  test("A1 malformed schemaMap values are rejected", () => {
    for (const bad of [[], "ApiErrorBody", { Error: 7 }, { Error: "" }]) {
      const dir = appWithConfig((c) => (c.schemaMap = bad));
      expect(() => loadConfig(dir)).toThrow();
    }
  });
});
