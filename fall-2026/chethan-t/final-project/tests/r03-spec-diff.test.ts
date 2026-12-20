// CONTRACT §3: spec diff (code, no model).
import { describe, expect, test } from "bun:test";
import { diffSpecs } from "../src/spec-diff";
import { baseSpec, DEV, loadYaml, renameProperty, seededSpec } from "./helpers";

const diff = (newSpecPath: string) => diffSpecs(baseSpec(), loadYaml(newSpecPath));

describe("R3.1 change records", () => {
  test("R3.1 property-renamed (dev 01): one fix record, User.fullName -> name", () => {
    const changes = diff(DEV.renameFullName);
    expect(changes).toHaveLength(1);
    expect(changes[0]).toMatchObject({
      kind: "property-renamed",
      class: "fix",
      schema: "User",
      oldName: "fullName",
      newName: "name",
    });
    expect(typeof changes[0].id).toBe("string");
    expect(changes[0].id.length).toBeGreaterThan(0);
  });

  test("R3.1 property-renamed (dev 05) is on OrderItem, not on a schema sharing the field", () => {
    const changes = diff(DEV.renameUnitPrice);
    expect(changes).toHaveLength(1);
    expect(changes[0]).toMatchObject({
      kind: "property-renamed",
      class: "fix",
      schema: "OrderItem",
      oldName: "unitPriceCents",
      newName: "priceCents",
    });
  });

  test("R3.1 property-renamed (dev 09) Order.placedAt -> createdAt stays on Order", () => {
    const changes = diff(DEV.renamePlacedAt);
    expect(changes).toHaveLength(1);
    expect(changes[0]).toMatchObject({ schema: "Order", oldName: "placedAt", newName: "createdAt" });
  });

  test("R3.1 two renames in one schema (dev 08) give two fix records with distinct ids", () => {
    const changes = diff(DEV.renameFullNameAndEmail);
    expect(changes).toHaveLength(2);
    const byOld = Object.fromEntries(changes.map((c) => [c.oldName, c]));
    expect(byOld.email).toMatchObject({ kind: "property-renamed", class: "fix", newName: "emailAddress" });
    expect(byOld.fullName).toMatchObject({ kind: "property-renamed", class: "fix", newName: "name" });
    expect(new Set(changes.map((c) => c.id)).size).toBe(2);
  });

  test("R3.1 path-renamed (dev 03) is a fix record with the old and new templates", () => {
    const changes = diff(DEV.renameOrdersPath);
    expect(changes).toHaveLength(1);
    expect(changes[0]).toMatchObject({
      kind: "path-renamed",
      class: "fix",
      oldName: "/users/{userId}/orders",
      newName: "/users/{userId}/purchases",
    });
  });

  test("R3.1 parameter-renamed (SEEDED status -> state) is a fix record", () => {
    const path = seededSpec("param-status-to-state", (spec) => {
      const params = spec.paths["/users/{userId}/orders"].get.parameters;
      const index = params.findIndex((p: any) => p.name === "status");
      params[index] = { ...params[index], name: "state", "x-renamed-from": "status" };
    });
    const changes = diff(path);
    expect(changes).toHaveLength(1);
    expect(changes[0]).toMatchObject({
      kind: "parameter-renamed",
      class: "fix",
      oldName: "status",
      newName: "state",
    });
  });

  test("R3.1 enum-value-renamed (SEEDED OrderStatus shipped -> sent) is a fix record", () => {
    const path = seededSpec("enum-shipped-to-sent", (spec) => {
      const status = spec.components.schemas.OrderStatus;
      status.enum = ["pending", "sent", "delivered", "cancelled"];
      status["x-enum-renames"] = { sent: "shipped" };
    });
    const changes = diff(path);
    expect(changes).toHaveLength(1);
    expect(changes[0]).toMatchObject({
      kind: "enum-value-renamed",
      class: "fix",
      schema: "OrderStatus",
      oldName: "shipped",
      newName: "sent",
    });
  });

  test("R3.1 property-removed without a marker (dev 11) is refused, with no new name", () => {
    const changes = diff(DEV.removeRole);
    expect(changes).toHaveLength(1);
    expect(changes[0]).toMatchObject({
      kind: "property-removed",
      class: "refuse",
      schema: "User",
      oldName: "role",
      newName: null,
    });
  });

  test("R3.1 type-changed (SEEDED OrderItem.quantity integer -> string) is refused", () => {
    const path = seededSpec("quantity-type", (spec) => {
      spec.components.schemas.OrderItem.properties.quantity.type = "string";
    });
    const changes = diff(path);
    expect(changes).toHaveLength(1);
    expect(changes[0]).toMatchObject({
      kind: "type-changed",
      class: "refuse",
      schema: "OrderItem",
      oldName: "quantity",
      newName: "quantity",
    });
  });

  test("R3.1 a format change alone (SEEDED createdAt date-time -> date) is type-changed", () => {
    const path = seededSpec("createdat-format", (spec) => {
      spec.components.schemas.User.properties.createdAt.format = "date";
    });
    const changes = diff(path);
    expect(changes).toHaveLength(1);
    expect(changes[0]).toMatchObject({ kind: "type-changed", class: "refuse", oldName: "createdAt" });
  });

  test("R3.1 property-added-optional (dev 13) is ignored", () => {
    const changes = diff(DEV.addPhone);
    expect(changes).toHaveLength(1);
    expect(changes[0]).toMatchObject({
      kind: "property-added-optional",
      class: "ignore",
      schema: "User",
      oldName: null,
      newName: "phone",
    });
  });

  test("R3.1 anything else: a new required property (SEEDED) is refused", () => {
    const path = seededSpec("required-tenant", (spec) => {
      const user = spec.components.schemas.User;
      user.properties.tenantId = { type: "string" };
      user.required.push("tenantId");
    });
    const changes = diff(path);
    expect(changes.length).toBeGreaterThan(0);
    expect(changes.every((c) => c.class === "refuse")).toBe(true);
  });

  test("R3.1 anything else: a path removed without a marker (SEEDED) is refused", () => {
    const path = seededSpec("remove-orders-path", (spec) => {
      delete spec.paths["/orders"];
    });
    const changes = diff(path);
    expect(changes.length).toBeGreaterThan(0);
    expect(changes.every((c) => c.class === "refuse")).toBe(true);
  });

  test("R3.1 identical specs give no records", () => {
    expect(diffSpecs(baseSpec(), baseSpec())).toEqual([]);
  });

  test("R3.1 ids are stable: the same diff twice gives the same ids", () => {
    const first = diff(DEV.renameFullNameAndEmail).map((c) => c.id);
    const second = diff(DEV.renameFullNameAndEmail).map((c) => c.id);
    expect(second).toEqual(first);
  });

  test("R3.1 a declared rename is not also reported as a removal and an addition", () => {
    const path = seededSpec("rename-createdat", (spec) => {
      renameProperty(spec, "User", "createdAt", "joinedAt");
    });
    const changes = diff(path);
    expect(changes).toHaveLength(1);
    expect(changes[0]).toMatchObject({ kind: "property-renamed", oldName: "createdAt", newName: "joinedAt" });
  });
});

describe("R3.2 examples", () => {
  test("R3.2 changed example values (SEEDED) produce no records", () => {
    const path = seededSpec("examples-only", (spec) => {
      const users = spec.paths["/users"].get.responses["200"].content["application/json"].example;
      users.users[0].fullName = "SEEDED Changed Name";
      users.total = 99;
      const orders =
        spec.paths["/users/{userId}/orders"].get.responses["200"].content["application/json"].example;
      orders.orders[0].totalCents = 1;
      orders.orders[0].status = "delivered";
    });
    expect(diff(path)).toEqual([]);
  });

  test("R3.2 a field added only to an example (SEEDED) produces no records", () => {
    const path = seededSpec("example-extra-field", (spec) => {
      const user = spec.paths["/users/{userId}"].get.responses["200"].content["application/json"].example;
      user.nickname = "SEEDED";
    });
    expect(diff(path)).toEqual([]);
  });

  test("R3.2 renamed example keys in dev 01 add nothing beyond the one rename", () => {
    // dev 01 also renames fullName inside three examples; only the schema change counts.
    expect(diff(DEV.renameFullName)).toHaveLength(1);
  });
});
