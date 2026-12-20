// CONTRACT §3: spec diff. Code only, no model.
//
// Renames are never guessed: they must be declared by the backend with `x-renamed-from`
// (property, path item, parameter) or `x-enum-renames: {new: old}` (enum). Anything removed
// without a marker is a removal, and removals, type changes and every other difference are
// refused. Examples and documentation never produce records (R3.2).
import type { ChangeClass, ChangeKind, ChangeRecord } from "./types";

type Json = any;

const METHODS = ["get", "put", "post", "delete", "patch", "head", "options", "trace"];

/** Keys that never change behavior: documentation, examples and our own rename markers. */
function isDocKey(key: string): boolean {
  return (
    key === "example" ||
    key === "examples" ||
    key === "description" ||
    key === "summary" ||
    key === "title" ||
    key === "externalDocs" ||
    key.startsWith("x-")
  );
}

/** A canonical, comparable form: documentation and examples removed, keys sorted. */
export function normalize(node: Json): Json {
  if (Array.isArray(node)) return node.map(normalize);
  if (node && typeof node === "object") {
    const out: Record<string, Json> = {};
    for (const key of Object.keys(node).sort()) {
      if (isDocKey(key)) continue;
      out[key] = normalize(node[key]);
    }
    return out;
  }
  return node;
}

const same = (a: Json, b: Json) => JSON.stringify(normalize(a)) === JSON.stringify(normalize(b));

class Recorder {
  readonly records: ChangeRecord[] = [];
  private readonly ids = new Set<string>();

  add(r: {
    kind: ChangeKind;
    class: ChangeClass;
    scope: string;
    schema?: string;
    oldName: string | null;
    newName: string | null;
    target?: ChangeRecord["target"];
    detail: string;
  }): void {
    let id = `${r.kind}:${r.scope}:${r.oldName ?? ""}->${r.newName ?? ""}`;
    for (let n = 2; this.ids.has(id); n++) id = `${id}#${n}`;
    this.ids.add(id);
    const record: ChangeRecord = { id, kind: r.kind, class: r.class, oldName: r.oldName, newName: r.newName };
    if (r.schema !== undefined) record.schema = r.schema;
    if (r.target !== undefined) record.target = r.target;
    record.detail = r.detail;
    this.records.push(record);
  }

  other(scope: string, detail: string, extra: Partial<Pick<ChangeRecord, "schema" | "oldName" | "newName" | "target">> = {}) {
    this.add({
      kind: "other",
      class: "refuse",
      scope,
      schema: extra.schema,
      oldName: extra.oldName ?? null,
      newName: extra.newName ?? null,
      target: extra.target,
      detail,
    });
  }
}

/** `type`, `format` and `$ref` together say what kind of value a property holds. */
const typeOf = (s: Json) => JSON.stringify([s?.type ?? null, s?.format ?? null, s?.$ref ?? null]);

function diffEnum(rec: Recorder, schema: string, o: Json, n: Json): void {
  const oldValues: Json[] = Array.isArray(o.enum) ? o.enum : [];
  const newValues: Json[] = Array.isArray(n.enum) ? n.enum : [];
  const renames: Record<string, string> = n["x-enum-renames"] ?? {};
  const renamedOld = new Set<string>();
  const renamedNew = new Set<string>();
  for (const [newValue, oldValue] of Object.entries(renames)) {
    if (oldValues.includes(oldValue) && newValues.includes(newValue) && !oldValues.includes(newValue)) {
      rec.add({
        kind: "enum-value-renamed",
        class: "fix",
        scope: schema,
        schema,
        oldName: oldValue,
        newName: newValue,
        target: "enum",
        detail: `${schema}: enum value "${oldValue}" renamed to "${newValue}" (x-enum-renames)`,
      });
      renamedOld.add(oldValue);
      renamedNew.add(newValue);
    } else {
      rec.other(schema, `${schema}: x-enum-renames ${newValue} <- ${oldValue} does not match the enum values`, {
        schema,
        oldName: String(oldValue),
        newName: String(newValue),
      });
    }
  }
  for (const v of oldValues) {
    if (!newValues.includes(v) && !renamedOld.has(v)) {
      rec.other(schema, `${schema}: enum value "${v}" removed without a marker`, {
        schema,
        oldName: String(v),
        target: "enum",
      });
    }
  }
  for (const v of newValues) {
    if (!oldValues.includes(v) && !renamedNew.has(v)) {
      rec.other(schema, `${schema}: enum value "${v}" added`, { schema, newName: String(v) });
    }
  }
}

function diffProperty(rec: Recorder, schema: string, oldName: string, newName: string, o: Json, n: Json): void {
  if (typeOf(o) !== typeOf(n)) {
    rec.add({
      kind: "type-changed",
      class: "refuse",
      scope: schema,
      schema,
      oldName,
      newName,
      target: "property",
      detail: `${schema}.${oldName}: type ${typeOf(o)} -> ${typeOf(n)}`,
    });
  } else if (!same(o, n)) {
    rec.other(`${schema}.${oldName}`, `${schema}.${oldName}: definition changed (${JSON.stringify(normalize(o))} -> ${JSON.stringify(normalize(n))})`, {
      schema,
      oldName,
      newName,
      target: "property",
    });
  }
}

