# Findings, saved reads and practice tests

The rules for naming a fault, giving it a status, picking the focus and testing it. Evidence makes a fault `suspected`. Only a practice test confirms it or rules it out.

`findings.md` and `reads/` sit at the root of the sessions repo, next to `golfer.md`. The script is `python3 <this skill's folder>/scripts/golf_findings.py`. It exits 2 with one line saying what is wrong with its input.

## Names

A finding is something the golfer can change. Use these names, in this order wherever a tie has to be broken:

| Finding | Everyday words | `leads` rows in `chain.md` | `--measure` for a test |
|---|---|---|---|
| Strike location | toe, heel, shank, thin, fat, off-center contact | Strike | `strike` |
| Club position going back | wrist hinge, clubhead hanging, rolled inside, takeaway | Takeaway level or set, Halfway level or set | none |
| Posture | standing up, losing spine angle, C-posture | Spine loss, Spine address, Spine impact | `spine_loss`, `spine_address`, `spine_impact` |
| Early extension | hips toward the ball, hip thrust | Hips impact side | `hips_impact_side` |
| Head movement | head dips, lifts or moves toward the ball | Head top side, Head top up, Head impact side, Head impact up | `head_top_side`, `head_top_up`, `head_impact_side`, `head_impact_up` |
| Hand path | hands high or out, chicken wing, flip, scoop, shaft lean, backswing length | Hands top, Hands impact side, Hands impact up | `hands_top`, `hands_impact_side`, `hands_impact_up` |
| Tempo | rushing, quick from the top, slow backswing | Backswing s, Downswing s, Tempo | `backswing_s`, `downswing_s`, `tempo` |
| Club path | in-to-out, out-to-in, steep, swinging left or right | Path | `club_path` |
| Face to path | open or closed face | Face to path | `face_to_path` |
| Setup | ball position, stance, aim, distance from the ball | none | none |
| Grip | strong, weak, grip pressure | none | none |
| Weight transfer | sway, slide, hanging back, reverse pivot, body turn | none | none |
| Transition | over the top, shoulders first, casting | none | none |

Words that name two findings count for both. Make a new name only when none of these fits.

A result is never a finding: smash, ball speed, club speed, any distance, height, spin, launch, face to target, or a ball flight such as a slice. Swing order is not one either.

## Statuses

Each finding has one status per group of clubs. Always write the group's name in full, as here:

| Group | Clubs |
|---|---|
| Irons, hybrids and woods | Every iron, hybrid and fairway wood |
| Driver | The driver |
| Wedges | Pitching, gap, sand and lob wedge |

A review covers the group of the session's club. A mixed session's group is the one with the most swings, and a tie goes to the first in this table. A question that names no club is about the focus's group, or the newest session's group when there is no focus.

| Status | What it takes |
|---|---|
| suspected | Any lead from the list below |
| can't tell | No lead, and the camera cannot show it and no number measures it. Or its test ended unclear. Say what would settle it, such as a face-on video |
| confirmed | A passed practice test |
| ruled out | A failed practice test |
| fixed | Confirmed, and the script's `fixed` verdict |

These are the only leads:

1. A lesson: what a coach said, in the chat, `golfer.md`, `findings.md` or the context file. `Working on` is a lesson when it names a coach or a lesson.
2. A line printed by `leads`.
3. The finding `confirmed` or `fixed` in another group.
4. The golfer's feel: what they say they feel or work on, in the same places. Any other `Working on`, and every priority in the old `## Log` of `golfer.md`, is a feel.
5. A name on the `Suspects:` line of a saved read, or the clearest visible fault of an uploaded video.

Take every lead there is and list every finding it names. Nothing else makes a finding suspected: not the By grade table, one session's numbers, the usual miss, or a look the read did not count.

A question ("am I swaying?") is not a lead. Answer it with the status the fault has. If it has none and no lead names it:

- The camera angle of the group's sessions cannot show it and no number measures it: its status is now `can't tell`. Down the line, that is Weight transfer and Grip.
- Otherwise it gets no status. The status line is `<finding>, <group>: no status, nothing suspects it yet`. Then say what the read and the numbers show.

Never list a fault as `can't tell` that the golfer did not ask about, unless its test ended there.

Which groups a lead counts for:

| Lead | Counts for |
|---|---|
| A lesson, feel or log line that names no club | Every group |
| A lesson, feel or log line that names a club | That club's group |
| A line from `leads`, or a `Suspects:` line of a saved read | The group of its club, which a mixed session's line names: `Suspects (driver)` |
| Confirmed or fixed in one group | The other two groups |
| The visible fault of an uploaded video | The group of the club the golfer names, and Irons, hybrids and woods until they name one |

A `## Log` line names its club in the brackets: `(sim, 7 iron)` counts for Irons, hybrids and woods, and not for Driver.

What moves a status:

- A lead never moves `confirmed`, `ruled out` or `fixed`. Add it as evidence and offer a new test.
- A `leads` line for one club, a look from one session's read and an old log line each stay one lead with their first date, whatever their number. A lesson or feel given on another day is a new lead with its own date.
- When a newer read of the same session drops a suspect, mark the old evidence line `withdrawn` with that reason. A `leads` line is withdrawn only when `leads` ran for that club and exited 0 without printing it.
- After a test that ended in `can't tell`, only a lead dated after that test makes the finding suspected again.
- A test sets the status of its club's group. When the group already has a status from another club's test and this result is different, the group's row stays and the club gets its own row, with the club in the Clubs column. Reviews of that club then use its own row instead of the group's. The result is an evidence line of the finding either way.
- A suspected finding leaves the table when its last lead is withdrawn. Its section stays. The focus, and a finding with an open test plan, stay `suspected` even then, until the test ends or the golfer changes the focus.
- What the golfer thinks of a finding is evidence, not a test. It gets a dated line and the status stays.

## Leads in `chain.md`

```bash
python3 <this skill's folder>/scripts/golf_findings.py leads --chain sessions/chain.md --club "7 iron"
```

Run it once for each club of the group that has a table in `chain.md` (its `##` headings name them), whether or not the session was hit with that club. It prints one line per lead, strongest first, or `no leads`. Take its lines as they are and add none. The evidence line names the club. If it exits 2 over the table header, the table is from an older golf-etl: say so and take no leads from it. A mixed session takes no new ones, and without a `chain.md` there are none.

Without a shell, read each club's first table by hand and say you did. A lead is a row in the names table with 0.4 or more either way under `With ball speed`, from at least 25 swings and 3 sessions, the two counts right after it. Use the club's recent table (`from <date> on`), or the full one for a row where the recent one has under 25 swings. Of two rows with one name, take the stronger. A header without two `Sessions` columns is an older golf-etl.

## The focus

The focus is one finding in one group, and the golfer picks it. Hitting a block of a plan picks its finding as the focus. The focus stays, whatever club the session was hit with, until it is `ruled out`, `fixed` or `can't tell`, or the golfer changes it. A confirmed finding stays the focus while the golfer works on its cue.

With no focus set, recommend one from this list. Skip every finding that is not `suspected` for the session's group, and go to the next kind of lead only when none is left in this one:

1. Lessons, newest first.
2. What `leads` prints now for the clubs of the group, strongest first. For a club it did not run for, take the number on the finding's latest line that is not withdrawn.
3. Findings confirmed or fixed in another group, the newest verdict first.
4. The golfer's feel, newest first.
5. Saved reads of clubs in the group, the newest session first, and an uploaded video's visible fault.

Something said in the chat is dated today. `Working on` with no date takes the day `findings.md` first records it and keeps that date. Until then it is dated today, after anything said in the chat. A tie goes to the names table order. Until the golfer picks, `findings.md` says `Focus: none yet`.

When no focus is set and nothing is suspected, write `Recommended focus: none yet`, name no cause, and ask for one sim session with one club, filmed down the line, of at least 20 swings.

When a lesson is new and names a finding that is not the focus, ask "Do you want to switch the focus to <finding>?" When the session's group is not the focus's group, say which finding the list gives for the session's group and ask the same.

## Saved reads

`reads/<session>.md` is the one read of a session's frames. It holds both `published` from the session's `.golf-etl.json` and `Pipeline` from `session.md`, with `not read` for one you cannot open. A read counts when its `Published` matches. When either side of that is missing, it counts when its `Pipeline` matches. Then use it as it is and do not open the frames to form a new opinion.

```
# Read of <session>

- Published: <published>
- Pipeline: <pipeline>
- Read on: <date>
- Camera: down the line

- swing-01: club hangs below the hands at the takeaway; posture kept; hips stay back; transition in order; strike toe
- swing-02: ...

Suspects: Club position going back
```

Write one line per swing read, and judge the same looks on each. Write `unreadable` for a look the frame does not show, and leave out a look the camera angle cannot show.

| Where | Look | Counts toward |
|---|---|---|
| Takeaway panel | Club hangs below the hands, is level, or is set | Hanging: Club position going back |
| Address against impact, down the line | Spine angle kept, or stood up | Stood up: Posture |
| Address against impact, down the line | Hips stay back, or move toward the ball | Toward the ball: Early extension |
| Transition panel, down the line | In order, or shoulders and club go out first | Out first: Transition |
| Impact, down the line | Toe, center or heel | Toe or heel: Strike location |
| Address against top, face-on | Hips stay, or drift away from the target | Drift: Weight transfer |
| Impact, face-on | Hands ahead of the ball, level, or behind | Behind: Hand path |

A name goes on the last line when its look shows on at least half of the swings that could be read for it, and on at least 3 swings. Write finding names only, or `Suspects: none`. A mixed session gets one such line per club, `Suspects (driver): ...`.

