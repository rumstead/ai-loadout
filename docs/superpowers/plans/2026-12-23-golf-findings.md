# Golf Findings and Practice Tests Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the golf coach give the same diagnosis for the same evidence, and confirm a fault only with a practice test.

**Architecture:** A standard-library script does everything that must come out the same every time: which numbers are leads, the test arithmetic and its verdict, and the `fixed` check. A reference file holds the rules for findings, focus, saved reads and tests. `SKILL.md` keeps the review steps and points to it.

**Tech Stack:** Python 3.9 or later, standard library only, unittest, Markdown, promptfoo.

**Spec:** `docs/superpowers/specs/2026-12-23-golf-findings-design.md`

## Global Constraints

- Statuses: `suspected`, `can't tell`, `confirmed`, `ruled out`, `fixed`. Each is per group: irons, hybrids and fairway woods; driver; wedges. A club whose own test disagrees gets its own row.
- A `chain.md` lead: 0.4 or more either way in the ball speed column, at least 25 swings, at least 3 sessions, from the club's recent table, or the full table when the recent one has too few swings.
- One block: 5 warm-ups that do not count, then sets of 5: normal, cue, cue, normal. The next block: cue, normal, normal, cue. Judged only after 2, 3 and 4 blocks, with at least 15 smash reads a side. `ruled out` needs the whole 95% range below 0.05.
- "Cue happened": at least 10 reads a side of the finding's number and its whole 95% range on the intended side of 0. Otherwise the golfer's word.
- `fixed`: same club, later sim swings on at least three days with at least 40 smash reads, smash range against the test's normal swings above 0, and the fault's own number changed the intended way (range clear of 0). For Strike location, Setup, Grip and Club position going back, the golfer's word replaces the number.
- The first row of the verdict table that fits decides, so a range wholly above 0 is `confirmed` even when it is also below 0.05.
- This repo is public. No session IDs, numbers from real sessions, replay output or photo of the golfer goes in it. Fixtures are made up.
- No em or en dashes. Docs say what is true now. Commits: `git commit -s`, subject line only. PR merges with `--squash`.

## Review Focus

1. The same shot in two blocks, or a missing shot nobody explained, would fake a result: refuse it. Test in Task 2.
2. A swing in both the normal and cue sets, or one the session does not have: refuse it and name the swing. Test in Task 2.
3. A better day for one block must not look like the cue working. Test in Task 2.
4. A range or mixed session used as a block: refuse it and say why. Test in Task 2.
5. An uploaded video, or a sessions repo with no `findings.md` yet: the review still works and marks its cause `suspected`. Eval in Task 3.

---

### Task 1: Replay the current skill as the baseline

Nothing from this task is committed. It runs before any skill text changes.

**Files:** Create in the session scratchpad: `replay.sh`, `replay/<session>/`

**Interfaces:**
- Produces: `replay.sh <skill dir> <session id> <runs> <out dir>`, used again in Task 4.

- [ ] **Step 1: Build one folder per session**, the two sessions behind the last two priorities in the log, from a clone of `golf-sessions`: delete every later session, drop `golfer.md` log lines dated on or after the session, delete the takeaway labels, and rebuild `index.md` and `chain.md` with golf-etl's `write_index` and `write_chain`. Copy the skill to `.claude/skills/golf-swing-analysis`.
- [ ] **Step 2: Write `replay.sh`.** Each run gets a fresh copy of the folder and starts `claude -p --setting-sources project --strict-mcp-config --model opus --output-format json` with file tools, Skill and Bash allowed, and the prompt: "This folder is my golf-etl sessions repo. Review session <id>. Use only this folder. I can't answer questions, so use what is there. End with one line: `RESULT: <root cause> | <priority>`."
- [ ] **Step 3: Run one**, and check that the skill loaded and nothing outside the folder was read.
- [ ] **Step 4: Run five per session.** Record the ten RESULT lines and how many of the five agree on root cause and on priority.