function diffObject(rec: Recorder, schema: string, o: Json, n: Json): void {
  const oldProps: Record<string, Json> = o.properties ?? {};
  const newProps: Record<string, Json> = n.properties ?? {};
  const newRequired: string[] = Array.isArray(n.required) ? n.required : [];
  const oldRequired: string[] = Array.isArray(o.required) ? o.required : [];

  // old name -> new name, only for declared renames of a property that existed.
  const renames = new Map<string, string>();
  for (const [key, value] of Object.entries<Json>(newProps)) {
    const from = value?.["x-renamed-from"];
    if (typeof from !== "string") continue;
    if (from in oldProps && !(from in newProps)) renames.set(from, key);
    else {
      rec.other(schema, `${schema}.${key}: x-renamed-from "${from}" names no removed property`, {
        schema,
        oldName: from,
        newName: key,
      });
    }
  }
  const renamedTo = new Set(renames.values());

  for (const [oldName, oldValue] of Object.entries<Json>(oldProps)) {
    const renamed = renames.get(oldName);
    if (renamed !== undefined) {
      rec.add({
        kind: "property-renamed",
        class: "fix",
        scope: schema,
        schema,
        oldName,
        newName: renamed,
        target: "property",
        detail: `${schema}.${oldName} renamed to ${renamed} (x-renamed-from)`,
      });
      diffProperty(rec, schema, oldName, renamed, oldValue, newProps[renamed]);
    } else if (oldName in newProps) {
      diffProperty(rec, schema, oldName, oldName, oldValue, newProps[oldName]);
    } else {
      rec.add({
        kind: "property-removed",
        class: "refuse",
        scope: schema,
        schema,
        oldName,
        newName: null,
        target: "property",
        detail: `${schema}.${oldName} removed with no x-renamed-from marker`,
      });
    }
  }

  for (const key of Object.keys(newProps)) {
    if (key in oldProps || renamedTo.has(key)) continue;
    if (newRequired.includes(key)) {
      rec.other(schema, `${schema}.${key}: new required property`, { schema, newName: key });
    } else {
      rec.add({
        kind: "property-added-optional",
        class: "ignore",
        scope: schema,
        schema,
        oldName: null,
        newName: key,
        detail: `${schema}.${key}: optional property added`,
      });
    }
  }

  // Required-ness of properties present in both versions (renames followed).
  const common = new Map<string, string>(); // new name -> old name
  for (const oldName of Object.keys(oldProps)) {
    const newName = renames.get(oldName) ?? (oldName in newProps ? oldName : undefined);
    if (newName !== undefined) common.set(newName, oldName);
  }
  for (const [newName, oldName] of common) {
    const wasRequired = oldRequired.includes(oldName);
    const isRequired = newRequired.includes(newName);
    if (wasRequired !== isRequired) {
      rec.other(schema, `${schema}.${newName}: ${isRequired ? "now required" : "no longer required"}`, {
        schema,
        oldName,
        newName,
      });
    }
  }
}

function diffSchema(rec: Recorder, name: string, o: Json, n: Json): void {
  const strip = (s: Json) => {
    const { properties, required, enum: _enum, ...rest } = s ?? {};
    return rest;
  };
  if (Array.isArray(o?.enum) || Array.isArray(n?.enum)) diffEnum(rec, name, o, n);
  if (o?.properties || n?.properties) diffObject(rec, name, o, n);
  if (!same(strip(o), strip(n))) {
    rec.other(name, `${name}: schema definition changed`, { schema: name });
  }
}

