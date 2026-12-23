"""Run golf_findings.py as a subprocess on made-up files."""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "skills/golf-swing-analysis/scripts/golf_findings.py"
HEADER = "| Measure | With ball speed | Swings | Sessions | With strike | Swings | Sessions |"
TABLE2 = "| Takeaway | Posture | Swings | Strike near | Strike off | Mean strike off |"


def run(*args):
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True, env=env)


def spread(base, n, s):
    """n values with mean base and a spread of s either side."""
    return [round(base + s * (-1) ** i, 4) for i in range(n)]


def verdict(result):
    return result.stdout.strip().splitlines()[-1]


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def refused_in_one_line(self, result, *messages):
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertEqual(len(result.stderr.strip().splitlines()), 1, result.stderr)
        for message in messages:
            self.assertIn(message, result.stderr)

    def write_lines(self, name, lines):
        path = self.dir / name
        path.write_text("".join(json.dumps(line) + "\n" for line in lines))
        return path

    def session(self, name, smash, captured="2026-12-08T09:30:00-05:00", club="7 iron", **extra):
        folder = self.dir / name
        folder.mkdir()
        swings = [{"swing": i + 1, "view": "down the line", "smash": s, "strike": round(0.1 * i, 1), "face_to_path": -2.0 + i} for i, s in enumerate(smash)]
        summary = {"session": name, "captured": captured, "venue": "sim", "per_swing": swings, **extra}
        if club:
            summary["club"] = club
        (folder / "summary.json").write_text(json.dumps(summary))
        return folder


def block(i, normal, cue, measure=None, nvals=(), cvals=(), club="7 iron", session=None, swings=None):
    n_swings, c_swings = swings or (range(1, len(normal) + 1), range(len(normal) + 1, len(normal) + len(cue) + 1))
    return {
        "session": session or f"b{i}",
        "captured": f"2026-12-0{i + 1}T10:00:00-05:00",
        "club": club,
        "measure": measure,
        "normal": {"swings": list(n_swings), "smash": normal, "values": list(nvals)},
        "cue": {"swings": list(c_swings), "smash": cue, "values": list(cvals)},
    }


def blocks(count, gain, s, n=10, **kw):
    return [block(i, spread(1.30, n, s), spread(1.30 + gain, n, s), **kw) for i in range(count)]


def later(i, smash, day, measure=None, values=(), club="7 iron"):
    return {
        "session": f"l{i}",
        "captured": f"2026-12-{day:02d}T10:00:00-05:00",
        "club": club,
        "measure": measure,
        "smash": smash,
        "values": list(values),
    }


