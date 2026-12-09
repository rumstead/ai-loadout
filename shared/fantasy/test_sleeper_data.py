import io
import os
import unittest
from contextlib import redirect_stdout

import sleeper_data as sd

SNAPSHOT = os.path.join(os.path.dirname(__file__), "..", "..", "evals", "workspace", "fantasy", "2026-wk10")


class PlayerIndexTest(unittest.TestCase):
    players = {
        "4634": {"full_name": "Kenneth Walker", "position": "WR", "team": None, "active": False},
        "8151": {"full_name": "Kenneth Walker III", "position": "RB", "team": "KC", "active": True},
        "100": {"full_name": "Marvin Harrison", "position": "WR", "team": "ARI", "active": True},
        "200": {"full_name": "Mike Williams", "position": "WR", "team": "PIT", "active": True},
        "201": {"full_name": "Mike Williams", "position": "WR", "team": "NYJ", "active": True},
        "300": {"full_name": "Kyren Williams", "position": "RB", "team": "LAR", "active": True},
        "400": {"full_name": "Amon-Ra St. Brown", "position": "WR", "team": "DET", "active": True,
                "gsis_id": "00-0036963"},
    }

    def setUp(self):
        self.index = sd.PlayerIndex(self.players)

    def test_suffix_never_falls_back_to_inactive_namesake(self):
        self.assertEqual(self.index.match("Kenneth Walker III", "KC"), "8151")
        self.assertEqual(self.index.match("Kenneth Walker III", "SEA"), "8151")

    def test_suffix_dropped_on_one_side(self):
        self.assertEqual(self.index.match("Marvin Harrison Jr.", "ARI"), "100")

    def test_team_breaks_name_ties(self):
        self.assertEqual(self.index.match("Mike Williams", "NYJ"), "201")
        self.assertIsNone(self.index.match("Mike Williams", "BUF"))

    def test_nflverse_rams_code(self):
        self.assertEqual(self.index.match("Kyren Williams", "LA"), "300")

    def test_gsis_wins(self):
        self.assertEqual(self.index.match("Amon Ra St Brown", "XXX", "00-0036963"), "400")

    def test_punctuation(self):
        self.assertEqual(self.index.match("Amon-Ra St. Brown", "DET"), "400")

    def test_name_without_suffix_and_team(self):
        self.assertEqual(self.index.match("Kenneth Walker"), "8151")
        self.assertIsNone(self.index.match("Mike Williams"))


class SnapIndexTest(unittest.TestCase):
    snaps = [
        {"player": "D.J. Moore", "week": "9", "team": "BUF", "offense_pct": "0.81"},
        {"player": "Deebo Samuel", "week": "4", "team": "SF", "offense_pct": "0.7"},
        {"player": "Kenneth Gainwell", "week": "8", "team": "TB", "offense_pct": "0.55"},
        {"player": "Kyren Williams", "week": "9", "team": "LA", "offense_pct": "0.64"},
        {"player": "Mike Williams", "week": "9", "team": "NYJ", "offense_pct": "0.6"},
        {"player": "Malik Williams", "week": "9", "team": "NYJ", "offense_pct": "0.2"},
    ]

    def setUp(self):
        self.index = sd.SnapIndex(self.snaps)

    def test_spellings_differ_between_files(self):
        self.assertEqual(self.index.pct("DJ Moore", 9, "BUF"), 0.81)
        self.assertEqual(self.index.pct("Deebo Samuel Sr.", 4, "SF"), 0.7)
        self.assertEqual(self.index.pct("Kenny Gainwell", 8, "TB"), 0.55)
        self.assertEqual(self.index.pct("Kyren Williams", 9, "LA"), 0.64)

    def test_initial_fallback_needs_a_unique_match(self):
        self.assertEqual(self.index.pct("Mike Williams", 9, "NYJ"), 0.6)
        self.assertIsNone(self.index.pct("Mo Williams", 9, "NYJ"))
        self.assertIsNone(self.index.pct("DJ Moore", 8, "BUF"))


