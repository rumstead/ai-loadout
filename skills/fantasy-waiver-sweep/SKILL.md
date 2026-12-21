---
name: fantasy-waiver-sweep
description: Weekly fantasy football waiver sweep for Sleeper leagues. Sets next week's lineup first and fills any hole a bye or injury leaves, then audits the bench, finds role-change pickups that could be league winners (not just trending adds), checks positional depth against upcoming byes, prices each claim from the league's waiver settings, and gives a DEF and K verdict every week. Names at most one add/drop per league plus any DEF, K or QB stream. Use when the user asks to run the waiver sweep, audit their bench, find league winners, decide who to drop for a pickup, or what to claim on waivers in a Sleeper league. Close calls between rostered players belong to fantasy-start-sit. When a request asks for both waivers and start/sit, run this sweep first, then that skill on the lineup, and end with one MOVES table.
license: MIT
compatibility: Needs a shell with curl and Python, network access to api.sleeper.app, github.com and raw.githubusercontent.com, and web search. Sleeper leagues only.
metadata:
  version: "0.5.1" # x-release-please-version
---

# Fantasy Waiver Sweep

Fill next week's lineup first, then find the add that could win a league before everyone else notices, without hollowing out the bench. Trending adds and platform projections are never the reason for a move.

## Context

If `~/.agents/context/fantasy-waiver-sweep.md` exists, read it first. It names the user's Sleeper account and leagues, and anything in it overrides the defaults below. Otherwise take the Sleeper username or user ID from the conversation or memory, and ask for it if neither has one. `context.example.md` shows the fields.

## Data

Fetch everything with `curl` (`-L` for GitHub), save it to disk, and analyze it with Python. Don't print the big files. Never guess the week.

`scripts/sleeper_data.py` (Python standard library, `--help` for usage) covers most of this: `fetch` saves every file below for the given leagues, `stakes` says what this week decides and how many weeks are left, `lineup` shows the user's starters, bench and IR with byes and kickoffs, `lines` gives the week's kickoffs, implied totals and weather, `usage` and `free-agents` give snap, touch and points trends in the league's scoring, `bench-audit` gives each bench player's last 3 games and the droppable criterion he meets, `offense` gives an offense's sacks allowed and giveaways per game for DEF calls, and `defense` gives a defense's own sacks, takeaways and points allowed per game with its league ranks. Every roster, availability, points and giveaway figure comes from its output. Never write your own Python to match players across `players.json`, the rosters and nflverse: the script ties nflverse rows to Sleeper players by `gsis_id`, then full name with suffix plus team, and never by name alone against an inactive player, so neither a retired namesake nor a rostered `Kyle Pitts Sr.` read as `Kyle Pitts` can pass for an available player.

- **Sleeper public API** (`https://api.sleeper.app/v1`):
  - `/state/nfl`: `season` and `week`.
  - `/user/<username>`: `user_id`, when you only have a username.
  - `/user/<user_id>/leagues/nfl/<season>`: the user's leagues. Use the ones the context lists, or all of them.
  - `/league/<id>`: settings, below.
  - `/league/<id>/rosters`: rosters, IR (`reserve`), and per roster `settings.waiver_budget_used` and `settings.waiver_position`. The user's roster is the one whose `owner_id` or `co_owners` has their `user_id`.
  - `/players/nfl`: injury status and depth chart. It is large, fetch it once.
  - `/league/<id>/winners_bracket`: playoff matchups, for `stakes` and `lineup --bracket`.
  - `/league/<id>/transactions/<week>`: last week's waiver claims and free agent adds, for `stakes`.
  - A player or team DEF is available if it is on no roster in that league.
- **nflverse**, the main usage source: `https://github.com/nflverse/nflverse-data/releases/download/snap_counts/snap_counts_<season>.csv` and `https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_<season>.csv`. Match players by name and team, and note that nflverse writes the Rams as `LA` where Sleeper writes `LAR`.
- **Schedule, byes and Vegas lines**: `https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv`. A team is on bye in a week it has no game. `spread_line` is from the home team's side: home implied total = `total_line`/2 + `spread_line`/2, away = `total_line`/2 - `spread_line`/2. The `roof` and `wind` columns cover weather, and `home_qb_name` and `away_qb_name` show the expected starting QBs.
- **News** (web search and fetch): injuries, practice reports, depth-chart moves.

Read each league's format from `/league/<id>`:

| Field | Meaning |
|---|---|
| `total_rosters` | league size |
| `roster_positions` | starting slots, whether there is a K or DEF slot, and bench size (`BN` count) |
| `scoring_settings.rec` | 1 is full PPR, 0.5 half, 0 standard |
| `settings.type` | 0 redraft, 1 keeper, 2 dynasty. `max_keepers` can be nonzero in a redraft league, ignore it |
| `settings.waiver_type` | 2 FAAB, 0 rolling priority, 1 reverse standings |
| `settings.waiver_budget`, `settings.waiver_bid_min` | FAAB budget and minimum bid. Remaining budget is `waiver_budget` minus the roster's `waiver_budget_used` |
| `settings.reserve_slots`, `settings.reserve_allow_out`, `settings.reserve_allow_doubtful` | IR slots, and whether Out or Doubtful players may use them |
| `settings.playoff_week_start` | first playoff week |

In a keeper or dynasty league, weigh next season too: a young player with a growing role is worth more than this week's points suggest.

## Process

Run `scripts/sleeper_data.py` for the rosters, availability, points and giveaways in every step below. Your own Python is only for what it has no command for, and never for matching players.

If the request also asks who to start ("start sit waivers", "set my lineup and run waivers"), finish steps 1 to 7, then invoke the `fantasy-start-sit` skill for the close lineup calls before writing the output, and write one answer for both.

0. **Stakes.** Run `stakes` for each league with its bracket and last week's transactions. It prints the playoff race (a spot or bye clinched, not clinched or out of reach) or the playoff round with its weeks and opponent, and how many weeks are left. Those weeks are the horizon for every comparison below. In the last regular-season week with a spot or bye not clinched, and in a playoff round, this week's points come first.
1. **Next week's lineup.** Fill every starting slot with the user's best healthy players who aren't on bye. A slot left empty, or filled only by a player who is Out, is a hole. Before dropping anyone, move each Out player to an open IR slot the league allows, which opens a roster spot for free. A hole fill is the league's one add for the week and the headline, ahead of any upside add. In a playoff week, pass `--bracket` to `lineup`, since Sleeper's matchups can keep the regular-season pairing. Then, even when no starter changes, put the earliest kickoffs in the RB, WR and TE slots and the latest in FLEX, so a late scratch can still be replaced from any position.
2. **Bench audit.** For each bench player, check the snap and touch trend over the last 2 to 3 games, any path to more work, and health. `bench-audit` prints the trend and status and flags the criteria below, so confirm each flag against the news. The result is the droppable set: players whose role shrank two straight weeks, who are buried with no path to more work, or who are injured with no timeline. The backup to a lead back is not buried: the starter's injury is his path, and that upside is what an add has to beat. Pass `--games` so it also flags an idle backup QB or TE, whose starter is healthy, plays every remaining week and outscored him. He scores only if the starter gets hurt, so he is droppable, and dropping him doesn't leave the position thin.
3. **Depth vs. byes.** Over the next 3 weeks, flag any position with no healthy backup in a `Week N:` bullet. A missing backup is filled the week the starter is out, never with this week's add.
4. **Candidates.** Screen nflverse for available players with a +20-point snap jump or rising targets or carries, then check the news for starters lost to injury. Strength of signal: starter out for the season, then a snap jump, then next man up behind a fragile starter. For a hole, line up the top three available players at that position and compare their fantasy points per game over their last 4 games in the league's scoring, their team's implied total, and their health, including the QB throwing to them. Snap share breaks ties and never outranks points.
5. **Decide.** The drop comes from step 2's droppable set, unless an IR move from step 1 opens the spot, and only a lineup hole may reach past the set to the weakest bench spot. An open roster spot, an empty bench slot or one an IR move opened, needs no drop: fill it with the best candidate from step 4 that clears the bar, a handcuff to a lead back included. With no open spot, an empty set and no lineup hole is "No move", however good the wire looks. Decide whether the add starts this week, on the evidence `fantasy-start-sit` uses, since step 6 prices from that answer. When more than one player is droppable, drop the one least likely to score for the user within the horizon: an idle backup before an injured player who may return inside it. Add only if the candidate clearly beats the player he replaces. Positional balance beats player value: never drop from a thin position to add to a deep one, and a swap within a position (an RB for an RB) needs a lead-role takeover. "No move" is fine. A pick that barely clears the bar, here or in step 7, is a toss-up: say so in its first bullet. When the user challenges a pick, re-rank every candidate from the same table, then name the new fact that changes the answer or hold the pick.
6. **Price it.**
   - FAAB, before the last regular-season week: 1 to 3% of the budget for a one-week hole fill, 1 to 5% for a stash, 30 to 50% only for a lead-role takeover. Never bid below `waiver_bid_min`.
   - Rolling priority or reverse standings: spend priority only on a lead-role takeover or a hole no free agent can fill, otherwise wait for free agency.
   - Within four weeks of `playoff_week_start`, break ties by playoff schedule.
   - FAAB from the last regular-season week on: money left after the season buys nothing, but it can still buy a playoff injury replacement. Bid up to half of what's left for an add who starts this week, a lead-role takeover included, at most a third for a toss-up start or a depth add, and keep at least a third of what's left. Never bid below `waiver_bid_min`.
   - Rolling priority or reverse standings in the playoffs: priority has little left to buy, so spend it on any add that clears step 5.
