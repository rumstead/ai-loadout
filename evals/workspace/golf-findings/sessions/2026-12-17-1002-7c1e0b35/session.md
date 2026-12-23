# Session 2026-12-17-1002-7c1e0b35

- Source: IMG_0205.MOV
- Captured: 2026-12-17 10:02 UTC
- Checksum: 7c1e0b3500000000000000000000000000000000000000000000000000000000
- Pipeline: eval
- Swings: 8
- Venue: sim
- Club: 7 iron

## How to read this session

- Each `swing-NN/` folder is one swing, in the order hit.
- Start with `06-sequence.jpg`: the whole swing in one image, read left to right, top row then bottom row: address, takeaway, halfway back, top, transition, impact, follow-through, finish. Takeaway is the hands reaching belt height going back (hip height when the shoulders are not in the pose, a fixed short time before the top when the hips are not), and halfway back is the hands reaching shoulder height, so those panels line up across swings. Transition and follow-through are the same short time before and after impact on every swing. Every panel of a swing is the same crop of the frame around the golfer, the club and the ball.
- `05-impact-zoom.jpg` is the ball area at full resolution for the frames just before, at, and after contact, top to bottom: contact is the last frame with the ball still on its spot. Without a contact frame (face-on, or the ball not found) the rows are the frames around impact instead. Use it for contact and strike, and for shaft lean when the camera is face-on.
- `07-after-shot.jpg` is a full-resolution frame about 13s after impact, or earlier when the next swing starts sooner. Its simulator screen shows this shot's numbers, which the Sim table below already has as text: look here for the cells the table leaves blank. Carry (game) and total length count up for about 13s after impact while the ball flies and rolls, so in an earlier frame they can still be short of the final values the table has. Numbers visible in any other frame belong to the previous shot.
- `sim.json` in each swing folder is that swing's Sim table row with each number's vote count and when it first showed, and `"unchanged": true` when the screen did not change after the swing.
- `pose.csv` is the pose estimate as numbers, one row per sample (up to 60 a second): time in the video, ms from impact, the frame number in the swing, then x, y and visibility for the nose, shoulders, elbows, wrists, hips, knees, and heels. x and y are fractions of the frame width and height from the top left; empty cells mean no pose. Use it to measure hip turn, head movement, and hand height instead of estimating from the images.
- Every image has its position and its time in the video in the top-left corner.
- The Timing table gives takeaway start (the club leaving the ball), top, and impact as frame numbers counted from 2.5s before impact with their time in the video, plus backswing and downswing time and tempo (backswing over downswing). A takeaway start marked `hands` is the hands leaving address instead, because the club was not seen leaving the ball; down the line that reads late, so its backswing and tempo read short and do not compare with the other swings. When the hands are not seen at the top (out of frame) the top is not known and the durations are left blank.
- Venue is sim when the simulator's readout panel was found in the video, otherwise range. Camera setups differ between the two, so compare pose and panels only with sessions at the same venue. Club is the club the golfer picked when uploading; mixed is a session of several clubs, so its swings do not compare with each other.
- The Body table measures the pose at the top and at impact against address, in leg lengths (hip to ankle), so it compares across swings at one venue. View is the camera angle, from which way the feet point. Down the line, side is toward the ball and the spine angle is the bend toward the ball in degrees. Face-on, side is to the right of the picture and the spine angle is the tilt that way. Up is positive. Hands top is how far the hands are over the shoulders at the top. A blank cell means the pose did not see the joint. The pose is an estimate, so read a measure across swings, not one value alone.
- The By grade table averages each number in this file over the swings of each grade. A number that is the same on good and poor swings does not explain the difference between them.
- Ball px/frame, Start dir and Grade come from following the ball in the swing video. Ball px/frame is how fast it leaves the club, in pixels per video frame, so compare it only within this session. Grade compares it to the session median: good is near the median or faster, poor is well under it, fair is between; `ball.json` in each swing folder has the thresholds. On a sim session where enough swings have a smash read, Grade comes from the sim's smash factor against the session median instead (good near the median or above, poor well under it, with the thresholds in `ball.json`), a swing without a smash read has no grade, and the summary line says which basis was used. Start dir is sideways over up: negative starts left of the camera line, positive right. Strike is where the ball sat on the face in the contact frame: the ball's center measured from where the shaft's line meets the ball's row, in ball diameters, larger toward the toe. The camera sees the face at a slant, so it ranks the swings of this session and is not inches on the face. It is blank face-on, and when the shaft is not seen in the contact frame; `strike.json` in each swing folder has the contact time and the points it was measured from. A `lost:` track says why the ball could not be followed; on the px basis that swing has no grade, and on the smash basis its grade still comes from the sim.

