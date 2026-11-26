# Shortlist

## Executive summary

**No posting passed the filter, so the shortlist is empty.** Of 163 postings
collected on 26 November 2026, 0 were kept.

This page still shows how a shortlist entry would be justified. It uses the three
rejected postings that came closest to passing. Each justification is split into
single claims, such as "this job is in the US" or "this employer sponsors visas".
Each claim is labeled against the posting's own words: *supported* (the posting says
it), *contradicted* (the posting says the opposite), or *insufficient* (the posting
does not say). Every supported or contradicted label quotes the sentence it rests on.

What it shows: a posting can match the filter's words without supporting the claim
the words seem to make. "REST" matched a sales job because of a "week of rest". The
rule "say *I cannot tell* when the posting is silent" is also only as good as the
phrase list behind it. In an earlier version of the filter, a posting that refused
sponsorship got "I cannot tell" instead of "contradicted".

**Labels: drafted by Claude, reviewed by Chethan, Nov 26 2026.** Chethan reviewed all
21 claim labels and accepted them.

## Record

- Filter: FILTER.md v1.3; results in `results.json` (0 kept, 163 rejected, 0 cannot tell)
- The 3 rejects were picked under FILTER.md v1.3, and the "week of rest" case below is what v1.3 did. v1.4 no longer matches "rest" (see `audit/RULE_CHANGES.md`).
- How the 3 were chosen: fewest failed checks, then more distinct topic words (each word counted once, the W3-correct count), then board and id. No hand-picking.
- Persona: Arjun Mehta (fictional), about 3 years of frontend-focused software engineering (Angular, TypeScript); needs visa sponsorship and an E-Verify employer.
- Label sources: rows marked **[rule]** come from `filter.label_claim` (FILTER.md section 2 phrase lists, deterministic). Rows marked **[judgment]** are Claude's reading of the posting: model judgments, not records.
- Quotes are copied from the posting text after HTML removal, as `filter.py` sees it.

## The abstention rule (FILTER.md section 2)

> The agent says **"I cannot tell"** when a claim is insufficient. Example: a posting
> silent on sponsorship passes check 5, but the claim "sponsors visas" is insufficient.

And: *"A keyword match alone is not support."*

## The 3 closest rejects

### 1. Senior AI Engineer: HubSpot, posting 8208410

Location: Remote - USA. Filter: **rejected**, failing check 1 (the title has none of
the listed role phrases) and check 3 ("Senior" title; smallest stated years: 5).

Justification: *"A US software engineering role using a stack Arjun knows."*

| # | Claim | Label | Evidence | Source |
|---|---|---|---|---|
| 1a | The job is software engineering. | **supported** | "Develop and maintain backend services and RESTful APIs using Java, Node.js, or Python." | [judgment] |
| 1b | It is open to someone with about 3 years of experience. | **contradicted** | "5+ years of professional software development experience or equivalent hands-on experience." The "or equivalent" hedge is noted; whether it opens the door is a judgment. | [judgment] |
| 1c | The job is in the US. | **supported** | "Location: United States" | [judgment] |
| 1d | The employer sponsors visas. | **insufficient**: "I cannot tell" | The posting does not mention sponsorship. | [rule] |
| 1e | The employer uses E-Verify. | **insufficient**: "I cannot tell" | The posting does not mention E-Verify. | [judgment] |
| 1f | The work uses a language on Arjun's list. | **supported** | "Develop and maintain backend services and RESTful APIs using Java, Node.js, or Python." | [judgment] |
| 1g | The work is frontend. | **insufficient**: "I cannot tell" | The posting describes backend work and does not mention frontend. Backend work is not a statement that there is no frontend. | [judgment] |

Note: claim 1a is supported even though the filter's check 1 failed. The title rule
and the posting's content disagree. Chethan labeled this posting *relevant*.

### 2. Data Science Co-Op: Analytic Partners, posting 006928a3

Location: Miami, Florida, United States. Filter: **rejected**, failing check 1 (role)
and check 5 ("not eligible for visa sponsorship").

Justification: *"A US role at an E-Verify employer that uses Python."*

