import type { UserList as UserListData } from "../api/types";
import { toUserSummary, userCountLabel } from "../lib/mappers";

export function UserList({ data }: { data: UserListData }) {
  const summaries = data.users.map(toUserSummary);
  return (
    <section>
      <h2>Users ({userCountLabel(data)})</h2>
      <ul>
        {summaries.map((s) => (
          <li key={s.id}>
            {s.displayName} — {s.email} {s.isAdmin ? "(admin)" : ""}
          </li>
        ))}
      </ul>
    </section>
  );
}