Ball flight: 5 good, 2 fair, 1 poor, 0 ungraded (graded by sim smash factor, median 1.32)

| Swing | Impact | Strength | Hand speed peak | Ball px/frame | Start dir | Strike | Grade | Track |
|---|---|---|---|---|---|---|---|---|
| swing-01 | 41.20s | 0.53 | -6ms | 23.1 | 0.02 | 0.62 | good | ok |
| swing-02 | 1:28.6 | 0.66 | -6ms | 21.6 | 0.02 | 0.91 | fair | ok |
| swing-03 | 2:11.4 | 0.76 | -6ms | 23.5 | 0.03 | 0.58 | good | ok |
| swing-04 | 2:59.9 | 0.73 | -6ms | 22.9 | 0.03 | 0.66 | good | ok |
| swing-05 | 3:46.3 | 0.89 | -6ms | 20.6 | 0.05 | 1.02 | poor | ok |
| swing-06 | 4:31.0 | 0.73 | -6ms | 23.2 | 0.01 | 0.60 | good | ok |
| swing-07 | 5:18.7 | 0.52 | -6ms | 22.5 | 0.01 | 0.74 | fair | ok |
| swing-08 | 6:06.1 | 0.68 | -6ms | 23.7 | 0.02 | 0.55 | good | ok |

## Sim

The numbers below are read off the simulator screen. A blank cell means the screen was covered or unreadable in most frames; check `07-after-shot.jpg` for those. A row of blanks can also mean the read failed, that the next swing started before this shot's numbers showed, or that the screen did not change after this swing (the simulator did not register a shot; `sim.json` has `"unchanged": true`). In the last two cases `07-after-shot.jpg` shows the previous shot.
Side spin, Launch (the launch angle up from the ground), Side launch (the launch angle to the side) and Offline come from a second panel on the left of the screen, which the golfer often stands in front of, so they are blank more often. They are as the simulator shows them: a negative number is to the left.

| Swing | Club mph | Ball mph | Smash | Carry raw yd | Carry game yd | Total yd | Peak ft | Back spin | Total spin | Path | Face to path | Face to target | Side spin | Launch | Side launch | Offline yd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| swing-01 | 79.9 | 106.3 | 1.33 | 142.1 | | 151.1 | 79.5 | 5859 | 5919 | 1.1 I-O | 2.3 C | 1.2 C | | | | |
| swing-02 | 80.1 | 99.3 | 1.24 | 130.9 | | 139.9 | 80.7 | 6002 | 6062 | 1.6 I-O | 1.9 C | 0.3 C | | | | |
| swing-03 | 80.1 | 108.2 | 1.35 | 145.2 | | 154.2 | 77.9 | 5994 | 6054 | 0.9 I-O | 1.4 C | 0.5 C | | | | |
| swing-04 | 80.5 | 105.4 | 1.31 | 140.7 | | 149.7 | 75.4 | 6063 | 6123 | 1.7 I-O | 1.5 C | 0.2 O | | | | |
| swing-05 | 79.7 | 94.8 | 1.19 | 123.7 | | 132.7 | 78.7 | 5977 | 6037 | 0.2 I-O | 1.6 C | 1.4 C | | | | |
| swing-06 | 79.7 | 106.8 | 1.34 | 142.9 | | 151.9 | 80.3 | 6027 | 6087 | 1.4 I-O | 2.0 C | 0.6 C | | | | |
| swing-07 | 80.2 | 103.5 | 1.29 | 137.6 | | 146.6 | 76.2 | 5819 | 5879 | 0.4 I-O | 2.3 C | 1.9 C | | | | |
| swing-08 | 80.1 | 108.9 | 1.36 | 146.3 | | 155.3 | 76.7 | 5652 | 5712 | 2.9 I-O | 1.7 C | 1.2 O | | | | |

## Timing

