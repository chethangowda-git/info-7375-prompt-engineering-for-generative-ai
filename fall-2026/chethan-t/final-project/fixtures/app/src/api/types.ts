// Hand-written API types for the SYNTHETIC Shop API.
// These are NOT generated from openapi.yaml, so they can drift from the spec.

export type UserRole = "admin" | "member";

export interface User {
  id: string;
  email: string;
  fullName: string;
  role: UserRole;
  createdAt: string;
}

export interface UserList {
  users: User[];
  total: number;
}

export type OrderStatus = "pending" | "shipped" | "delivered" | "cancelled";

export interface OrderItem {
  sku: string;
  quantity: number;
  unitPriceCents: number;
}

export interface Order {
  id: string;
  userId: string;
  status: OrderStatus;
  totalCents: number;
  currency: string;
  placedAt: string;
  items: OrderItem[];
}

export interface OrderList {
  orders: Order[];
  nextCursor: string | null;
}

export interface NewOrderItem {
  sku: string;
  quantity: number;
}

export interface NewOrder {
  userId: string;
  currency: string;
  items: NewOrderItem[];
}

export interface ApiErrorBody {
  code: string;
  message: string;
}
