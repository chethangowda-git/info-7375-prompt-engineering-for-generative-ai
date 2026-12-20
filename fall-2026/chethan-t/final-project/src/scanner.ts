// CONTRACT §4: scanner. Code only, no model. Uses the target's own tsconfig so that it
// resolves types (R4.1), not just names.
import { realpathSync } from "node:fs";
import { join, relative, sep } from "node:path";
import {
  type InterfaceDeclaration,
  Node,
  Project,
  type SourceFile,
  SyntaxKind,
  type Type,
  type TypeAliasDeclaration,
  type TypeChecker,
} from "ts-morph";
import { isUnder, typeNameFor } from "./config";
import type { ChangeRecord, Location, TargetConfig } from "./types";

/** R4.1: a ts-morph Project built from the target's own tsconfig.json. */
export function createProject(repoDir: string, config: TargetConfig): Project {
  return new Project({ tsConfigFilePath: join(repoDir, "tsconfig.json") });
}

/** Which scan a change needs. Records from spec-diff carry `target`; this covers hand-made records. */
export function targetOf(change: ChangeRecord): ChangeRecord["target"] {
  if (change.target) return change.target;
  switch (change.kind) {
    case "property-renamed":
    case "property-removed":
    case "type-changed":
      return "property";
    case "path-renamed":
      return "path";
    case "parameter-renamed":
      return "parameter";
    case "enum-value-renamed":
      return "enum";
    default:
      return undefined;
  }
}

interface ScanContext {
  config: TargetConfig;
  checker: TypeChecker;
  typesFile: SourceFile | undefined;
  files: Array<{ sf: SourceFile; rel: string; lines: string[] }>;
}

type Hit = { node: Node; rel: string; lines: string[] };

// ---------- type helpers ----------

/** Every type in a union, or the type itself. */
function constituents(t: Type | undefined): Type[] {
  if (!t) return [];
  return t.isUnion() ? t.getUnionTypes() : [t];
}

/** True when `t` (or a member of its union) is the interface declared by `decl`. */
function isInterfaceType(t: Type | undefined, decl: InterfaceDeclaration): boolean {
  for (const c of constituents(t)) {
    const symbol = c.getSymbol() ?? c.getAliasSymbol();
    if (symbol?.getDeclarations().some((d) => d.compilerNode === decl.compilerNode)) return true;
  }
  return false;
}

/** The string values of a union of string literal types. */
function stringLiterals(t: Type | undefined): Set<string> {
  const out = new Set<string>();
  for (const c of constituents(t)) {
    if (c.isStringLiteral()) out.add(String(c.getLiteralValue()));
  }
  return out;
}

/** True when `t` holds every value of the enum alias, so a literal typed by it is one of the enum's. */
function coversEnum(t: Type | undefined, enumValues: Set<string>): boolean {
  if (!t || enumValues.size === 0) return false;
  const values = stringLiterals(t);
  for (const v of enumValues) if (!values.has(v)) return false;
  return true;
}

// ---------- property changes ----------

function scanProperty(ctx: ScanContext, change: ChangeRecord, push: (hit: Hit) => void): void {
  const name = change.oldName;
  const iface = change.schema ? ctx.typesFile?.getInterface(typeNameFor(change.schema, ctx.config)) : undefined;
  if (!name || !iface) return;
  const member = iface.getProperty(name);

  const matchesMember = (node: Node): boolean => {
    const symbol = node.getSymbol();
    if (!symbol || !member) return false;
    return symbol.getDeclarations().some((d) => d.compilerNode === member.compilerNode);
  };

  for (const file of ctx.files) {
    file.sf.forEachDescendant((node) => {
      const isName =
        (Node.isIdentifier(node) && node.getText() === name) ||
        (Node.isStringLiteral(node) && node.getLiteralValue() === name);
      if (!isName) return;
      const parent = node.getParent();
      if (!parent) return;

      // The interface member itself.
      if (member && Node.isPropertySignature(parent) && parent.compilerNode === member.compilerNode) {
        if (parent.getNameNode().compilerNode === node.compilerNode) push({ node, ...file });
        return;
      }

      // obj.name: the symbol is that member; or, once the member is gone (rescan after a
      // partial fix), the receiver's type is still the interface.
      if (Node.isPropertyAccessExpression(parent) && parent.getNameNode().compilerNode === node.compilerNode) {
        if (matchesMember(node)) push({ node, ...file });
        else if (!node.getSymbol() && isInterfaceType(parent.getExpression().getType(), iface)) push({ node, ...file });
        return;
      }

      // obj["name"]
      if (Node.isElementAccessExpression(parent) && parent.getArgumentExpression()?.compilerNode === node.compilerNode) {
        if (isInterfaceType(parent.getExpression().getType(), iface)) push({ node, ...file });
        return;
      }

      // { name: value } and { name } contextually typed by the interface.
      if (
        (Node.isPropertyAssignment(parent) || Node.isShorthandPropertyAssignment(parent)) &&
        parent.getNameNode().compilerNode === node.compilerNode
      ) {
        const literal = parent.getParent();
        if (Node.isObjectLiteralExpression(literal)) {
          if (isInterfaceType(ctx.checker.getContextualType(literal), iface)) push({ node, ...file });
        }
        return;
      }

      // const { name } = value, where value has the interface type.
      if (Node.isBindingElement(parent)) {
        const key = parent.getPropertyNameNode() ?? parent.getNameNode();
        const pattern = parent.getParent();
        if (key.compilerNode === node.compilerNode && Node.isObjectBindingPattern(pattern)) {
          if (isInterfaceType(pattern.getType(), iface)) push({ node, ...file });
        }
      }
    });
  }
}