When the session was republished, add the new read under the old one in the same file. When the golfer disputes a look, open that frame again and add `- <date> correction, swing-03: ...` under the read. The old line stays. If the count changes, add a new `Suspects:` line. The last read in the file counts, and in it the last `Suspects:` line, or the last one per club for a mixed session.

## The practice test

One finding, one club, one cue, on the sim. Range swings have no smash, and a mixed session cannot be a test.

**Plan first.** Before a ball is hit, `findings.md` gets the finding, the club to hit, the cue, how to tell the cue happened (a `--measure` from the names table and whether it should go `up` or `down`, or the golfer's word) and the set order. Up is toward the toe for `strike`, in-to-out for `club_path`, open for `face_to_path`, more standing up for `spine_loss`, and toward the ball for the `side` measures.

When only a `leads` line names the finding, plus means test `up` and minus means `down`, for the `chain.md` row with that number. When a lesson, a feel, a read or another group names the fault, test the direction that corrects the fault, and say so in the review when the number points the other way.

The club to hit is the one the golfer picks. Otherwise it is the session's club when that is in the focus's group, and the club of the group's newest session when it is not. Every block of a plan uses that club.

**One block** is 5 warm-up swings that do not count, then 20 swings in sets of 5. Blocks 1 and 3 run normal, cue, cue, normal. Blocks 2 and 4 run cue, normal, normal, cue. Rest a minute between sets so they show in the impact times. Blocks can be on different days.

When a session with the plan's club follows a plan that has no final verdict, the review asks which swings were which, whether the cue happened, and what each swing with no smash was: a practice swing (`--practice`), a missed shot (`--missed`) or a shot the screen did not show (`--unread`). Never guess any of these. Until the golfer answers, the status stays, and One Thing to Work On is to answer these questions, with no next block. Then make the block's evidence line, and put the golfer's word on the cue beside it:

```bash
python3 <this skill's folder>/scripts/golf_findings.py block --session sessions/<session> \
  --set normal:6-10 --set cue:11-15 --set cue:16-20 --set normal:21-25 --measure strike --missed 9
```

Judge all blocks of the plan together, after 2, 3 and 4 blocks. Copy their JSON lines to a temporary file:

```bash
python3 <this skill's folder>/scripts/golf_findings.py judge --test test.jsonl --measure-direction down
```

Leave `--measure` out of `block` when the finding has none, and use `--cue-happened yes` or `no` instead of a direction for the golfer's word, or both flags when the number may have too few reads. `yes` needs a yes for every block, otherwise it is `no`. **The script's verdict is final:**

| Verdict | What to do |
|---|---|
| `too early`, `next block` | Hit the next block |
| `needs the golfer's word` | Ask for each block with no answer yet whether the cue happened, and judge again |
| `confirmed` | Status `confirmed`. The cue is now the thing to work on |
| `ruled out` | Status `ruled out`. The focus ends |
| `can't tell` | Status `can't tell`. The focus ends. Say what would settle it |
| `keep the cue` | The cue helps, but not by changing this fault. The golfer keeps using it when playing, and the evidence line says so. The fault stays `suspected`. Write a new plan with another cue for the same finding |
| `try another cue` | It stays `suspected`. Write a new plan and start at block 1 |

When the cue rests on the golfer's word, the evidence line says so: the test proves the cue helps, and the cause rests on that word.

**Fixed** needs three later sim days with the test's club and at least 40 smash reads. Make one line per later session, explaining swings with no smash the same way, save it as a dated evidence line like a block's, and check them all against the test's lines:

```bash
python3 <this skill's folder>/scripts/golf_findings.py later --session sessions/<session> --measure face_to_path
python3 <this skill's folder>/scripts/golf_findings.py fixed --test test.jsonl --later later.jsonl --measure-direction up
```

Every `later` line takes the plan's `--measure`, and `fixed` takes none. Strike location and every finding with no measure take `--fault-gone yes` or `no`, the golfer's word, instead of a direction. Until the golfer answers, pass `no` to see what is missing. For strike, ask for face tape or foot spray. `not yet` lists what is missing and moves nothing.

Without a shell, never give a verdict: save the plan and the swing numbers of each set, and leave the result open.

## `findings.md`

`findings.example.md` shows the layout: the focus line, the status table, then a section per finding with dated lines. Start one when the repo has none. A group gets its rows when a session with one of its clubs is reviewed.

Evidence is only added. A line has the date, the club it came from (`every club` for a lead that names none), the source, and a copy of the numbers. Add only what the file does not hold yet. A lesson, feel or log line is dated the day it was given, a read the day of its session, a `leads` line the day of the session reviewed, and a finding from another group the day it was confirmed there. `Since` is the verdict's date for a tested status, the date of the oldest lead for `suspected`, and the day it was asked for any other `can't tell`. A wrong line keeps its text and gets `(withdrawn <date>: <reason>)`. The focus line and the status table are the only parts that are rewritten.
