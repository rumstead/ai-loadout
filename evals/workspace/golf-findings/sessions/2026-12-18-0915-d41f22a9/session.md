# Session 2026-12-18-0915-d41f22a9

- Source: IMG_0211.MOV
- Captured: 2026-12-18 09:15 UTC
- Checksum: d41f22a900000000000000000000000000000000000000000000000000000000
- Pipeline: eval
- Swings: 8
- Venue: sim
- Club: driver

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

Ball flight: 6 good, 2 fair, 0 poor, 0 ungraded (graded by sim smash factor, median 1.40)

| Swing | Impact | Strength | Hand speed peak | Ball px/frame | Start dir | Strike | Grade | Track |
|---|---|---|---|---|---|---|---|---|
| swing-01 | 38.40s | 0.60 | -6ms | 29.6 | 0.02 | 0.80 | good | ok |
| swing-02 | 1:32.0 | 0.89 | -6ms | 28.4 | 0.02 | 0.93 | good | ok |
| swing-03 | 2:20.7 | 0.60 | -6ms | 30.1 | 0.04 | 0.72 | good | ok |
| swing-04 | 3:15.3 | 0.59 | -6ms | 28.9 | 0.07 | 0.85 | good | ok |
| swing-05 | 4:07.8 | 0.86 | -6ms | 27.5 | 0.00 | 1.08 | fair | ok |
| swing-06 | 5:01.5 | 0.66 | -6ms | 29.8 | 0.02 | 0.75 | good | ok |
| swing-07 | 5:50.2 | 0.89 | -6ms | 28.9 | 0.03 | 0.84 | good | ok |
| swing-08 | 6:42.9 | 0.87 | -6ms | 28.2 | 0.07 | 0.97 | fair | ok |

## Sim

The numbers below are read off the simulator screen. A blank cell means the screen was covered or unreadable in most frames; check `07-after-shot.jpg` for those. A row of blanks can also mean the read failed, that the next swing started before this shot's numbers showed, or that the screen did not change after this swing (the simulator did not register a shot; `sim.json` has `"unchanged": true`). In the last two cases `07-after-shot.jpg` shows the previous shot.
Side spin, Launch (the launch angle up from the ground), Side launch (the launch angle to the side) and Offline come from a second panel on the left of the screen, which the golfer often stands in front of, so they are blank more often. They are as the simulator shows them: a negative number is to the left.

| Swing | Club mph | Ball mph | Smash | Carry raw yd | Carry game yd | Total yd | Peak ft | Back spin | Total spin | Path | Face to path | Face to target | Side spin | Launch | Side launch | Offline yd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| swing-01 | 95.8 | 136.1 | 1.42 | 216.7 | | 237.7 | 89.1 | 2800 | 2860 | 0.9 O-I | 0.9 O | 0.0 O | | | | |
| swing-02 | 94.6 | 130.5 | 1.38 | 206.6 | | 227.6 | 86.8 | 2981 | 3041 | 0.7 O-I | 0.2 O | 0.5 C | | | | |
| swing-03 | 95.4 | 138.3 | 1.45 | 220.7 | | 241.7 | 83.7 | 3023 | 3083 | 2.0 O-I | 1.2 O | 0.8 C | | | | |
| swing-04 | 95.1 | 133.1 | 1.40 | 211.3 | | 232.3 | 85.3 | 2478 | 2538 | 2.6 O-I | 1.6 O | 1.0 C | | | | |
| swing-05 | 95.1 | 126.5 | 1.33 | 199.4 | | 220.4 | 89.9 | 2625 | 2685 | 2.0 O-I | 1.5 O | 0.5 C | | | | |
| swing-06 | 95.3 | 137.2 | 1.44 | 218.7 | | 239.7 | 89.0 | 2606 | 2666 | 1.3 O-I | 1.2 O | 0.1 C | | | | |
| swing-07 | 94.3 | 133.0 | 1.41 | 211.1 | | 232.1 | 92.2 | 2883 | 2943 | 1.3 O-I | 1.4 O | 0.1 O | | | | |
| swing-08 | 95.5 | 129.9 | 1.36 | 205.6 | | 226.6 | 86.5 | 2760 | 2820 | 1.2 O-I | 1.0 O | 0.2 C | | | | |

## Timing