class ScheduleTest(unittest.TestCase):
    games = [
        {"season": "2026", "week": "10", "game_type": "REG", "gameday": "2026-11-15", "gametime": "09:30",
         "away_team": "NE", "home_team": "DET", "spread_line": "2.5", "total_line": "51.5"},
        {"season": "2026", "week": "10", "game_type": "REG", "gameday": "2026-11-15", "gametime": "13:00",
         "away_team": "LA", "home_team": "ARI", "spread_line": "-9.5", "total_line": "40.5"},
        {"season": "2026", "week": "9", "game_type": "REG", "gameday": "2026-11-08", "gametime": "13:00",
         "away_team": "CHI", "home_team": "TB", "spread_line": "1", "total_line": "44"},
    ]

    def test_kickoff_and_byes(self):
        sched, byes = sd.schedule(self.games, 2026, 10)
        self.assertEqual(sched["NE"][2], "Sun 9:30 AM ET")
        self.assertEqual(sched["LAR"][0], "ARI")
        self.assertEqual(byes, ["CHI", "TB"])

    def test_implied_totals(self):
        self.assertEqual(sd.implied(self.games[0]), (24.5, 27.0))
        self.assertEqual(sd.implied(self.games[1]), (25.0, 15.5))

    def test_player_without_a_team(self):
        sched, _ = sd.schedule(self.games, 2026, 10)
        players = {"1": {"full_name": "Kendre Miller", "position": "RB", "team": None}}
        self.assertIn("no team", sd.describe("1", players, sched))
        self.assertNotIn("BYE", sd.describe("1", players, sched))


class PointsTest(unittest.TestCase):
    def test_reception_bonus(self):
        row = {"fantasy_points": "10", "receptions": "4"}
        self.assertEqual(sd.fantasy_points(row, 0.5), 12.0)
        self.assertEqual(sd.fantasy_points(row, 1), 14.0)


class DropReasonTest(unittest.TestCase):
    def games(self, *weeks):
        return [(w, {"carries": str(car), "targets": "0"}, pct) for w, pct, car in weeks]

    def test_role_shrank_needs_snaps_and_touches_to_fall(self):
        healthy = {"injury_status": None}
        shrank = self.games((6, 0.7, 15), (7, 0.55, 10), (8, 0.4, 6))
        self.assertEqual(sd.drop_reason(healthy, shrank, None), "role shrank two straight weeks")
        touches_up = self.games((6, 0.7, 15), (7, 0.55, 18), (8, 0.4, 6))
        self.assertIsNone(sd.drop_reason(healthy, touches_up, None))
        small_dip = self.games((6, 0.82, 15), (7, 0.8, 10), (8, 0.79, 6))
        self.assertIsNone(sd.drop_reason(healthy, small_dip, None))

    def test_role_shrank_skips_a_gap_longer_than_a_bye(self):
        back_from_injury = self.games((2, 0.65, 21), (3, 0.48, 16), (9, 0.43, 15))
        self.assertIsNone(sd.drop_reason({}, back_from_injury, None))

    def test_buried_unless_he_backs_up_a_lead_back(self):
        buried = self.games((7, 0.1, 2), (8, 0.15, 3), (9, 0.05, 1))
        self.assertTrue(sd.drop_reason({}, buried, None).startswith("buried"))
        self.assertTrue(sd.drop_reason({}, [], None).startswith("buried"))
        self.assertIsNone(sd.drop_reason({}, buried, "4034"))

    def test_injured_even_when_protected(self):
        self.assertTrue(sd.drop_reason({"injury_status": "Out"}, [], "4034").startswith("injured (Out)"))

    def test_lead_back_needs_a_starter_with_half_the_snaps(self):
        players = {
            "1": {"full_name": "Lead Back", "position": "RB", "team": "SF", "depth_chart_order": 1},
            "2": {"full_name": "Handcuff", "position": "RB", "team": "SF", "depth_chart_order": 2},
            "3": {"full_name": "Committee Back", "position": "RB", "team": "SEA", "depth_chart_order": 1},
            "4": {"full_name": "Committee Two", "position": "RB", "team": "SEA", "depth_chart_order": 2},
        }
        recent = {"1": self.games((8, 0.7, 20), (9, 0.75, 22)), "3": self.games((8, 0.45, 12), (9, 0.4, 10))}
        self.assertEqual(sd.lead_back("2", players, recent), "1")
        self.assertIsNone(sd.lead_back("4", players, recent))
        self.assertIsNone(sd.lead_back("1", players, recent))


