import type { User } from "../api/types";
import { toUserSummary } from "../lib/mappers";

export function UserCard({ user }: { user: User }) {
  const summary = toUserSummary(user);
  return (
    <article>
      <h3>{summary.displayName}</h3>
      <p>{summary.email}</p>
      <p>Member since {user.createdAt.slice(0, 10)}</p>
    </article>
  );
}
