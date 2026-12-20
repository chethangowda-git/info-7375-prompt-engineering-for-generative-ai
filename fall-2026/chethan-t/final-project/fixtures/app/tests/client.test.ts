// SYNTHETIC tests. All API data comes from openapi.yaml through the spec mock;
// these tests never name API fields, only what the app produces from them.
import { describe, expect, test } from "bun:test";
import { ApiError, createApiClient } from "../src/api/client";
import { buildNewOrder } from "../src/lib/orders";
import {
  toItemRows,
  toOrderRow,
  totalSpentCents,
  toUserSummary,
  userCountLabel,
} from "../src/lib/mappers";
import { createSpecMock } from "./spec-mock";

const client = createApiClient("/api", createSpecMock());

describe("users", () => {
  test("listUsers maps to summaries", async () => {
    const list = await client.listUsers();
    const first = toUserSummary(list.users[0]);
    expect(first.displayName).toBe("Ada Example");
    expect(first.email).toBe("ada@example.test");
    expect(first.isAdmin).toBe(true);
    expect(toUserSummary(list.users[1]).isAdmin).toBe(false);
  });

  test("user count label", async () => {
    expect(userCountLabel(await client.listUsers())).toBe("2 users");
  });

  test("getUser maps to a summary", async () => {
    const summary = toUserSummary(await client.getUser("usr_001"));
    expect(summary.displayName).toBe("Ada Example");
    expect(summary.email).toBe("ada@example.test");
  });

  test("getUser error carries the API's code and message", async () => {
    const failing = createApiClient("/api", createSpecMock({ forceStatus: 404 }));
    const error = await failing.getUser("usr_999").catch((e) => e);
    expect(error).toBeInstanceOf(ApiError);
    expect(error.status).toBe(404);
    expect(error.code).toBe("not_found");
    expect(error.message).toBe("User usr_999 was not found");
  });
});

describe("orders", () => {
  test("order rows", async () => {
    const list = await client.listUserOrders("usr_001");
    const row = toOrderRow(list.orders[0]);
    expect(row.id).toBe("ord_1001");
    expect(row.statusLabel).toBe("Shipped");
    expect(row.total).toBe("45.98 USD");
    expect(row.itemCount).toBe(3);
    expect(row.placedOn).toBe("2026-04-10");
  });

  test("cancelled orders get a label and are excluded from spend", async () => {
    const list = await client.listUserOrders("usr_001");
    expect(toOrderRow(list.orders[2]).statusLabel).toBe("Cancelled");
    expect(totalSpentCents(list.orders)).toBe(5448);
  });

  test("filtering by status sends a declared query parameter", async () => {
    const list = await client.listUserOrders("usr_001", { status: "shipped" });
    expect(list.orders.length).toBeGreaterThan(0);
  });

  test("item rows show unit prices", async () => {
    const list = await client.listUserOrders("usr_001");
    const items = toItemRows(list.orders[0]);
    expect(items[0].unitPrice).toBe("12.99 USD");
    expect(items[1].unitPrice).toBe("20.00 USD");
  });

  test("createOrder sends a body the spec accepts", async () => {
    const order = await client.createOrder(
      buildNewOrder("usr_002", "USD", [{ sku: "SKU-MUG-01", quantity: 1 }]),
    );
    expect(order.id).toBe("ord_1003");
    expect(toOrderRow(order).total).toBe("12.99 USD");
  });
});
