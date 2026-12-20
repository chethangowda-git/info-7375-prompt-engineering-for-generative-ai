// CONTRACT §9: state and logs. Paths under the user's home are written as `~`.
import { appendFileSync, mkdirSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";

const escape = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

/** R9.1: paths under the user's home are written as `~`, only on a path boundary. */
export function redactHome(text: string, home: string = homedir()): string {
  if (!home || home === "/") return text;
  const base = home.replace(/\/+$/, "");
  return text.replace(new RegExp(`${escape(base)}(?=/|$|[^\\w.-])`, "g"), "~");
}

/** Writes log.txt, state.json and model/<n>.json under runs/<runId>/, always redacted. */
export class RunRecorder {
  private readonly lines: string[] = [];
  private exchanges = 0;

  constructor(
    readonly runDir: string,
    private readonly now: () => Date = () => new Date(),
    private readonly echo?: (line: string) => void,
  ) {
    mkdirSync(runDir, { recursive: true });
    writeFileSync(join(runDir, "log.txt"), "");
  }

  log(line: string): void {
    const entry = `${this.now().toISOString()} ${redactHome(line)}`;
    this.lines.push(entry);
    appendFileSync(join(this.runDir, "log.txt"), entry + "\n");
    this.echo?.(redactHome(line));
  }

  /** R8.2: every prompt and response, with its date. */
  saveExchange(prompt: string, response: string): void {
    this.exchanges++;
    mkdirSync(join(this.runDir, "model"), { recursive: true });
    const record = { n: this.exchanges, date: this.now().toISOString(), prompt, response };
    writeFileSync(join(this.runDir, "model", `${this.exchanges}.json`), redactHome(JSON.stringify(record, null, 2)) + "\n");
  }

  writeJson(name: string, value: unknown): void {
    writeFileSync(join(this.runDir, name), redactHome(JSON.stringify(value, null, 2)) + "\n");
  }

  writeText(name: string, text: string): void {
    writeFileSync(join(this.runDir, name), redactHome(text));
  }
}
