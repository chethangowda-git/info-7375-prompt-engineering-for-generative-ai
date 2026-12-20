/** Every stub throws this until its rule is implemented. */
export function notImplemented(name: string): never {
  throw new Error(`not implemented: ${name}`);
}
