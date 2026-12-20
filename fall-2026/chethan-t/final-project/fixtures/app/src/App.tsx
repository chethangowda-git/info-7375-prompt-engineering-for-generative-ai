import { useEffect, useState } from "react";
import { createApiClient } from "./api/client";
import type { User, UserList as UserListData } from "./api/types";
import { UserList } from "./components/UserList";
import { UserCard } from "./components/UserCard";
import { OrdersTable } from "./components/OrdersTable";
import { NewOrderForm } from "./components/NewOrderForm";

const client = createApiClient("/api");

export function App() {
  const [users, setUsers] = useState<UserListData | null>(null);
  const [selected, setSelected] = useState<User | null>(null);

  useEffect(() => {
    client.listUsers().then(setUsers);
    client.getUser("usr_001").then(setSelected);
  }, []);

  return (
    <main>
      <h1>SYNTHETIC Shop</h1>
      {users && <UserList data={users} />}
      {selected && <UserCard user={selected} />}
      {selected && <OrdersTable client={client} userId={selected.id} />}
      {selected && <NewOrderForm client={client} userId={selected.id} />}
    </main>
  );
}
