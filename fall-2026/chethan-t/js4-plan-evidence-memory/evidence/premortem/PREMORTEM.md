# Premortem: the lost update, predicted then triggered

## Executive summary

Before the agent was built, the plan predicted one way its shared memory would fail. Two watchers both read the memory at the same version, and the second one to save silently erases what the first one saved. This document shows the prediction, shows the failure is real when there is no protection, and shows what happened when it was triggered on purpose during the real Day 1 run.

What happened: the second save was **rejected** because the memory had changed underneath it. The second watcher then reloaded the newer version and merged its own postings in, once. Nothing was lost. The final memory holds all 163 postings, and every version is kept.

## The prediction (written before any run)

PLAN.md v1, section 9, committed in `d90eb17` at 2026-11-27T06:13:40Z, before any code existed. The Day 1 run started at 07:58:58Z.

> Prediction: lost update. Both watchers read version N; the second write would silently overwrite the first. The version rule must reject it. I will trigger this on purpose.

## The failure is real without the rule

- `tests/test_memory.py::test_prediction_holds_without_the_version_rule`: with a plain "last writer wins" save, watcher A's postings are gone after watcher B saves.
- Mutation check, in a scratch copy (not committed): with the version comparison in `agent/memory.py` removed, 4 tests fail, including the offline end-to-end run. A second guard also showed up. Kept versions are opened with `"x"` (create only), so a second write of `v0001.json` raises `FileExistsError` instead of overwriting.

## How it was triggered

`python3 -m agent.run --label "Day 1 (Nov 27, 2026)" --premortem-trigger`

- Both watchers start from the version read at step 1 (version 0).
- Each re-reads the version right before saving (PLAN.md v1.1). Both see 0.
- A barrier then holds them until both have re-read. Watcher A saves first. Watcher B waits for A, then saves the document it built from version 0.

## What the design did

From `state/writes.log`, real run `20261127T075858Z`:

| At (UTC) | Writer | Attempt | Built from | On disk | Result | Version after |
|---|---|---|---:|---:|---|---:|
| 07:58:58 | run | create | — | — | accepted | 0 |
| 07:59:46 | watcher A | save | 0 | 0 | accepted | 1 |
| 07:59:46 | watcher B | save | 0 | **1** | **rejected** | 1 |
| 07:59:46 | watcher B | save (merge after stale write) | 1 | 1 | accepted | 2 |

Kept versions, `state/versions/`:

| Version | Saved by | HubSpot | Analytic Partners |
|---|---|---:|---:|
| v0000 | run (first run creates it) | 0 | 0 |
| v0001 | watcher A | 141 | 0 |
| v0002 | watcher B, after reload and merge | 141 | 22 |

Watcher A's 141 postings survived watcher B's save. That is the update the prediction said would be lost.

## Not shown

- A **second** conflict after the merge is refused, not merged again. That is shown only in the test `test_second_conflict_after_merge_is_refused`, not on a real run.
- The two watchers are threads in one process. The lock (`flock`) also works across processes, but no cross-process race was run.
- The merge is safe here because the watchers own different boards. Two watchers on the **same** board would need a field-level merge rule. Review items #4 and #22 were rejected for this plan for that reason.
