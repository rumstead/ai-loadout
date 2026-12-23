# Golf findings and practice tests: design

## Why
The coach changes its diagnosis from one review to the next. Three causes:

- The skill must name one root cause in every review, even when the evidence cannot support one.
- Reads of frames count as proof, and each chat reads them again and may see something else.
- Only the priority is logged, not the evidence, so each chat starts over.

## Goals
- The same session reviewed several times gives the same statuses and the same focus.
- A fault is called the cause only after a practice test shows that changing it helps.
- Progress is the list of findings confirmed, fixed and ruled out, for each group of clubs.
- Every full-swing club gets the same feedback. 7 iron is only the default.

## Non-goals
A round log, new swing measurements in golf-etl, an app, proof from range sessions (they have no smash), putting, chips and pitches.

## Anti-goal
A coach that hedges on everything. Every review ends with one thing to do next.

## Approaches
- **Findings file plus practice tests (picked).** Correlations and frames suggest, a test decides. Nothing is confirmed until the golfer hits a test.
- **Findings file with an evidence bar on correlations.** Quicker answers, but there are too few swings: about three of the values in `chain.md` would pass 0.4 by chance.
- **Better video.** Shows more, but does not stop the changes of mind.

## Design

### Files, at the root of the sessions repo
- `findings.md`: the focus, a status table, then one section per finding with dated evidence lines, its test plan and its results.
- `reads/<session>.md`: the one saved read of that session's frames, with the session's `published` time from `.golf-etl.json` and its `Pipeline` version, which is compared when the time cannot be. It sits outside `sessions/` because publishing replaces the session folder.

Evidence is only added. Each line copies its numbers, so a republished session cannot change it. A wrong line is marked `withdrawn` with the date and reason.

### What can be a finding
Something the golfer can change: setup, takeaway, body movement, timing, path, face to path, strike location. Results cannot: smash, ball speed, club speed, distances, height, spin, launch, face to target. `Swing order` cannot either.

### Statuses
| Status | What it takes |
|---|---|
| suspected | Any lead: a lesson, the golfer's feel, a saved read, or a `chain.md` lead |
| can't tell | The camera cannot show it and no number measures it, or its test ended unclear. Names what would settle it |
| confirmed | A passed practice test |
| ruled out | A failed practice test |
| fixed | Confirmed, and over three later sim days with the same club and at least 40 smash reads, both hold: smash still beats the test's normal swings (95% range above 0), and the fault itself has changed |

"The fault itself has changed" means its number on the later swings differs from the test's normal swings in the intended direction, 95% range clear of 0. Strike location depends on where the phone stood, and setup and takeaway have no number, so for those it is the golfer's word, with face tape or foot spray for strike.

A `chain.md` lead is a value of 0.4 or more either way in the ball speed column, from at least 25 swings over 3 sessions. It is read from the club's recent table, or from the full table when the recent one has too few swings.

A lead beats can't tell: a fault the camera cannot show is suspected when a lesson or the golfer's feel names it. After an unclear test, only a lead dated later makes it suspected again.

A lesson, feel or log line is about the swing, so it counts for every group. One given for a club counts for that club's group.

A new lead never moves a confirmed or ruled out finding. It is added as evidence, and the review can offer a new test.

### Clubs
- Three groups: irons, hybrids and fairway woods; driver; wedges (pitching, gap, sand, lob). The swing is much the same within a group, so a finding has one status for each group, and a lead from any club in the group counts for it.
- A finding confirmed in one group becomes suspected in the others.
- `chain.md` leads, tests and `fixed` each use one club's swings, since the numbers do not compare between clubs. The evidence line names the club.
- When a club's own test gives another result than its group has, that club gets its own row in the status table, and its reviews use that row.
- A mixed session still gets a review, swing by swing, once the golfer says which club each was. It gives no `chain.md` leads and cannot be a test, so the skill recommends one video per club.

### The focus
One finding in one group, chosen by the golfer from the suspects. With no focus set, the review recommends the first suspect among these: the newest lesson, the strongest `chain.md` lead, a finding confirmed on another club, the golfer's feel, the newest saved read. It stays the focus until it is ruled out, fixed or can't tell, or the golfer changes it, so a confirmed finding stays while the golfer works on its cue. With nothing suspected, the review recommends no focus and asks for one sim session: one club, down the line, at least 20 swings. A new lesson is added as a suspect, and the review asks whether to switch.

