#!/usr/bin/env python3
"""Fetch and summarize Sleeper and nflverse data for the fantasy skills.

The canonical copy lives in shared/fantasy/ of the ai-loadout repo, and
shared/sync.sh copies it into each fantasy skill's scripts/ folder so every
skill ships with it. Edit the canonical copy, then run shared/sync.sh.

Standard library only. Every command but fetch reads local files, so it runs
the same against a live fetch or a saved snapshot.

    sleeper_data.py fetch --out DIR --league ID [--league ID ...]
    sleeper_data.py lines --games games.csv --season 2026 --week 10
    sleeper_data.py stakes --league L.json --rosters R.json --week 14 --owner USER_ID \\
        [--bracket B.json] [--transactions T.json]
    sleeper_data.py lineup --league L.json --rosters R.json --matchups M.json \\
        --players players.json --games games.csv --week 10 --owner USER_ID [--bracket B.json]
    sleeper_data.py usage --stats S.csv --snaps N.csv --players players.json \\
        --rec 0.5 --name "Breece Hall" [--name ...] [--since 5]
    sleeper_data.py free-agents --stats S.csv --snaps N.csv --players players.json \\
        --rosters R.json --games games.csv --season 2026 --week 10 --rec 1
    sleeper_data.py offense --stats S.csv --team NYJ [--team ...]
    sleeper_data.py defense --stats S.csv --games games.csv --team BAL [--team ...]
    sleeper_data.py bench-audit --league L.json --rosters R.json --players players.json \\
        --stats S.csv --snaps N.csv --week 10 --owner USER_ID [--games games.csv]
"""

import argparse
import csv
import datetime
import json
import math
import os
import re
import sys
import urllib.request

SLEEPER = "https://api.sleeper.app/v1"
NFLVERSE = "https://github.com/nflverse/nflverse-data/releases/download"
GAMES_CSV = "https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv"

# nflverse team codes that differ from Sleeper's.
TEAM_ALIASES = {"LA": "LAR"}
SUFFIXES = {"jr", "sr", "ii", "iii", "iv", "v"}
SKILL_POSITIONS = ("QB", "RB", "WR", "TE")
UNAVAILABLE = {"Out", "IR", "PUP", "Sus", "NA", "Doubtful"}
INJURED = {"Out", "IR", "PUP"}


def team_code(team):
    return TEAM_ALIASES.get(team, team)


def name_tokens(name, keep_suffix=True):
    tokens = re.sub(r"[^a-z0-9 ]", "", (name or "").lower().replace("-", " ")).split()
    if not keep_suffix:
        tokens = [t for t in tokens if t not in SUFFIXES]
    return " ".join(tokens)


class PlayerIndex:
    """Maps nflverse rows to Sleeper player IDs.

    Order: gsis_id, then full name with suffix plus team, then name without
    suffix plus team, then a name that is unique among active players (a
    player traded since the game). Inactive players and players without a team
    never match by name, so a retired "Kenneth Walker" can't stand in for
    Kenneth Walker III.
    """

    def __init__(self, players):
        self.players = players
        self.by_gsis = {}
        self.by_name_team = {}
        self.by_name = {}
        for pid, p in players.items():
            gsis = (p.get("gsis_id") or "").strip()
            if gsis:
                self.by_gsis[gsis] = pid
            if not (p.get("active") and p.get("team") and p.get("full_name")):
                continue
            for key in {name_tokens(p["full_name"]), name_tokens(p["full_name"], keep_suffix=False)}:
                self.by_name_team.setdefault((key, p["team"]), []).append(pid)
                self.by_name.setdefault(key, []).append(pid)

    def match(self, name, team=None, gsis=None):
        if gsis and gsis in self.by_gsis:
            return self.by_gsis[gsis]
        team = team_code(team) if team else None
        for keep in (True, False):
            key = name_tokens(name, keep)
            hits = self.by_name_team.get((key, team), []) if team else []
            if len(hits) == 1:
                return hits[0]
        for keep in (True, False):
            hits = self.by_name.get(name_tokens(name, keep), [])
            if len(hits) == 1:
                return hits[0]
        return None


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def fantasy_points(row, rec):
    """nflverse fantasy_points is standard scoring; add rec per reception."""
    return fnum(row.get("fantasy_points")) + rec * fnum(row.get("receptions"))


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def read_json(path):
    with open(path) as f:
        return json.load(f)


def week_games(games, season, week):
    return [g for g in games if g["season"] == str(season) and g["week"] == str(week) and g["game_type"] == "REG"]


