import type { CitationContext, CitationResult, EditAction, ParseResult } from "./types";
import { notImplemented } from "./not-implemented";

/** R5.3: the model's answer must be one JSON object of a known shape. */
export function parseModelResponse(text: string): ParseResult {
  return notImplemented("parseModelResponse");
}

/** R5.4: code checks a citation before any edit. */
export function checkCitation(edit: EditAction, ctx: CitationContext): CitationResult {
  return notImplemented("checkCitation");
}
