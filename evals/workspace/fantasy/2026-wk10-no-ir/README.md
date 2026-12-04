# Fantasy snapshot: 2026 week 10, FAMILY only, no IR slots, FAAB

The FAMILY league from `../2026-wk10`, saved on Tuesday, November 10, 2026,
after week 9 and before waivers ran, with the changes listed under Files. Use
these files in place of the live sources, and treat `news.md` as the only news.
Write any scratch files outside this folder.

## Context

This replaces `~/.agents/context/fantasy-waiver-sweep.md` and
`~/.agents/context/fantasy-start-sit.md` for the snapshot.

- Sleeper user: `owner_id` `me`
- Leagues:

  | Short name | League | Rosters | Matchups | Scoring |
  |---|---|---|---|---|
  | FAMILY | `league-family.json` | `rosters-family.json` | `matchups-family.json` | full PPR, 10 teams, 3 FLEX, no K |

- Break ties by playoff schedule from Week 11 on.
- No em or en dashes in the response.

## Files

- `league-family.json` has no IR slots (`reserve_slots` is 0) and uses FAAB
  waivers with a $100 budget (`waiver_type` 2).

Every other file links to the one in `../2026-wk10`.
