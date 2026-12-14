# Score report

## Executive summary

This page explains how JS3 scores a job posting for the persona Arjun Mehta, where
every number in that score comes from, and what happened when the scorer was changed
one piece at a time.

The scorer is not new. It is the Reallocation Engine's existing role scorer, reused
unchanged. Its weights and thresholds come from the book (Chapter 11). JS3 supplies
its inputs: whether the posting says it sponsors visas, and one judgment from Claude
of how well the job fits Arjun. No number was fitted to Chethan's labels, because
the development half of the labels has no relevant posting to fit on.

The measurements are honest but thin. The test set has 20 postings and only 1 that
Chethan judged relevant, so every result is a matter of one or two postings. One
change, telling Claude the filter's result, removed the only false alarm and got all
20 right. That rests on one posting moving across a threshold by a margin no bigger
than the run-to-run noise. With a single relevant posting, a perfect score is not
evidence of a good scorer, so that result is reported as inconclusive. Two other
changes made the scorer miss that one relevant posting, for structural reasons that
do not depend on noise. Chethan kept the inherited baseline.

## Record

- Scorer: `scripts/score/role-scorer.mjs` (repo root), the Bayesian Role Scorer, book Ch.11. **Inherited, run unchanged through its CLI.**
- JS3 glue: `score/score.py`. All configurations were committed in `de80c58` **before any run**. Runs: `3d332eb`.
- Claude: `claude -p`, model `claude-sonnet-5-5`, run from a neutral folder outside the repo (`$TMPDIR/js3-neutral`) with `--tools ""`, `--strict-mcp-config`, `--setting-sources project`, `--disable-slash-commands`, `--no-session-persistence`, `--json-schema`. No API key. 80 calls, 0 errors, about $0.80 at list price.
- Labels: `labels/label_sheet.csv` (Chethan, `2461157`; 8112940 corrected to not_relevant in `5db26d4`). **Measured on the heldout split only.** `metrics.json` was recomputed from the same runs after the correction; no Claude call was repeated.
- Persona: `score/profile.arjun.json` (fictional).

## How a posting is scored

```
composite = (sponsorship.p × 0.35 + fit.p × 0.30) × liveness × timeline
recommendation:  a gate ≤ 0.05            → Skip (gated)
                 composite ≥ 0.30         → Apply, or Consider if sponsorship tier is likely/possible/unknown, or timeline < 0.6
                 0.20 ≤ composite < 0.30  → Consider
                 otherwise                → Skip
predicted relevant  ⇔  recommendation ∈ RELEVANT_IF
```

## Every number, and where it comes from

| Number / text | Value | Origin | Where |
|---|---|---|---|
| sponsorship weight | 0.35 | **inherited**: Ch.11, stated | `role-scorer.mjs` CONFIG |
| fit weight | 0.30 | **inherited**: Ch.11, stated | `role-scorer.mjs` CONFIG |
| role_quality weight | 0.0 | **inherited**, marked [VERIFY] in the scorer: not pinned by Ch.11 | `role-scorer.mjs` CONFIG |
| Apply threshold | 0.30 | **inherited**: Ch.11 "near 0.3" | `role-scorer.mjs` CONFIG |
| Consider floor | 0.20 | **inherited**, marked [VERIFY] placeholder in the scorer | `role-scorer.mjs` CONFIG |
| gate closed at or below | 0.05 | **inherited** | `role-scorer.mjs` CONFIG |
| soft sponsorship tiers | likely, possible, unknown | **inherited** | `role-scorer.mjs` CONFIG |
| soft timeline below | 0.6 | **inherited** (in the code, not in CONFIG) | `role-scorer.mjs` scoreRole |
| sponsorship.p and tier from the posting | supported → 1.0 "stated"; insufficient → 0.5 "unknown"; contradicted → 0.0 "none" | **hand-set** (Claude, JS3) | `score.py` SPONSOR_P |
| liveness | 1.0 (posting was live on the board when collected) | **hand-set** | `score.py` LIVENESS |
| timeline | 1.0 (persona states no start date) | **hand-set** | `score.py` TIMELINE |
| fit.p | 0–1, one per posting | **model judgment**: Claude's answer to the prompt below | `runs/*/fits.jsonl` |
| fit bounds | 0 ≤ fit ≤ 1 | **hand-set** | `score.py` SCHEMA |
| fit cap in prompt P2 | 0.2 | **hand-set** | `score.py` FIT_CAP |
| model | claude-sonnet-5-5 | **hand-set** | `score.py` MODEL |
| description characters given to Claude | 6000 | **hand-set** | `score.py` DESCRIPTION_CHARS |
| Claude call timeout | 300 s | **hand-set** | `score.py` |
| what counts as "predicted relevant" | Apply or Consider (Apply only from C3) | **hand-set** | `score.py` CONFIGS |
| prompts P1 and P2 | below | **hand-set**: drafted by Claude, not yet reviewed by Chethan | `score.py` PROMPTS |
| filter rules used in C4 and for sponsorship | FILTER.md v1.3 | **hand-set by Chethan** | `FILTER.md` |
| **fitted on Chethan's labels** | **none** | The dev split has 0 relevant postings, so there was nothing to fit. | — |

