import type { ChangeRecord } from "./types";
import { notImplemented } from "./not-implemented";

/** R3.1, R3.2: compares two parsed OpenAPI documents. Code only, no model. */
export function diffSpecs(oldSpec: unknown, newSpec: unknown): ChangeRecord[] {
  return notImplemented("diffSpecs");
}