7. **DEF, K and QB.** Give a DEF verdict every week in leagues with a DEF slot and a K verdict in leagues with a K slot, even when the answer is to keep the starter. Check QB only when the user's starter is hurt or on bye. Compare the starter's upcoming matchup with the best available option.
   - **DEF:** a lower opponent implied total is better, plus the opposing offense's sacks allowed and giveaways per game this season. Compute both for the current DEF's opponent and each candidate's from `stats_player_week`, summed over the offense's players and divided by its games played: sacks allowed is `sacks_suffered`, and giveaways are `passing_interceptions` plus every `*_fumbles_lost` column. Injuries carry the most weight. Check the opposing offense for a backup QB starting (`games.csv` QB names plus the news), missing offensive linemen, and a missing WR1 or RB1. Check the user's own defense for missing pass rushers and corners. A backup QB start clears the bar even with a smaller implied-total gap. Then rate each defense itself with `defense`: a weak opponent is half the call, and a DEF that `defense` flags `bottom third` streams only against a backup QB. Never stream a DEF that faces the user's starting QB. If it is the best on the numbers, name the conflict in the DEF line and take the next one.
   - **K:** a higher team implied total is better, plus a dome or low wind. Downgrade a kicker whose own QB or top receiver is out.
   - **QB:** when streaming, look for an opposing defense missing its top pass rusher or corners.
   - Recommend a swap only for a clear gap, roughly 4 or more points of implied total, a major injury edge, or a giveaway rate at least double the current opponent's. The swap is one for one (drop the current DEF, K or QB), unless a roster spot is still open after step 5's add and any IR moves: then the stream takes the open spot, the current one moves to the bench for a later week, and nobody is dropped. Count the spots before writing the MOVES table. FAAB: bid 1 to 3% of the budget. Rolling priority or reverse standings: never spend priority on a DEF or K stream, and on a QB stream only when the starter is out for more than one week. Waivers clear before the week's games, so the stream is a free agent pickup once waivers clear, with the next-best option named in case someone claims it.

## Output

The reader is on a phone and should get the answer in 30 seconds. Use plain text and this exact shape. The example shows the format only, with players from a past week and made-up league names. Each league goes by its short name from the context, or its Sleeper name in capitals.

```
Subject: Waiver sweep Wk 8: add Jaydon Blue (OFFICE), Mason Taylor for the TE hole (FAMILY)

OFFICE: Add Jaydon Blue (RB, PHI) over Tyjae Spears, drop TreVeyon Henderson. Bid \$30 of \$74.
- Barkley (back) is tracking to miss Sunday, and Blue is the Eagles' only healthy RB.
- Spears splits the Titans' work with Pollard.
- Henderson has played 16 to 24% of snaps three weeks running.
- Risk: if Barkley plays, Blue is a \$30 handcuff.
DEF: Stream Jaguars over Bengals, bid \$2 (Colts start a backup QB; implied 17 vs 26; giveaways 1.8 vs 0.9 a game; sacks plus takeaways 3.4 vs 2.9 a game).
K: Keep Bass (Bills implied 27, best available 23).

FAMILY: Add Mason Taylor (TE, NYJ) over Zach Ertz, Hunter Henry to IR, no drop. Use priority #2.
- Kittle is on bye and Taylor has averaged 9 points over his last four games.
- Ertz plays more snaps but his QB is a backup this week.
- Risk: Taylor's targets dipped to 2 last week.
- Week 10: no healthy RB backup when Swift is on bye.
DEF: Keep Steelers (Browns implied 17 with 1.6 giveaways a game, sacks plus takeaways 4.1 vs 3.2 a game, no free agent better on either).

WATCH: Breece Hall (quad, week to week), Dylan Sampson (CLE, Judkins handcuff).

Sources: bleedinggreennation.com/..., pff.com/...

MOVES
| League | Move | Player | Price | By |
|---|---|---|---|---|
| OFFICE | Add | Jaydon Blue (RB, PHI) | \$30 | Wed waivers |
| OFFICE | Drop | TreVeyon Henderson (RB, NE) | | Wed waivers |
| OFFICE | Add | Jaguars (DEF) | \$2 | Wed waivers |
| OFFICE | Drop | Bengals (DEF) | | Wed waivers |
| FAMILY | IR | Hunter Henry (TE, NE) | | now |
| FAMILY | Add | Mason Taylor (TE, NYJ) | priority #2 | Wed waivers |
| FAMILY | Start | Mason Taylor (TE, NYJ) at TE | | Sun 1:00 PM ET |
| FAMILY | Bench | George Kittle (TE, SF) | | Sun 1:00 PM ET |
```