@unittest.skipUnless(os.path.isdir(SNAPSHOT), "eval snapshot not present")
class SnapshotTest(unittest.TestCase):
    def run_cmd(self, *argv):
        out = io.StringIO()
        with redirect_stdout(out):
            sd.main(list(argv))
        return out.getvalue()

    def path(self, name):
        return os.path.join(SNAPSHOT, name)

    def test_lineup_shows_bye_and_opponent(self):
        out = self.run_cmd(
            "lineup", "--league", self.path("league-office.json"), "--rosters", self.path("rosters-office.json"),
            "--matchups", self.path("matchups-office.json"), "--players", self.path("players.json"),
            "--games", self.path("games.csv"), "--week", "10", "--owner", "me",
        )
        self.assertRegex(out, r"TE\s+Colston Loveland \(TE, CHI\) BYE")
        self.assertIn("OPPONENT", out)

    def free_agents(self, week, *extra):
        return self.run_cmd(
            "free-agents", "--stats", self.path("stats_player_week_2026.csv"),
            "--snaps", self.path("snap_counts_2026.csv"), "--players", self.path("players.json"),
            "--rosters", self.path("rosters-office.json"), "--games", self.path("games.csv"),
            "--season", "2026", "--week", str(week), "--rec", "0.5", "--top", "500", *extra,
        )

    def test_free_agents_skip_rostered_players(self):
        self.assertNotIn("Kenneth Walker", self.free_agents(10, "--position", "RB"))

    def test_free_agents_rank_healthy_players_first(self):
        rows = [line for line in self.free_agents(10, "--position", "RB").splitlines() if line.startswith("  ")]
        hurt = [any(f"| {s}" in r for s in sd.UNAVAILABLE) for r in rows]
        self.assertIn(True, hurt)
        self.assertEqual(hurt, sorted(hurt))

    def test_free_agents_use_games_before_the_week(self):
        for line in self.free_agents(6, "--position", "TE").splitlines():
            if line.startswith("  "):
                weeks = [int(w) for w in line.split(" wk ")[1].split(" ")[0].split(",")]
                self.assertTrue(2 <= len(weeks) <= 4 and max(weeks) < 6, line)

    def test_usage_joins_snaps_across_spellings(self):
        out = self.run_cmd(
            "usage", "--stats", self.path("stats_player_week_2026.csv"),
            "--snaps", self.path("snap_counts_2026.csv"), "--players", self.path("players.json"),
            "--rec", "0.5", "--name", "DJ Moore", "--name", "Deebo Samuel", "--name", "Nobody Atall",
        )
        self.assertNotIn("snap    ?", out)
        self.assertIn("Deebo Samuel Sr.", out)
        self.assertIn("Nobody Atall: no Sleeper player matched", out)

    def bench_audit(self, snapshot, league):
        d = SNAPSHOT + snapshot
        return self.run_cmd(
            "bench-audit", "--league", os.path.join(d, f"league-{league}.json"),
            "--rosters", os.path.join(d, f"rosters-{league}.json"), "--players", os.path.join(d, "players.json"),
            "--stats", os.path.join(d, "stats_player_week_2026.csv"),
            "--snaps", os.path.join(d, "snap_counts_2026.csv"), "--week", "10", "--owner", "me",
        )

    def test_bench_audit_protects_the_handcuff(self):
        out = self.bench_audit("", "office")
        self.assertRegex(out, r"Kaelon Black .*\| droppable: none \| protected: backup to Christian McCaffrey")
        self.assertRegex(out, r"Deebo Samuel Sr\. .*\| droppable: injured \(Out\)")
        self.assertRegex(out, r"Tony Pollard .*wk 6,7,8 snaps 76,75,82 touches 20,28,26 pts 7\.6,35\.0,27\.2")
        self.assertNotIn("Colston Loveland", out)

    def test_bench_audit_no_move_snapshot_has_nobody_droppable(self):
        rows = [line for line in self.bench_audit("-no-move", "family").splitlines() if line.startswith("  ")]
        self.assertEqual(len(rows), 7)
        self.assertTrue(all("| droppable: none" in r for r in rows), rows)

    def test_offense(self):
        out = self.run_cmd("offense", "--stats", self.path("stats_player_week_2026.csv"), "--team", "LA")
        self.assertRegex(out, r"^LAR: \d+ games, sacks allowed \d+\.\d/g, giveaways \d+\.\d/g$")

    def defense(self, *teams):
        args = ["defense", "--stats", self.path("stats_player_week_2026.csv"), "--games", self.path("games.csv")]
        for t in teams:
            args += ["--team", t]
        return self.run_cmd(*args)

    def test_defense_counts_what_opposing_offenses_gave_up(self):
        out = self.defense("BAL", "MIN", "KC", "LA")
        self.assertRegex(
            out,
            r"(?m)^BAL: 9 games, sacks 1\.9/g, takeaways 0\.9/g, points allowed 26\.2/g, "
            r"rank \d+ of 32 in sacks plus takeaways, \d+ of 32 in points allowed, bottom third$",
        )
        self.assertRegex(out, r"(?m)^MIN: \d+ games, sacks 3\.6/g, takeaways 1\.5/g, points allowed 14\.5/g, rank [1-3] of 32 in sacks plus takeaways, 1 of 32 in points allowed$")
        # KC is bottom third in sacks plus takeaways but third in points allowed.
        self.assertRegex(out, r"(?m)^KC: .*, 3 of 32 in points allowed$")
        self.assertRegex(out, r"(?m)^LAR: ")