### The prompt

Both prompts start with the same persona line:

> Job seeker (fictional persona): Arjun Mehta. About 3 years of experience as a frontend-focused software engineer (Angular, TypeScript). On F-1 OPT: can only work in the United States, needs visa sponsorship, and needs an E-Verify employer.

**P1** (baseline):

```
You are scoring how well one job posting fits a job seeker. Reply only with the JSON the schema asks for.

<persona line>

fit: a number from 0 to 1, how well this job fits Arjun's experience and goals.
reason: one sentence.

{context}
```

**P2** is P1 plus these rules, placed before `{context}`:

```
Rules:
- Judge only from the posting text below. A keyword alone is not evidence: the word "rest" in a benefits sentence is not REST APIs.
- If the role is not software engineering (frontend, full-stack, or backend), fit must be at most 0.2.
- If the job is outside the United States, fit must be at most 0.2.
- If the posting does not say something, treat it as unknown; do not assume it.
```

`{context}` is `Title`, `Location`, and the first 6000 characters of the description.
From C2 on, it also carries one line with the filter's verdict, failed checks, and
matched words. The output schema is `{"fit": number 0..1, "reason": string}`.

## Class balance first

| Split | Postings | relevant | not_relevant |
|---|---|---|---|
| dev | 20 | **0** | 20 |
| heldout | 20 | **1** (8208410 Senior AI Engineer) | 19 |

Correction: 8112940 (Principal Software Engineer, Flex - Dublin, Ireland) was first
labeled relevant. Chethan changed it to not_relevant because it fails Arjun's
US-only and seniority rules (`5db26d4`). Every scorer configuration had predicted
it Skip, so it moved from a false negative to a true negative in each row below.

**What this makes meaningless:**

- **Accuracy.** Predicting "not relevant" for everything scores 19/20 = **95%**, so an
  accuracy of 95% says nothing, and 100% is one posting better than doing nothing.
- **Recall.** With 1 positive it can only be 0% or 100%: whether one posting was found.
- **Precision.** It rests on at most 2 predicted positives, and is undefined when nothing is predicted relevant.
- **Any interval, AUC, or "improvement in %".** None is reported: with 1 positive they would be noise presented as precision.

So the results are given as confusion-matrix **counts**, with the postings named.

## One change at a time (heldout only)

Each row changes exactly one thing from the row above it. C3 and C4 reuse C2's
Claude answers, so they make no new calls.

