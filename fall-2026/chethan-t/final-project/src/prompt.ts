// Reads one answer from the terminal (the owner's gate decision or confirmation).
import { createInterface } from "node:readline/promises";

export async function askOnStdin(question: string, options?: string[]): Promise<string> {
  const rl = createInterface({ input: process.stdin, output: process.stdout });
  try {
    const answer = await rl.question(options ? `${question}` : question);
    return answer.trim();
  } finally {
    rl.close();
  }
}
