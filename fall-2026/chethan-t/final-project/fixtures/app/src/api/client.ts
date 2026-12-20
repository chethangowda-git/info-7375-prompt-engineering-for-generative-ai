import type {
  ApiErrorBody,
  NewOrder,
  Order,
  OrderList,
  OrderStatus,
  User,
  UserList,
} from "./types";

export type FetchLike = (input: string, init?: RequestInit) => Promise<Response>;

export class ApiError extends Error {
  readonly status: number;
  readonly code: string;

  constructor(status: number, body: ApiErrorBody) {
    super(body.message);
    this.name = "ApiError";
    this.status = status;
    this.code = body.code;
  }
}

export interface ApiClient {
  listUsers(): Promise<UserList>;
  getUser(userId: string): Promise<User>;
  listUserOrders(userId: string, options?: { status?: OrderStatus }): Promise<OrderList>;
  createOrder(order: NewOrder): Promise<Order>;
}

export function createApiClient(baseUrl: string, fetchImpl: FetchLike = fetch): ApiClient {
  const root = baseUrl.replace(/\/+$/, "");

  async function request<T>(path: string, init?: RequestInit): Promise<T> {
    const response = await fetchImpl(`${root}${path}`, {
      ...init,
      headers: { Accept: "application/json", ...(init?.headers ?? {}) },
    });
    const body = await response.json();
    if (!response.ok) {
      throw new ApiError(response.status, body as ApiErrorBody);
    }
    return body as T;
  }

  return {
    listUsers() {
      return request<UserList>("/users");
    },
    getUser(userId) {
      return request<User>(`/users/${encodeURIComponent(userId)}`);
    },
    listUserOrders(userId, options = {}) {
      const query = options.status ? `?status=${encodeURIComponent(options.status)}` : "";
      return request<OrderList>(`/users/${encodeURIComponent(userId)}/orders${query}`);
    },
    createOrder(order) {
      return request<Order>("/orders", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(order),
      });
    },
  };
}