class T975Test(unittest.TestCase):
    def test_t975(self):
        spec = importlib.util.spec_from_file_location("golf_findings", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for df, want in ((10, 2.228), (26, 2.056), (76, 1.992)):
            self.assertAlmostEqual(module.t975(df), want, places=3)


class LeadsTest(Case):
    def chain(self, *sections):
        out = ["# Swing chain", ""]
        for title, rows in sections:
            out += [f"## {title}", "", "30 swings from 4 sessions.", "", HEADER, "|---|---|---|---|---|---|---|"]
            out += [f"| {n} | {rho} | {sw} | {se} | | | |" for n, rho, sw, se in rows]
            out += ["", TABLE2, "|---|---|---|---|---|---|", "| hanging | kept | 4 | 2 | 2 | +0.10 |", ""]
        path = self.dir / "chain.md"
        path.write_text("\n".join(out))
        return path

    def leads(self, path, club="7 iron"):
        return run("leads", "--chain", path, "--club", club)

    def test_strike_is_a_lead_and_carry_is_not(self):
        path = self.chain(
            ("7 iron, from 2026-10-31 on", [("Strike", "-0.62", "44", "5"), ("Carry raw yd", "+0.88", "61", "7"), ("Swing order", "+0.45", "61", "7")])
        )
        result = self.leads(path)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "Strike location: -0.62 with ball speed, 44 swings, 5 sessions, recent table")

    def test_recent_table_wins_unless_too_few_swings(self):
        recent, full = "7 iron, from 2026-10-31 on", "7 iron"
        path = self.chain((recent, [("Strike", "+0.10", "30", "4")]), (full, [("Strike", "+0.60", "80", "9")]))
        self.assertEqual(self.leads(path).stdout.strip(), "no leads")
        path = self.chain((recent, [("Strike", "+0.60", "12 (too few)", "4")]), (full, [("Strike", "+0.10", "80", "9")]))
        self.assertEqual(self.leads(path).stdout.strip(), "no leads")
        path = self.chain((recent, [("Strike", "+0.60", "12 (too few)", "4")]), (full, [("Strike", "+0.50", "80", "9")]))
        self.assertIn("Strike location: +0.50 with ball speed, 80 swings, 9 sessions, full table", self.leads(path).stdout)

    def test_two_rows_of_one_finding_give_one_lead(self):
        path = self.chain(("7 iron", [("Tempo", "+0.45", "40", "5"), ("Backswing s", "-0.50", "40", "5")]))
        self.assertEqual(self.leads(path).stdout.strip(), "Tempo: -0.50 with ball speed, 40 swings, 5 sessions, full table")

    def test_leads_stay_within_the_club(self):
        path = self.chain(("driver", [("Strike", "-0.62", "44", "5")]))
        self.assertEqual(self.leads(path).stdout.strip(), "no leads: no swings for 7 iron in chain.md, it has driver")

    def test_club_names_match_whatever_their_case(self):
        path = self.chain(("7 Iron", [("Strike", "-0.62", "44", "5")]))
        self.assertIn("Strike location", self.leads(path, "7 IRON").stdout)

    def test_a_heading_with_no_table_says_so_in_full(self):
        path = self.dir / "chain.md"
        path.write_text("## 7 iron\n\n12 swings from 2 sessions.\n\n## driver\n\n" + HEADER + "\n|---|---|---|---|---|---|---|\n")
        self.assertEqual(self.leads(path).stdout.strip(), "no leads: no swings for 7 iron in chain.md, it has driver")

    def test_a_chain_that_is_not_utf8_is_refused(self):
        path = self.dir / "chain.md"
        path.write_bytes(b"## 7 iron \xff\n")
        self.refused_in_one_line(self.leads(path), "chain.md")
        self.assertNotIn("Traceback", self.leads(path).stderr)

    def test_no_table_lists_every_club(self):
        path = self.chain(("driver", []), ("5 iron, from 2026-10-31 on", []), ("5 iron", []))
        out = self.leads(path).stdout.strip()
        self.assertEqual(out, "no leads: no swings for 7 iron in chain.md, it has 5 iron, driver")

    def test_strongest_lead_comes_first_and_thin_ones_are_skipped(self):
        rows = [("Path", "+0.42", "30", "4"), ("Hips impact side", "-0.61", "30", "4"), ("Face to path", "+0.9", "30", "2"), ("Hands top", "+0.5", "24", "4")]
        lines = self.leads(self.chain(("7 iron", rows))).stdout.strip().splitlines()
        self.assertEqual([x.split(":")[0] for x in lines], ["Early extension", "Club path"])

    def refused(self, text, message):
        path = self.dir / "bad.md"
        path.write_text(text)
        result = self.leads(path)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn(message, result.stderr)
        self.assertEqual(len(result.stderr.strip().splitlines()), 1)

    def test_an_unknown_header_is_refused_whatever_its_separator(self):
        self.refused("## 7 iron\n\n| Measure | Rho |\n| Strike | -0.5 |\n", "header I do not know")
        self.refused("## 7 iron\n\n| Measure | Rho |\n|:--|--:|\n| Strike | -0.5 |\n", "header I do not know")
        self.refused("## 7 iron\n\n" + HEADER + "\n| Strike | -0.5 | 30 | 4 | | | |\n", "no separator")

    def test_a_row_with_missing_cells_is_refused(self):
        self.refused("## 7 iron\n\n" + HEADER + "\n|---|---|---|---|---|---|---|\n| Strike | -0.62 | 44 | 5 |\n", "4 cells, not 7")

    def test_a_header_it_does_not_know_exits_2(self):
        path = self.dir / "chain.md"
        path.write_text("## 7 iron\n\n| Measure | Rho |\n|---|---|\n| Strike | -0.5 |\n")
        result = self.leads(path)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(len(result.stderr.strip().splitlines()), 1)