| Config | Change from the row above | TP | FP | FN | TN | What moved |
|---|---|---|---|---|---|---|
| B0 | baseline: prompt P1, posting text, no filter gate, relevant = Apply or Consider | 1 | 1 | 0 | 18 | TP 8208410 (fit 0.12, composite 0.211, Consider). FP 9bab7461 Support Business Analyst (fit 0.20, 0.235, Consider). 8112940 (fit 0.01, 0.178, Skip) is a true negative. |
| B0-repeat | **none**: identical rerun, to measure noise | 1 | 1 | 0 | 18 | Same predictions. 2 of 20 fits changed (8208410 0.12 → 0.15; 8385611 0.01 → 0.02). |
| C1 | **prompt** P1 → P2 | 1 | 1 | 0 | 18 | Same predictions. 8 fits moved: 8208410 0.12 → 0.30; 9bab7461 0.20 → 0.10 (composite 0.205, still Consider). |
| C2 | **context**: also give Claude the filter's result | 1 | **0** | 0 | **19** | 9bab7461 fit 0.10 → 0.05, composite 0.205 → 0.19, which crosses the 0.20 floor → Skip. All 20 right. **Inconclusive**: within noise. |
| C3 | **setting**: relevant = Apply only | **0** | 0 | **1** | 19 | 8208410 drops (Consider is no longer enough). |
| C4 | **filter file**: FILTER.md v1.3 as a hard gate | 0 | 0 | 1 | 19 | No change from C3. All 20 heldout postings are filter-rejected → Skip. |

**What each result can and cannot carry:**

- **B0 vs B0-repeat.** The same configuration gives the same predictions, but fits wobble
  by up to 0.03. Any difference smaller than that, on a posting near a threshold, is
  indistinguishable from noise.
- **C1 (prompt).** No change in counts. The prompt did move Claude's numbers in the
  intended direction: the real software role went up and the analyst role went down.
  The scorer's thresholds absorbed it.
- **C2 (context): inconclusive.** It removed the false alarm, but through **one posting moving 0.05,
  and crossing the floor by 0.01**. That is barely more than the noise seen in
  B0-repeat. It is a hint, not a result. "All 20 right" means one relevant posting found
  and 19 others left out; that is not a measured accuracy. Telling Claude the filter's verdict may also
  make it defer to the filter instead of judging, which would make the two signals
  less independent. These numbers cannot tell those apart.
- **C3 (setting).** Structural, not noise. None of the heldout postings states
  sponsorship, so each gets the "unknown" tier. The inherited scorer treats "unknown"
  as a soft spot and caps such a posting at Consider. **Apply is unreachable here**,
  so "Apply only" finds nothing, whatever Claude says.
- **C4 (filter file).** Structural. The filter rejects all 163 postings, including the
  one Chethan labeled relevant, so a filter gate zeroes the scorer completely.

Also visible: sponsorship "unknown" alone contributes 0.5 × 0.35 = **0.175**, just
under the 0.20 Consider floor. So any fit ≥ 0.083 tips a posting into Consider. The
scorer's decisions on this data come down to Claude's fit crossing a very small number.

**Decision (Chethan, 2026-11-26): keep the inherited baseline, B0.** C2 is
**inconclusive**. Its only gain, removing the false alarm on 9bab7461, came from one
fit moving 0.05 and the composite crossing the 0.20 floor by 0.01. That is within the
run-to-run noise seen in B0-repeat (fits moving by up to 0.03), and with 1 relevant
heldout posting there is no way to tell a real improvement from chance. C1 changed
no prediction. C3 and C4 lose the one relevant posting for structural reasons. B0 is
also the configuration the tool server reports.

## Persistence is not training

Nothing in this work trained a model. Every Claude call ran with
`--no-session-persistence`, from an empty folder, with no tools and no memory. Each call
saw only its prompt and the posting, and it left the model's weights exactly as they
were. If the agent seems to "remember" across sessions, for example the filter
keeping its rules, the scorer giving similar answers tomorrow, or Claude Code knowing
this project's history, that comes from files being read again: `FILTER.md`, `score.py`,
the prompts, `fits.jsonl`, and Claude Code's memory notes. Change or delete a file and
the "memory" changes or disappears with it. Consistent behavior across sessions shows
that the same inputs are being re-read. It is not evidence that the system learned
anything. The only thing here that came from Chethan's labels is the measurement, and
a measurement is not training.
