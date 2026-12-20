// CONTRACT §4: scanner (code, no model). Expected locations come from reading fixtures/app
// against the rules in R4.2 and R4.3, not from any answer key.
import { describe, expect, test } from "bun:test";
import { appendFileSync, mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { loadConfig } from "../src/config";
import { createProject, scan } from "../src/scanner";
import { diffSpecs } from "../src/spec-diff";
import type { ChangeRecord } from "../src/types";
import {
  APP,
  appLine,
  baseSpec,
  copyApp,
  DEV,
  keys,
  loadYaml,
  renameProperty,
  seededSpec,
} from "./helpers";

async function scanSpec(newSpecPath: string, repoDir = APP) {
  const changes = diffSpecs(baseSpec(), loadYaml(newSpecPath));
  const locations = await scan({ repoDir, config: loadConfig(repoDir), changes });
  return { changes, locations };
}

const forChange = (locs: Awaited<ReturnType<typeof scanSpec>>["locations"], c: ChangeRecord) =>
  locs.filter((l) => l.changeId === c.id);

const SEEDED_NEWORDER_USERID = () =>
  seededSpec("neworder-userid", (spec) => renameProperty(spec, "NewOrder", "userId", "customerId"));
const SEEDED_NEWORDER_ITEMS = () =>
  seededSpec("neworder-items", (spec) => renameProperty(spec, "NewOrder", "items", "lines"));

describe("R4.1 ts-morph with the target's tsconfig", () => {
  test("R4.1 the project is built from fixtures/app/tsconfig.json", async () => {
    const project = await createProject(APP, loadConfig(APP));
    const options = project.getCompilerOptions();
    expect(options.strict).toBe(true);
    expect(options.jsx).toBeDefined();
    expect(project.getSourceFile(join(APP, "src/lib/mappers.ts"))).toBeDefined();
  });

  test("R4.1 resolves types, not names: NewOrder.userId does not match Order.userId (SEEDED)", async () => {
    const { locations } = await scanSpec(SEEDED_NEWORDER_USERID());
    expect(keys(locations)).not.toContain("src/api/types.ts:29");
    expect(keys(locations)).toContain("src/api/types.ts:48");
  });
});

describe("R4.2 locations reported", () => {
  test("R4.2 property (dev 01): the interface member and the property access", async () => {
    const { locations } = await scanSpec(DEV.renameFullName);
    expect(keys(locations)).toEqual(["src/api/types.ts:9", "src/lib/mappers.ts:35"]);
  });

  test("R4.2 property (dev 05): OrderItem.unitPriceCents", async () => {
    const { locations } = await scanSpec(DEV.renameUnitPrice);
    expect(keys(locations)).toEqual(["src/api/types.ts:24", "src/lib/mappers.ts:63"]);
  });

  test("R4.2 property (dev 09): Order.placedAt", async () => {
    const { locations } = await scanSpec(DEV.renamePlacedAt);
    expect(keys(locations)).toEqual(["src/api/types.ts:33", "src/lib/mappers.ts:55"]);
  });

  test("R4.2 property (dev 08): each location carries the id of its own change", async () => {
    const { changes, locations } = await scanSpec(DEV.renameFullNameAndEmail);
    const email = changes.find((c) => c.oldName === "email")!;
    const fullName = changes.find((c) => c.oldName === "fullName")!;
    expect(keys(forChange(locations, email))).toEqual(["src/api/types.ts:8", "src/lib/mappers.ts:36"]);
    expect(keys(forChange(locations, fullName))).toEqual(["src/api/types.ts:9", "src/lib/mappers.ts:35"]);
  });

  test("R4.2 property: shorthand object-literal key typed by the interface (SEEDED NewOrder.userId)", async () => {
    const { locations } = await scanSpec(SEEDED_NEWORDER_USERID());
    expect(keys(locations)).toEqual(["src/api/types.ts:48", "src/lib/orders.ts:10"]);
  });

  test("R4.2 property: object-literal key typed by the interface (SEEDED NewOrder.items)", async () => {
    const { locations } = await scanSpec(SEEDED_NEWORDER_ITEMS());
    expect(keys(locations)).toEqual(["src/api/types.ts:50", "src/lib/orders.ts:12"]);
  });

  test("R4.2 path (dev 03): the template literal whose shape matches the old path", async () => {
    const { locations } = await scanSpec(DEV.renameOrdersPath);
    expect(keys(locations)).toEqual(["src/api/client.ts:56"]);
  });

  test("R4.2 parameter (SEEDED status -> state): the literal containing ?status=", async () => {
    const path = seededSpec("param-status-to-state", (spec) => {
      const params = spec.paths["/users/{userId}/orders"].get.parameters;
      const index = params.findIndex((p: any) => p.name === "status");
      params[index] = { ...params[index], name: "state", "x-renamed-from": "status" };
    });
    const { locations } = await scanSpec(path);
    expect(keys(locations)).toEqual(["src/api/client.ts:55"]);
  });

  test("R4.2 enum (SEEDED shipped -> sent): type alias, Record key, contextually typed literal", async () => {
    const path = seededSpec("enum-shipped-to-sent", (spec) => {
      const status = spec.components.schemas.OrderStatus;
      status.enum = ["pending", "sent", "delivered", "cancelled"];
      status["x-enum-renames"] = { sent: "shipped" };
    });
    const { locations } = await scanSpec(path);
    expect(keys(locations)).toEqual([
      "src/api/types.ts:19",
      "src/components/OrdersTable.tsx:6",
      "src/lib/mappers.ts:27",
    ]);
  });

  test("R4.2 refuse-class changes are scanned too (dev 11)", async () => {
    const { changes, locations } = await scanSpec(DEV.removeRole);
    expect(keys(locations)).toEqual(["src/api/types.ts:10", "src/lib/mappers.ts:37"]);
    expect(locations.every((l) => l.changeId === changes[0].id)).toBe(true);
  });

  test("R4.2 ignore-class changes give no locations (dev 13)", async () => {
    const { locations } = await scanSpec(DEV.addPhone);
    expect(locations).toEqual([]);
  });

  test("R4.2 each location is {changeId, file, line, text} with a repo-relative file", async () => {
    const { changes, locations } = await scanSpec(DEV.renameFullNameAndEmail);
    const ids = new Set(changes.map((c) => c.id));
    for (const l of locations) {
      expect(ids.has(l.changeId)).toBe(true);
      expect(l.file.startsWith("/")).toBe(false);
      expect(l.file.includes("\\")).toBe(false);
      expect(Number.isInteger(l.line) && l.line >= 1).toBe(true);
      expect(l.text.trim()).toBe(appLine(l.file, l.line).trim());
    }
  });
});

describe("R4.3 never reported", () => {
  test("R4.3 another interface's member, a mapper's own output type (dev 08: UserSummary.email)", async () => {
    const { locations } = await scanSpec(DEV.renameFullNameAndEmail);
    const found = keys(locations);
    expect(found).not.toContain("src/lib/mappers.ts:7");
    expect(found).not.toContain("src/components/UserCard.tsx:9");
    expect(found).not.toContain("src/components/UserList.tsx:12");
  });

  test("R4.3 parameters and props that only share the name (SEEDED NewOrder.userId)", async () => {
    const found = keys((await scanSpec(SEEDED_NEWORDER_USERID())).locations);
    for (const k of [
      "src/lib/orders.ts:5",
      "src/components/NewOrderForm.tsx:5",
      "src/components/NewOrderForm.tsx:11",
      "src/components/OrdersTable.tsx:8",
      "src/components/OrdersTable.tsx:14",
      "src/App.tsx:25",
      "src/App.tsx:26",
    ]) {
      expect(found).not.toContain(k);
    }
  });

  test("R4.3 Order.items is not reported for a NewOrder.items change (SEEDED)", async () => {
    const found = keys((await scanSpec(SEEDED_NEWORDER_ITEMS())).locations);
    for (const k of ["src/api/types.ts:34", "src/lib/mappers.ts:54", "src/lib/mappers.ts:60"]) {
      expect(found).not.toContain(k);
    }
  });

  test("R4.3 comments, local names and testDirs files are never reported (SEEDED copy, dev 01)", async () => {
    const repo = copyApp();
    appendFileSync(
      join(repo, "src/lib/mappers.ts"),
      [
        "",
        "// SEEDED: user.fullName in a line comment must not be flagged",
        "/* SEEDED: user.fullName in a block comment */",
        "export function seededLocal(fullName: string): string {",
        "  const copy = { fullName };",
        "  return copy.fullName;",
        "}",
        "",
      ].join("\n"),
    );
    mkdirSync(join(repo, "tests"), { recursive: true });
    writeFileSync(
      join(repo, "tests/SEEDED-extra.ts"),
      'import type { User } from "../src/api/types";\nexport const seededName = (u: User) => u.fullName;\n',
    );
    const { locations } = await scanSpec(DEV.renameFullName, repo);
    expect(keys(locations)).toEqual(["src/api/types.ts:9", "src/lib/mappers.ts:35"]);
  });

  test("R4.3 nothing under testDirs for any dev case", async () => {
    for (const spec of Object.values(DEV)) {
      const { locations } = await scanSpec(spec);
      expect(locations.filter((l) => l.file.startsWith("tests/"))).toEqual([]);
    }
  });
});

describe("R4.4 stable order", () => {
  test("R4.4 sorted by file, then line (dev 08, two changes interleaved)", async () => {
    const { locations } = await scanSpec(DEV.renameFullNameAndEmail);
    expect(keys(locations)).toEqual([
      "src/api/types.ts:8",
      "src/api/types.ts:9",
      "src/lib/mappers.ts:35",
      "src/lib/mappers.ts:36",
    ]);
  });

  test("R4.4 the same input gives identical output twice", async () => {
    const first = (await scanSpec(DEV.renameFullNameAndEmail)).locations;
    const second = (await scanSpec(DEV.renameFullNameAndEmail)).locations;
    expect(JSON.stringify(second)).toBe(JSON.stringify(first));
  });
});