### Reading frames
1. Use the saved read when its `published` time matches the session's. Never read the frames again to form a new opinion.
2. Otherwise check the camera angle, then read the frames before opening any results, `golfer.md` or `findings.md`, and save the read.
3. A republished session gets a new read under the old one.
4. When the golfer disputes a read, look at that frame again and add a dated correction. The original stays.

### The practice test
Sim only, one club, one cue.

- **Plan first.** `findings.md` gets the finding, the cue, the measure that shows the cue happened, and the set order before any ball is hit.
- **One block:** 5 warm-up swings that do not count, then 20 swings in sets of 5: normal, cue, cue, normal. The next block runs cue, normal, normal, cue. A minute between sets makes them visible in the impact times, and the golfer confirms which swings were which.
- **Judge after 2, 3 and 4 blocks**, all pooled, never earlier. Blocks can be on different days, and each side needs at least 15 smash reads. The number judged is the average smash of cue swings minus normal swings, with its 95% range.

The first row that fits decides:

| Smash gain | Cue happened | Cue did not happen |
|---|---|---|
| Whole range above 0 | confirmed | Keep the cue; the finding stays suspected |
| Whole range below 0.05 | ruled out | Stays suspected; try another cue |
| Neither | Next block. After 4 blocks, can't tell | Stays suspected; try another cue |

The plan says how "cue happened" is judged. With at least 10 reads a side of the finding's own number, its 95% range has to be all on the intended side of 0. With fewer reads, or no number (setup, takeaway), it is the golfer's word, and the evidence line says so: the test then proves the cue helps, and the cause rests on that word.

A swing in a set with no smash read is never dropped silently. The golfer says whether it was a practice swing (left out), a missed shot (counted as the lowest smash in its block), or a shot whose screen could not be read (left out).

With an assumed swing to swing smash spread of 0.10, simulated tests came out like this. A club with more spread ends in can't tell more often.

| True gain in smash | Confirmed | Ruled out | Can't tell | Average counted swings |
|---|---|---|---|---|
| 0 | 5% | 66% | 29% | 61 |
| 0.05 | 66% | 5% | 29% | 61 |
| 0.08 | 95% | 0% | 5% | 49 |

A script in the skill does the arithmetic, using only the Python standard library. Without a shell the review saves the plan and leaves the result open.

### The review
- "Root Cause" becomes "Where Things Stand": the focus, the status table, and what changed with its evidence.
- "One Thing to Work On" is the focus's next test block, or its cue once confirmed.
- Pushback follows the rules above. A status moves only by the status table.
- With push access the skill commits both files. Otherwise it prints only the new lines and where to add them, and says they are not saved yet.
- `findings.md` replaces new entries in the `golfer.md` log. Old entries stay.
- An uploaded video with no sessions repo gets its clearest visible fault marked `suspected`, whatever the swing count, with the test to run.

### golf-etl
- `chain.md` counts only label rows whose `by` is `golfer`, for both positions, and says so.
- The upload page offers every full-swing club, with 7 iron as the default: driver, 3, 5 and 7 wood, 2 to 6 hybrid, 2 to 9 iron, pitching, gap, sand and lob wedge, and mixed. The page, the file name tags and the command line share one list, and a test checks that they match.
- `index.md` gets a Club column, and the skill compares sessions only within one club.

### Order
golf-etl first, then the skill, then the first `findings.md`. That file is built from existing sessions and the log, and the golfer sees it before it is committed.

## Checks
- Script: known gains and no gain give the right result, and it refuses to judge early.
- Evals: a fault the camera cannot show gets `can't tell`; a strong `chain.md` value stays `suspected`; carry is never a finding; a new lesson does not move the focus by itself; pushback without a misread moves nothing; a finding confirmed on 7 iron is only suspected on driver; something only the saved read mentions shows up as `suspected`.
- Replay: the two sessions behind the last two priorities, five runs each, starting with no `findings.md`. With one shared saved read, all five must give the same statuses and recommend the same focus. One more run with a changed read has to change the suspects to match. Five more runs with fresh reads show how much the reads vary, and are reported, not passed or failed.
- Baseline: the current skill gets the same replay first, scored on whether its root cause and priority match across runs.

## Left to the builder
Exact wording, file templates, eval fixtures, and the script's interface.
