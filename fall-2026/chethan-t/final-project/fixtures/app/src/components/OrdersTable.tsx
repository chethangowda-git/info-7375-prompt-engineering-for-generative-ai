import { useEffect, useState } from "react";
import type { ApiClient } from "../api/client";
import type { Order, OrderStatus } from "../api/types";
import { toItemRows, toOrderRow, totalSpentCents, formatMoney } from "../lib/mappers";

const STATUS_FILTERS: OrderStatus[] = ["pending", "shipped", "delivered", "cancelled"];

export function OrdersTable({ client, userId }: { client: ApiClient; userId: string }) {
  const [status, setStatus] = useState<OrderStatus | "">("");
  const [orders, setOrders] = useState<Order[]>([]);

  useEffect(() => {
    const options = status ? { status } : {};
    client.listUserOrders(userId, options).then((list) => setOrders(list.orders));
  }, [client, userId, status]);

  return (
    <section>
      <select value={status} onChange={(e) => setStatus(e.target.value as OrderStatus | "")}>
        <option value="">All</option>
        {STATUS_FILTERS.map((s) => (
          <option key={s} value={s}>
            {s}
          </option>
        ))}
      </select>
      <table>
        <tbody>
          {orders.map((order) => {
            const row = toOrderRow(order);
            return (
              <tr key={row.id}>
                <td>{row.placedOn}</td>
                <td>{row.statusLabel}</td>
                <td>{row.total}</td>
                <td>{toItemRows(order).map((i) => `${i.sku} × ${i.quantity}`).join(", ")}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <p>Spent: {formatMoney(totalSpentCents(orders), "USD")}</p>
    </section>
  );
}
