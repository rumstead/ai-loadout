# Swing chain

Every published swing of one club, down the line, pooled across sessions. Each number is the swing's value minus its session's median, so where the phone stood and the day drop out; a session needs 4 values of a measure for it to count. Mixed-club sessions are left out.

The first table ranks each measure against ball speed (sim sessions only) and against strike (larger is toward the toe). Each Sessions column counts the sessions that gave at least one pair to the value on its left. A rank correlation near +1 or -1 means the measure moves with it across swings; near 0 means it does not. It shows what travels together, not what causes what. Takeaway and Halfway level or set are the golfer's labels, 1 for a level or set club and 0 for a hanging one, taken as they are. Swing order is the swing's place in its session: when ball speed climbs with it, warm-up can pass for anything else that changed during the session. Spine loss is degrees stood up from address to impact. It is partly the shoulders turning, so read it beside Hips impact side.

The second table counts swings by takeaway, posture and strike. The takeaway is the golfer's label for the swing's takeaway panel in `takeaway-labels.csv` (columns session, swing, label, side, by, date, and position, `takeaway` when blank or `halfway` for the halfway-back panel). Only rows with `golfer` in the by column count. A swing is hanging when the clubhead is clearly below the hands, level or set otherwise. Takeaway labels count only on sessions processed with the takeaway panel at belt height, from the day they were processed on. A swing labeled unreadable, or not labeled, is counted in its own rows. A count under 10 is marked too few to read.

Each club then repeats both tables for sessions from 2026-10-31 on, when the lessons started.


## 7 iron

86 swings from 5 sessions.

| Measure | With ball speed | Swings | Sessions | With strike | Swings | Sessions |
|---|---|---|---|---|---|---|
| Swing order | +0.12 | 74 | 5 | -0.05 | 70 | 5 |
| Spine loss | -0.18 | 44 | 5 | +0.14 | 42 | 5 |
| Hips impact side | +0.55 | 40 | 5 | +0.21 | 38 | 5 |
| Strike | -0.36 | 70 | 5 |  |  |  |
| Head top side | -0.07 | 48 | 5 | +0.03 | 45 | 5 |
| Head top up | +0.11 | 48 | 5 | -0.09 | 45 | 5 |
| Head impact side | +0.16 | 48 | 5 | +0.08 | 45 | 5 |
| Head impact up | -0.04 | 48 | 5 | +0.12 | 45 | 5 |
| Hands impact side | +0.19 | 48 | 5 | +0.27 | 45 | 5 |
| Hands impact up | -0.13 | 48 | 5 | +0.10 | 45 | 5 |
| Hands top | +0.02 | 48 | 5 | -0.06 | 45 | 5 |
| Spine address | +0.09 | 46 | 5 | -0.02 | 43 | 5 |
| Spine impact | +0.21 | 44 | 5 | -0.11 | 42 | 5 |
| Backswing s | -0.10 | 68 | 5 | +0.05 | 64 | 5 |
| Downswing s | -0.24 | 68 | 5 | +0.08 | 64 | 5 |
| Tempo | +0.15 | 68 | 5 | -0.03 | 64 | 5 |
| Club mph | +0.71 | 74 | 5 | -0.08 | 70 | 5 |
| Ball mph |  |  |  | -0.36 | 70 | 5 |
| Smash | +0.62 | 74 | 5 | -0.58 | 70 | 5 |
| Carry raw yd | +0.95 | 74 | 5 | -0.33 | 70 | 5 |
| Peak ft | +0.48 | 74 | 5 | -0.20 | 70 | 5 |
| Back spin | -0.17 | 74 | 5 | +0.09 | 70 | 5 |
| Path | +0.06 | 72 | 5 | +0.11 | 68 | 5 |
| Face to path | -0.22 | 72 | 5 | +0.15 | 68 | 5 |
| Face to target | -0.14 | 72 | 5 | +0.18 | 68 | 5 |