class PlayoffTest(unittest.TestCase):
    def league(self, teams, start, kind):
        return {"settings": {"playoff_teams": teams, "playoff_week_start": start, "playoff_round_type": kind}}

    def test_round_lengths(self):
        self.assertEqual(sd.playoff_spans(self.league(4, 14, 2), []), {1: [14, 15], 2: [16, 17]})
        self.assertEqual(sd.playoff_spans(self.league(6, 15, 0), []), {1: [15], 2: [16], 3: [17]})
        self.assertEqual(sd.playoff_spans(self.league(4, 15, 1), []), {1: [15], 2: [16, 17]})

    def test_opponent_waits_on_the_feeding_match(self):
        bracket = [{"r": 1, "m": 1, "t1": 3, "t2": 12}, {"r": 2, "m": 3, "t1": 5, "t2": None, "t2_from": {"w": 1}}]
        self.assertEqual(sd.playoff_match(bracket, 3, 1)[1], 12)
        self.assertIsNone(sd.playoff_match(bracket, 5, 2)[1])
        self.assertIsNone(sd.playoff_match(bracket, 5, 1)[0])

    def test_idle_backup_needs_the_starter_to_outscore_him(self):
        players = {
            "s": {"full_name": "Starter", "position": "QB", "team": "TEN"},
            "b": {"full_name": "Backup", "position": "QB", "team": "JAX"},
        }
        games = [{"season": "2026", "week": "17", "game_type": "REG", "gameday": "2026-12-27", "gametime": "13:00",
                  "away_team": "PIT", "home_team": "TEN", "spread_line": "0", "total_line": "40"}]
        mine = {"starters": ["s"]}

        def recent(starter, backup):
            return {"s": [(13, {"fantasy_points": str(starter)}, 1.0)], "b": [(13, {"fantasy_points": str(backup)}, 1.0)]}

        self.assertEqual(sd.idle_backup("b", players, mine, recent(24, 13), 0, games, "2026", [17]), "s")
        self.assertIsNone(sd.idle_backup("b", players, mine, recent(13, 24), 0, games, "2026", [17]))
        self.assertIsNone(sd.idle_backup("b", players, mine, recent(24, 13), 0, games, "2026", [16, 17]))


