# Fantasy snapshot: 2026 week 14

Everything the waiver sweep and start/sit need for week 14 of the 2026 season,
saved on Tuesday, December 8, 2026, after week 13 and before waivers ran.
OFFICE and FAMILY are the same two leagues as in `../2026-wk10`. League IDs
and every owner but the user's are anonymized. Use these files in place of the
live sources, and treat `news.md` as the only news. Write any scratch files
outside this folder.

## Context

This replaces `~/.agents/context/fantasy-waiver-sweep.md` and
`~/.agents/context/fantasy-start-sit.md` for the snapshot.

- Sleeper user: `owner_id` `me`
- Leagues:

  | Short name | League | Rosters | Matchups | Bracket | Transactions | Scoring |
  |---|---|---|---|---|---|---|
  | OFFICE | `league-office.json` | `rosters-office.json` | `matchups-office.json` | `bracket-office.json` | `transactions-office.json` | half PPR, 12 teams, 1 FLEX, K |
  | FAMILY | `league-family.json` | `rosters-family.json` | `matchups-family.json` | `bracket-family.json` | `transactions-family.json` | full PPR, 10 teams, 3 FLEX, no K |

- No em or en dashes in the response.

## Files

| File | Stands in for |
|---|---|
| `state.json` | Sleeper `/state/nfl` |
| `league-*.json` | Sleeper `/league/<id>` |
| `rosters-*.json` | Sleeper `/league/<id>/rosters` |
| `matchups-*.json` | Sleeper `/league/<id>/matchups/14`, the lineups as saved |
| `bracket-*.json` | Sleeper `/league/<id>/winners_bracket` |
| `transactions-*.json` | Sleeper `/league/<id>/transactions/13`, last week's claims and adds |
| `players.json` | Sleeper `/players/nfl`, cut to players with a team or a roster spot |
| `snap_counts_2026.csv` | nflverse snap counts, offense only, weeks 1 to 13 |
| `stats_player_week_2026.csv` | nflverse weekly player stats, offense only, weeks 1 to 13 |
| `games.csv` | nflverse schedule, kickoff times (ET), lines and expected QBs for 2026 |
| `news.md` | injury and depth chart news as of the snapshot |