class BlockTest(Case):
    def block(self, folder, *extra):
        return run("block", "--session", folder, "--set", "normal:6-10", "--set", "cue:11-15", *extra)

    def test_a_block_prints_its_evidence(self):
        folder = self.session("s1", [1.0] * 5 + [1.30, 1.32, 1.28, 1.31, 1.29] + [1.40, 1.42, 1.38, 1.41, 1.39])
        result = self.block(folder, "--measure", "strike")
        self.assertEqual(result.returncode, 0, result.stderr)
        got = json.loads(result.stdout)
        self.assertEqual(got["session"], "s1")
        self.assertEqual(got["club"], "7 iron")
        self.assertEqual(got["measure"], "strike")
        self.assertEqual(got["normal"]["swings"], [6, 7, 8, 9, 10])
        self.assertEqual(got["cue"]["smash"], [1.40, 1.42, 1.38, 1.41, 1.39])
        self.assertEqual(got["cue"]["values"], [1.0, 1.1, 1.2, 1.3, 1.4])

    def test_a_summary_that_cannot_be_read_exits_2(self):
        folder = self.session("s1", [1.3] * 15)
        path = folder / "summary.json"
        good = json.loads(path.read_text())
        cases = {
            "big integer": {**good, "per_swing": [{**good["per_swing"][0], "smash": 10**400}]},
            "per_swing a number": {**good, "per_swing": 5},
            "per_swing an object": {**good, "per_swing": {"swing": 1}},
        }
        for name, summary in cases.items():
            with self.subTest(name):
                path.write_text(json.dumps(summary))
                for command in (self.block(folder), run("later", "--session", folder)):
                    self.refused_in_one_line(command, "summary.json")
                    self.assertNotIn("Traceback", command.stderr)
        for name, raw in {"not UTF-8": b'{"a": "\xff"}', "too deep": b"[" * 200000}.items():
            with self.subTest(name):
                path.write_bytes(raw)
                self.refused_in_one_line(self.block(folder), "summary.json")

    def test_a_standard_block_has_four_sets(self):
        folder = self.session("s1", [1.0] * 5 + [1.30] * 5 + [1.40] * 5 + [1.41] * 5 + [1.31] * 5)
        result = run("block", "--session", folder, "--set", "normal:6-10", "--set", "cue:11-15", "--set", "cue:16-20", "--set", "normal:21-25")
        self.assertEqual(result.returncode, 0, result.stderr)
        got = json.loads(result.stdout)
        self.assertEqual(got["normal"]["swings"], [6, 7, 8, 9, 10, 21, 22, 23, 24, 25])
        self.assertEqual(got["cue"]["smash"], [1.40] * 5 + [1.41] * 5)

    def test_a_practice_swing_is_left_out_of_the_swings(self):
        folder = self.session("s1", [1.0] * 5 + [1.30, 1.32, 1.28, 1.31, None] + [1.40] * 5)
        got = json.loads(self.block(folder, "--unread", "10").stdout)
        self.assertEqual((got["normal"]["swings"], len(got["normal"]["smash"])), ([6, 7, 8, 9], 4))

    def refused(self, folder, message, *args, sets=("normal:6-10", "cue:11-15")):
        flags = [x for s in sets for x in ("--set", s)]
        result = run("block", "--session", folder, *flags, *args)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn(message, result.stderr)
        self.assertEqual(len(result.stderr.strip().splitlines()), 1)

    def test_contradictory_flags_are_refused(self):
        folder = self.session("s1", [None] + [1.0] * 4 + [1.30, None, 1.28, 1.31, 1.29] + [1.40] * 5 + [None] * 3)
        self.refused(folder, "swing 6 has a smash", "--practice", "6")
        self.refused(folder, "swing 1 is in --practice but in no set", "--practice", "1")
        self.refused(folder, "swing 7 is in both --practice and --missed", "--practice", "7", "--missed", "7")
        self.refused(folder, "runs backwards", sets=("normal:10-6", "cue:11-15"))
        self.refused(folder, "no cue swings", sets=("normal:6-10",))
        self.refused(folder, "every cue swing was left out", "--practice", "7", sets=("normal:6-6", "cue:7-7"))
        for name in ("carry_raw", "ball_speed", "smash", "typo"):
            self.refused(folder, f"--measure {name} is not behind a lead name", "--measure", name, "--practice", "7")

    def test_spine_loss_is_address_minus_impact(self):
        folder = self.session("s1", [1.3] * 15)
        path = folder / "summary.json"
        summary = json.loads(path.read_text())
        for s in summary["per_swing"]:
            s.update(spine_address=36.0, spine_impact=26.5)
        path.write_text(json.dumps(summary))
        got = json.loads(self.block(folder, "--measure", "spine_loss").stdout)
        self.assertEqual(got["normal"]["values"], [9.5] * 5)

    def test_a_swing_with_no_smash_has_to_be_explained(self):
        folder = self.session("s1", [1.0] * 5 + [1.30, 1.32, 1.28, None, 1.29] + [1.40, 1.42, 1.38, 1.41, 1.39])
        result = self.block(folder)
        self.assertEqual(result.returncode, 2)
        self.assertIn("swing 9", result.stderr)
        got = json.loads(self.block(folder, "--missed", "9").stdout)
        self.assertEqual(got["normal"]["swings"], [6, 7, 8, 9, 10])
        self.assertEqual(got["normal"]["smash"], [1.30, 1.32, 1.28, 1.28, 1.29])
        got = json.loads(self.block(folder, "--practice", "9").stdout)
        self.assertEqual(got["normal"]["swings"], [6, 7, 8, 10])

    def test_a_swing_in_both_sets_or_missing_is_refused(self):
        folder = self.session("s1", [1.3] * 22)
        result = run("block", "--session", folder, "--set", "normal:6-10", "--set", "cue:10-15")
        self.assertEqual(result.returncode, 2)
        self.assertIn("10", result.stderr)
        result = run("block", "--session", folder, "--set", "normal:6-10", "--set", "cue:40-40")
        self.assertEqual(result.returncode, 2)
        self.assertIn("40", result.stderr)

    def test_range_mixed_and_wrong_club_are_refused(self):
        folder = self.session("range", [None] * 15)
        self.refused_in_one_line(self.block(folder), "no smash reads, only sim swings can be a test")
        result = run("later", "--session", folder)
        self.refused_in_one_line(result, "no smash reads, only sim swings can be a test")
        folder = self.session("mix", [1.3] * 15, club="mixed")
        result = self.block(folder)
        self.assertEqual(result.returncode, 2)
        self.assertIn("mixed", result.stderr)

    def test_a_summary_without_a_club_is_a_7_iron(self):
        folder = self.session("old", [1.3] * 15, club=None)
        self.assertEqual(json.loads(self.block(folder).stdout)["club"], "7 iron")
        got = json.loads(run("later", "--session", folder).stdout)
        self.assertEqual(got["club"], "7 iron")
        self.assertEqual(len(got["smash"]), 15)

    def test_later_prints_its_evidence(self):
        folder = self.session("l1", [1.3, None, 1.4])
        got = json.loads(run("later", "--session", folder, "--measure", "face_to_path", "--practice", "2").stdout)
        self.assertEqual(got["smash"], [1.3, 1.4])
        self.assertEqual(got["values"], [-2.0, 0.0])
        self.assertEqual(got["measure"], "face_to_path")

    def test_later_explains_every_swing_with_no_smash(self):
        folder = self.session("l1", [1.3, None, 1.4, 1.2])
        result = run("later", "--session", folder)
        self.assertEqual(result.returncode, 2)
        self.assertIn("swing 2 has no smash", result.stderr)
        got = json.loads(run("later", "--session", folder, "--missed", "2").stdout)
        self.assertEqual(got["smash"], [1.3, 1.2, 1.4, 1.2])
        result = run("later", "--session", folder, "--practice", "9")
        self.assertIn("swing 9 is in --practice but not in the session", result.stderr)
        result = run("later", "--session", folder, "--practice", "1")
        self.assertIn("swing 1 has a smash", result.stderr)

    def test_only_down_the_line_swings_give_body_numbers(self):
        folder = self.session("l1", [1.3, 1.4, 1.35])
        path = folder / "summary.json"
        summary = json.loads(path.read_text())
        summary["per_swing"][1]["view"] = "face-on"
        path.write_text(json.dumps(summary))
        got = json.loads(run("later", "--session", folder, "--measure", "strike").stdout)
        self.assertEqual((got["smash"], got["values"]), ([1.3, 1.4, 1.35], [0.0, 0.2]))
        got = json.loads(run("later", "--session", folder, "--measure", "face_to_path").stdout)
        self.assertEqual(got["values"], [-2.0, -1.0, 0.0])


