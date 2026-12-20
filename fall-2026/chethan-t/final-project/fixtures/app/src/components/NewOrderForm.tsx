import { useState } from "react";
import type { ApiClient } from "../api/client";
import { buildNewOrder } from "../lib/orders";

export function NewOrderForm({ client, userId }: { client: ApiClient; userId: string }) {
  const [sku, setSku] = useState("SKU-MUG-01");
  const [message, setMessage] = useState("");

  async function submit() {
    try {
      const order = await client.createOrder(buildNewOrder(userId, "USD", [{ sku, quantity: 1 }]));
      setMessage(`Placed ${order.id}`);
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Something went wrong");
    }
  }

  return (
    <section>
      <input value={sku} onChange={(e) => setSku(e.target.value)} />
      <button onClick={submit}>Place order</button>
      <p>{message}</p>
    </section>
  );
}
