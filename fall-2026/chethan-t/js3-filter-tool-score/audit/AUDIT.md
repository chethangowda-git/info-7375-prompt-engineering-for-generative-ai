# Reject audit

## Executive summary

This is the check on the job filter's rejections. Chethan read 31 postings the
filter had thrown out and marked each one agree or disagree. He agreed with all 31.
Read this page to see how far that result can be trusted, and where the filter
matches words for the wrong reason.

Zero disagreements in 31 does not mean the filter never wrongly rejects. With a
sample this size, the honest statement is that the true rate of wrong rejections
is probably below about 1 in 10. A second sample found one miss. In Chethan's
separate relevance labels, 1 of 40 rejected postings was judged relevant to the
persona, and it was not in the audit sample. The filter also has
three "false friends", words that match for the wrong reason: "REST" matching the
everyday word "rest", "Python" matching data-science and analytics roles, and
"engineer" matching sales-engineer titles if it were ever allowed alone.

No posting was kept by the filter (0 of 163), so there was no kept sample to audit.

## Record

- Filter: FILTER.md v1.3. Results: `results.json` (2026-11-26 collection, 163 postings: 0 kept, 163 rejected, 0 cannot tell)
- Audit sheet: `audit/audit_sheet.csv`, 31 rows. Hand verdicts by Chethan, commit `2461157`.
- Sample: seed 7375, recorded in `audit/sampling.json`. 30 random rejects, plus 1 closest call (`006928a3`, drawn under v1.2; see [RULE_CHANGES.md](RULE_CHANGES.md)), plus 0 kept.
- Numbers below are computed by script from the sheets and `results.json`. Claude wrote this page and Chethan reviews it.

## Error count and rate

| Sample | Rows | Chethan disagrees | Observed rate | 95% upper bound (rule of three, 3/n) | Wilson 95% interval |
|---|---|---|---|---|---|
| All audit rows | 31 | **0** | 0% | 9.7% | 0% – 11.0% |
| Random rejects only (the rate's proper base) | 30 | **0** | 0% | 10.0% | 0% – 11.3% |

The random-rejects row is the one to quote. The 31st row was chosen *because* it was
a close call, so it is not a random draw and should not feed a rate. With 0 errors
the rule of three applies: the 95% upper bound is about 3/n.

### What 30 rows can and cannot show

Thirty agreements show that the filter is not *badly* wrong on its rejects. If it
wrongly rejected one posting in five, a clean sample of 30 would be very unlikely.
They cannot show that the filter is right. A wrong-rejection rate anywhere from 0%
to about 10% is consistent with what was seen: up to roughly 16 of the 163 rejects.
The sample says nothing about rare failure types. The filter's real risks are
false friends and phrase-list gaps, and each one touches only a few postings, so a
random 30 will usually miss them. Two of the three false friends below did appear
in audited rows but did not change the verdict, because other checks had already
failed. And 30 rejects say nothing about the kept side: with 0 kept, there was no
kept sample at all, so how often the filter wrongly *keeps* a posting is untested.

### A second sample finds one miss

Chethan's relevance labels (`labels/label_sheet.csv`, 40 postings, all rejected by
the filter) mark **1 as relevant**. That is 2.5%, with a Wilson 95% interval of 0.4% – 12.9%.

| Posting | Title | Location | Filter: failed checks |
|---|---|---|---|
| 8208410 | Senior AI Engineer | Remote - USA | 1 role (no listed role phrase in the title); 3 experience (smallest stated years: 5) |

This posting is not in the audit sample. The two samples do not contradict each
other: 0 of 31 and 1 of 40 are both consistent with a wrong-rejection rate of a few
percent. But the label sheet does contain a reject that Chethan judges worth Arjun's
time, which the audit sample happened to miss. The two sheets may also have been
answering different questions. "Did the filter apply its rules correctly?" and "is
this posting worth Arjun's time?" are not the same thing. Which question each sheet
answered is Chethan's to say.