class JudgeTest(Case):
    def judge(self, lines, *flags):
        return run("judge", "--test", self.write_lines("test.jsonl", lines), *flags)

    def test_one_block_is_too_early(self):
        result = self.judge(blocks(1, 0.20, 0.03), "--cue-happened", "yes")
        self.assertEqual(verdict(result), "verdict: too early")
        self.assertNotIn("gain", result.stdout)

    def test_too_few_smash_reads_is_too_early(self):
        lines = [block(i, spread(1.3, 10, 0.03), spread(1.45, 7, 0.03)) for i in range(2)]
        self.assertEqual(verdict(self.judge(lines, "--cue-happened", "yes")), "verdict: too early")

    def test_four_blocks_with_too_few_reads_cannot_tell(self):
        lines = [block(i, spread(1.3, 5, 0.03), spread(1.45, 3, 0.03)) for i in range(4)]
        self.assertEqual(verdict(self.judge(lines, "--cue-happened", "yes")), "verdict: can't tell")

    def test_clear_gain_is_confirmed(self):
        result = self.judge(blocks(2, 0.12, 0.05), "--cue-happened", "yes")
        self.assertEqual(verdict(result), "verdict: confirmed")
        self.assertIn("+0.120", result.stdout)

    def test_no_gain_is_ruled_out(self):
        self.assertEqual(verdict(self.judge(blocks(2, 0, 0.03), "--cue-happened", "yes")), "verdict: ruled out")

    def test_unclear_gain_asks_for_a_block_then_stops(self):
        self.assertEqual(verdict(self.judge(blocks(2, 0.03, 0.12), "--cue-happened", "yes")), "verdict: next block")
        self.assertEqual(verdict(self.judge(blocks(3, 0.03, 0.12), "--cue-happened", "yes")), "verdict: next block")
        self.assertEqual(verdict(self.judge(blocks(4, 0.03, 0.12), "--cue-happened", "yes")), "verdict: can't tell")

    def test_gain_without_the_cue_keeps_the_cue(self):
        self.assertEqual(verdict(self.judge(blocks(2, 0.12, 0.05), "--cue-happened", "no")), "verdict: keep the cue")

    def test_no_gain_without_the_cue_tries_another(self):
        self.assertEqual(verdict(self.judge(blocks(2, 0, 0.03), "--cue-happened", "no")), "verdict: try another cue")
        self.assertEqual(verdict(self.judge(blocks(2, 0.03, 0.12), "--cue-happened", "no")), "verdict: try another cue")

    def strike_blocks(self, cue_reads=10):
        return [
            block(i, spread(1.3, 10, 0.05), spread(1.42, 10, 0.05), "strike", spread(0.0, 10, 0.2), spread(-0.8, cue_reads, 0.2))
            for i in range(2)
        ]

    def test_measure_decides_whether_the_cue_happened(self):
        down = self.judge(self.strike_blocks(), "--measure-direction", "down")
        self.assertEqual(verdict(down), "verdict: confirmed")
        up = self.judge(self.strike_blocks(), "--measure-direction", "up")
        self.assertEqual(verdict(up), "verdict: keep the cue")

    def test_the_number_beats_the_word_when_it_has_the_reads(self):
        result = self.judge(self.strike_blocks(), "--measure-direction", "up", "--cue-happened", "yes")
        self.assertEqual(verdict(result), "verdict: keep the cue")

    def test_few_measure_reads_need_the_golfers_word(self):
        lines = self.strike_blocks(cue_reads=0)
        lines[0]["cue"]["values"] = spread(-0.8, 5, 0.2)
        lines[1]["cue"]["values"] = spread(-0.8, 4, 0.2)
        self.assertEqual(verdict(self.judge(lines, "--measure-direction", "down")), "verdict: needs the golfer's word")
        self.assertEqual(verdict(self.judge(lines, "--measure-direction", "down", "--cue-happened", "yes")), "verdict: confirmed")

    def test_a_better_day_is_not_the_cue(self):
        lines = [
            block(0, spread(1.30, 10, 0.01), spread(1.30, 5, 0.01)),
            block(1, spread(1.45, 5, 0.01), spread(1.45, 10, 0.01)),
        ]
        out = verdict(self.judge(lines, "--cue-happened", "yes"))
        self.assertNotEqual(out, "verdict: confirmed")
        self.assertEqual(out, "verdict: ruled out")

    def test_a_range_above_zero_and_below_the_margin_is_confirmed(self):
        self.assertEqual(verdict(self.judge(blocks(2, 0.02, 0.01), "--cue-happened", "yes")), "verdict: confirmed")

    def test_the_same_line_twice_is_refused(self):
        line = blocks(1, 0.1, 0.05)[0]
        result = self.judge([line, line], "--cue-happened", "yes")
        self.assertEqual(result.returncode, 2)
        self.assertIn("swing 1 of b0 is in line 1 and line 2", result.stderr)

    def test_a_shot_in_two_blocks_is_refused(self):
        a = block(0, spread(1.3, 10, 0.05), spread(1.4, 10, 0.05), session="s")
        b = block(1, spread(1.4, 10, 0.05), spread(1.3, 10, 0.05), session="s", swings=(range(11, 21), range(1, 11)))
        result = self.judge([a, b], "--cue-happened", "yes")
        self.assertEqual(result.returncode, 2)
        self.assertIn("swing 11 of s is in line 1 and line 2", result.stderr)
        b = block(1, spread(1.3, 10, 0.05), spread(1.4, 10, 0.05), session="s", swings=(range(20, 30), range(30, 40)))
        result = self.judge([a, b], "--cue-happened", "yes")
        self.assertEqual(result.returncode, 2)
        self.assertIn("swing 20 of s is in line 1 and line 2", result.stderr)

    def test_two_clubs_in_one_test_are_refused(self):
        lines = [blocks(1, 0.1, 0.05)[0], block(1, spread(1.3, 10, 0.05), spread(1.4, 10, 0.05), club="driver")]
        result = self.judge(lines, "--cue-happened", "yes")
        self.assertEqual(result.returncode, 2)
        self.assertIn("club", result.stderr)

    def damaged(self, mutate, message):
        lines = blocks(2, 0.12, 0.05)
        mutate(lines[1])
        path = self.dir / "damaged.jsonl"
        path.write_text("".join(json.dumps(x) + "\n" for x in lines))
        result = run("judge", "--test", path, "--cue-happened", "yes")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertEqual(len(result.stderr.strip().splitlines()), 1, result.stderr)
        self.assertIn("line 2", result.stderr)
        self.assertIn(message, result.stderr)

    def test_a_damaged_line_exits_2_naming_its_line(self):
        self.damaged(lambda b: b["normal"].pop("swings"), "normal swings")
        self.damaged(lambda b: b["cue"].update(smash=b["cue"]["smash"][:-1]), "not the same length")
        self.damaged(lambda b: b["cue"].update(smash=[float("nan")] * 10), "smash is not a list of numbers")
        self.damaged(lambda b: b["cue"].update(smash=["1.4"] * 10), "smash is not a list of numbers")
        self.damaged(lambda b: b["cue"].update(swings=[], smash=[], values=[]), "swings")
        self.damaged(lambda b: b["cue"].update(values=[0.1] * 11), "more reads than there are swings")
        self.damaged(lambda b: b.update(normal=[1, 2]), "normal is not an object")
        self.damaged(lambda b: b.pop("captured"), "captured")
        self.damaged(lambda b: b.update(measure="carry_raw"), "measure")
        path = self.dir / "text.jsonl"
        path.write_text(json.dumps(blocks(1, 0.1, 0.05)[0]) + "\nnot json\n")
        result = run("judge", "--test", path, "--cue-happened", "yes")
        self.assertEqual(result.returncode, 2)
        self.assertIn("line 2", result.stderr)
        path.write_text("[1, 2]\n")
        self.assertIn("line 1: not an object", run("judge", "--test", path, "--cue-happened", "yes").stderr)

    def test_a_captured_time_may_end_in_z(self):
        lines = blocks(2, 0.12, 0.05)
        for line in lines:
            line["captured"] = line["captured"].replace("-05:00", "Z")
        result = self.judge(lines, "--cue-happened", "yes")
        self.assertEqual(verdict(result) if result.stdout else result.stderr, "verdict: confirmed")

    def test_the_golfers_word_cannot_beat_a_number_with_the_reads(self):
        result = self.judge(self.strike_blocks(), "--cue-happened", "yes")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--measure-direction", result.stderr)

    def test_a_flag_is_required_and_five_blocks_are_refused(self):
        result = self.judge(blocks(2, 0.1, 0.05))
        self.refused_in_one_line(result, "judge needs --measure-direction or --cue-happened")
        result = self.judge(blocks(5, 0.1, 0.05), "--cue-happened", "yes")
        self.refused_in_one_line(result, "5 blocks, a test has at most 4")

    def test_evidence_that_cannot_be_read_exits_2_naming_its_line(self):
        good = json.dumps(blocks(1, 0.1, 0.05)[0])
        bad_measure = json.dumps({**json.loads(good), "measure": ["strike"]})
        empty_measure = json.dumps({**json.loads(good), "measure": {}})
        huge = good.replace("1.3", "1" + "0" * 400, 1)
        cases = {
            "a list as the measure": bad_measure.encode(),
            "an object as the measure": empty_measure.encode(),
            "an integer too big for a float": huge.encode(),
            "text that is not UTF-8": b'{"session": "\xff"}',
            "nesting too deep": b"[" * 200000,
        }
        for name, row in cases.items():
            with self.subTest(name):
                path = self.dir / "evidence.jsonl"
                path.write_bytes(good.encode() + b"\n" + row + b"\n")
                result = run("judge", "--test", path, "--cue-happened", "yes")
                self.refused_in_one_line(result, "line 2")
                self.assertNotIn("Traceback", result.stderr)


