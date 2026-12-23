---
name: golf-swing-analysis
description: Analyze golf swings from uploaded videos or from golf-etl session folders in a GitHub repo. Use this skill whenever the user uploads a golf swing video (.mov, .mp4, or similar) and asks for coaching feedback, what they're doing wrong, or how to improve. Use it before answering any question about their swing, such as what to work on, whether they have a fault, or a finding, lesson or practice test they ask about or disagree with. Also use it whenever the user asks to review a golf session, their latest or recent swings, today's range session, or a folder under sessions in their golf-etl sessions repo, even if they don't say golf-etl. Also use it for a session's simulator or launch monitor numbers, even a quick lookup. Also trigger when the user says they're at the range and wants swing feedback, or when they share multiple swing videos for comparison. Get the frames (from the session folder or the video), identify the camera angle, and deliver structured coaching feedback with one thing to work on next.
license: MIT
compatibility: Uploaded videos need a shell with ffmpeg. golf-etl sessions need access to the GitHub repo that holds them.
metadata:
  version: "0.8.0" # x-release-please-version
---

# Golf Swing Analysis Skill

A structured coaching workflow for analyzing golf swings from any camera angle, with calibrated confidence and prioritized feedback. Frames come either from a golf-etl session or from a video the user uploads.

---

## Core Principles (from real coaching sessions)

1. **Camera angle first**: state what the angle allows and doesn't allow before diagnosing anything
2. **Ball flight is ground truth**: ask for it before making path/face claims
3. **Evidence suggests, a practice test decides**: frames, numbers and lessons make a fault `suspected`; only a practice test calls it the cause
4. **Calibrate confidence**: say "clearly visible", "likely", or "hard to confirm from this angle" on every call
5. **Strengths first**: always lead with what's working before observations
6. **One focus at a time**: one finding in one group of clubs, not five things to work on

---

## Context

If `~/.agents/context/golf-swing-analysis.md` exists, read it first, but for a golf-etl review take only where the sessions are from it until the read is written (Step 1A). It says where the golfer's golf-etl sessions live, and can give their handicap, usual miss, and what they are working on. Anything in it overrides the defaults below. `context.example.md` shows the fields.

A golf-etl sessions repo can hold three more files at its root, the folder that holds the session's own `sessions/` folder. Step 1A says when to open them. Never take them from another folder or repo; when they are not there, the golfer has none yet.

- `golfer.md`: the golfer's own file, with the same handicap, usual miss and working-on fields. An older one can also have a `## Log` of past priorities. Where it disagrees with the context, it wins. `golfer.example.md` shows its layout.
- `findings.md`: the focus, each fault's status per group of clubs, and the evidence. `findings.example.md` shows its layout.
- `reads/<session>.md`: the one saved read of a session's frames.

**Read `references/findings.md` in this skill's folder before any review, and before answering a question about a fault or a test.** It holds the finding names, the statuses, the focus order and the practice test.

There are three kinds of request:

| Request | What to do | Answer |
|---|---|---|
| A number lookup | Step 1A, sub-steps 1, 7 and 8 | The numbers asked for |
| A review of a session, or "what should I work on?", also when it names a fault, a lesson or a feel | Every step | The whole outline of Step 4 |
| Any other question or doubt about a fault, a finding or a test | Step 1A, sub-steps 7, 10 and 11, and Step 5 for a doubt | The status line, then the evidence and what would settle it, then Save (Step 4) when it adds a line or sets a status |

The status line opens the answer to a question, word for word `<finding>, <group>: <status>`, such as `Early extension, Driver: suspected`.

---

## Step 1: Get the Frames

There are two sources. Use 1A when the user mentions a session or their latest or recent swings. Use 1B when they upload a video.

### 1A: From a golf-etl session