| Swing | Takeaway start | Top | Impact | Backswing | Downswing | Tempo |
|---|---|---|---|---|---|---|
| swing-01 | 82 (40.07s) | 134 (40.93s) | 150 (41.20s) | 0.86s | 0.27s | 3.2 |
| swing-02 | 81 (1:27.4) | 133 (1:28.3) | 150 (1:28.6) | 0.87s | 0.28s | 3.1 |
| swing-03 | 83 (2:10.3) | 133 (2:11.1) | 150 (2:11.4) | 0.83s | 0.29s | 2.9 |
| swing-04 | 82 (2:58.8) | 134 (2:59.6) | 150 (2:59.9) | 0.87s | 0.26s | 3.3 |
| swing-05 | 86 (3:45.2) | 134 (3:46.0) | 150 (3:46.3) | 0.80s | 0.27s | 3.0 |
| swing-06 | 84 (4:29.9) | 134 (4:30.7) | 150 (4:31.0) | 0.84s | 0.26s | 3.2 |
| swing-07 | 83 (5:17.6) | 135 (5:18.4) | 150 (5:18.7) | 0.87s | 0.25s | 3.5 |
| swing-08 | 82 (6:05.0) | 134 (6:05.8) | 150 (6:06.1) | 0.86s | 0.27s | 3.2 |

## Body

| Swing | View | Head top side | Head top up | Head impact side | Head impact up | Hips impact side | Hands impact side | Hands impact up | Hands top | Spine address | Spine impact |
|---|---|---|---|---|---|---|---|---|---|---|---|
| swing-01 | down the line | +0.03 | -0.01 | +0.05 | -0.02 | +0.07 | +0.09 | +0.11 | +0.17 | 34.8 | 29.8 |
| swing-02 | down the line | +0.04 | -0.06 | +0.01 | -0.01 | +0.04 | +0.04 | +0.10 | +0.25 | 33.2 | 30.3 |
| swing-03 | down the line | +0.04 | -0.02 | +0.03 | -0.02 | +0.06 | +0.08 | +0.12 | +0.20 | 33.8 | 29.8 |
| swing-04 | down the line | +0.03 | -0.04 | +0.04 | -0.00 | +0.06 | +0.07 | +0.07 | +0.22 | 33.9 | 28.8 |
| swing-05 | down the line | +0.06 | -0.04 | +0.05 | -0.06 | +0.05 | +0.06 | +0.11 | +0.25 | 34.5 | 29.3 |
| swing-06 | down the line | +0.03 | -0.02 | +0.03 | -0.03 | +0.02 | +0.09 | +0.11 | +0.22 | 34.5 | 29.5 |
| swing-07 | down the line | +0.07 | -0.01 | +0.01 | -0.04 | +0.02 | +0.08 | +0.12 | +0.21 | 34.2 | 30.5 |
| swing-08 | down the line | -0.02 | -0.04 | +0.02 | -0.02 | +0.05 | +0.08 | +0.09 | +0.24 | 34.2 | 28.6 |

## By grade

| Measure | good (5) | fair (2) | poor (1) |
|---|---|---|---|
| Club mph | 80.1 | 80.2 | 79.7 |
| Ball mph | 107.1 | 101.4 | 94.8 |
| Smash | 1.34 | 1.27 | 1.19 |
| Carry raw yd | 143.4 | 134.2 | 123.7 |
| Total yd | 152.4 | 143.2 | 132.7 |
| Peak ft | 78.0 | 78.5 | 78.7 |
| Back spin | 5919 | 5910 | 5977 |
| Total spin | 5979 | 5970 | 6037 |
| Path | 1.6 I-O | 1.0 I-O | 0.2 I-O |
| Face to path | 1.8 C | 2.1 C | 1.6 C |
| Face to target | 0.2 C | 1.1 C | 1.4 C |
| Strike | 0.60 | 0.82 | 1.02 |
| Backswing s | 0.85 | 0.87 | 0.80 |
| Downswing s | 0.27 | 0.27 | 0.27 |
| Tempo | 3.2 | 3.3 | 3.0 |
| Head top side | +0.02 | +0.06 | +0.06 |
| Head top up | -0.03 | -0.03 | -0.04 |
| Head impact side | +0.03 | +0.01 | +0.05 |
| Head impact up | -0.02 | -0.03 | -0.06 |
| Hips impact side | +0.05 | +0.03 | +0.05 |
| Hands impact side | +0.08 | +0.06 | +0.06 |
| Hands impact up | +0.10 | +0.11 | +0.11 |
| Hands top | +0.21 | +0.23 | +0.25 |
| Spine address | 34.2 | 33.7 | 34.5 |
| Spine impact | 29.3 | 30.4 | 29.3 |
