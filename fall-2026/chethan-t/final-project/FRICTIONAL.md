# Frictional log — API Impact

Factual entries only. Drafted by Claude Code (entries 1–3 on 2026-12-19 and 2026-12-20, entries 4–11 on 2026-12-20), to be edited by the owner.

## 1. A test assumed the wrong TypeScript error code

- **What happened:** during Phase B part 4, `tests/r05-fix-loop.test.ts:122` ("R5.2 the retry
  prompt carries the tsc error…") failed. The test plants the edit `displayName: user.nam,`
  and expected the retry prompt to contain `TS2339`.
- **What tsc actually reports:** the fixture's TypeScript is 7.1.2. With `User.fullName`
  renamed to `name`, its only output was
  `src/lib/mappers.ts(35,23): error TS2551: Property 'nam' does not exist on type 'User'. Did you mean 'name'?`
  TS2551 is the "did you mean" form, used because `nam` is close to `name`. A typo with no
  close member (`user.zzz`, `user.nmae`) gives TS2339.
- **What was done:** Claude stopped and reported it; tests are not edited after commit. The
  owner approved a one-time exception: the assertion became `toMatch(/TS2339|TS2551/)`.
- **Commit:** `f23cd5b2` test(api-impact): accept TS2551 or TS2339 in retry prompt (test assumed wrong code)

## 2. Schema name and interface name differ (amendment A1)

- **What happened:** CONTRACT.md §2 mapped each schema to the TypeScript interface of the same
  name. In the fixture, the `Error` schema is implemented as `ApiErrorBody`, so a change to
  `Error` would have produced no scanner locations.
- **How it was found:** during part 4, from the held-out file name
  `07-rename-error-message` (visible in `git status`) and the contract. No held-out spec or
  answer key was opened.
- **What was done:** owner-approved one-time exception to the CONTRACT.md and fixtures/app
  rules. Amendment A1 adds an optional `schemaMap` to the target config, the fixture maps
  `Error` to `ApiErrorBody`, a failing test was committed first, then the implementation.
- **Commits:**
  - `5fd83852` docs(api-impact): amendment A1 schemaMap, with its failing test (a01: 3 of 5 failing)
  - `0d104b61` feat(api-impact): schemaMap in target config (amendment A1) (a01: 5 of 5 passing)

## 3. A test required line drift that amendment A2 forbids

- **What happened:** the independent review (`runs/review/review-2026-12-20T09-21-52Z.md`,
  finding H2) found that the fix loop accepted a multi-line `after`, so an edit could add lines
  the scanner never confirmed. The owner judged it genuine and asked for amendment A2: `after`
  must be one line. `tests/r05-fix-loop.test.ts:245-260` ("R5.4 line drift (dev 08)") required
  exactly that two-line edit to be applied, so A2 could not pass without changing an earlier test.
- **What was done:** Claude stopped and reported the conflict. The owner approved a one-time
  edit of that test: it now checks that the two-line `after` is blocked, no line moves,
  `types.ts` is unchanged, and a stale citation is still blocked. Drift is now impossible by
  construction, and this test proves it (finding M9).
- **Commit:** `80fae31b` test(api-impact): drift test now checks that a two-line after is blocked (H2)

## 4. The project's scope changed twice

- **What happened (owner's account):** in October the owner pitched a tool that shows which
  frontend code breaks when a backend OpenAPI spec changes (detection only). In November the
  project moved to third-party vendor API changes (OpenAI functions → tools). For the final
  project the owner returned to their own backend → frontend, and added the fix agent, the
  human gate and a draft pull request.
- **Record in this folder:** `docs/packet/brief.md`, dated 2026-12-19 (`537552be`): "Replaces
  the earlier vendor-API version of this project." The October and November versions are not
  in this folder.
- **From Claude (owner's account of the claude.ai chat, 2026-12-18 to 2026-12-20):**
  - Rejected: switching to the owner's job-search agent because of the deadline.
  - Withdrawn by Claude: Claude suggested writing the scanner in Rust, then withdrew the
    suggestion itself because of the deadline. The owner did not reject it.
  - Accepted: cutting scope; keeping a single agent; moving the gate after the fix, so the owner
    approves the exact diff; adding a refuse path; adding dry-run and replay modes.
  - Choosing the owner's own backend → frontend over vendor APIs was the owner's decision.

## 5. The first commits landed on the JS1 branch

- **What happened:** on 2026-12-19 (about 23:05Z), an earlier Claude Code session committed
  `c831dec` ("packet docs before code") and `f765ed7` ("scaffold, SYNTHETIC app, target setup")
  to `js1-chethan-g`, the branch that was checked out, not to a final-project branch. Nothing
  was pushed: `origin/js1-chethan-g` still ends at `594d296e` (2026-10-31).
- **What was done:** the owner asked for both commits to be cherry-picked onto a new branch
  `api-impact-chethan-t`, and removed from `js1-chethan-g` only if they were the top two and
  unpushed. Claude reported that `git reset --hard HEAD~2` there would discard 32 modified files
  and bring back 112 deleted files outside this folder, and proposed a worktree plus a mixed
  reset. That session ended at 23:51Z with no recorded result. The final project was started
  again in a new session from `final-project.zip` (unzipped 2026-12-20T00:24Z) and committed
  fresh as `537552be`.
- **Where it stands (owner's account):** the two commits exist only in the old local repo in
  `~/Documents` and were never pushed; `origin/js1-chethan-g` is unaffected. Whether the local
  cleanup finished is unverified, and the owner is leaving it that way.
- **From Claude:** rejected where Claude put the commits (the checked-out branch); accepted
  Claude's proposed worktree + mixed reset over `reset --hard`.

## 6. iCloud evicted .git, which forced a fresh clone in ~/code

- **What happened:** on 2026-12-20 (00:30–00:57Z) the course repo lived in `~/Documents`,
  which iCloud syncs. iCloud had moved hundreds of files inside `.git` to the cloud (Claude
  counted about 370 of 668 still missing), and git hung whenever it read one. A stale, empty
  `.git/index.lock` from before the session also blocked branch switches and commits.
- **What was done:** Claude proposed reading the evicted files in the background so they would
  download again, then deleting the stale lock only once `pgrep -l git` showed no git process.
  The owner accepted that at 00:48Z, then at 00:57Z changed course: stop the background jobs,
  clone the repo fresh into `~/code/` (outside iCloud; a one-time exception to the folder
  rule), copy this folder without `node_modules`, and create `api-impact-chethan-t` from
  `origin/main` (`4f42656b`). Every commit from `537552be` on was made in that clone. The old
  repo in `~/Documents` was left untouched, stale lock included.
- **From Claude:** accepted the background-download plan at first, then rejected it in favour of
  the fresh clone.

## 7. Claude skipped ahead while git was blocked; the "strictly in order" rule

- **What happened:** Phase A (2026-12-20T00:26Z) listed steps 0–5, with step 0 the branch and
  step 2 the first commit. While git hung (entry 6), Claude ran step 1 and then wrote the
  scaffold (step 3) and the tests (step 4) before steps 0 and 2 could finish.
- **What was done:** at 00:48Z the owner told Claude to do steps 0, 2 and 5 in that order. The
  Phase B instruction (01:07Z) added the rule "Do the parts strictly in order. If one can't
  finish, stop and tell me; don't skip ahead.", and later multi-step instructions repeated it
  (for example 09:28Z). Since then Claude has stopped instead
  of going on twice: entry 1 (r05 line 122) and entry 3 (the drift test).
- **From Claude:** kept the scaffold and tests Claude had written, committed after the step-2
  commit (`537552be`, then `1eb7b4da`); changed the working rule so that order is no longer
  Claude's call.

## 8. Held-out tied grep on found breaks

- **What happened:** the only held-out run (`01d42a71`, 2026-12-20) found 17/17 planted breaks;
  so did the grep baseline. The brief's criterion "beats a grep baseline on both found breaks
  and false flags" was therefore not met. The commit message gave both numbers but did not say
  the criterion failed.
- **What was done:** the owner predicted the tie before the review (`5c38aaa8`, 09:17:41Z). The
  reviewer raised it as H6 ("not met and not reported"); the owner judged it genuine, to be
  fixed in docs (`87d250e5`). `docs/packet/evidence.md` and the README now state it was NOT met
  (`79078402`), with and without the contaminated case 07.
- **From Claude:** accepted the reviewer's finding H6; changed Claude Code's reporting, which
  had left the failed criterion unsaid.

## 9. The independent review's 25 findings, and amendment A2

- **What happened:** a read-only `claude -p` reviewer listed 25 findings, 7 high, 11 medium and
  7 low (`5fe75f9e`, 2026-12-20).
- **What was done:** the owner judged every finding before any fix (`87d250e5`). Code fixes
  went in as amendment A2: failing tests first (`2c38cad0`, 8 of 9 failing), then the
  implementation (`0b5d2159`, 138 tests passing), with the one-time drift-test edit (`80fae31b`,
  entry 3). The dev evaluation was rerun live once after A2 (`b66f7824`) and gave the same
  numbers. Doc fixes followed in `79078402`.
- **From Claude:** accepted 21 findings as genuine (5 fixed in code: H2, H3, H5, M5, M11; 10
  fixed in docs; 6 reported as known limits), accepted M1 in part (labeling only), and rejected 3
  as false positives (L1, L4, L7).

## 10. The decision changed from Ship to Narrow

- **What happened (owner's account of the claude.ai chat):** the owner's first decision was
  Ship. Claude in chat pushed back because the evidence did not support it: one SYNTHETIC app, a
  tie with grep on recall, and limited live runs. The owner agreed and chose Narrow. The earlier
  Ship decision is not recorded in this folder. Narrow is recorded in `docs/packet/transfer-reflection.md` (`c9c2054d`, 2026-12-20): ship only for
  TypeScript frontends with hand-written types and specs that declare renames, and refuse
  everything else.
- **What was done:** Claude Code wrote the decision down with three changes: "one live run per
  split" became "held-out once, dev twice with identical answers" (dev did run twice); a line
  was added to `evidence.md` so the scanner reason had evidence to cite; and a note says that
  turning away other frontends is a scope rule, not a check in the code.
- **From Claude:** accepted the chat's pushback on Ship; accepted all three of Claude Code's
  changes when writing up Narrow.

## 11. The premortem's recovery: SEEDED refusals accepted, no rerun

- **What happened:** the premortem's "reviewed recovery" asks the owner to read the
  blocked-edit log, confirm that no file changed and no pull request was opened, then rerun or
  accept the refusal. On 2026-12-20 (10:07Z) the owner reviewed `runs/SEEDED-controlled-*/`:
  every edit was blocked, no file changed, and the diff was empty. The owner accepted the
  refusals and did not rerun.
- **Record:** `docs/packet/evidence.md` §4.
- **From Claude:** accepted Claude Code's SEEDED replays and runs (`653e66ef`) as the controlled
  failure, and accepted the refusals they produced.
