# API Impact demo (VHS, charmbracelet/vhs). Narration is typed on screen as the owner, Chethan.
#
# Run it from the folder where the video should go (VHS does not expand ~ in Output):
#   cd ~/Desktop && API_IMPACT_DIR=<path to final-project> vhs <path to final-project>/demo/demo.tape
# Writes api-impact-demo.mp4 in that folder. MP4s are never committed (.gitignore, data-boundary.md).
#
# Step 3 replays Claude's saved answers from the live dev eval (no model call) with --dry-run
# (no GitHub call). Its run folder goes to a fresh mktemp folder, not runs/, so the demo's
# approval.json (written in dry-run) is never committed.

Output api-impact-demo.mp4

Set Shell bash
Set FontSize 24
Set Width 1920
Set Height 1080
Set Padding 30
Set LineHeight 1.2
Set TypingSpeed 22ms
Set WaitTimeout 3m
Set WaitPattern /^\$\s*$/

Hide
Type `export BASH_SILENCE_DEPRECATION_WARNING=1 GH_NO_UPDATE_NOTIFIER=1 PS1='$ ' && cd "$API_IMPACT_DIR" && export DEMO_RUNS="$(mktemp -d)" && clear`
Enter
Sleep 1s
Show

# 1. Intro
Type "# Hi, I'm Chethan. This is API Impact, my INFO 7375 final project."
Enter
Type "# When a backend changes its OpenAPI spec, it finds the frontend lines that break, has Claude"
Enter
Type "# propose one-line fixes, checks every fix in code, and stops at a gate where I approve the diff."
Enter
Sleep 3s

# 2. The spec change
Type "# The spec change: the backend renamed email and fullName; the frontend still uses the old names."
Enter
Type `grep -n -B1 -A2 "x-renamed-from" eval/dev/08-rename-fullname-and-email.yaml`
Enter
Wait
Sleep 4s
Type "clear"
Enter

# 3. Replay + dry-run of dev case 08
Type "# Now dev case 08 in replay mode with --dry-run. Replay feeds back Claude's real saved answers"
Enter
Type "# from the live dev eval run: no model call now, and dry-run makes no GitHub call."
Enter
Type "# Watch for: the spec diff (2 renames), then the scanner: 4 lines. UserSummary.email is a"
Enter
Type "# different type, so the scanner skips it. Then the loop: apply each fix, run tsc after each"
Enter
Type "# edit, then tsc and bun test at the end. Code, not the model, decides 'ready'."
Enter
Type "# At the gate I check the diff and its SHA-256, then type approve. Nothing is published."
Enter
Sleep 2s
Type `bun run api-impact run --repo fixtures/app --old-spec fixtures/app/openapi.yaml \`
Enter
Type `  --new-spec eval/dev/08-rename-fullname-and-email.yaml \`
Enter
Type `  --replay runs/eval-dev-2026-12-20T01-29-25-788Z/08-rename-fullname-and-email \`
Enter
Type `  --dry-run --runs-dir "$DEMO_RUNS"`
Enter
Wait+Screen /Decision for run/
Sleep 10s
Type "approve"
Sleep 1s
Enter
Wait+Screen /run folder:/
Sleep 5s
Type "clear"
Enter
Type "# Recap from that run's log, written by code at each step:"
Enter
Type `grep -E "spec diff|\[fix\]|scanner:|tsc after|final checks|stop condition|gate:|publish:" "$DEMO_RUNS"/*/log.txt | cut -c26-`
Enter
Wait
Sleep 7s
Type "# The line the scanner skipped: UserSummary.email (line 7) is not the User type."
Enter
Type `grep -n "email" fixtures/app/src/lib/mappers.ts`
Enter
Wait
Sleep 4s
Type "clear"
Enter

# 4. The real draft PR
Type "# An earlier approved live run opened this real draft PR in my sandbox repo, with the same diff."
Enter
Type "gh pr view 1 --repo chethangowda-git/api-impact-sandbox"
Enter
Wait
Type "# Same diff SHA-256 as the dry-run above: 939a22ef...4573."
Enter
Sleep 6s
Type "clear"
Enter

# 5. Controlled failure (SEEDED)
Type "# A controlled failure: SEEDED answers that cite line 73 of a 72-line file. A fake citation is blocked."
Enter
Type `grep -E "BLOCKED|stop condition" runs/SEEDED-controlled-line-past-end/log.txt | cut -c26-`
Enter
Wait
Sleep 5s
Type "# No file changed, so the diff is empty:"
Enter
Type `grep -A1 "^Diff" runs/SEEDED-controlled-line-past-end/console.txt`
Enter
Wait
Type "# And approve isn't offered on a blocked run: only refuse or defer (this saved run used --auto-defer)."
Enter
Type "sed -n 61,63p src/gate.ts"
Enter
Wait
Sleep 5s
Type "clear"
Enter

# 6. Where the agentic parts live
Type "# Where the agentic parts live, from the README (cut to fit the screen; full table in README.md):"
Enter
Type `awk -F'|' '/^\| Part/,/^\| Gate/ { if ($0 !~ /^\|---/) printf "%-30s%s\n", $2, substr($3,1,86) }' README.md`
Enter
Wait
Sleep 10s
Type "clear"
Enter

# 7. Held-out results
Type "# Held-out, run once: 17/17 breaks found and 0 false flags, against grep's 26."
Enter
Type "# On finding breaks it only tied grep: grep also found 17/17."
Enter
Type `grep -n -E '^\| (\*\*)?held-out' docs/packet/evidence.md`
Enter
Wait
Sleep 6s

# 8. Decision
Type "# My decision: Narrow: declared renames in TS frontends only. One SYNTHETIC app, and it only tied grep on breaks."
Enter
Sleep 5s