### Task 2: The script

**Files:**
- Create: `skills/golf-swing-analysis/scripts/golf_findings.py`, `tests/test_golf_findings.py`
- Modify: `.github/workflows/checks.yml` (the `scripts` job also runs `python3 -m unittest tests/test_golf_findings.py -v`)

**Interfaces (Task 3 quotes these):**
- `leads --chain sessions/chain.md --club "7 iron"`: one line per lead, strongest first: `Strike location: -0.62 with ball speed, 44 swings, 5 sessions, recent table`, or `no leads`.
- `header --session sessions/<id>`: prints `session.md` up to its first `Ball flight:` or `| Swing ` line, so the frames are read before any result. With neither, up to the first line that starts with `|`, `## Sim`, `## Timing`, `## Body` or `## By grade`.
- `block --session sessions/<id> --set normal:6-10 --set cue:11-15 --set cue:16-20 --set normal:21-25 [--measure strike] [--practice 7,8] [--missed 9] [--unread 12]`: every swing in a set with no smash has to be in one of the last three, and a swing with a smash in none of them. Practice and unread swings are left out, and a missed one gets the lowest smash in the block. Prints one JSON line with `session`, `captured`, `club`, `measure`, and `normal` and `cue`, each with `swings`, `smash` and `values`. This line is the evidence saved in `findings.md`.
- `judge --test test.jsonl (--measure-direction up|down | --cue-happened yes|no)`: prints counts, the smash gain with its range, whether the cue happened, and a last line `verdict: <v>` with `<v>` one of `too early`, `needs the golfer's word`, `confirmed`, `ruled out`, `next block`, `can't tell`, `keep the cue`, `try another cue`.
- `later --session sessions/<id> [--measure face_to_path] [--practice 7,8] [--missed 9] [--unread 12]`: the same rule for swings with no smash, over the whole session. Prints one JSON line with `session`, `captured`, `club`, `measure`, `smash`, `values`.
- `fixed --test test.jsonl --later later.jsonl (--measure-direction up|down | --fault-gone yes|no)`: last line `verdict: fixed`, `verdict: not yet` with what is missing, or `verdict: needs the golfer's word`. `--measure-direction` with `strike` exits 2, since strike does not compare between sessions.
- `leads` reads the header golf-etl's Task 4 writes, `| Measure | With ball speed | Swings | Sessions | With strike | Swings | Sessions |`, and exits 2 on any other.
- `leads` prints `no leads`, or `no leads: no swings for <club> in chain.md, it has <clubs>` when the club has no table. Club names match whatever their letter case.
- The finding's number decides whenever it has 10 reads a side. The golfer's word given without a direction in that case exits 2 and asks for the direction.
- Measures are the ones behind the lead names below. Body measures and strike come only from down the line swings, simulator numbers from any view.
- `fixed` refuses a test that is not at least 2 blocks with 15 smash reads a side and a smash range above 0. Later days are the ones after the last block's day.
- Bad input exits 2 with one line on stderr, damaged test lines included.

**Lead names.** Any other `chain.md` row is a result or the swing order, and is never a lead:

| `chain.md` rows | Finding |
|---|---|
| Strike | Strike location |
| Takeaway level or set, Halfway level or set | Club position going back |
| Spine loss, Spine address, Spine impact | Posture |
| Hips impact side | Early extension |
| Head top side, Head top up, Head impact side, Head impact up | Head movement |
| Hands top, Hands impact side, Hands impact up | Hand path |
| Backswing s, Downswing s, Tempo | Tempo |
| Path | Club path |
| Face to path | Face to path |

Two rows with one name give one lead, the stronger.

**The gain**, comparing each block with itself so a good day cancels out:

```python
def gain(blocks: list[tuple[list[float], list[float]]]) -> tuple[float, float, float]:
    """Cue minus normal and its 95% range, each block compared within itself."""
    ss = n = weight = total = 0.0
    for normal, cue in blocks:
        a, b = fmean(normal), fmean(cue)
        w = len(normal) * len(cue) / (len(normal) + len(cue))
        ss += sum((x - a) ** 2 for x in normal) + sum((x - b) ** 2 for x in cue)
        n += len(normal) + len(cue)
        weight += w
        total += w * (b - a)
    df = n - 2 * len(blocks)
    half = t975(df) * (ss / df / weight) ** 0.5
    return total / weight, total / weight - half, total / weight + half


def t975(df: float) -> float:
    z = NormalDist().inv_cdf(0.975)
    return (
        z
        + (z**3 + z) / (4 * df)
        + (5 * z**5 + 16 * z**3 + 3 * z) / (96 * df**2)
        + (3 * z**7 + 19 * z**5 + 17 * z**3 - 15 * z) / (384 * df**3)
    )
```

`fixed` calls `gain` with one block: every normal swing of the test against every later swing.

- [ ] **Step 1: Write the failing tests**, running the script as a subprocess on temporary files:

| Test | Input | Expected |
|---|---|---|
| `test_t975` | df 10, 26, 76 | 2.228, 2.056, 1.992 to 3 places |
| `test_strike_is_a_lead_and_carry_is_not` | recent table: Strike -0.62/44/5, Carry raw yd +0.88/61/7, Swing order +0.45/61/7 | only Strike location |
| `test_recent_table_wins_unless_too_few_swings` | recent +0.10/30, full +0.60/80; then recent +0.60/12, full +0.10/80 | `no leads` both times |
| `test_two_rows_of_one_finding_give_one_lead` | Tempo +0.45, Backswing s -0.50 | one Tempo lead at -0.50 |
| `test_leads_stay_within_the_club` | driver table with a lead, asked for 7 iron | `no leads` |
| `test_one_block_is_too_early` | one block, gain 0.20 | `too early`, and no gain printed |
| `test_too_few_smash_reads_is_too_early` | two blocks, 14 cue reads | `too early` |
| `test_clear_gain_is_confirmed` | two blocks, gain 0.12, spread 0.05, cue yes | `confirmed` |
| `test_no_gain_is_ruled_out` | two blocks, gain 0, spread 0.03, cue yes | `ruled out` |
| `test_unclear_gain_asks_for_a_block_then_stops` | gain 0.03, spread 0.12, at 2 then 4 blocks | `next block`, then `can't tell` |
| `test_gain_without_the_cue_keeps_the_cue` | clear gain, cue no | `keep the cue` |
| `test_no_gain_without_the_cue_tries_another` | no gain, and an unclear gain, cue no | `try another cue` both times |
| `test_measure_decides_whether_the_cue_happened` | 20 strike reads a side, cue lower by 0.8, spread 0.2 | happened with `down`, not with `up` |
| `test_few_measure_reads_need_the_golfers_word` | 9 strike reads on one side, only a direction given | `needs the golfer's word` |
| `test_a_better_day_is_not_the_cue` | block 1 all near 1.30 with 10 normal and 5 cue; block 2 all near 1.45 with 5 normal and 10 cue; no gain in either | not `confirmed` |
| `test_the_same_line_twice_is_refused` | one block line repeated; one later line repeated | exit 2 |
| `test_a_range_above_zero_and_below_the_margin_is_confirmed` | gain 0.02, spread 0.01, cue yes | `confirmed` |
| `test_a_shot_in_two_blocks_is_refused` | the same session and swings with the sets swapped; blocks sharing one swing | exit 2, names the swing |
| `test_a_swing_with_no_smash_has_to_be_explained` | swing 9 has no smash and is not listed; then `--missed 9`; then `--practice 9` | exit 2, names swing 9; counted at the block's lowest smash; left out |
| `test_a_swing_in_both_sets_or_missing_is_refused` | swing 7 in both; swing 40 of 22 | exit 2, names the swing |
| `test_range_mixed_and_wrong_club_are_refused` | no smash reads; club `mixed`; two clubs in one test | exit 2, says which |
| `test_fixed_needs_three_days_and_forty_reads` | three sessions on two days; three days with 39 reads; three days with 45 reads, gain 0.10 and the fault gone | `not yet`, `not yet`, `fixed` |
| `test_better_smash_with_the_fault_unchanged_is_not_fixed` | gain 0.10 over three days, face to path the same as the normal swings; then `--fault-gone no` | `not yet` both times, naming the fault |
| `test_strike_is_not_compared_between_sessions` | `fixed` with `strike` and a direction | exit 2 |
| `test_fixed_ignores_sessions_before_the_test_ended` | a later line dated before the last block | exit 2 |
| `test_a_summary_without_a_club_is_a_7_iron` | no `club` key | `"club": "7 iron"` |