class HeaderTest(Case):
    NEW = """# Session s1

- Source: IMG_1.MOV
- Pipeline: eval
- Venue: sim
- Club: 7 iron

## How to read this session

- Start with the sequence sheet.

Ball flight: 5 good, 2 fair, 1 poor (graded by sim smash factor)

| Swing | Impact | Grade |
|---|---|---|
| swing-01 | 41.20s | good |

## Sim

| Swing | Smash |
"""
    OLD = "# Session s0\n\n- Club: 7 iron\n\n## How to read this session\n\n- Look at the frames.\n\n## Sim\n\n| Run | Smash |\n| 01 | 1.3 |\n"

    def header(self, text):
        folder = self.dir / "s1"
        folder.mkdir(exist_ok=True)
        (folder / "session.md").write_bytes(text if isinstance(text, bytes) else text.encode())
        return run("header", "--session", folder)

    def test_the_grade_line_and_every_table_stay_out(self):
        result = self.header(self.NEW)
        self.assertEqual(result.returncode, 0, result.stderr)
        for kept in ("- Club: 7 iron", "- Pipeline: eval", "## How to read this session", "Start with the sequence sheet."):
            self.assertIn(kept, result.stdout)
        for left in ("Ball flight", "good", "| Swing", "## Sim", "41.20s"):
            self.assertNotIn(left, result.stdout)

    def test_an_old_layout_with_no_grade_line_stops_at_its_first_table_or_section(self):
        result = self.header(self.OLD)
        self.assertIn("Look at the frames.", result.stdout)
        for left in ("## Sim", "| Run", "1.3"):
            self.assertNotIn(left, result.stdout)
        result = self.header("- Club: 7 iron\n\nnotes\n\n| a | b |\nsecret\n")
        self.assertEqual(result.stdout, "- Club: 7 iron\n\nnotes\n\n")

    def test_a_swing_table_before_the_grade_line_wins(self):
        self.assertEqual(self.header("a\n| Swing | x |\nBall flight: 1 good\n").stdout, "a\n")

    def test_a_missing_or_non_utf8_file_exits_2(self):
        result = run("header", "--session", self.dir / "nowhere")
        self.refused_in_one_line(result, "session.md")
        self.refused_in_one_line(self.header(b"Club: \xff\n"), "session.md", "not UTF-8")