| # | Claim | Label | Evidence | Source |
|---|---|---|---|---|
| 2a | The job is software engineering. | **contradicted** | "Position: Data Science Co-Op FY27 (6 or 8 month Co-Op Program)". Reading a data-science co-op as *not* a software engineering role is a judgment. | [judgment] |
| 2b | It is open to someone with about 3 years of experience. | **insufficient**: "I cannot tell" | "Undergraduate and graduate students graduating between 2027 – 2028". The posting limits by graduation date, not years. The persona does not state a graduation date. | [judgment] |
| 2c | The job is in the US. | **supported** | Location field: "Miami, Florida, United States" | [judgment] |
| 2d | The employer sponsors visas. | **contradicted** | "This position is not eligible for visa sponsorship" | [rule] |
| 2e | The employer uses E-Verify for this job. | **insufficient**: "I cannot tell" | "Additionally, Analytic Partners participates in the E-Verify program in certain locations, as required by law." This supports *the employer uses E-Verify somewhere*, not *for this job*: the posting does not say Miami is one of the "certain locations". | [judgment] |
| 2f | The work uses a language on Arjun's list. | **supported** | "Proficient in Python and SQL." | [judgment] |
| 2g | The work is frontend. | **insufficient**: "I cannot tell" | The posting does not mention frontend. | [judgment] |

Chethan's audit note on this posting: *"Skills match but its data role"*. That is claim 2f
supported and claim 2a contradicted.

### 3. Account Executive, Small Business - Central & East Europe: HubSpot, posting 5986171

Location: Remote - Ireland. Filter: **rejected**, failing check 1 (role) and check 4
(location). It passed check 6 (topic) on one word: "REST".

Justification: *"A HubSpot software job whose work involves REST."*

| # | Claim | Label | Evidence | Source |
|---|---|---|---|---|
| 3a | The job is software engineering. | **contradicted** | "As an Account Executive at HubSpot, you use selling strategies to find new business and help them grow using HubSpot software." | [judgment] |
| 3b | It is open to someone with about 3 years of experience. | **insufficient**: "I cannot tell" | "1+ years of Closing Sales experience". The stated years are sales experience, which says nothing about a software engineer's 3 years. | [judgment] |
| 3c | The job is in the US. | **contradicted** | "We are actively hiring for a Small Business Account Executive; candidates have the choice to be office, flex or remotely located in Republic of Ireland or Germany only!!" | [judgment] |
| 3d | The employer sponsors visas. | **insufficient**: "I cannot tell" | The posting does not mention sponsorship. | [rule] |
| 3e | The work involves REST APIs. | **insufficient**: "I cannot tell" | The only match is "An additional "week of rest" at the beginning of August for all EMEA employees". See the next section. | [judgment] |

## Relevance is not entailment

Posting 5986171 is **relevant** to check 6 under FILTER.md's own rule. "REST" is on
the topic list, matching is case-insensitive and whole-word, and "rest" appears as a
whole word, so check 6 passes. But the sentence it matched,

> An additional "week of rest" at the beginning of August for all EMEA employees

does not **entail** claim 3e, "the work involves REST APIs". It is about holidays. The
word matches; the claim does not follow. That is why FILTER.md says *"A keyword match
alone is not support"*, and why 3e is labeled insufficient, not supported. The same
pattern caused 13 of the 14 "REST" matches in the whole collection (see
[AUDIT.md](../audit/AUDIT.md#false-friends)).

The reverse also happens. On posting 8208410, check 1 failed on the title, yet the
posting supports claim 1a ("the job is software engineering"). Words in the right
field are neither necessary nor sufficient for the claim.

## Counterexample: where the abstention rule breaks

The abstention rule works when "insufficient" really means the posting is silent. It
cannot tell **silence** apart from **a refusal phrased in words the phrase list does not
know**.

Posting 006928a3 says "This position is not eligible for visa sponsorship". Under
FILTER.md **v1.2**, check 5's sponsorship phrases were "unable to sponsor", "will not
sponsor", "not able to sponsor", "no sponsorship", "without sponsorship". None of them
matches that sentence. So the rule produced:

| Filter version | Label for "sponsors visas" on 006928a3 | Correct? |
|---|---|---|
| v1.2 | insufficient: **"I cannot tell"** | No. The posting contradicts the claim. |
| v1.3 | **contradicted**, quoting "This position is not eligible for visa sponsorship" | Yes |

(Computed by running `filter.label_claim` with each version's sponsorship phrases.)

An "I cannot tell" from v1.2 looked exactly as honest as a true abstention, and Arjun
would have spent time on a posting that had already said no. Adding the phrase in
v1.3 fixed this one wording. The limit remains for any refusal worded in a new way
("we do not offer visa support", "this role cannot support H-1B transfers"). The abstention is honest about what the phrase list found, not
about what the posting says.

A second, narrower limit: the rule reads **the posting text only**. "I cannot tell" on
8208410 means the HubSpot posting is silent. It does not mean HubSpot's sponsorship
record is unknown, because records such as DOL H-1B filings exist outside the posting.
This page does not check them.
