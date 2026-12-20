// Reads one answer from the terminal (the owner's gate decision or confirmation).
// Resolves "" if stdin ends before a line arrives, so a piped or closed stdin never hangs.
import { createInterface } from "node:readline";

export async function askOnStdin(question: string, _options?: string[]): Promise<string> {
  process.stdout.write(question);
  const rl = createInterface({ input: process.stdin, terminal: false });
  return new Promise((resolve) => {
    let done = false;
    const finish = (answer: string) => {
      if (done) return;
      done = true;
      rl.close();
      resolve(answer.trim());
    };
    rl.once("line", (line) => finish(line));
    rl.once("close", () => finish(""));
  });
}