[golf-etl](https://github.com/rumstead/golf-etl) turns each range video into a session folder with frames already picked, labeled, and in order. Sessions live under `sessions/` in a GitHub repo. The context names the repo; otherwise ask.

1. **Find the session.** If the repo is not in the chat, ask the user to add it (in claude.ai, **+ > Add from GitHub**), then list `sessions/`. Folder names start with the capture date and time (`YYYY-MM-DD-HHMM-<id>`), so the newest name is the latest session. For the latest session with one club, go by the `Club:` lines. Use the session the user names if they name one.
2. **Keep the read apart from the results.** Print `session.md` to its first result: `python3 <this skill's folder>/scripts/golf_findings.py header --session sessions/<id>`. Do not search or open it otherwise until the read is written (no shell: its first 18 lines). A session without a `Club:` line is a 7 iron unless the golfer says otherwise.
   - **A saved read that counts:** use it and skip to sub-step 7.
   - **None:** identify the camera angle from the frames (Step 2), read them (sub-steps 3 to 6) and write the read down. Do that before opening the rest of `session.md`, `summary.json`, `index.md`, `chain.md`, `golfer.md` or `findings.md`, since knowing the results changes what you see. A session with no frames gets no read: say so.
3. **Know the files.** Each swing has `06-sequence.jpg`, `05-impact-zoom.jpg`, and `07-after-shot.jpg`, and there are no clips. Newer sessions also have `takeaways-NN.jpg` and `impacts-NN.jpg` in the session folder: contact sheets of every swing the simulator registered, 12 to a sheet in the order hit, each cell labeled with its swing. Older sessions keep an older file set: they may have `01-address.jpg` to `04-finish.jpg` instead of the sequence sheet, may lack `pose.csv` and the Timing, Body and By grade tables, may draw the pose as green lines on the sequence panels (trust the photo over the lines), and their `session.md` may mention a `clip.mp4` that does not exist. Use what is there.
4. **Choose the swings.** Leave out a swing as a practice swing only when the simulator did not register a shot (`grep -l '"unchanged": true' swing-*/sim.json`), or, on a session without `sim.json` files, when its impact zoom shows no ball. When the session's `Club:` is `mixed`, ask which swings were which club, compare swings only within one club, and recommend one video per club next time. View the session's `takeaways-NN.jpg` and `impacts-NN.jpg`, because hinge and strike are read on every remaining swing (sub-steps 5 and 6). A session without them gets contact sheets you build from each swing's takeaway panel and impact frame. Then read full sequences: all of them if there are 5 or fewer, otherwise the first, the last, and three evenly spaced between them. Swings the golfer names, and those on either side of a change they made mid-session, are read as well, not instead.
5. **For each of those swings, view `swing-NN/06-sequence.jpg` first.** It is the whole swing in one image, read left to right, top row then bottom row: address, takeaway, halfway back, top, transition, impact, follow-through, finish. Takeaway is the hands reaching belt height and halfway back the hands reaching shoulder height, so those panels are the same body position on every swing. Each panel is labeled with the position and its time in the video, and every panel of a swing is the same crop around the golfer, the club and the ball. **Read hinge on the takeaway panel for every swing, off the takeaways sheets when the session has them:** find the hands, then the clubhead. Hanging means the head is near the knee with the shaft below the hands, so there is no hinge yet. Set means the shaft looks short because it points at the camera, or the head is at hand height or above. A head left of the hands is inside them, and a camera behind the golfer exaggerates that. "How to read this session" says how the takeaway was picked: panels at a fixed time before the top do not compare.
6. **Then view `swing-NN/05-impact-zoom.jpg`.** It is the ball area for the frames just before, at, and just after impact, top to bottom. Use it for contact, and for shaft lean only when the camera is face-on (down the line the shaft leans along the line of sight), and **read strike location on every swing:** on the impacts sheets when the session has them, where each cell is the ball at contact at full resolution, and otherwise in the impact row (labeled contact on newer sessions), place the ball center along the face from hosel to toe and call it toe, center, or heel. Do not say this view cannot show strike without checking the frames. If the ball has already left in that frame, or the club is still short of the ball, mark the swing unreadable. A thin strike is judged by its numbers, not here. **Then write the read** in the layout `references/findings.md` gives, to `reads/<session>.md` when the repo is on disk and otherwise in the chat, before sub-step 7.
7. **Now open the results**: the rest of `session.md`, then `sessions/index.md`, `sessions/chain.md`, `golfer.md`, `findings.md` and the last read in `reads/` of every session in the group, mixed ones that name one of its clubs included. They never change the read. **For simulator or launch monitor numbers, use the Sim table in `session.md` first.** golf-etl reads the screen off the video: club speed, ball speed, smash, carry, total, peak height, back and total spin, club path, face to path, and face to target, and on newer sessions side spin, launch (VLA), side launch (HLA) and offline from the screen's left panel, where negative is left. Those four are blank more often because the golfer stands in front of that panel. Use them to tell a strike miss from a face miss: side spin that curves the ball more than face to path explains, with low smash, points at the strike (toe or heel) and not the face. `swing-NN/sim.json` holds the same row. A blank cell means the number could not be read confidently. A blank row can mean the read failed, that the next swing started before this shot's numbers showed, or that the screen did not change after the swing (`sim.json` has `"unchanged": true`). In the last two cases `07-after-shot.jpg` shows the previous shot, so take no numbers for that swing. For other blank cells, for numbers the table does not have (launch, side spin and offline on older sessions), and for sessions without a Sim table, read `swing-NN/07-after-shot.jpg`. It is taken a few seconds after impact, when the screen shows this shot's numbers, but carry (game) and total length count up for about 13s after impact while the ball flies and rolls, so this frame can show them short. Take those two from the Sim table only: when the table leaves them blank, say they were not read. Read what is clearly legible: club path, face to path, face to target, club speed, ball speed, smash factor, launch (VLA/HLA), spin (back, side, total), carry, offline, peak height. Only report digits you can actually read; if part of the panel is hidden behind the golfer or blurred, say which numbers you could not read rather than guessing. **Numbers in the address, impact, or sequence frames belong to the previous shot, so never attribute them to the current swing.** They are useful one way: the left column (launch, side spin, offline) is usually hidden in `07-after-shot.jpg` but legible in the next swing's address panel. Confirm it is the right shot by matching its back spin and peak height.
8. **Use the numbers in `session.md` and the swing folder instead of estimating from pictures.**
   - Ball flight table: `Grade` (good, fair, poor) is strike quality relative to the session median, not distance. The summary line gives its basis: sim smash on sim sessions, px/frame otherwise. px/frame is unreliable indoors, so use sim ball speed when both exist. Smash is ball speed over club speed, so it moves with the sim's club speed read: when a swing's smash and its ball speed and carry disagree about how well it was struck, say so and lean on ball speed and carry. `Start dir` is negative left of the camera line, positive right. Speeds only compare within one session.
   - `Strike` column, on newer sessions: the ball's center from the shaft's line in ball diameters, larger toward the toe. It ranks the swings of one session and is not inches on the face. When it disagrees with the read, say so. A blank cell means the pipeline could not measure that swing, not that it was centered. A centered strike with low smash, low peak height, and low spin is thin, not a toe.
   - Timing table: backswing time, downswing time, and tempo (backswing over downswing) per swing. The takeaway start is the club leaving the ball. A start marked `hands` was timed off the hands instead and reads late down the line, so leave that swing's backswing and tempo out of comparisons, as older sessions' are throughout. Compare tempo across swings in the session rather than against a fixed ratio. A blank row means the hands left the frame at the top.
   - Body table: how far the head, hips and hands moved from address at the top and at impact, the hands' height over the shoulders at the top, and the spine's lean at address and impact, in leg lengths and degrees. `View` is the camera angle the pipeline saw. Down the line, side is toward the ball, so hips moving toward the ball at impact is early extension and hands moving up or toward the body at impact changes where the face meets the ball. Face-on, side is to the right of the picture. The pose is an estimate: read a measure across swings, and check a surprising value against the photo.
   - By grade table: the mean of every Sim, Timing and Body number over the good, fair and poor swings. Quote it beside a finding, for or against. It is not a lead.
   - `swing-NN/pose.csv`: joint positions per sample, as fractions of the frame from the top left. Frame numbers count from 2.5s before impact. Open it only for a measure the Body table does not have, or on a session without one.
9. **Use `sessions/index.md` for progress.** Compare this session's medians only with earlier sessions with the same `Venue` and the same `Club`, and say which way the numbers tied to the focus have moved. Call a trend only when it holds over more than one session.
10. **Get the `chain.md` leads from the script**, with the `leads` command in `references/findings.md`. `chain.md` pools every down-the-line swing of one club across sessions and ranks each measure against ball speed. When `Swing order` moves with ball speed, the golfer warmed up through the sessions, and anything else that drifted during a session can look tied to it: say so beside the lead. The takeaway rows are the golfer's own labels in `sessions/takeaway-labels.csv`, and a label counts only when its `by` is `golfer`. Your hinge read is not a label, so never write that file.
11. **Collect the leads and set the statuses** by `references/findings.md`. Go through its five kinds of lead one by one, each `## Log` line included, and give every finding they name for this group a row. Point at a single swing (by its folder name, like `swing-03`) only when it differs from the rest. Say what the session could not measure.

Then continue with Step 3 and answer with the outline in Step 4. Do not run ffmpeg for a session; the frames are already chosen.

### 1B: From an uploaded video

Find the swing in the video before picking frames. Tile the video at 8fps into sheets of 24 small frames, read left to right, top row first:

```bash
mkdir -p swing_frames/<video_id>
ffmpeg -i <video_path> -vf "fps=8,scale=320:-2,tile=6x4" \
  swing_frames/<video_id>/sheet_%02d.jpg -y -loglevel error
```

Each sheet covers 3 seconds and each cell is 0.125s after the one before it, so cell k of sheet N is at `(N-1)*3 + (k-1)*0.125` seconds. View every sheet and write down the time of each position from what the frames show: address, takeaway, mid-backswing, top, transition, impact, follow-through, finish. Never place a position by how far through the video it is: the setup before the swing and the hold after it can be any length.

For a video over 30 seconds, tile it at `fps=2` first (12 seconds a sheet, 0.5s a cell) to find the swing, then tile that stretch at 8fps with `-ss <start> -t <length>` ahead of `-i`. Cell times then count from `<start>`.

The downswing takes about a quarter of a second, so 8fps can step over impact. Tile the quarter second around your impact time at 60fps and take the cell with the club at the ball:

```bash
ffmpeg -ss <impact minus 0.15> -t 0.25 -i <video_path> -vf "fps=60,scale=480:-2,tile=5x3" \
  swing_frames/<video_id>/impact_sheet.jpg -y -loglevel error
```

Then pull each position at full size and view it:

```bash
ffmpeg -ss <seconds> -i <video_path> -frames:v 1 -vf "scale=960:-2" \
  swing_frames/<video_id>/<position>.jpg -y -loglevel error
```

An uploaded video has no saved read. Its clearest visible fault is `suspected` however few swings there are: the one that shows on the most swings, then the first in the names table. It cannot get a verdict: say the fault stays `suspected`, give the cue and the sets to hit, and say that a golf-etl sim session is what gives a verdict. If the video comes from a sessions repo's session, use 1A.

---

## Step 2: Identify Camera Angle

Before any diagnosis, determine the camera angle and state it explicitly. On a golf-etl session, compare it with the Body table's `View` column once the read is written, and say when they differ.

**True Face-On**: Camera pointing directly at the golfer's chest at address. Shows: weight transfer, lateral sway and slide, shoulder tilt, shaft lean at impact. Does NOT show: swing plane, club path, early extension.

**True Down-the-Line (DTL)**: Camera pointing directly down the target line from behind. Shows: swing plane, club path above/below plane, over-the-top, flat/steep, early extension (hips moving toward the ball), posture. Does NOT show: lateral sway, weight transfer direction, shaft lean at impact.

**In-Between / Oblique**: Most range videos. State clearly: "This angle is between face-on and DTL. I can see [X] reliably but [Y] is harder to confirm. Ball flight will help verify."

**High/Low**: Note if the camera is significantly above or below hip height, as this distorts plane readings.

Do NOT make confident plane or path calls from a non-DTL angle. Do NOT make confident weight transfer calls from a non-face-on angle.

---

## Step 3: Ask for Context (Before Diagnosing)

For an uploaded video, ask the golfer these questions after identifying the angle and before the full analysis. Ball flight resolves ambiguity that camera angle cannot:

```
Before I give you the full read, a few quick questions:
1. What club is this?
2. What does the ball typically do: pull, slice, push, draw, something else?
3. What have you already been told or are you already working on?
4. Did you change anything during the session, and at which swing?
```

Drop any question the context, `golfer.md` or `session.md` already answers (its `Club:` line answers the first, except `mixed`), and say what you took from it ("you're working on X"). A new lesson is a lead: `references/findings.md` gives its status and the question to ask. It never moves the focus by itself.

If the user is at the range and wants quick feedback, you can deliver a preliminary visual read while waiting for their answers, but clearly label it as "preliminary" and revisit after they answer.

For a golf-etl session, do not wait for answers: deliver the review with what is there and end it with the questions still open, once for the whole session. The exception is a `mixed` session, where you need the clubs first. The Ball flight grades already say which swings were struck well, so ask about the shape of the ball flight (start line and curve), not about contact.

When the Sim table or `07-after-shot.jpg` shows simulator or launch monitor numbers, those numbers are the ball flight: use club path, face to path, and face to target to settle path and face questions (for example, a positive club path with a closed face to path is a draw or hook pattern) and do not ask the golfer to describe ball flight for those swings. Tie every observation back to both the frames and the numbers, and say when they disagree.

---

## Step 4: Deliver Structured Analysis

Copy this outline and fill in every heading:

```
## Since Last Time
## Camera Angle & Confidence
## Strengths
## Key Observations
## Where Things Stand
Focus: <finding>, <group> (<status>)
  no focus set: Recommended focus: <finding>, <group> (suspected)
  no focus set and nothing suspected: Recommended focus: none yet
<status table>
## One Thing to Work On
## What to Leave Alone
## Save
```

### Since Last Time
Only for a golf-etl session with an earlier review. Take the newest evidence dated before this session from `findings.md`, or the latest entry in the `## Log` of `golfer.md` when there is no `findings.md`. Say in one or two sentences what the focus was and how its number has moved: take both values from `sessions/index.md` or the two `session.md` files, never from memory, for example "Last time (2026-11-24) the focus was the face opening through impact: face to path was 3.6 open, today 2.6." Say plainly when it did not move or got worse, and when the sessions do not compare.

### Camera Angle & Confidence
State the angle and what it allows/limits in 2-3 sentences.

### Strengths
List 2-4 genuine positives. Look for:
- Setup/posture quality
- Weight transfer direction and completeness
- Lower body sequencing
- Shoulder turn
- Finish position
- Rhythm and tempo

Do not invent positives.

### Key Observations
List the 1-3 most significant issues visible from this angle. For each:
- State what you see ("the right shoulder fires toward the target at the start of the downswing")
- State your confidence level ("clearly visible from this angle" / "likely but hard to confirm without DTL" / "ball flight suggests this")
- Name the finding it is evidence for, or say it is not a lead. An observation gives no fault a status

**Common fault cascade, to mention beside the evidence:** steep/outside-in path or lost posture → early extension (hips thrust to move low point) → flip, scoop or chicken wing (hand release to close face). The later faults are often compensations. This changes no status

### Where Things Stand
The first line is one of the three forms in the outline, word for word. A focus set in `findings.md` is shown also when this session's club is in another group. Then the status table: every finding that has a status for the session's group and no others, with only its name from the names table, in that table's order:

| Finding | Clubs | Status | Since | What would move it |
|---|---|---|---|---|

Under it, say what changed in this review and the evidence for it, and ask whether to switch focus when `references/findings.md` says to. Skip the table only when it would have no rows.

### One Thing to Work On
One thing, and it follows from the focus as it stands, not from one you offer to switch to:

- **Suspected**: the next block of its practice test, once the questions about the last one are answered. Give the club to hit, the cue, what it should feel like, how you will both know the cue happened, and that block's sets in order. Without a plan in `findings.md`, write one now and give block 1.
- **Confirmed**: the cue that passed the test, and what is still missing for `fixed`. Its test is over, so there is no next block.
- **None yet**: the sim session `references/findings.md` asks for.

### What to Leave Alone
Explicitly name 1-2 things the golfer should NOT tinker with.

### Save
For a golf-etl session, end by showing the new lines for `findings.md`, and for `reads/<session>.md` when you wrote a read. Say where each goes. Then:

- **With push access** (`git push --dry-run` works in the sessions repo): commit and push both files, and say you did.
- **Otherwise**: leave `findings.md` as it is, and say the lines are not saved yet.

---

## Step 5: Handle Pushback

If the golfer pushes back on a call:
1. **They dispute what a frame shows**: open that frame again with fresh eyes. Never defend a call from memory or for consistency
2. If they're right, correct clearly: "You're right. Looking again at [frame], [corrected read]. I'll pull back what I said about [X]." Add the dated correction to the read, and mark the evidence line that rested on it `withdrawn`
3. **They doubt a finding without pointing at a misread**: add what they said as a dated line under Save, say what the evidence is, and offer a new test
4. Either way the status moves only by the rules in `references/findings.md`, and the answer opens with the status line

---

## Angle-Specific Limitations Reference

| What You're Trying to Assess | Best Angle | Fallback |
|------------------------------|-----------|---------|
| Swing plane / club above or below plane | DTL | Ask about ball flight (slice = steep/over-top) |
| Over-the-top move | DTL | Look for low finish, hands exiting left |
| Early extension (hips toward the ball) | DTL | Face-on shows the golfer standing up through impact |
| Lateral sway on backswing | Face-on | Hard to confirm from DTL |
| Weight transfer direction | Face-on | Look at trail foot at finish |
| Shoulder tilt at address | Face-on | N/A |
| Shaft lean at impact | Face-on | N/A |
| Grip | Either close-up | Ask player |

---

## Handicap Context

Calibrate the cue and the wording to the player's level, from the context when it gives a handicap. It changes no status and not the focus order:

**20+ handicap**: Path and contact usually matter most. Don't add swing thoughts; remove them.

**10-20 handicap**: Path is usually solid or near-solid. Look at transition, shaft lean, and release pattern. One ball-striking variable at a time.

**Under 10**: Precision matters. Plane, attack angle, face control, and sequencing timing. Subtle feels are appropriate.

---

## Red Flags (Things Often Misdiagnosed)

Check these before planning a test. None of them is a verdict, and none makes a fault `suspected`:

- **Short/low finish** → symptom of outside-in path and/or deceleration, not a cause.
- **Arm-dominated backswing** → often over-called. Confirm with good shoulder turn evidence before calling it.
- **C-posture** → check carefully before calling. Camera angle and clothing can make good posture look rounded.
- **Over-the-top** → the move happens in the transition (right shoulder), not necessarily because the takeaway is bad.

---

## Output Tone

- Direct, practical, no fluff
- Whenever you name a swing from a session, also give its source video and the time to scrub to, from that swing's Impact time in `session.md`, for example "`swing-07`, scrub to 12:07 in `IMG_0218`". The golfer checks your read against the original video that way; there are no clips
- One coach talking to one golfer, not a written report
- No bullet point overload; use prose where it flows better
- End with a clear "here's what to do next" statement: the One Thing, in a sentence