**Correction (2026-11-26, commit `5db26d4`).** Chethan first labeled 8112940
(Principal Software Engineer, Flex - Dublin, Ireland) *relevant*, then changed it to
*not_relevant*: "It's Dublin and Principal level, so it fails Arjun's US-only and
seniority rules, and my label was wrong." The figures above use the corrected label.
Before the correction they read 2 of 40 (5.0%, 1.4% – 16.5%).

## False friends

A false friend is a rule word that matches for the wrong reason.

**1. "REST" matches the everyday word "rest".** It is case-insensitive and whole-word,
as FILTER.md specifies. Check 6 matched "REST" in 14 postings. In 13 of them it is
not about REST APIs:

- "rest assured that we keep all applications on file": 5988680, 7137634
- "week of rest" for EMEA employees: 5986173, 5986171, 5986419, 5986418, 5986358, 5986360, 5986399, 5986990, 5986989, 5986981, 5986980

Only 8208410 means REST APIs ("Strong experience building and consuming REST APIs…").
Audited rows with this false friend are 5986358 and 5986981. Chethan agreed with both
rejections: both fail checks 1 (role) and 4 (location), so the false match did not
change a verdict. The risk is a posting that passes checks 1–5 and reaches check 6 only
because of "week of rest".

*Decision (Chethan, 2026-11-26): fixed in FILTER.md v1.4. "REST" is replaced by "REST
API", "REST APIs", and case-sensitive "RESTful". All 13 "rest" postings now fail check 6.
8208410 still passes it.* See [RULE_CHANGES.md](RULE_CHANGES.md).

**2. "Python" matches data-science and analytics roles.** Python is a real stack word
for the persona, but matching it does not mean the job is frontend or full-stack
work:

- 006928a3, Data Science Co-Op: "Proficient in Python and SQL." Chethan's note: *"Skills match but its data role"*.
- 8128853, Manager, Analytics Engineering, and 7988079, Staff Analytics Engineer: "Experience with Python is a plus, but not required."

Check 1 rejects all three on the title, so check 6's match did no harm here.

*Decision (Chethan, 2026-11-26): kept as a **known false friend**, cutting it is
rejected. Arjun uses Python (FastAPI), and check 1 already blocks the data roles.*
See [RULE_CHANGES.md](RULE_CHANGES.md#rejected-cutting-python-from-the-topic-words-kept-as-a-known-false-friend).

**3. "Engineer" alone would match sales-engineer roles.** It was proposed and rejected
before any change was made. If "engineer" were a role word, 10 HubSpot Solutions and
PreSales Engineer sales roles would pass check 1: 8223099, 6887348, 7666937, 8222830,
7873690, 8401399, 7953436, 8223123, 8066767, 7741758. Two of them are in the audit
sample (6887348, 7741758), and Chethan agreed with both rejections. See
[RULE_CHANGES.md](RULE_CHANGES.md#rejected-engineer-alone-as-a-role-word).

**4. "able to sponsor" matches inside "not able to sponsor".** This was in the
"sponsors visas" support phrases and was cut in FILTER.md v1.2. **No posting in this
sample contains it.** The false match is shown by construction in
`tests/test_filter.py::test_support_first_with_able_to_sponsor_version_is_caught`,
not by a real posting.

Chethan's other note, on 7973939 (Sales Manager, Mid Market: *"Marketing or sale
role"*), is not a false friend. The filter matched "Manager" for check 2 and
rejected the title on check 1, which is correct.

## Rules added, cut, or rejected after measuring

All are in [RULE_CHANGES.md](RULE_CHANGES.md), with evidence:

| Rule | Status | Version |
|---|---|---|
| "able to sponsor" as support for "sponsors visas" | CUT | v1.2 |
| Lever `additionalPlain` in the description | ADDED | v1.2 |
| "engineer" alone as a role word | REJECTED | — |
| "not eligible for (visa) sponsorship" in check 5 | ADDED | v1.3 |
| Cut "Python" from the topic words | REJECTED (kept as a known false friend) | — |
| "REST" → "REST API", "REST APIs", "RESTful" (case-sensitive) | CHANGED | v1.4 |

This audit proposes no further rule change. Chethan decided to keep "Python" and to
narrow "REST" (v1.4). The audit verdicts above were made under v1.3, and the v1.4
change altered no verdict.
