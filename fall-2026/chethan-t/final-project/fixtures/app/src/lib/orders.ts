// Builds the request body for placing an order.
import type { NewOrder } from "../api/types";

export function buildNewOrder(
  userId: string,
  currency: string,
  items: { sku: string; quantity: number }[],
): NewOrder {
  return {
    userId,
    currency,
    items: items.map((item) => ({ sku: item.sku, quantity: item.quantity })),
  };
}
