// Data-mapping functions: turn API responses into what the components display.
import type { Order, OrderStatus, User, UserList } from "../api/types";

export interface UserSummary {
  id: string;
  displayName: string;
  email: string;
  isAdmin: boolean;
}

export interface OrderRow {
  id: string;
  statusLabel: string;
  total: string;
  itemCount: number;
  placedOn: string;
}

export interface ItemRow {
  sku: string;
  quantity: number;
  unitPrice: string;
}

const STATUS_LABELS: Record<OrderStatus, string> = {
  pending: "Pending",
  shipped: "Shipped",
  delivered: "Delivered",
  cancelled: "Cancelled",
};

export function toUserSummary(user: User): UserSummary {
  return {
    id: user.id,
    displayName: user.fullName,
    email: user.email,
    isAdmin: user.role === "admin",
  };
}

export function userCountLabel(list: UserList): string {
  return `${list.total} users`;
}

export function formatMoney(cents: number, currency: string): string {
  return `${(cents / 100).toFixed(2)} ${currency}`;
}

export function toOrderRow(order: Order): OrderRow {
  return {
    id: order.id,
    statusLabel: STATUS_LABELS[order.status],
    total: formatMoney(order.totalCents, order.currency),
    itemCount: order.items.reduce((sum, item) => sum + item.quantity, 0),
    placedOn: order.placedAt.slice(0, 10),
  };
}

export function toItemRows(order: Order): ItemRow[] {
  return order.items.map((item) => ({
    sku: item.sku,
    quantity: item.quantity,
    unitPrice: formatMoney(item.unitPriceCents, order.currency),
  }));
}

/** Total spend across orders, excluding cancelled ones. Assumes one currency. */
export function totalSpentCents(orders: Order[]): number {
  return orders
    .filter((order) => order.status !== "cancelled")
    .reduce((sum, order) => sum + order.totalCents, 0);
}