Posture is lost when the spine stood up more than +0.1 degrees against its session's median, and strike is off when it is more than 0.09 ball diameters from its session's good swings (or from its session's median, in a session with fewer than two good swings). Both cuts are the medians of these swings. Mean strike off is signed, positive toward the toe.

| Takeaway | Posture | Swings | Strike near | Strike off | Mean strike off |
|---|---|---|---|---|---|
| not labeled | kept | 21 | 12 | 9 (too few) | +0.06 |
| not labeled | lost | 21 | 9 (too few) | 12 | +0.13 |

## 7 iron, from 2026-10-31 on

86 swings from 5 sessions.

| Measure | With ball speed | Swings | Sessions | With strike | Swings | Sessions |
|---|---|---|---|---|---|---|
| Swing order | +0.12 | 74 | 5 | -0.05 | 70 | 5 |
| Spine loss | -0.18 | 44 | 5 | +0.14 | 42 | 5 |
| Hips impact side | +0.55 | 40 | 5 | +0.21 | 38 | 5 |
| Strike | -0.36 | 70 | 5 |  |  |  |
| Head top side | -0.07 | 48 | 5 | +0.03 | 45 | 5 |
| Head top up | +0.11 | 48 | 5 | -0.09 | 45 | 5 |
| Head impact side | +0.16 | 48 | 5 | +0.08 | 45 | 5 |
| Head impact up | -0.04 | 48 | 5 | +0.12 | 45 | 5 |
| Hands impact side | +0.19 | 48 | 5 | +0.27 | 45 | 5 |
| Hands impact up | -0.13 | 48 | 5 | +0.10 | 45 | 5 |
| Hands top | +0.02 | 48 | 5 | -0.06 | 45 | 5 |
| Spine address | +0.09 | 46 | 5 | -0.02 | 43 | 5 |
| Spine impact | +0.21 | 44 | 5 | -0.11 | 42 | 5 |
| Backswing s | -0.10 | 68 | 5 | +0.05 | 64 | 5 |
| Downswing s | -0.24 | 68 | 5 | +0.08 | 64 | 5 |
| Tempo | +0.15 | 68 | 5 | -0.03 | 64 | 5 |
| Club mph | +0.71 | 74 | 5 | -0.08 | 70 | 5 |
| Ball mph |  |  |  | -0.36 | 70 | 5 |
| Smash | +0.62 | 74 | 5 | -0.58 | 70 | 5 |
| Carry raw yd | +0.95 | 74 | 5 | -0.33 | 70 | 5 |
| Peak ft | +0.48 | 74 | 5 | -0.20 | 70 | 5 |
| Back spin | -0.17 | 74 | 5 | +0.09 | 70 | 5 |
| Path | +0.06 | 72 | 5 | +0.11 | 68 | 5 |
| Face to path | -0.22 | 72 | 5 | +0.15 | 68 | 5 |
| Face to target | -0.14 | 72 | 5 | +0.18 | 68 | 5 |

Posture is lost when the spine stood up more than +0.1 degrees against its session's median, and strike is off when it is more than 0.09 ball diameters from its session's good swings (or from its session's median, in a session with fewer than two good swings). Both cuts are the medians of these swings. Mean strike off is signed, positive toward the toe.

| Takeaway | Posture | Swings | Strike near | Strike off | Mean strike off |
|---|---|---|---|---|---|
| not labeled | kept | 21 | 12 | 9 (too few) | +0.06 |
| not labeled | lost | 21 | 9 (too few) | 12 | +0.13 |

## driver

8 swings from 1 session.

| Measure | With ball speed | Swings | Sessions | With strike | Swings | Sessions |
|---|---|---|---|---|---|---|
| Swing order | -0.21 | 8 (too few) | 1 | +0.10 | 8 (too few) | 1 |
| Hips impact side | +0.12 | 8 (too few) | 1 | +0.05 | 8 (too few) | 1 |
| Strike | -0.88 | 8 (too few) | 1 |  |  |  |
| Tempo | -0.19 | 8 (too few) | 1 | +0.24 | 8 (too few) | 1 |
| Smash | +0.93 | 8 (too few) | 1 | -0.90 | 8 (too few) | 1 |
| Carry raw yd | +0.98 | 8 (too few) | 1 | -0.86 | 8 (too few) | 1 |
| Path | -0.31 | 8 (too few) | 1 | +0.17 | 8 (too few) | 1 |
| Face to path | +0.26 | 8 (too few) | 1 | -0.12 | 8 (too few) | 1 |

Takeaway, posture and strike: no swing has both a posture and a strike.

## driver, from 2026-10-31 on

8 swings from 1 session.

| Measure | With ball speed | Swings | Sessions | With strike | Swings | Sessions |
|---|---|---|---|---|---|---|
| Swing order | -0.21 | 8 (too few) | 1 | +0.10 | 8 (too few) | 1 |
| Hips impact side | +0.12 | 8 (too few) | 1 | +0.05 | 8 (too few) | 1 |
| Strike | -0.88 | 8 (too few) | 1 |  |  |  |
| Tempo | -0.19 | 8 (too few) | 1 | +0.24 | 8 (too few) | 1 |
| Smash | +0.93 | 8 (too few) | 1 | -0.90 | 8 (too few) | 1 |
| Carry raw yd | +0.98 | 8 (too few) | 1 | -0.86 | 8 (too few) | 1 |
| Path | -0.31 | 8 (too few) | 1 | +0.17 | 8 (too few) | 1 |
| Face to path | +0.26 | 8 (too few) | 1 | -0.12 | 8 (too few) | 1 |

Takeaway, posture and strike: no swing has both a posture and a strike.