Rules:
- The subject line carries the headline move.
- Each league gets one headline line, then at most 4 bullets. Each bullet is one sentence, with at most one number.
- In the last regular-season week with a spot or bye not clinched, and in a playoff round, add one `Stakes:` line after the bullets, as in `Stakes: semifinal, weeks 14 and 15 scored as one total, against roster 5.` or `Stakes: last regular-season week, playoff spot not clinched.`
- A lineup hole is the headline: add the fill and name any IR move in the same line.
- An `Add` headline names the runner-up with `over`: the best option the pick beat for the same spot.
- Always include exactly one `Risk:` bullet. Add a `Week N:` bullet only for a depth gap in a later week.
- Every league gets one `DEF:` line if it has a DEF slot and one `K:` line if it has a K slot: `Keep <current> (<why, with implied totals>)` or `Stream <new> over <current>, <price> (<why, with implied totals>)`, where the price in a rolling-priority league is `free agency after waivers clear`. A DEF line also gives both opponents' giveaways per game (interceptions plus fumbles lost, not sacks), written `giveaways <A> vs <B> a game`, where A is the opponent of the DEF you start and B the opponent of the one you don't. It also gives both defenses' own sacks plus takeaways per game from `defense`, written `sacks plus takeaways <A> vs <B> a game`, where A is the DEF you start and B the one you don't. Add a `QB:` line in the same shape only when the starter is hurt or on bye.
- With only IR moves, the headline is exactly `<LEAGUE>: No add. <players> to IR.` With no move at all, it is exactly `<LEAGUE>: No move.`, with nothing after the period. A slot move from step 1 alone keeps that headline and still gets its rows in `MOVES`. Either way, the reason goes in one bullet below it.
- End with `MOVES` and a table of every roster move from the lines above, one row each for an IR move, add or drop, in the order to make them, then a `Start` row and a `Bench` row for each lineup change step 1 made, including each hole an add fills, and a `Start` row alone for a starter it moved between slots. One player per row, and a `Start` row's player always ends with ` at <slot>`, as in `Mason Taylor (TE, NYJ) at TE`. Leave out keeps and WATCH players. With no moves in any league, write `MOVES: none.` instead, but a slot move from step 1 is a move.
- `By` is the deadline. An IR move is `now`. A claim and its drop are the league's waiver run, `Wed waivers` unless the league or the user says otherwise (Wednesday is Sleeper's default), and a free-agent stream is `after waivers`. A `Start` or `Bench` row is the earlier kickoff of the two players in that swap, the one going in and the one coming out, as day, time and ET, from `games.csv` (a player on bye has none). Other players in the lineup don't count. A `Start` row alone is due by the earliest kickoff among the players whose slots change.
- When `fantasy-start-sit` runs after this sweep for the same request, the answer ends with one table: this sweep's IR, Add and Drop rows, then start-sit's `Start` and `Bench` rows in place of all of this sweep's for that league.
- No headings, numbered sections, banners, nested lists or bench rankings.
- At most 3 sources, and only news articles (full URLs). Never list API or data URLs. Sources go just before `MOVES`.
- Mention a data problem (stale nflverse week, blocked site) only if it changed a call, in one line just before Sources.
- Never make roster moves. If Sleeper is unreachable, say so in two lines naming the host that failed.