function resolveRef(spec: Json, node: Json): Json {
  let current = node;
  for (let depth = 0; current && typeof current.$ref === "string" && depth < 20; depth++) {
    const parts = current.$ref.replace(/^#\//, "").split("/");
    let target = spec;
    for (const part of parts) target = target?.[part.replace(/~1/g, "/").replace(/~0/g, "~")];
    current = target;
  }
  return current;
}

function diffParameters(rec: Recorder, scope: string, oldSpec: Json, newSpec: Json, o: Json[], n: Json[]): void {
  const oldParams = (o ?? []).map((p) => resolveRef(oldSpec, p)).filter(Boolean);
  const newParams = (n ?? []).map((p) => resolveRef(newSpec, p)).filter(Boolean);
  const key = (p: Json) => `${p.in}:${p.name}`;
  const oldByKey = new Map(oldParams.map((p) => [key(p), p]));
  const matchedOld = new Set<string>();

  for (const p of newParams) {
    const from = p["x-renamed-from"];
    const targetOf = (param: Json): ChangeRecord["target"] => (param.in === "query" ? "parameter" : undefined);
    if (typeof from === "string") {
      const old = oldByKey.get(`${p.in}:${from}`);
      if (old && !oldByKey.has(key(p))) {
        matchedOld.add(key(old));
        rec.add({
          kind: "parameter-renamed",
          class: "fix",
          scope,
          oldName: from,
          newName: p.name,
          target: targetOf(p),
          detail: `${scope}: ${p.in} parameter ${from} renamed to ${p.name} (x-renamed-from)`,
        });
        if (!same({ ...old, name: null }, { ...p, name: null })) rec.other(scope, `${scope}: parameter ${p.name} definition changed`, { oldName: from, newName: p.name });
        continue;
      }
      rec.other(scope, `${scope}: x-renamed-from "${from}" names no removed parameter`, { oldName: from, newName: p.name });
      continue;
    }
    const old = oldByKey.get(key(p));
    if (old) {
      matchedOld.add(key(old));
      if (!same(old, p)) {
        rec.other(scope, `${scope}: parameter ${p.name} definition changed`, {
          oldName: p.name,
          newName: p.name,
          target: targetOf(p),
        });
      }
    } else {
      rec.other(scope, `${scope}: ${p.required ? "required" : "optional"} ${p.in} parameter ${p.name} added`, {
        newName: p.name,
      });
    }
  }
  for (const p of oldParams) {
    if (matchedOld.has(key(p))) continue;
    rec.other(scope, `${scope}: ${p.in} parameter ${p.name} removed without a marker`, {
      oldName: p.name,
      target: p.in === "query" ? "parameter" : undefined,
    });
  }
}

function diffPathItem(rec: Recorder, path: string, oldSpec: Json, newSpec: Json, o: Json, n: Json): void {
  for (const method of METHODS) {
    const scope = `${method.toUpperCase()} ${path}`;
    const oldOp = o?.[method];
    const newOp = n?.[method];
    if (!oldOp && !newOp) continue;
    if (!newOp) {
      rec.other(scope, `${scope}: operation removed`, { oldName: path, target: "path" });
      continue;
    }
    if (!oldOp) {
      rec.other(scope, `${scope}: operation added`, { newName: path });
      continue;
    }
    diffParameters(
      rec,
      scope,
      oldSpec,
      newSpec,
      [...(o.parameters ?? []), ...(oldOp.parameters ?? [])],
      [...(n.parameters ?? []), ...(newOp.parameters ?? [])],
    );
    if (!same(oldOp.requestBody, newOp.requestBody)) rec.other(scope, `${scope}: request body changed`);
    if (!same(oldOp.responses, newOp.responses)) rec.other(scope, `${scope}: responses changed`);
  }
}

function diffPaths(rec: Recorder, oldSpec: Json, newSpec: Json): void {
  const oldPaths: Record<string, Json> = oldSpec?.paths ?? {};
  const newPaths: Record<string, Json> = newSpec?.paths ?? {};
  const renamedFrom = new Map<string, string>(); // old path -> new path
  for (const [path, item] of Object.entries<Json>(newPaths)) {
    const from = item?.["x-renamed-from"];
    if (typeof from !== "string") continue;
    if (from in oldPaths && !(from in newPaths)) renamedFrom.set(from, path);
    else rec.other(path, `${path}: x-renamed-from "${from}" names no removed path`, { oldName: from, newName: path });
  }
  const renamedTo = new Set(renamedFrom.values());

  for (const [path, item] of Object.entries<Json>(oldPaths)) {
    const renamed = renamedFrom.get(path);
    if (renamed !== undefined) {
      rec.add({
        kind: "path-renamed",
        class: "fix",
        scope: "paths",
        oldName: path,
        newName: renamed,
        target: "path",
        detail: `path ${path} renamed to ${renamed} (x-renamed-from)`,
      });
      diffPathItem(rec, path, oldSpec, newSpec, item, newPaths[renamed]);
    } else if (path in newPaths) {
      diffPathItem(rec, path, oldSpec, newSpec, item, newPaths[path]);
    } else {
      rec.other(path, `path ${path} removed without a marker`, { oldName: path, target: "path" });
    }
  }
  for (const path of Object.keys(newPaths)) {
    if (!(path in oldPaths) && !renamedTo.has(path)) rec.other(path, `path ${path} added`, { newName: path });
  }
}

function diffComponents(rec: Recorder, oldSpec: Json, newSpec: Json): void {
  const oldSchemas: Record<string, Json> = oldSpec?.components?.schemas ?? {};
  const newSchemas: Record<string, Json> = newSpec?.components?.schemas ?? {};
  for (const [name, o] of Object.entries<Json>(oldSchemas)) {
    if (name in newSchemas) diffSchema(rec, name, o, newSchemas[name]);
    else rec.other(name, `schema ${name} removed`, { schema: name, oldName: name });
  }
  for (const name of Object.keys(newSchemas)) {
    if (!(name in oldSchemas)) rec.other(name, `schema ${name} added`, { schema: name, newName: name });
  }
}

/** R3.1, R3.2: compares two parsed OpenAPI documents. Code only, no model. */
export function diffSpecs(oldSpec: unknown, newSpec: unknown): ChangeRecord[] {
  const rec = new Recorder();
  diffPaths(rec, oldSpec, newSpec);
  diffComponents(rec, oldSpec, newSpec);
  return rec.records;
}