WEEK14 = os.path.join(os.path.dirname(__file__), "..", "..", "evals", "workspace", "fantasy", "2026-wk14")


@unittest.skipUnless(os.path.isdir(WEEK14), "eval snapshot not present")
class Week14SnapshotTest(unittest.TestCase):
    def run_cmd(self, *argv):
        out = io.StringIO()
        with redirect_stdout(out):
            sd.main(list(argv))
        return out.getvalue()

    def path(self, name):
        return os.path.join(WEEK14, name)

    def stakes(self, league):
        return self.run_cmd(
            "stakes", "--league", self.path(f"league-{league}.json"), "--rosters", self.path(f"rosters-{league}.json"),
            "--bracket", self.path(f"bracket-{league}.json"),
            "--transactions", self.path(f"transactions-{league}.json"), "--week", "14", "--owner", "me",
        )

    def test_stakes_in_the_last_regular_season_week(self):
        out = self.stakes("office")
        self.assertIn("Week 14: the last regular-season week", out)
        self.assertIn("Playoff spot (top 6): not clinched", out)
        self.assertIn("roster 1 13-13, 1408.90 points, up to 15 wins", out)
        self.assertNotIn("roster 11 ", out)
        self.assertIn("you have $59 of $100", out)

    def test_stakes_in_a_two_week_semifinal(self):
        out = self.stakes("family")
        self.assertIn("semifinal, weeks 14 and 15 scored as one total, opponent roster 5", out)
        self.assertIn("you are #2 of 10, behind roster 5", out)
        self.assertIn("waiver claims 0", out)
        self.assertIn("free agent adds 8", out)

    def lineup(self, *extra):
        return self.run_cmd(
            "lineup", "--league", self.path("league-family.json"), "--rosters", self.path("rosters-family.json"),
            "--matchups", self.path("matchups-family.json"), "--players", self.path("players.json"),
            "--games", self.path("games.csv"), "--week", "14", "--owner", "me", *extra,
        )

    def test_lineup_takes_the_playoff_opponent_from_the_bracket(self):
        self.assertIn("OPPONENT roster 5", self.lineup("--bracket", self.path("bracket-family.json")))
        self.assertIn("pass --bracket", self.lineup())

    def test_bench_audit_flags_the_idle_backup_qb(self):
        out = self.run_cmd(
            "bench-audit", "--league", self.path("league-office.json"), "--rosters", self.path("rosters-office.json"),
            "--players", self.path("players.json"), "--stats", self.path("stats_player_week_2026.csv"),
            "--snaps", self.path("snap_counts_2026.csv"), "--games", self.path("games.csv"),
            "--week", "14", "--owner", "me",
        )
        self.assertRegex(out, r"Trevor Lawrence .*droppable: idle backup, Cam Ward plays every remaining week")
        self.assertRegex(out, r"Woody Marks .*droppable: none")