def implied(game):
    total, spread = fnum(game["total_line"]), fnum(game["spread_line"])
    home = total / 2 + spread / 2
    return total - home, home


def kickoff(game):
    """'Sun 1:00 PM ET' from nflverse gameday and gametime, which are Eastern."""
    day = datetime.date.fromisoformat(game["gameday"])
    if not game.get("gametime"):
        return f"{day.strftime('%a')} (time unknown)"
    hour, minute = (int(x) for x in game["gametime"].split(":"))
    clock = datetime.time(hour, minute).strftime("%I:%M %p").lstrip("0")
    return f"{day.strftime('%a')} {clock} ET"


def schedule(games, season, week):
    """Team -> (opponent, home, kickoff, game) for the week, plus bye teams."""
    by_team = {}
    teams = set()
    for g in games:
        if g["season"] == str(season):
            teams.update((team_code(g["home_team"]), team_code(g["away_team"])))
    for g in week_games(games, season, week):
        home, away = team_code(g["home_team"]), team_code(g["away_team"])
        by_team[home] = (away, True, kickoff(g), g)
        by_team[away] = (home, False, kickoff(g), g)
    return by_team, sorted(teams - set(by_team))


def get(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": "fantasy-skills"})
    with urllib.request.urlopen(req, timeout=120) as resp, open(path, "wb") as out:
        out.write(resp.read())
    print(f"saved {path}")


def cmd_fetch(args):
    os.makedirs(args.out, exist_ok=True)
    state_path = os.path.join(args.out, "state.json")
    get(f"{SLEEPER}/state/nfl", state_path)
    state = read_json(state_path)
    season = state["season"]
    week = args.week or state["week"]
    print(f"season {season} week {week}")
    players_path = os.path.join(args.out, "players.json")
    fresh = os.path.exists(players_path) and (
        datetime.datetime.now().timestamp() - os.path.getmtime(players_path) < 12 * 3600
    )
    if not fresh:
        get(f"{SLEEPER}/players/nfl", players_path)
    for lid in args.league:
        get(f"{SLEEPER}/league/{lid}", os.path.join(args.out, f"league-{lid}.json"))
        get(f"{SLEEPER}/league/{lid}/rosters", os.path.join(args.out, f"rosters-{lid}.json"))
        get(f"{SLEEPER}/league/{lid}/users", os.path.join(args.out, f"users-{lid}.json"))
        get(f"{SLEEPER}/league/{lid}/matchups/{week}", os.path.join(args.out, f"matchups-{lid}.json"))
        get(f"{SLEEPER}/league/{lid}/winners_bracket", os.path.join(args.out, f"bracket-{lid}.json"))
        get(f"{SLEEPER}/league/{lid}/transactions/{max(week - 1, 1)}",
            os.path.join(args.out, f"transactions-{lid}.json"))
    get(GAMES_CSV, os.path.join(args.out, "games.csv"))
    get(f"{NFLVERSE}/snap_counts/snap_counts_{season}.csv", os.path.join(args.out, f"snap_counts_{season}.csv"))
    get(f"{NFLVERSE}/stats_player/stats_player_week_{season}.csv",
        os.path.join(args.out, f"stats_player_week_{season}.csv"))


def cmd_lines(args):
    games = read_csv(args.games)
    for g in sorted(week_games(games, args.season, args.week), key=lambda g: (g["gameday"], g["gametime"])):
        away_pts, home_pts = implied(g)
        away, home = team_code(g["away_team"]), team_code(g["home_team"])
        print(
            f"{kickoff(g):<16} {away} {away_pts:.1f} @ {home} {home_pts:.1f}"
            f" | spread {g['spread_line']} total {g['total_line']}"
            f" | roof {g['roof'] or '?'} wind {g['wind'] or '-'} temp {g['temp'] or '-'}"
            f" | QBs {g['away_qb_name']} @ {g['home_qb_name']}"
        )
    _, byes = schedule(games, args.season, args.week)
    print("BYE: " + (", ".join(byes) or "none"))


def describe(pid, players, sched):
    p = players.get(pid)
    if not p:
        return f"{pid} (DEF)" if pid.isalpha() else pid
    team = pid if p.get("position") == "DEF" or pid.isalpha() else p.get("team")
    opp = sched.get(team)
    if not team:
        team, game = "no team", "no game"
    elif opp:
        game = f"vs {opp[0]}" if opp[1] else f"@ {opp[0]}"
    else:
        game = "BYE"
    when = opp[2] if opp else ""
    status = p.get("injury_status") or ""
    name = p.get("full_name") or f"{p.get('first_name', '')} {p.get('last_name', '')}".strip()
    return f"{name} ({p.get('position')}, {team}) {game} {when} {status}".rstrip()


def owned_roster(rosters, owner):
    mine = next(
        (r for r in rosters if r.get("owner_id") == owner or owner in (r.get("co_owners") or [])), None
    )
    if not mine:
        sys.exit(f"no roster owned by {owner}")
    return mine


def playoff_spans(league, bracket):
    """Playoff round -> the weeks it spans. playoff_round_type 0 is one week a
    round, 1 a two-week final, and 2 two weeks a round."""
    s = league["settings"]
    teams = s.get("playoff_teams") or 2
    rounds = max((m["r"] for m in bracket or []), default=max(1, math.ceil(math.log2(teams))))
    kind, week, spans = s.get("playoff_round_type", 0), s.get("playoff_week_start") or 15, {}
    for r in range(1, rounds + 1):
        n = 2 if kind == 2 or (kind == 1 and r == rounds) else 1
        spans[r] = list(range(week, week + n))
        week += n
    return spans


def round_name(r, rounds, place):
    if place and place != 1:
        return f"game for place {place}"
    return {0: "final", 1: "semifinal", 2: "quarterfinal"}.get(rounds - r, f"round {r}")


def playoff_match(bracket, roster_id, r):
    """The roster's match in round r and its opponent's roster ID, which is
    None until the match feeding that spot is decided."""
    for m in bracket or []:
        if m["r"] == r and roster_id in (m.get("t1"), m.get("t2")):
            return m, m.get("t2") if m.get("t1") == roster_id else m.get("t1")
    return None, None


def cmd_lineup(args):
    league = read_json(args.league)
    rosters = read_json(args.rosters)
    matchups = read_json(args.matchups)
    players = read_json(args.players)
    sched, byes = schedule(read_csv(args.games), league.get("season", args.season), args.week)
    mine = owned_roster(rosters, args.owner)
    me = next(m for m in matchups if m["roster_id"] == mine["roster_id"])
    opp = next((m for m in matchups if m["matchup_id"] == me["matchup_id"] and m["roster_id"] != me["roster_id"]), None)
    slots = league["roster_positions"]
    print(f"{league.get('name')}: rec {league['scoring_settings'].get('rec')} | slots {' '.join(slots)} | BYE {', '.join(byes)}")
    if args.week >= (league["settings"].get("playoff_week_start") or 15):
        # In playoff weeks Sleeper's matchups can keep the regular-season pairing.
        if args.bracket:
            bracket = read_json(args.bracket)
            r = next((r for r, weeks in playoff_spans(league, bracket).items() if args.week in weeks), None)
            _, opp_id = playoff_match(bracket, mine["roster_id"], r)
            opp = next((m for m in matchups if m["roster_id"] == opp_id), None)
            if not opp:
                print("no playoff opponent set this week: a bye, out of the bracket, or waiting on another match")
        else:
            print("playoff week: pass --bracket, the matchups pairing may not be the playoff opponent")
    for label, m in (("ME", me), ("OPPONENT", opp)):
        if not m:
            continue
        roster = next(r for r in rosters if r["roster_id"] == m["roster_id"])
        reserve = set(roster.get("reserve") or [])
        s = roster.get("settings", {})
        print(f"\n{label} roster {m['roster_id']} ({s.get('wins', 0)}-{s.get('losses', 0)})")
        starters = m["starters"]
        for slot, pid in zip(slots, starters):
            print(f"  {slot:<10} {describe(pid, players, sched) if pid != '0' else 'EMPTY'}")
        for pid in m["players"]:
            if pid not in starters:
                print(f"  {'IR' if pid in reserve else 'BN':<10} {describe(pid, players, sched)}")


def cmd_stakes(args):
    """What this week decides, how many weeks are left, and how the league uses waivers."""
    league = read_json(args.league)
    rosters = read_json(args.rosters)
    bracket = read_json(args.bracket) if args.bracket else []
    s = league["settings"]
    mine = owned_roster(rosters, args.owner)
    spans = playoff_spans(league, bracket)
    start, last = spans[1][0], spans[max(spans)][-1]
    teams = s.get("playoff_teams") or 0
    byes = 2 ** math.ceil(math.log2(teams)) - teams if teams > 1 else 0
    per_round = {0: "one week a round", 1: "one week a round, two-week final", 2: "two weeks a round"}
    print(f"{league.get('name')}: {league['total_rosters']} teams, {teams} make the playoffs"
          f"{f' ({byes} byes)' if byes else ''}, playoffs weeks {start} to {last},"
          f" {per_round.get(s.get('playoff_round_type', 0), 'unknown round length')}")
    if (s.get("divisions") or 0) > 1:
        print(f"{s['divisions']} divisions: division winners may take playoff spots, which this does not model")

    def pts(r):
        st = r["settings"]
        return st.get("fpts", 0) + st.get("fpts_decimal", 0) / 100

    def wins_of(r):
        st = r["settings"]
        return st.get("wins", 0) + st.get("ties", 0) / 2

    def record(r):
        st = r["settings"]
        ties = f"-{st['ties']}" if st.get("ties") else ""
        return f"{st.get('wins', 0)}-{st.get('losses', 0)}{ties}"

    if args.week > last:
        print(f"Week {args.week}: the season is over")
    elif args.week < start:
        left = start - args.week
        per_week = 2 if s.get("league_average_match") else 1
        gain = per_week * left
        table = sorted(rosters, key=lambda r: (wins_of(r), pts(r)), reverse=True)
        seed = 1 + table.index(mine)
        wins = wins_of(mine)
        last_week = "the last regular-season week" if left == 1 else f"{left} regular-season weeks left"
        results = "a game and the league median" if per_week == 2 else "one game"
        print(f"Week {args.week}: {last_week}, each worth {results}")
        print(f"You: roster {mine['roster_id']}, {record(mine)}, {pts(mine):.2f} points, seed {seed}")
        others = [r for r in rosters if r is not mine]
        catch = [r for r in table if r is not mine and wins_of(r) + gain >= wins]
        ahead = [r for r in others if wins_of(r) > wins + gain]

        def race(label, spots):
            if len(catch) < spots:
                return f"{label}: clinched"
            if len(ahead) >= spots:
                return f"{label}: out of reach"
            return f"{label}: not clinched"

        if teams:
            print(race(f"Playoff spot (top {teams})", teams))
        if byes:
            print(race(f"Bye (top {byes})", byes))
        if teams and catch:
            print(f"Teams that can finish with {wins:g} wins or more (Sleeper breaks ties on points for):")
            for r in catch:
                print(f"  roster {r['roster_id']} {record(r)}, {pts(r):.2f} points, up to {wins_of(r) + gain:g} wins")
        print(f"Weeks left: up to {last - args.week + 1}, this week through week {last}")
    elif not bracket:
        print(f"Week {args.week}: a playoff week, pass --bracket for the user's round and opponent")
        print(f"Weeks left: up to {last - args.week + 1}, this week through week {last}")
    else:
        r = next(r for r, weeks in spans.items() if args.week in weeks)
        weeks = spans[r]
        match, opp = playoff_match(bracket, mine["roster_id"], r)
        when = f"weeks {weeks[0]} and {weeks[1]} scored as one total" if len(weeks) == 2 else f"week {weeks[0]}"
        if match:
            name = round_name(r, max(spans), match.get("p"))
            if opp:
                rival = next(x for x in rosters if x["roster_id"] == opp)
                vs = f"opponent roster {opp} ({record(rival)}, {pts(rival):.2f} points)"
            else:
                feeder = (match.get("t1_from") if match.get("t1") is None else match.get("t2_from")) or {}
                vs = f"opponent is the {'winner' if 'w' in feeder else 'loser'} of match {next(iter(feeder.values()), '?')}"
            print(f"Week {args.week}: {name}, {when}, {vs}")
        elif any(playoff_match(bracket, mine["roster_id"], later)[0] for later in spans if later > r):
            print(f"Week {args.week}: bye in round {r} ({when})")
        else:
            print(f"Week {args.week}: not in a playoff match in round {r} ({when})")
        print(f"Weeks left: up to {last - args.week + 1}, this week through week {last}")

    if s.get("waiver_type") == 2:
        budget = s.get("waiver_budget", 0)
        left = sorted(((budget - r["settings"].get("waiver_budget_used", 0), r["roster_id"]) for r in rosters), reverse=True)
        mine_left = budget - mine["settings"].get("waiver_budget_used", 0)
        print(f"Waivers: FAAB, you have ${mine_left} of ${budget}; most left: "
              + ", ".join(f"roster {rid} ${amt}" for amt, rid in left[:4]))
    else:
        order = sorted(rosters, key=lambda r: r["settings"].get("waiver_position", 99))
        kind = "rolling priority" if s.get("waiver_type") == 0 else "reverse standings"
        ahead_of_me = [f"roster {r['roster_id']}" for r in order[: order.index(mine)]]
        print(f"Waivers: {kind}, you are #{mine['settings'].get('waiver_position')} of {len(rosters)}"
              + (f", behind {', '.join(ahead_of_me)}" if ahead_of_me else ""))
    if args.transactions:
        tx = read_json(args.transactions)
        claims = [t for t in tx if t.get("type") == "waiver"]
        won = sum(1 for t in claims if t.get("status") == "complete")
        adds = sum(1 for t in tx if t.get("type") == "free_agent" and t.get("status") == "complete" and t.get("adds"))
        print(f"Last week: waiver claims {len(claims)} ({won} won), free agent adds {adds}")


def snap_keys(name, week, team):
    """Keys that join a stats row to its snap row.

    The two nflverse files spell names differently ("DJ Moore" and "D.J. Moore",
    "Deebo Samuel Sr." and "Deebo Samuel", "Kenny Gainwell" and "Kenneth
    Gainwell"), so the first key drops punctuation and suffixes and the second
    is first initial plus last name.
    """
    tokens = name_tokens(name, keep_suffix=False).split()
    key = (week, team_code(team))
    if not tokens:
        return key + ("",), None
    return key + (" ".join(tokens),), key + (tokens[0][0], tokens[-1])


class SnapIndex:
    def __init__(self, snaps):
        self.full = {}
        self.initial = {}
        for r in snaps:
            full, initial = snap_keys(r["player"], int(r["week"]), r["team"])
            self.full[full] = r
            if initial:
                self.initial.setdefault(initial, []).append(r)

    def pct(self, name, week, team):
        full, initial = snap_keys(name, week, team)
        row = self.full.get(full)
        if row is None and initial and len(self.initial.get(initial, [])) == 1:
            row = self.initial[initial][0]
        return fnum(row["offense_pct"]) if row else None


def usage_rows(stats, snaps, index, since=1, until=None):
    """Regular-season stat rows from week `since` up to but not including `until`."""
    snap = SnapIndex(snaps)
    for r in stats:
        week = int(r["week"])
        if r.get("season_type", "REG") != "REG" or week < since or (until and week >= until):
            continue
        pid = index.match(r["player_display_name"], r["team"], r.get("player_id"))
        yield pid, week, r, snap.pct(r["player_display_name"], week, r["team"])


def cmd_usage(args):
    players = read_json(args.players)
    index = PlayerIndex(players)
    stats, snaps = read_csv(args.stats), read_csv(args.snaps)
    wanted = {}
    for label in args.name:
        name, _, team = label.partition("@")
        pid = index.match(name, team or None)
        if pid:
            wanted[pid] = label
        else:
            print(f"== {label}: no Sleeper player matched, try the full name or name@TEAM")
    rows = {}
    for pid, week, r, pct in usage_rows(stats, snaps, index, args.since):
        if pid in wanted:
            rows.setdefault(pid, []).append((week, r, pct))
    for pid, label in wanted.items():
        p = players[pid]
        print(f"== {p.get('full_name', label)} ({p.get('position', '?')}, {p.get('team', '?')}) {p.get('injury_status') or ''}")
        for week, r, pct in sorted(rows.get(pid, []), key=lambda x: x[0]):
            snap = f"{pct * 100:.0f}%" if pct is not None else "?"
            print(
                f"  wk{week:>2} v {team_code(r['opponent_team']):<3} snap {snap:>4}"
                f" car {int(fnum(r['carries'])):>2} rush {int(fnum(r['rushing_yards'])):>4}"
                f" tgt {int(fnum(r['targets'])):>2} share {fnum(r['target_share']):.2f}"
                f" rec {int(fnum(r['receptions'])):>2} yds {int(fnum(r['receiving_yards'])):>4}"
                f" td {int(fnum(r['rushing_tds']) + fnum(r['receiving_tds']) + fnum(r['passing_tds']))}"
                f" pass {r['completions']}/{r['attempts']} {r['passing_yards']} int {r['passing_interceptions']}"
                f" | pts {fantasy_points(r, args.rec):.1f}"
            )
        if pid not in rows:
            print(f"  no regular-season games since week {args.since}")


def cmd_free_agents(args):
    players = read_json(args.players)
    index = PlayerIndex(players)
    rostered = set()
    for path in args.rosters:
        for r in read_json(path):
            rostered.update(r.get("players") or [])
    sched, byes = schedule(read_csv(args.games), args.season, args.week)
    games = {}
    for pid, week, r, pct in usage_rows(read_csv(args.stats), read_csv(args.snaps), index, until=args.week):
        if pid and pid not in rostered and r["position"] in SKILL_POSITIONS:
            games.setdefault(pid, []).append((week, r, pct))
    for pos in args.position or SKILL_POSITIONS:
        print(f"-- {pos}: available, points per game over each player's last {args.last} games"
              f" (at least {args.min_games}), injured players last")
        rows = []
        for pid, played in games.items():
            p = players[pid]
            if p.get("position") != pos or not p.get("team"):
                continue
            recent = sorted(played, key=lambda x: x[0])[-args.last:]
            if len(recent) < args.min_games:
                continue
            avg = sum(fantasy_points(r, args.rec) for _, r, _ in recent) / len(recent)
            hurt = p.get("injury_status") in UNAVAILABLE
            rows.append((hurt, -avg, pid, recent))
        for hurt, neg_avg, pid, recent in sorted(rows)[: args.top]:
            p = players[pid]
            opp = sched.get(p["team"])
            if opp:
                away_pts, home_pts = implied(opp[3])
                game = f"implied {home_pts if opp[1] else away_pts:.1f}, {opp[2]}"
            else:
                game = "BYE"
            snaps = ",".join(f"{pct * 100:.0f}" if pct is not None else "?" for _, _, pct in recent)
            tgt = sum(int(fnum(r["targets"])) for _, r, _ in recent)
            car = sum(int(fnum(r["carries"])) for _, r, _ in recent)
            weeks = ",".join(str(w) for w, _, _ in recent)
            print(
                f"  {p['full_name']:<24} {p['team']:<4} {-neg_avg:5.1f}/g wk {weeks}"
                f" | snaps {snaps} tgt {tgt} car {car} | {game} | {p.get('injury_status') or 'healthy'}"
            )


def cmd_offense(args):
    stats = read_csv(args.stats)
    lost = [c for c in (stats[0].keys() if stats else []) if c.endswith("fumbles_lost")]
    for team in args.team:
        team = team_code(team)
        games, sacks, giveaways = set(), 0.0, 0.0
        for r in stats:
            if team_code(r["team"]) != team or r.get("season_type", "REG") != "REG":
                continue
            games.add(r["week"])
            sacks += fnum(r["sacks_suffered"])
            giveaways += fnum(r["passing_interceptions"]) + sum(fnum(r[c]) for c in lost)
        n = len(games) or 1
        print(f"{team}: {len(games)} games, sacks allowed {sacks / n:.1f}/g, giveaways {giveaways / n:.1f}/g")


def cmd_defense(args):
    """A defense's own sacks and takeaways per game, counted from what each
    opposing offense gave up against it, and its points allowed per game, with
    its league rank in each. Rank 1 is the best defense. A defense in the bottom
    third in both is flagged."""
    stats = read_csv(args.stats)
    lost = [c for c in (stats[0].keys() if stats else []) if c.endswith("fumbles_lost")]
    games, sacks, takeaways = {}, {}, {}
    for r in stats:
        if r.get("season_type", "REG") != "REG" or not r.get("opponent_team"):
            continue
        team = team_code(r["opponent_team"])
        games.setdefault(team, set()).add(r["week"])
        sacks[team] = sacks.get(team, 0.0) + fnum(r["sacks_suffered"])
        takeaways[team] = takeaways.get(team, 0.0) + fnum(r["passing_interceptions"]) + sum(fnum(r[c]) for c in lost)
    allowed = {}
    for g in read_csv(args.games):
        if g["game_type"] != "REG" or g["home_score"] == "" or g["away_score"] == "":
            continue
        allowed.setdefault(team_code(g["home_team"]), []).append(fnum(g["away_score"]))
        allowed.setdefault(team_code(g["away_team"]), []).append(fnum(g["home_score"]))
    teams = sorted(games)
    pressure = {t: (sacks[t] + takeaways[t]) / len(games[t]) for t in teams}
    points = {t: sum(allowed[t]) / len(allowed[t]) for t in teams if allowed.get(t)}

    def rank(values, team, higher_is_better):
        v = values[team]
        return 1 + sum(1 for o in values.values() if (o > v if higher_is_better else o < v))

    cut = len(teams) * 2 / 3
    for team in args.team:
        team = team_code(team)
        if team not in games:
            print(f"{team}: no games in the stats")
            continue
        n = len(games[team])
        p_rank = rank(pressure, team, True)
        line = f"{team}: {n} games, sacks {sacks[team] / n:.1f}/g, takeaways {takeaways[team] / n:.1f}/g"
        worst = p_rank > cut
        if team in points:
            a_rank = rank(points, team, False)
            worst = worst and a_rank > cut
            line += (f", points allowed {points[team]:.1f}/g, rank {p_rank} of {len(pressure)} in sacks plus takeaways,"
                     f" {a_rank} of {len(points)} in points allowed")
        else:
            line += f", rank {p_rank} of {len(pressure)} in sacks plus takeaways"
        print(line + (", bottom third" if worst else ""))


def lead_back(pid, players, recent):
    """The lead back this player backs up: he is his team's RB2 on Sleeper's
    depth chart, and the RB1 averaged half the snaps or more over his last
    games."""
    p = players[pid]
    if p.get("position") != "RB" or p.get("depth_chart_order") != 2:
        return None
    for oid, o in players.items():
        if o.get("team") == p.get("team") and o.get("position") == "RB" and o.get("depth_chart_order") == 1:
            snaps = [pct for _, _, pct in recent.get(oid, []) if pct is not None]
            if snaps and sum(snaps) / len(snaps) >= 0.5:
                return oid
    return None


def drop_reason(p, recent, protected):
    """The droppable criterion a bench player meets, or None.

    Role shrank: over his last three games, with at most a bye between any
    two, snap share and touches both fell each game, and snap share ended at
    least 10 points below where it started. Buried: under 25% of snaps in each
    of his last games, or no games at all. The backup to a lead back is never
    buried or shrinking, since the starter's injury is his path to work.
    """
    status = p.get("injury_status")
    if status in INJURED:
        return f"injured ({status}), if the news gives no timeline"
    if protected:
        return None
    weeks = [week for week, _, _ in recent]
    snaps = [pct for _, _, pct in recent]
    touches = [fnum(r["carries"]) + fnum(r["targets"]) for _, r, _ in recent]
    straight = len(recent) == 3 and weeks[2] - weeks[0] <= 3 and None not in snaps
    if (straight and snaps[0] > snaps[1] > snaps[2] and touches[0] > touches[1] > touches[2]
            and snaps[0] - snaps[2] >= 0.1):
        return "role shrank two straight weeks"
    if all(pct is not None and pct < 0.25 for pct in snaps):
        return "buried, if nothing opens a path to more work"
    return None


def idle_backup(pid, players, mine, recent, rec, games, season, weeks):
    """The starter a backup QB or TE sits behind, when that starter is healthy,
    has a game in every remaining week, and outscored him over their last
    games. Such a backup scores only if the starter gets hurt."""
    p = players[pid]
    if p.get("position") not in ("QB", "TE") or not weeks:
        return None

    def avg(x):
        return sum(fantasy_points(r, rec) for _, r, _ in recent.get(x, [])) / max(len(recent.get(x, [])), 1)

    for sid in mine.get("starters") or []:
        st = players.get(sid) or {}
        if st.get("position") != p["position"] or st.get("injury_status"):
            continue
        if any(st.get("team") not in schedule(games, season, w)[0] for w in weeks):
            continue
        if recent.get(sid) and avg(sid) > avg(pid):
            return sid
    return None


def cmd_bench_audit(args):
    league = read_json(args.league)
    players = read_json(args.players)
    mine = owned_roster(read_json(args.rosters), args.owner)
    rec = fnum(league["scoring_settings"].get("rec"))
    recent = {}
    for pid, week, r, pct in usage_rows(read_csv(args.stats), read_csv(args.snaps), PlayerIndex(players),
                                        until=args.week):
        if pid:
            recent.setdefault(pid, []).append((week, r, pct))
    recent = {pid: sorted(games, key=lambda x: x[0])[-3:] for pid, games in recent.items()}
    out = set(mine.get("starters") or []) | set(mine.get("reserve") or [])
    games_csv, remaining = None, []
    if args.games:
        games_csv = read_csv(args.games)
        spans = playoff_spans(league, [])
        remaining = list(range(args.week, spans[max(spans)][-1] + 1))
    print(f"{league.get('name')}: bench, last 3 games before week {args.week}, points at rec {rec:g}")
    for pid in mine.get("players") or []:
        p = players.get(pid)
        if pid in out or not p or p.get("position") not in SKILL_POSITIONS:
            continue
        games = recent.get(pid, [])
        lead = lead_back(pid, players, recent)
        if games:
            weeks = ",".join(str(w) for w, _, _ in games)
            snaps = ",".join(f"{pct * 100:.0f}" if pct is not None else "?" for _, _, pct in games)
            touches = ",".join(str(int(fnum(r["carries"]) + fnum(r["targets"]))) for _, r, _ in games)
            pts = ",".join(f"{fantasy_points(r, rec):.1f}" for _, r, _ in games)
            usage = f"wk {weeks} snaps {snaps} touches {touches} pts {pts}"
        else:
            usage = f"no games before week {args.week}"
        reason = drop_reason(p, games, lead)
        starter = None
        if games_csv and not reason:
            starter = idle_backup(pid, players, mine, recent, rec, games_csv, league.get("season"), remaining)
        if starter:
            reason = f"idle backup, {players[starter]['full_name']} plays every remaining week and outscores him"
        line = (f"  {p['full_name']:<24} {p.get('position', '?'):<3}{p.get('team') or 'FA':<4}"
                f"{p.get('injury_status') or 'healthy':<12}| {usage} | droppable: {reason or 'none'}")
        if lead:
            line += f" | protected: backup to {players[lead]['full_name']}"
        print(line)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("fetch", help="download Sleeper and nflverse data")
    p.add_argument("--out", required=True)
    p.add_argument("--league", action="append", required=True)
    p.add_argument("--week", type=int)
    p.set_defaults(func=cmd_fetch)

    p = sub.add_parser("lines", help="kickoffs, implied totals, weather and byes for a week")
    p.add_argument("--games", required=True)
    p.add_argument("--season", required=True)
    p.add_argument("--week", type=int, required=True)
    p.set_defaults(func=cmd_lines)

    p = sub.add_parser("lineup", help="the user's lineup and bench next to their opponent's")
    for flag in ("--league", "--rosters", "--matchups", "--players", "--games", "--owner"):
        p.add_argument(flag, required=True)
    p.add_argument("--season")
    p.add_argument("--week", type=int, required=True)
    p.add_argument("--bracket", help="winners bracket, for the opponent in playoff weeks")
    p.set_defaults(func=cmd_lineup)

    p = sub.add_parser("stakes", help="what this week decides, weeks left, and how the league uses waivers")
    for flag in ("--league", "--rosters", "--owner"):
        p.add_argument(flag, required=True)
    p.add_argument("--week", type=int, required=True)
    p.add_argument("--bracket", help="winners bracket")
    p.add_argument("--transactions", help="last week's transactions")
    p.set_defaults(func=cmd_stakes)

    p = sub.add_parser("usage", help="weekly snaps, touches and points for named players")
    for flag in ("--stats", "--snaps", "--players"):
        p.add_argument(flag, required=True)
    p.add_argument("--rec", type=float, required=True, help="points per reception: 1, 0.5 or 0")
    p.add_argument("--name", action="append", required=True, help="full name, or name@TEAM to disambiguate")
    p.add_argument("--since", type=int, default=1, help="first week to show")
    p.set_defaults(func=cmd_usage)

    p = sub.add_parser("free-agents", help="available players ranked by points per game")
    for flag in ("--stats", "--snaps", "--players", "--games", "--season"):
        p.add_argument(flag, required=True)
    p.add_argument("--rosters", action="append", required=True)
    p.add_argument("--week", type=int, required=True, help="the week being set, byes are taken from it")
    p.add_argument("--rec", type=float, required=True)
    p.add_argument("--last", type=int, default=4, help="games per player to average")
    p.add_argument("--min-games", type=int, default=2)
    p.add_argument("--top", type=int, default=8)
    p.add_argument("--position", action="append", choices=SKILL_POSITIONS)
    p.set_defaults(func=cmd_free_agents)

    p = sub.add_parser("offense", help="sacks allowed and giveaways per game, for DEF streams")
    p.add_argument("--stats", required=True)
    p.add_argument("--team", action="append", required=True)
    p.set_defaults(func=cmd_offense)

    p = sub.add_parser("defense", help="a defense's own sacks, takeaways and points allowed per game, with league ranks")
    p.add_argument("--stats", required=True)
    p.add_argument("--games", required=True)
    p.add_argument("--team", action="append", required=True)
    p.set_defaults(func=cmd_defense)

    p = sub.add_parser("bench-audit", help="each bench player's last 3 games and the droppable criterion he meets")
    for flag in ("--league", "--rosters", "--players", "--stats", "--snaps", "--owner"):
        p.add_argument(flag, required=True)
    p.add_argument("--week", type=int, required=True, help="the week being set, games before it count")
    p.add_argument("--games", help="schedule, to flag a backup QB or TE whose starter plays every remaining week")
    p.set_defaults(func=cmd_bench_audit)

    args = ap.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