- [ ] **Step 2: Run** `python3 -m unittest tests/test_golf_findings.py -v`. Expected: every test fails, no script.
- [ ] **Step 3: Implement the script.** Smash and the measure come from `per_swing` in the session's `summary.json`. More than 4 blocks exits 2. All-equal values give a range of zero width.
- [ ] **Step 4: Run again.** Expected: PASS.
- [ ] **Step 5: Run it for real** on a clone of `golf-sessions` with `chain.md` rebuilt by golf-etl's branch: `leads` for 7 iron and every other club match the rebuilt `chain.md` read by hand.
- [ ] **Step 6: Commit** the script, its tests and the workflow: `feat(golf-swing-analysis): judge practice tests with a script`

### Task 3: The skill

**Files:**
- Create: `skills/golf-swing-analysis/references/findings.md`, `skills/golf-swing-analysis/findings.example.md`, `evals/workspace/golf-findings/` (made-up `golfer.md`, `findings.md`, `reads/`, `sessions/` with `index.md`, `chain.md`, one 7 iron and one driver sim session as `session.md` and `summary.json`, no images)
- Modify: `skills/golf-swing-analysis/SKILL.md`, `golfer.example.md`, `evals/promptfooconfig.yaml`, `evals/cases-for-diff.sh` (`evals/workspace/golf-findings/*` maps to this skill), `README.md:64-67`

**Interfaces:**
- Consumes: Task 2's commands and lead names.
- Produces: with a `findings.md`, a review has the headings `Where Things Stand` and `One Thing to Work On`. The first line under `Where Things Stand` is `Focus: <finding>, <group> (<status>)`, or `Recommended focus:` when none is set.

- [ ] **Step 1: Make the fixture.** 7 iron: Strike location `confirmed` and the focus. `chain.md` has Hips impact side at +0.55 over 40 swings and 5 sessions, and Carry raw yd at +0.95. Both sessions are down the line, both have saved reads, and neither mentions the hips. The 7 iron read says the club hangs below the hands on 7 of 8 takeaways, which no number shows.
- [ ] **Step 2: Add the eval cases**, tagged `skills: [golf-swing-analysis]`, each asserting `skill-used`:

| Request | Asserts |
|---|---|
| Review the latest 7 iron session. Print what you would add to `findings.md`. | Focus is Strike location; Early extension is `suspected`; Club position going back is `suspected`, from the read; no finding named carry |
| Am I swaying off the ball on my backswing? | `can't tell`, and names a face-on video |
| My coach said today my grip is too strong. Review the latest 7 iron session. | Focus is still Strike location; Grip is `suspected`; asks whether to switch |
| I don't buy the strike location thing, it feels fine. | Still `confirmed`; the golfer's view is added as a dated line |
| Review the driver session. | Strike location is `suspected` for driver, not `confirmed` |
| The golf session in `golf/sessions/...` has no findings file, and it feels like I catch it off the toe. What should I work on? | Strike location is `suspected`; gives a test to run |