// ---------- enum changes ----------

function scanEnum(ctx: ScanContext, change: ChangeRecord, push: (hit: Hit) => void): void {
  const value = change.oldName;
  const alias: TypeAliasDeclaration | undefined = change.schema
    ? ctx.typesFile?.getTypeAlias(typeNameFor(change.schema, ctx.config))
    : undefined;
  if (value === null || !alias) return;
  const enumValues = stringLiterals(alias.getType());
  const inAlias = (node: Node) => node.getAncestors().some((a) => a.compilerNode === alias.compilerNode);

  for (const file of ctx.files) {
    file.sf.forEachDescendant((node) => {
      const isString = Node.isStringLiteral(node) || Node.isNoSubstitutionTemplateLiteral(node);
      const isKey = Node.isIdentifier(node) && node.getText() === value;
      if (!(isString && node.getLiteralValue() === value) && !isKey) return;
      const parent = node.getParent();
      if (!parent) return;

      // The value in the type alias itself: type OrderStatus = "pending" | "shipped" | ...
      if (isString && inAlias(node)) {
        if (Node.isLiteralTypeNode(parent)) push({ node, ...file });
        return;
      }

      // A Record<Enum, T> key: { shipped: "Shipped" } or { "shipped": "Shipped" }.
      if (Node.isPropertyAssignment(parent) && parent.getNameNode().compilerNode === node.compilerNode) {
        const literal = parent.getParent();
        if (Node.isObjectLiteralExpression(literal)) {
          const contextual = ctx.checker.getContextualType(literal);
          for (const c of constituents(contextual)) {
            if (c.getAliasSymbol()?.getName() === "Record" && coversEnum(c.getAliasTypeArguments()[0], enumValues)) {
              push({ node, ...file });
              return;
            }
          }
        }
        return;
      }
      if (!isString || Node.isLiteralTypeNode(parent)) return;

      // A string literal whose contextual type is the enum.
      if (coversEnum(ctx.checker.getContextualType(node as any), enumValues)) {
        push({ node, ...file });
        return;
      }
      // Compared with, or switched on, a value of the enum type: x.status !== "cancelled".
      if (Node.isBinaryExpression(parent)) {
        const op = parent.getOperatorToken().getKind();
        const equality = [
          SyntaxKind.EqualsEqualsEqualsToken,
          SyntaxKind.ExclamationEqualsEqualsToken,
          SyntaxKind.EqualsEqualsToken,
          SyntaxKind.ExclamationEqualsToken,
        ].includes(op);
        const other = parent.getLeft().compilerNode === node.compilerNode ? parent.getRight() : parent.getLeft();
        if (equality && coversEnum(other.getType(), enumValues)) push({ node, ...file });
        return;
      }
      if (Node.isCaseClause(parent)) {
        const sw = parent.getFirstAncestorByKind(SyntaxKind.SwitchStatement);
        if (sw && coversEnum(sw.getExpression().getType(), enumValues)) push({ node, ...file });
      }
    });
  }
}

// ---------- path and parameter changes (string shapes) ----------

const HOLE = "\u0000";

