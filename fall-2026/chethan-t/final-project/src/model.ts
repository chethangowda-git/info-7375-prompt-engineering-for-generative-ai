// CONTRACT §8: model calls. The fix agent only ever gets text in and gives text out.
import { existsSync, mkdtempSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { shellQuote } from "./exec";
import type { Exec, ModelClient } from "./types";

/**
 * R8.1: the exact `claude -p` argv. `--tools ""` turns off every built-in tool,
 * `--strict-mcp-config` with no `--mcp-config` loads no MCP server, and slash commands
 * (skills) are off, so the model can only answer with text. The prompt goes on stdin.
 */
export function claudeCommand(): string[] {
  return [
    "claude",
    "-p",
    "--tools",
    "",
    "--strict-mcp-config",
    "--disable-slash-commands",
    "--no-session-persistence",
    "--output-format",
    "text",
  ];
}

/** R8.1: live model; shows the command and asks once before first use. */
export function createLiveModel(opts: {
  confirm: (command: string) => Promise<boolean>;
  spawn: Exec;
  out?: (text: string) => void;
}): ModelClient {
  const out = opts.out ?? ((t: string) => process.stdout.write(t));
  let confirmed = false;
  // An empty working folder, so no project file (CLAUDE.md or other) is picked up as context.
  let cwd: string | undefined;
  return {
    label: "live claude -p",
    async complete(prompt: string) {
      const argv = claudeCommand();
      if (!confirmed) {
        const command = shellQuote(argv) + "   (prompt on stdin)";
        out(`\nLive model call. The exact command is:\n  ${command}\n`);
        if (!(await opts.confirm(command))) throw new Error("live model call not confirmed by the owner; nothing was sent");
        confirmed = true;
      }
      cwd ??= mkdtempSync(join(tmpdir(), "api-impact-claude-"));
      const result = await opts.spawn(argv, { input: prompt, cwd });
      if (result.code !== 0) {
        throw new Error(`claude -p exited with ${result.code}: ${result.stderr.trim().slice(0, 500)}`);
      }
      return result.stdout;
    },
  };
}

/** R8.3: reads `<dir>/model/<n>.json` in order; never calls the model. */
export function createReplayModel(dir: string): ModelClient {
  let n = 0;
  return {
    label: `replay from ${dir}`,
    async complete() {
      n++;
      const path = join(dir, "model", `${n}.json`);
      if (!existsSync(path)) throw new Error(`replay: no saved response ${n} (${path}); the run stops`);
      const saved = JSON.parse(readFileSync(path, "utf8"));
      if (typeof saved?.response !== "string") throw new Error(`replay: ${path} has no response text`);
      return saved.response;
    },
  };
}