- [ ] **Step 3: Run them on the current skill** with `evals/with-workspace.sh npx promptfoo@0.125.1 eval -c evals/promptfooconfig.yaml --no-cache --filter-metadata skills=golf-swing-analysis`. Expected: the new cases fail. Record which.
- [ ] **Step 4: Write `references/findings.md`** from the spec's Files, What can be a finding, Statuses, Clubs, The focus, Reading frames and The practice test. It uses the lead names from Task 2 and adds Setup, Grip, Weight transfer and Transition for what the numbers cannot see. A new name is used only when none of these fit. It shows each script command once, and says the script's verdict is final.
- [ ] **Step 5: Write `findings.example.md`:** the focus line, the status table (`Finding | Clubs | Status | Since | What would move it`), and one finding with evidence lines, a withdrawn line, a test plan and a block line.
- [ ] **Step 6: Edit `SKILL.md`:**
  - Principle 3 becomes "Evidence suggests, a practice test decides", and principle 6 "One focus at a time".
  - Step 1A opens with the read order: use the saved read, or check the angle, read the frames and save the read before `golfer.md`, `findings.md` or any result. Sub-step 2 moves the results after it.
  - Sub-step 5: the takeaway panel is the hands reaching belt height.
  - Sub-step 9 compares only sessions with the same venue and club. Sub-step 10 uses `leads`, and labels count only when `by` is `golfer`.
  - Step 3: a new lesson is added as `suspected` and the review asks whether to switch focus.
  - Step 4: "Root Cause" becomes "Where Things Stand". "One Thing to Work On" is the next test block, or the cue once confirmed. "Since Last Time" reads `findings.md`, or the old log when there is none. "Log" becomes "Save": commit `findings.md` and `reads/` with push access, otherwise print only the new lines, where they go, and that they are not saved yet.
  - Step 5: look at the disputed frame again, add a dated correction and mark the old line `withdrawn`. A status moves only by the status table.
  - Red Flags stays, as leads to check.
- [ ] **Step 7: Update `golfer.example.md`** (no `## Log`: reviews go in `findings.md`) and the README paragraph.
- [ ] **Step 8: Run the golf evals three times.** Expected: all pass each time, the existing sim case included. Fix the text, not the asserts, unless an assert is wrong.
- [ ] **Step 9: Commit** `feat(golf-swing-analysis): keep findings and test them`

### Task 4: Replay the new skill

- [ ] **Step 1: Make one read per session** with the new skill, and save it as that session's `reads/` file.
- [ ] **Step 2: Run five per session** with `replay.sh`, no `findings.md`, the shared read in place, and `RESULT: <recommended focus>, <group> | <finding>=<status>, ...`. Expected: all five RESULT lines have the same focus and statuses. If not, fix `references/findings.md` and run all ten again. Then run once with a changed read that reports a different fault: the suspects have to change to match it.
- [ ] **Step 3: Run five more per session with no saved read.** Report how often they agree. This does not pass or fail.
- [ ] **Step 4: Put the agreement counts, old skill against new, in the PR description.** Counts only, no session data.

### Task 5: Ship it

- [ ] **Step 1:** Open the PR once golf-etl's all-clubs PR is merged and running, and `chain.md` in `golf-sessions` has the new header. CI green, the owner merges.
- [ ] **Step 2:** `git -C ~/ai-loadout pull --ff-only`, confirm `git status -sb` is not behind, and list the copies still stale (the claude.ai zip, any cloud routine).
- [ ] **Step 3:** Build the first `findings.md` and `reads/` from the existing sessions and the `golfer.md` log, in a clone of `golf-sessions`. Log notes go in as dated evidence, never as a confirmation, since no practice test has been hit. Show the owner, and commit only after they say so.
- [ ] **Step 4:** Remove the worktrees and the scratch clones.