/** A literal's text with each `${...}` replaced by a placeholder; null for non-literals. */
function literalShape(node: Node): string | null {
  if (Node.isStringLiteral(node) || Node.isNoSubstitutionTemplateLiteral(node)) return node.getLiteralValue();
  if (Node.isTemplateExpression(node)) {
    let text = node.getHead().getLiteralText();
    for (const span of node.getTemplateSpans()) text += HOLE + span.getLiteral().getLiteralText();
    return text;
  }
  return null;
}

/** Does a literal's shape match an OpenAPI path template such as /users/{userId}/orders? */
export function matchesPathTemplate(shape: string, template: string): boolean {
  let path = shape;
  const query = path.indexOf("?");
  if (query >= 0) path = path.slice(0, query);
  const got = path.split("/");
  const want = template.split("/");
  // A leading base-URL expression: `${root}/users/...`.
  if (got.length > 0 && got[0] !== "" && got[0].split(HOLE).join("") === "") got[0] = "";
  if (got.length !== want.length) return false;
  for (let i = 0; i < want.length; i++) {
    const w = want[i];
    const g = got[i];
    if (/^\{[^}]+\}$/.test(w)) {
      if (g === "") return false;
      continue;
    }
    if (g === w) continue;
    // The last segment may carry a trailing expression, e.g. a query string: `/orders${query}`.
    if (i === want.length - 1 && g.startsWith(w) && g.slice(w.length).split(HOLE).join("") === "") continue;
    return false;
  }
  return true;
}

function scanStrings(ctx: ScanContext, test: (shape: string) => boolean, push: (hit: Hit) => void): void {
  for (const file of ctx.files) {
    file.sf.forEachDescendant((node, traversal) => {
      if (Node.isImportDeclaration(node) || Node.isExportDeclaration(node)) {
        traversal.skip();
        return;
      }
      const shape = literalShape(node);
      if (shape === null) return;
      if (Node.isTemplateExpression(node)) traversal.skip(); // don't revisit its parts
      if (test(shape)) push({ node, ...file });
    });
  }
}

// ---------- entry point ----------

/** R4.2 to R4.4: every location in sourceDirs for each fix or refuse change. */
export function scan(opts: { repoDir: string; config: TargetConfig; changes: ChangeRecord[] }): Location[] {
  const { config, changes } = opts;
  const wanted = changes.filter((c) => c.class !== "ignore" && targetOf(c) !== undefined);
  if (wanted.length === 0) return [];

  const repoDir = realpathSync(opts.repoDir);
  const project = createProject(repoDir, config);
  const relOf = (sf: SourceFile) => relative(repoDir, realpathSync(sf.getFilePath())).split(sep).join("/");

  const files = project
    .getSourceFiles()
    .map((sf) => ({ sf, rel: relOf(sf) }))
    .filter(({ rel }) => !rel.startsWith("..") && isUnder(rel, config.sourceDirs) && !isUnder(rel, config.testDirs))
    .filter(({ rel }) => !rel.split("/").includes("node_modules"))
    .sort((a, b) => (a.rel < b.rel ? -1 : a.rel > b.rel ? 1 : 0))
    .map(({ sf, rel }) => ({ sf, rel, lines: sf.getFullText().split("\n").map((l) => l.replace(/\r$/, "")) }));

  const ctx: ScanContext = {
    config,
    checker: project.getTypeChecker(),
    typesFile: project.getSourceFile(join(repoDir, config.typesFile)),
    files,
  };

  const found = new Map<string, Location & { order: number }>();
  wanted.forEach((change, order) => {
    const push = ({ node, rel, lines }: Hit) => {
      const line = node.getStartLineNumber();
      const key = `${change.id}\u0001${rel}\u0001${line}`;
      if (!found.has(key)) found.set(key, { changeId: change.id, file: rel, line, text: lines[line - 1] ?? "", order });
    };
    const old = change.oldName;
    switch (targetOf(change)) {
      case "property":
        scanProperty(ctx, change, push);
        break;
      case "enum":
        scanEnum(ctx, change, push);
        break;
      case "path":
        if (old) scanStrings(ctx, (shape) => matchesPathTemplate(shape, old), push);
        break;
      case "parameter":
        if (old) scanStrings(ctx, (shape) => shape.includes(`?${old}=`) || shape.includes(`&${old}=`), push);
        break;
    }
  });

  // R4.4: by file, then line, then the change's position in the diff.
  return [...found.values()]
    .sort((a, b) => (a.file < b.file ? -1 : a.file > b.file ? 1 : a.line - b.line || a.order - b.order))
    .map(({ order, ...location }) => location);
}