class FixedTest(Case):
    def make_test(self, measure="face_to_path"):
        lines = [block(i, spread(1.30, 10, 0.05), spread(1.42, 10, 0.05), measure, spread(4.0, 10, 0.5), spread(1.0, 10, 0.5)) for i in range(2)]
        return self.write_lines("test.jsonl", lines)

    def fixed(self, test, lines, *flags):
        return run("fixed", "--test", test, "--later", self.write_lines("later.jsonl", lines), *flags)

    def days(self, days, reads, gain=0.10, values=None):
        return [
            later(i, spread(1.30 + gain, reads, 0.05), d, "face_to_path", values if values is not None else spread(0.0, reads, 0.5))
            for i, d in enumerate(days)
        ]

    def test_fixed_needs_three_days_and_forty_reads(self):
        test = self.make_test()
        flags = ("--measure-direction", "down")
        two_days = self.fixed(test, self.days([10, 10, 11], 15), *flags)
        self.assertEqual(verdict(two_days), "verdict: not yet")
        self.assertIn("days", two_days.stdout)
        few = self.fixed(test, self.days([10, 11, 12], 13), *flags)
        self.assertEqual(verdict(few), "verdict: not yet")
        self.assertIn("40", few.stdout)
        done = self.fixed(test, self.days([10, 11, 12], 15), *flags)
        self.assertEqual(verdict(done), "verdict: fixed", done.stdout)
        word = self.fixed(test, self.days([10, 11, 12], 15, values=[]), "--fault-gone", "yes")
        self.assertEqual(verdict(word), "verdict: fixed")

    def test_the_golfers_word_cannot_beat_a_number_with_the_reads(self):
        result = self.fixed(self.make_test(), self.days([10, 11, 12], 15), "--fault-gone", "yes")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--measure-direction", result.stderr)

    def test_strike_goes_by_the_golfers_word_even_with_the_reads(self):
        lines = [later(i, spread(1.40, 15, 0.05), d, "strike", spread(0.0, 15, 0.5)) for i, d in enumerate((10, 11, 12))]
        result = self.fixed(self.make_test("strike"), lines, "--fault-gone", "yes")
        self.assertEqual(verdict(result), "verdict: fixed", result.stderr)

    def test_better_smash_with_the_fault_unchanged_is_not_fixed(self):
        test = self.make_test()
        same = lambda: spread(4.0, 15, 0.5)
        lines = [later(i, spread(1.40, 15, 0.05), d, "face_to_path", same()) for i, d in enumerate((10, 11, 12))]
        result = self.fixed(test, lines, "--measure-direction", "down")
        self.assertEqual(verdict(result), "verdict: not yet")
        self.assertIn("face_to_path", result.stdout)
        result = self.fixed(test, self.days([10, 11, 12], 15, values=[]), "--fault-gone", "no")
        self.assertEqual(verdict(result), "verdict: not yet")
        self.assertIn("missing: face_to_path changed", result.stdout)

    def test_no_smash_gain_is_not_fixed(self):
        result = self.fixed(self.make_test(), self.days([10, 11, 12], 15, gain=0.0, values=[]), "--fault-gone", "yes")
        self.assertEqual(verdict(result), "verdict: not yet")
        self.assertIn("smash", result.stdout)

    def test_no_way_to_judge_the_fault_needs_the_golfers_word(self):
        lines = self.days([10, 11, 12], 15, values=[])
        result = self.fixed(self.make_test(), lines, "--measure-direction", "down")
        self.assertEqual(verdict(result), "verdict: needs the golfer's word")

    def test_strike_is_not_compared_between_sessions(self):
        test = self.make_test("strike")
        result = self.fixed(test, self.days([10, 11, 12], 15), "--measure-direction", "up")
        self.assertEqual(result.returncode, 2)
        self.assertIn("strike does not compare between sessions", result.stderr)

    def test_fixed_ignores_sessions_before_the_test_ended(self):
        lines = self.days([10, 11, 12], 15)
        lines[0]["captured"] = "2026-12-01T08:00:00-05:00"
        result = self.fixed(self.make_test(), lines, "--fault-gone", "yes")
        self.assertEqual(result.returncode, 2)
        self.assertIn("line 1: l0 was captured before the test ended", result.stderr)

    def test_a_session_on_the_day_the_test_ended_is_not_a_later_day(self):
        lines = self.days([10, 11, 12], 15)
        lines[0]["captured"] = "2026-12-02T19:00:00-05:00"
        result = self.fixed(self.make_test(), lines, "--fault-gone", "yes")
        self.assertEqual(result.returncode, 2)
        self.assertIn("line 1: l0 was captured on the day the test ended", result.stderr)

    def test_the_same_later_line_twice_is_refused(self):
        line = self.days([10], 15)[0]
        result = self.fixed(self.make_test(), [line, line], "--fault-gone", "yes")
        self.assertEqual(result.returncode, 2)
        self.assertIn("line 2: l0 is already in the test or listed twice", result.stderr)

    def test_a_test_that_confirmed_nothing_is_refused(self):
        later_lines = self.days([10, 11, 12], 15, values=[])
        cases = {
            "it has 1 blocks and 20 reads": blocks(1, 0.12, 0.05, n=20),
            "it has 2 blocks and 14 reads": blocks(2, 0.12, 0.05, n=7),
            "is not wholly above 0": blocks(2, 0.0, 0.05),
        }
        for message, lines in cases.items():
            with self.subTest(message):
                path = self.write_lines("weak.jsonl", lines)
                result = self.fixed(path, later_lines, "--fault-gone", "yes")
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)

    def test_a_later_file_that_cannot_be_read_exits_2_naming_its_line(self):
        good = json.dumps(self.days([10], 15, values=[])[0])
        self.assertIn('"measure": "face_to_path"', good)
        for name, row in {"not UTF-8": b'{"s": "\xff"}', "too deep": b"[" * 200000, "a list as the measure": good.replace('"measure": "face_to_path"', '"measure": [1]').encode()}.items():
            with self.subTest(name):
                path = self.dir / "later.jsonl"
                path.write_bytes(good.encode() + b"\n" + row + b"\n")
                result = run("fixed", "--test", self.make_test(), "--later", path, "--fault-gone", "yes")
                self.refused_in_one_line(result, "line 2")

    def test_a_later_session_is_a_day_in_the_last_blocks_own_offset(self):
        test = self.make_test()
        same_evening = self.days([10], 15, values=[])
        same_evening[0]["captured"] = "2026-12-03T02:00:00+00:00"
        result = self.fixed(test, same_evening, "--fault-gone", "yes")
        self.refused_in_one_line(result, "line 1", "on the day the test ended")
        lines = self.days([10, 11, 12], 15, values=[])
        lines[0]["captured"] = "2026-12-10T23:00:00-05:00"
        lines[1]["captured"] = "2026-12-11T03:00:00+00:00"
        result = self.fixed(test, lines, "--fault-gone", "yes")
        self.assertEqual(verdict(result), "verdict: not yet")
        self.assertIn("later days: 2", result.stdout)

    def test_a_time_too_near_the_edge_of_the_calendar_exits_2(self):
        for captured in ("0001-01-01T00:00:00+05:00", "9999-12-31T23:59:59-05:00"):
            with self.subTest(captured):
                lines = self.days([10, 11, 12], 15, values=[])
                lines[0]["captured"] = captured
                result = self.fixed(self.make_test(), lines, "--fault-gone", "yes")
                self.refused_in_one_line(result, "l0", "cannot")
                self.assertNotIn("Traceback", result.stderr)

    def test_a_damaged_later_line_exits_2_naming_its_line(self):
        lines = self.days([10, 11], 15, values=[])
        lines[1]["values"] = [0.0] * 16
        result = self.fixed(self.make_test(), lines, "--fault-gone", "yes")
        self.assertEqual(result.returncode, 2)
        self.assertIn("line 2", result.stderr)
        self.assertIn("more reads than there are swings", result.stderr)

    def test_another_club_is_refused(self):
        lines = self.days([10, 11, 12], 15)
        lines[1]["club"] = "driver"
        result = self.fixed(self.make_test(), lines, "--fault-gone", "yes")
        self.assertEqual(result.returncode, 2)
        self.assertIn("the lines are not all the same club", result.stderr)


if __name__ == "__main__":
    unittest.main()