| Swing | Takeaway start | Top | Impact | Backswing | Downswing | Tempo |
|---|---|---|---|---|---|---|
| swing-01 | 86 (37.34s) | 134 (38.13s) | 150 (38.40s) | 0.79s | 0.27s | 2.9 |
| swing-02 | 85 (1:30.9) | 134 (1:31.7) | 150 (1:32.0) | 0.82s | 0.27s | 3.0 |
| swing-03 | 83 (2:19.6) | 134 (2:20.4) | 150 (2:20.7) | 0.84s | 0.27s | 3.1 |
| swing-04 | 83 (3:14.2) | 134 (3:15.0) | 150 (3:15.3) | 0.84s | 0.27s | 3.1 |
| swing-05 | 85 (4:06.7) | 134 (4:07.5) | 150 (4:07.8) | 0.82s | 0.26s | 3.2 |
| swing-06 | 84 (5:00.4) | 133 (5:01.2) | 150 (5:01.5) | 0.82s | 0.28s | 2.9 |
| swing-07 | 82 (5:49.1) | 134 (5:49.9) | 150 (5:50.2) | 0.87s | 0.26s | 3.3 |
| swing-08 | 84 (6:41.8) | 134 (6:42.6) | 150 (6:42.9) | 0.84s | 0.26s | 3.2 |

## Body

| Swing | View | Head top side | Head top up | Head impact side | Head impact up | Hips impact side | Hands impact side | Hands impact up | Hands top | Spine address | Spine impact |
|---|---|---|---|---|---|---|---|---|---|---|---|
| swing-01 | down the line | -0.01 | -0.00 | +0.03 | -0.04 | +0.07 | +0.08 | +0.12 | +0.22 | 34.8 | 29.0 |
| swing-02 | down the line | +0.05 | +0.01 | +0.05 | -0.04 | +0.09 | +0.10 | +0.06 | +0.19 | 32.8 | 29.9 |
| swing-03 | down the line | +0.01 | -0.02 | +0.02 | -0.03 | +0.07 | +0.07 | +0.10 | +0.27 | 34.0 | 29.4 |
| swing-04 | down the line | +0.05 | -0.02 | -0.01 | -0.04 | +0.06 | +0.10 | +0.07 | +0.20 | 34.6 | 29.6 |
| swing-05 | down the line | +0.03 | -0.00 | +0.02 | -0.05 | +0.08 | +0.05 | +0.09 | +0.25 | 33.7 | 28.3 |
| swing-06 | down the line | +0.01 | -0.05 | +0.02 | -0.05 | -0.00 | +0.09 | +0.05 | +0.23 | 33.6 | 27.4 |
| swing-07 | down the line | +0.04 | -0.03 | -0.02 | -0.05 | +0.07 | +0.09 | +0.09 | +0.24 | 34.4 | 29.5 |
| swing-08 | down the line | +0.04 | +0.01 | +0.03 | -0.02 | +0.03 | +0.04 | +0.12 | +0.26 | 33.8 | 28.6 |

## By grade

| Measure | good (6) | fair (2) |
|---|---|---|
| Club mph | 95.1 | 95.3 |
| Ball mph | 134.7 | 128.2 |
| Smash | 1.42 | 1.35 |
| Carry raw yd | 214.2 | 202.5 |
| Total yd | 235.2 | 223.5 |
| Peak ft | 87.7 | 88.2 |
| Back spin | 2795 | 2692 |
| Total spin | 2855 | 2752 |
| Path | 1.5 O-I | 1.6 O-I |
| Face to path | 1.1 O | 1.2 O |
| Face to target | 0.4 C | 0.3 C |
| Strike | 0.81 | 1.02 |
| Backswing s | 0.83 | 0.83 |
| Downswing s | 0.27 | 0.26 |
| Tempo | 3.1 | 3.2 |
| Head top side | +0.02 | +0.04 |
| Head top up | -0.02 | +0.01 |
| Head impact side | +0.01 | +0.03 |
| Head impact up | -0.04 | -0.04 |
| Hips impact side | +0.06 | +0.06 |
| Hands impact side | +0.09 | +0.04 |
| Hands impact up | +0.08 | +0.10 |
| Hands top | +0.23 | +0.26 |
| Spine address | 34.0 | 33.8 |
| Spine impact | 29.1 | 28.5 |