class StakesTest(unittest.TestCase):
    def run_stakes(self, rosters, week, bracket=None, **settings):
        league = {"name": "L", "total_rosters": len(rosters),
                  "settings": {"playoff_teams": 2, "playoff_week_start": 15, "playoff_round_type": 0, **settings}}
        files = {"league": league, "rosters": rosters, "bracket": bracket or []}
        paths = {}
        import json
        import tempfile
        tmp = tempfile.mkdtemp()
        for name, obj in files.items():
            paths[name] = os.path.join(tmp, f"{name}.json")
            with open(paths[name], "w") as f:
                json.dump(obj, f)
        argv = ["stakes", "--league", paths["league"], "--rosters", paths["rosters"], "--week", str(week), "--owner", "me"]
        if bracket:
            argv += ["--bracket", paths["bracket"]]
        out = io.StringIO()
        with redirect_stdout(out):
            sd.main(argv)
        return out.getvalue()

    def roster(self, rid, wins, owner=None, ties=0):
        return {"roster_id": rid, "owner_id": owner or f"t{rid}",
                "settings": {"wins": wins, "losses": 13 - wins - ties, "ties": ties, "fpts": 1000, "waiver_position": rid}}

    def test_clinched_and_out_of_reach(self):
        clinched = [self.roster(1, 12, "me"), self.roster(2, 9), self.roster(3, 5), self.roster(4, 4)]
        self.assertIn("Playoff spot (top 2): clinched", self.run_stakes(clinched, 14))
        out = [self.roster(1, 4, "me"), self.roster(2, 12), self.roster(3, 11), self.roster(4, 3)]
        self.assertIn("Playoff spot (top 2): out of reach", self.run_stakes(out, 14))

    def test_a_tie_counts_half_a_win(self):
        rosters = [self.roster(1, 7, "me", ties=1), self.roster(2, 7), self.roster(3, 1), self.roster(4, 1)]
        self.assertIn("seed 1", self.run_stakes(rosters, 14))

    def test_opponent_waits_on_the_empty_side(self):
        rosters = [self.roster(1, 9, "me"), self.roster(2, 8), self.roster(3, 7), self.roster(4, 6)]
        bracket = [{"r": 1, "m": 1, "t1": 3, "t2": 4}, {"r": 1, "m": 2, "t1": 2, "t2": 5},
                   {"r": 2, "m": 3, "t1": None, "t2": 1, "t1_from": {"w": 1}, "t2_from": {"w": 2}}]
        out = self.run_stakes(rosters, 16, bracket, playoff_teams=4)
        self.assertIn("opponent is the winner of match 1", out)

    def test_playoff_week_without_a_bracket(self):
        rosters = [self.roster(1, 9, "me"), self.roster(2, 8)]
        self.assertIn("pass --bracket", self.run_stakes(rosters, 15))


class IdleBackupTest(unittest.TestCase):
    games = [{"season": "2026", "week": "17", "game_type": "REG", "gameday": "2026-12-27", "gametime": "13:00",
              "away_team": "PIT", "home_team": "TEN", "spread_line": "0", "total_line": "40"}]
    recent = {"s": [(13, {"fantasy_points": "24"}, 1.0)], "b": [(13, {"fantasy_points": "13"}, 1.0)]}

    def players(self, status=None):
        starter = {"full_name": "Starter", "position": "QB", "team": "TEN"}
        if status:
            starter["injury_status"] = status
        return {"s": starter, "b": {"full_name": "Backup", "position": "QB", "team": "JAX"}}

    def test_a_questionable_starter_keeps_his_backup(self):
        mine = {"starters": ["s"]}
        self.assertEqual(sd.idle_backup("b", self.players(), mine, self.recent, 0, self.games, "2026", [17]), "s")
        self.assertIsNone(sd.idle_backup("b", self.players("Questionable"), mine, self.recent, 0, self.games, "2026", [17]))

    def test_no_weeks_left_flags_nobody(self):
        self.assertIsNone(sd.idle_backup("b", self.players(), {"starters": ["s"]}, self.recent, 0, self.games, "2026", []))


if __name__ == "__main__":
    unittest.main()
