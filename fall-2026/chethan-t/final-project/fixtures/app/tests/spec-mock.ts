// SYNTHETIC test helper: a mock fetch built from openapi.yaml at test time.
// It answers with the spec's examples and rejects routes, query parameters and request-body
// fields the spec doesn't declare, so the tests follow whichever spec version is in place.
// Test files must never name API fields directly; all API data comes from the spec.
import { readFileSync } from "node:fs";
import { parse } from "yaml";

type Json = any;

const SPEC_PATH = new URL("../openapi.yaml", import.meta.url);

function loadSpec(): Json {
  return parse(readFileSync(SPEC_PATH, "utf8"));
}

function resolve(spec: Json, node: Json): Json {
  if (node && typeof node === "object" && typeof node.$ref === "string") {
    const parts = node.$ref.replace(/^#\//, "").split("/");
    let target = spec;
    for (const part of parts) target = target[part];
    return resolve(spec, target);
  }
  return node;
}

function checkBody(spec: Json, schemaNode: Json, value: Json, where: string): string | null {
  const schema = resolve(spec, schemaNode);
  if (!schema) return null;
  if (schema.type === "array" && Array.isArray(value)) {
    for (const [i, entry] of value.entries()) {
      const problem = checkBody(spec, schema.items, entry, `${where}[${i}]`);
      if (problem) return problem;
    }
    return null;
  }
  if (schema.type === "object" && value && typeof value === "object") {
    const declared = schema.properties ?? {};
    for (const key of Object.keys(value)) {
      if (!(key in declared)) return `${where}.${key} is not declared in the spec`;
    }
    for (const key of schema.required ?? []) {
      if (!(key in value)) return `${where}.${key} is required by the spec`;
    }
    for (const [key, sub] of Object.entries(declared)) {
      if (key in value) {
        const problem = checkBody(spec, sub, value[key], `${where}.${key}`);
        if (problem) return problem;
      }
    }
  }
  return null;
}

function json(status: number, body: Json): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

export interface SpecMockOptions {
  /** Answer every request with this status's example instead of the success example. */
  forceStatus?: number;
}

export function createSpecMock(options: SpecMockOptions = {}) {
  const spec = loadSpec();
  return async (input: string, init?: RequestInit): Promise<Response> => {
    const url = new URL(input, "http://synthetic.test");
    const path = url.pathname.replace(/^\/api/, "");
    const method = (init?.method ?? "GET").toLowerCase();

    for (const [template, item] of Object.entries<Json>(spec.paths)) {
      const pattern = new RegExp("^" + template.replace(/\{[^}]+\}/g, "[^/]+") + "$");
      if (!pattern.test(path) || !item[method]) continue;
      const operation = item[method];
      const params = (operation.parameters ?? []).map((p: Json) => resolve(spec, p));
      const queryNames = new Set(params.filter((p: Json) => p.in === "query").map((p: Json) => p.name));
      for (const key of url.searchParams.keys()) {
        if (!queryNames.has(key)) return json(400, { problem: `query parameter ${key} is not declared` });
      }
      if (operation.requestBody) {
        const media = operation.requestBody.content["application/json"];
        const body = init?.body ? JSON.parse(String(init.body)) : undefined;
        const problem = checkBody(spec, media.schema, body, "body");
        if (problem) return json(400, { problem });
      }
      const responses = operation.responses;
      const status =
        options.forceStatus !== undefined
          ? String(options.forceStatus)
          : Object.keys(responses).find((code) => code.startsWith("2"))!;
      const response = responses[status];
      if (!response) return json(500, { problem: `no ${status} response in spec` });
      return json(Number(status), response.content["application/json"].example);
    }
    return json(404, { problem: `${method.toUpperCase()} ${path} is not in the spec` });
  };
}
