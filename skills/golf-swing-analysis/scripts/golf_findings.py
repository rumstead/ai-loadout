#!/usr/bin/env python3
"""The arithmetic of a golf review: chain.md leads, practice test verdicts and fixed.

Standard library only. Bad input exits 2 with one line on stderr.

    golf_findings.py leads --chain sessions/chain.md --club "7 iron"
    golf_findings.py header --session sessions/ID
    golf_findings.py block --session sessions/ID --set normal:6-10 --set cue:11-15 \\
        --set cue:16-20 --set normal:21-25 [--measure strike] [--practice 7,8] [--missed 9] [--unread 12]
    golf_findings.py judge --test test.jsonl (--measure-direction up|down | --cue-happened yes|no)
    golf_findings.py later --session sessions/ID [--measure face_to_path] \\
        [--practice 7,8] [--missed 9] [--unread 12]
    golf_findings.py fixed --test test.jsonl --later later.jsonl \\
        (--measure-direction up|down | --fault-gone yes|no)
"""

import argparse
import json
import math
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from statistics import NormalDist, fmean

DEFAULT_CLUB = "7 iron"  # a summary.json without a club predates the club tag
MAX_BLOCKS = 4
MIN_BLOCKS = 2
MIN_SMASH_READS = 15  # per side, to judge a test
MIN_MEASURE_READS = 10  # per side, for the finding's own number to decide
MIN_FIXED_DAYS = 3
MIN_FIXED_READS = 40
MARGIN = 0.05  # a gain whose whole range is below this is ruled out
LEAD_RHO = 0.4
LEAD_SWINGS = 25
LEAD_SESSIONS = 3

LEAD_NAMES = {
    "Strike": "Strike location",
    "Takeaway level or set": "Club position going back",
    "Halfway level or set": "Club position going back",
    "Spine loss": "Posture",
    "Spine address": "Posture",
    "Spine impact": "Posture",
    "Hips impact side": "Early extension",
    "Head top side": "Head movement",
    "Head top up": "Head movement",
    "Head impact side": "Head movement",
    "Head impact up": "Head movement",
    "Hands top": "Hand path",
    "Hands impact side": "Hand path",
    "Hands impact up": "Hand path",
    "Backswing s": "Tempo",
    "Downswing s": "Tempo",
    "Tempo": "Tempo",
    "Path": "Club path",
    "Face to path": "Face to path",
}
# per_swing keys behind the lead names; body, strike and timing count only from down the line swings
DOWN_THE_LINE = {
    "strike", "spine_loss", "spine_address", "spine_impact", "hips_impact_side", "head_top_side",
    "head_top_up", "head_impact_side", "head_impact_up", "hands_top", "hands_impact_side",
    "hands_impact_up", "backswing_s", "downswing_s", "tempo",
}  # fmt: skip
MEASURES = DOWN_THE_LINE | {"club_path", "face_to_path"}
VIEW = "down the line"
RESULT_LINES = ("Ball flight:", "| Swing ")  # where session.md starts showing results
SECTION_LINES = ("|", "## Sim", "## Timing", "## Body", "## By grade")  # the same, with no grade line
MEASURE_HEADER = "| Measure | With ball speed | Swings | Sessions | With strike | Swings | Sessions |"
COUNTS_HEADER = "| Takeaway | Posture | Swings | Strike near | Strike off | Mean strike off |"


def die(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(2)


class Parser(argparse.ArgumentParser):
    def error(self, message):
        die(message)


def gain(blocks: list[tuple[list[float], list[float]]]) -> tuple[float, float, float]:
    """Cue minus normal and its 95% range, each block compared within itself."""
    ss = n = weight = total = 0.0
    for normal, cue in blocks:
        a, b = fmean(normal), fmean(cue)
        w = len(normal) * len(cue) / (len(normal) + len(cue))
        ss += sum((x - a) ** 2 for x in normal) + sum((x - b) ** 2 for x in cue)
        n += len(normal) + len(cue)
        weight += w
        total += w * (b - a)
    df = n - 2 * len(blocks)
    half = t975(df) * (ss / df / weight) ** 0.5
    return total / weight, total / weight - half, total / weight + half


def t975(df: float) -> float:
    z = NormalDist().inv_cdf(0.975)
    return (
        z
        + (z**3 + z) / (4 * df)
        + (5 * z**5 + 16 * z**3 + 3 * z) / (96 * df**2)
        + (3 * z**7 + 19 * z**5 + 17 * z**3 - 15 * z) / (384 * df**3)
    )


def show(g, lo, hi):
    return f"{g:+.3f} (95% range {lo:+.3f} to {hi:+.3f})"


def both_sides(pairs):
    """The blocks where each side has reads; a block with an empty side cannot be compared."""
    return [(x, y) for x, y in pairs if x and y]


def reads(pairs):
    return sum(len(x) for x, _ in pairs), sum(len(y) for _, y in pairs)


def decide(direction, pairs, word, number_ok=True):
    """Whether a change happened: the number when it has the reads, else the golfer's word."""
    pairs = both_sides(pairs)
    enough = min(reads(pairs)) >= MIN_MEASURE_READS
    if enough and number_ok and not direction:
        die(f"the number has {min(reads(pairs))} reads a side and decides, give --measure-direction up or down")
    if enough and direction:
        g, lo, hi = gain(pairs)
        return (lo > 0 if direction == "up" else hi < 0), show(g, lo, hi)
    if word:
        return word == "yes", "golfer's word"
    return None, "too few reads, needs the golfer's word"


def yes_no(value):
    return {True: "yes", False: "no", None: "unknown"}[value]


# leads


def read_tables(text, club):
    """The club's measure rows as {"full" or "recent": {row: (rho, swings, sessions)}}, and every club with a table."""
    tables, names, name, kind, table = {}, set(), None, None, None
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("## "):
            title = line[3:].strip()
            name = re.sub(r", from \d{4}-\d{2}-\d{2} on$", "", title)
            kind = None if name.lower() != club.lower() else ("full" if title == name else "recent")
            table = None
        elif not line.startswith("|"):
            table = None
        elif not lines[i - 1].startswith("|"):
            names.update([name] if name else [])
            if not kind:
                continue
            if line.strip() not in (MEASURE_HEADER, COUNTS_HEADER):
                die(f"chain.md has a table header I do not know: {line.strip()}")
            if not re.fullmatch(r"\|(\s*:?-+:?\s*\|)+", lines[i + 1].strip() if i + 1 < len(lines) else ""):
                die(f"chain.md has no separator under: {line.strip()}")
            table = line.strip()
        elif kind and table and not re.fullmatch(r"\|(\s*:?-+:?\s*\|)+", line.strip()):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) != len(table.strip("|").split("|")):
                die(f"chain.md row has {len(cells)} cells, not {len(table.strip('|').split('|'))}: {line.strip()}")
            if table == MEASURE_HEADER and cells[1]:
                try:
                    rho = float(cells[1])
                except ValueError:
                    die(f"chain.md has a value I cannot read: {cells[1]}")
                tables.setdefault(kind, {})[cells[0]] = (rho, count(cells[2]), count(cells[3]))
    return tables, names


def count(cell):
    if not cell:
        return 0
    found = re.match(r"\d+", cell)
    if not found:
        die(f"chain.md has a count I cannot read: {cell}")
    return int(found.group())


def cmd_leads(a):
    try:
        text = Path(a.chain).read_bytes().decode("utf-8")
    except OSError as e:
        die(f"cannot read {a.chain}: {e.strerror}")
    except UnicodeDecodeError:
        die(f"{a.chain} is not UTF-8 text")
    tables, names = read_tables(text, a.club)
    if a.club.lower() not in {n.lower() for n in names}:
        return print(f"no leads: no swings for {a.club} in chain.md, it has {', '.join(sorted(names)) or 'none'}")
    best = {}
    for row, finding in LEAD_NAMES.items():
        recent = tables.get("recent", {}).get(row)
        full = tables.get("full", {}).get(row)
        source, found = ("recent", recent) if recent and recent[1] >= LEAD_SWINGS else ("full", full)
        if not found:
            continue
        rho, swings, sessions = found
        if abs(rho) >= LEAD_RHO and swings >= LEAD_SWINGS and sessions >= LEAD_SESSIONS:
            if finding not in best or abs(rho) > abs(best[finding][0]):
                best[finding] = (rho, swings, sessions, source)
    if not best:
        print("no leads")
    for finding, (rho, swings, sessions, source) in sorted(best.items(), key=lambda kv: -abs(kv[1][0])):
        print(f"{finding}: {rho:+.2f} with ball speed, {swings} swings, {sessions} sessions, {source} table")


# header, block and later


def cmd_header(a):
    path = Path(a.session) / "session.md"
    try:
        lines = path.read_bytes().decode("utf-8").splitlines(keepends=True)
    except OSError as e:
        die(f"cannot read {path}: {e.strerror}")
    except UnicodeDecodeError:
        die(f"{path} is not UTF-8 text")
    for stops in (RESULT_LINES, SECTION_LINES):
        stop = next((i for i, line in enumerate(lines) if line.startswith(stops)), None)
        if stop is not None:
            return sys.stdout.write("".join(lines[:stop]))
    sys.stdout.write("".join(lines))


def is_number(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return False
    try:
        return math.isfinite(x)
    except OverflowError:  # an integer too big for a float
        return False


def load_json(raw):
    """One JSON value from bytes, or ValueError saying why not."""
    try:
        return json.loads(raw.decode("utf-8"))
    except UnicodeDecodeError:
        raise ValueError("not UTF-8 text") from None
    except RecursionError:
        raise ValueError("nested too deep") from None


def read_session(folder):
    folder = Path(folder)
    try:
        summary = load_json((folder / "summary.json").read_bytes())
        swings = summary.get("per_swing") or []
        if not isinstance(swings, list):
            raise ValueError("per_swing is not a list")
        if not all(isinstance(s, dict) and isinstance(s.get("swing"), int) for s in swings):
            raise ValueError("per_swing has a swing with no number")
        if not all(s.get("smash") is None or is_number(s["smash"]) for s in swings):
            raise ValueError("per_swing has a smash that is not a number")
    except (OSError, ValueError, AttributeError) as e:
        die(f"cannot read {folder}/summary.json: {e.strerror if isinstance(e, OSError) else e}")
    club = summary.get("club") or DEFAULT_CLUB
    if club == "mixed":
        die(f"{folder.name} is a mixed-club session, it cannot be a test")
    if not summary.get("captured"):
        die(f"{folder.name} has no captured time")
    return summary, club, swings


def measure_value(swing, measure):
    if measure in DOWN_THE_LINE and swing.get("view") != VIEW:
        return None
    if measure == "spine_loss":
        a, b = swing.get("spine_address"), swing.get("spine_impact")
        value = a - b if is_number(a) and is_number(b) else None
    else:
        value = swing.get(measure)
    return value if is_number(value) else None


def check_measure(measure):
    if measure and measure not in MEASURES:
        die(f"--measure {measure} is not behind a lead name, use one of: {', '.join(sorted(MEASURES))}")


def parse_numbers(text):
    """Swing numbers from '6-10,12'."""
    out = []
    for part in text.split(","):
        found = re.fullmatch(r"\s*(\d+)(?:-(\d+))?\s*", part)
        if not found:
            die(f"cannot read the swing numbers {text!r}")
        low = int(found.group(1))
        high = int(found.group(2) or low)
        if high < low:
            die(f"the range {low}-{high} runs backwards")
        out += range(low, high + 1)
    return out


def parse_sets(items):
    sets = {"normal": [], "cue": []}
    for item in items:
        name, _, numbers = item.partition(":")
        if name not in sets:
            die(f"--set takes normal:A-B or cue:A-B, not {item!r}")
        sets[name] += parse_numbers(numbers)
    for name, numbers in sets.items():
        if not numbers:
            die(f"--set has no {name} swings")
    return sets


def settle(by_number, numbers, a, where):
    """Each counted swing's smash. Practice and unread swings are left out, a missed one gets the lowest."""
    listed = {}
    for name in ("practice", "missed", "unread"):
        for n in parse_numbers(getattr(a, name)) if getattr(a, name) else []:
            if n in listed:
                die(f"swing {n} is in both --{listed[n]} and --{name}")
            if n not in numbers:
                die(f"swing {n} is in --{name} but {where}")
            if by_number[n].get("smash") is not None:
                die(f"swing {n} has a smash, so it cannot be in --{name}")
            listed[n] = name
    if all(by_number[n].get("smash") is None for n in numbers):
        die("no smash reads, only sim swings can be a test")
    for n in numbers:
        if by_number[n].get("smash") is None and n not in listed:
            die(f"swing {n} has no smash: say whether it was practice, missed or unread")
    lowest = min(by_number[n]["smash"] for n in numbers if n not in listed)
    return {n: lowest if listed.get(n) == "missed" else by_number[n]["smash"] for n in numbers if listed.get(n) not in ("practice", "unread")}


def cmd_block(a):
    check_measure(a.measure)
    summary, club, swings = read_session(a.session)
    session = summary.get("session") or Path(a.session).name
    by_number = {s["swing"]: s for s in swings}
    sets = parse_sets(a.set)
    numbers = [n for ns in sets.values() for n in ns]
    for n in numbers:
        if n not in by_number:
            die(f"swing {n} is not in {session}")
        if numbers.count(n) > 1:
            die(f"swing {n} is in both sets or listed twice")
    settled = settle(by_number, set(numbers), a, "in no set")
    out = {"session": session, "captured": summary["captured"], "club": club, "measure": a.measure}
    for name, ns in sets.items():
        kept = [n for n in ns if n in settled]
        if not kept:
            die(f"every {name} swing was left out")
        values = [measure_value(by_number[n], a.measure) for n in kept] if a.measure else []
        out[name] = {"swings": kept, "smash": [settled[n] for n in kept], "values": [v for v in values if v is not None]}
    print(json.dumps(out))


def cmd_later(a):
    check_measure(a.measure)
    summary, club, swings = read_session(a.session)
    by_number = {s["swing"]: s for s in swings}
    settled = settle(by_number, set(by_number), a, "not in the session")
    values = [measure_value(by_number[n], a.measure) for n in settled] if a.measure else []
    print(json.dumps({
        "session": summary.get("session") or Path(a.session).name,
        "captured": summary["captured"],
        "club": club,
        "measure": a.measure,
        "smash": list(settled.values()),
        "values": [v for v in values if v is not None],
    }))


# judge and fixed


def when(line):
    try:
        moment = datetime.fromisoformat(re.sub("Z$", "+00:00", line["captured"]))  # 3.9 cannot read a Z
    except (KeyError, TypeError, ValueError):
        raise ValueError("captured is not a time") from None
    return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)


def numbers_in(line, key, longest=None):
    items = line.get(key)
    if not isinstance(items, list) or not all(is_number(x) for x in items):
        raise ValueError(f"{key} is not a list of numbers")
    if longest is not None and len(items) > longest:
        raise ValueError(f"{key} has more reads than there are swings")
    return items


def check_common(line):
    if not isinstance(line, dict):
        raise ValueError("not an object")
    if not all(isinstance(line.get(k), str) and line[k] for k in ("session", "club")):
        raise ValueError("session and club must be text")
    if line.get("measure") is not None and (not isinstance(line["measure"], str) or line["measure"] not in MEASURES):
        raise ValueError(f"measure {line['measure']!r} is not one I know")
    when(line)


def check_block(line):
    check_common(line)
    for side in ("normal", "cue"):
        part = line.get(side)
        if not isinstance(part, dict):
            raise ValueError(f"{side} is not an object")
        swings = part.get("swings")
        if not isinstance(swings, list) or not swings or not all(isinstance(n, int) and not isinstance(n, bool) for n in swings):
            raise ValueError(f"{side} swings is not a list of swing numbers")
        if len(set(swings)) != len(swings):
            raise ValueError(f"{side} swings has a swing twice")
        if len(numbers_in(part, "smash")) != len(swings):
            raise ValueError(f"{side} smash and swings are not the same length")
        numbers_in(part, "values", len(swings))


def check_later(line):
    check_common(line)
    if not numbers_in(line, "smash"):
        raise ValueError("smash is empty")
    numbers_in(line, "values", len(line["smash"]))


def read_lines(path, check):
    """The lines of a .jsonl file as (line number, object), each checked."""
    try:
        rows = Path(path).read_bytes().splitlines()
    except OSError as e:
        die(f"cannot read {path}: {e.strerror}")
    out = []
    for n, row in enumerate(rows, 1):
        if row.strip():
            try:
                line = load_json(row)
                check(line)
            except ValueError as e:
                die(f"{path} line {n}: {e}")
            out.append((n, line))
    if not out:
        die(f"{path} has no lines")
    return out


def same_club_and_measure(lines):
    for key in ("club", "measure"):
        if len({x.get(key) for _, x in lines}) > 1:
            die(f"the lines are not all the same {key}: {sorted(str(x.get(key)) for _, x in lines)}")


def read_blocks(path):
    lines = read_lines(path, check_block)
    if len(lines) > MAX_BLOCKS:
        die(f"{len(lines)} blocks, a test has at most {MAX_BLOCKS}")
    same_club_and_measure(lines)
    seen = {}
    for n, line in lines:
        for side in ("normal", "cue"):
            for swing in line[side]["swings"]:
                if (line["session"], swing) in seen:
                    die(f"swing {swing} of {line['session']} is in line {seen[line['session'], swing]} and line {n}")
                seen[line["session"], swing] = n
    return [line for _, line in lines]


def cmd_judge(a):
    if not (a.measure_direction or a.cue_happened):
        die("judge needs --measure-direction or --cue-happened")
    blocks = read_blocks(a.test)
    pairs = both_sides([(b["normal"]["smash"], b["cue"]["smash"]) for b in blocks])
    normal, cue = reads(pairs)
    print(f"blocks: {len(blocks)}")
    print(f"smash reads: {normal} normal, {cue} cue")
    if len(blocks) < MIN_BLOCKS or min(normal, cue) < MIN_SMASH_READS:
        return print("verdict: " + ("can't tell" if len(blocks) == MAX_BLOCKS else "too early"))
    g, lo, hi = gain(pairs)
    print(f"smash gain: {show(g, lo, hi)}")
    pairs = [(b["normal"]["values"], b["cue"]["values"]) for b in blocks]
    happened, how = decide(a.measure_direction, pairs, a.cue_happened)
    print(f"cue happened: {yes_no(happened)} ({how})")
    if happened is None:
        return print("verdict: needs the golfer's word")
    if lo > 0:
        result = "confirmed" if happened else "keep the cue"
    elif hi < MARGIN:
        result = "ruled out" if happened else "try another cue"
    elif not happened:
        result = "try another cue"
    else:
        result = "can't tell" if len(blocks) == MAX_BLOCKS else "next block"
    print(f"verdict: {result}")


def test_end(blocks):
    return max(when(b) for b in blocks)


def day(line, end):
    """The calendar day of a line in the offset of the test's last block."""
    try:
        return when(line).astimezone(end.tzinfo).date()
    except OverflowError:
        die(f"cannot work out the day of {line['session']}, its captured time is at the edge of the calendar")


def read_later(path, blocks):
    lines = read_lines(path, check_later)
    same_club_and_measure([(0, blocks[0])] + lines)
    end = test_end(blocks)
    ended = end.date()
    seen = {b["session"] for b in blocks}
    for n, line in lines:
        if line["session"] in seen:
            die(f"{path} line {n}: {line['session']} is already in the test or listed twice")
        seen.add(line["session"])
        if day(line, end) < ended:
            die(f"{path} line {n}: {line['session']} was captured before the test ended")
        if day(line, end) == ended:
            die(f"{path} line {n}: {line['session']} was captured on the day the test ended, it is not a later day")
    return [line for _, line in lines]


def check_test(blocks):
    """A test that could not be judged confirmed cannot have a fault to fix."""
    pairs = both_sides([(b["normal"]["smash"], b["cue"]["smash"]) for b in blocks])
    if len(blocks) < MIN_BLOCKS or min(reads(pairs)) < MIN_SMASH_READS:
        die(f"the test needs {MIN_BLOCKS} blocks with {MIN_SMASH_READS} smash reads a side, it has {len(blocks)} blocks and {min(reads(pairs))} reads")
    g, lo, hi = gain(pairs)
    if lo <= 0:
        die(f"the test's smash range {show(g, lo, hi)} is not wholly above 0, so it did not confirm anything")


def cmd_fixed(a):
    if not (a.measure_direction or a.fault_gone):
        die("fixed needs --measure-direction or --fault-gone")
    blocks = read_blocks(a.test)
    measure = blocks[0].get("measure")
    if a.measure_direction and measure == "strike":
        die("strike does not compare between sessions, use --fault-gone")
    check_test(blocks)
    later = read_later(a.later, blocks)
    normal = [x for b in blocks for x in b["normal"]["smash"]]
    smash = [x for line in later for x in line["smash"]]
    days = len({day(line, test_end(blocks)) for line in later})
    g, lo, hi = gain([(normal, smash)])
    print(f"later days: {days}, smash reads: {len(smash)}")
    print(f"smash against the normal swings: {show(g, lo, hi)}")
    pairs = [([x for b in blocks for x in b["normal"]["values"]], [x for line in later for x in line["values"]])]
    changed, how = decide(a.measure_direction, pairs, a.fault_gone, measure != "strike")
    print(f"{measure or 'the fault'} changed the intended way: {yes_no(changed)} ({how})")
    missing = []
    if days < MIN_FIXED_DAYS:
        missing.append(f"later sim swings on {MIN_FIXED_DAYS} days, have {days}")
    if len(smash) < MIN_FIXED_READS:
        missing.append(f"{MIN_FIXED_READS} smash reads, have {len(smash)}")
    if lo <= 0:
        missing.append("smash clearly above the normal swings")
    if changed is False:
        missing.append(f"{measure or 'the fault'} changed the intended way")
    for item in missing:
        print(f"missing: {item}")
    if missing:
        print("verdict: not yet")
    elif changed is None:
        print("verdict: needs the golfer's word")
    else:
        print("verdict: fixed")


def main(argv=None):
    ap = Parser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("leads", help="correlations in chain.md that are leads")
    p.add_argument("--chain", required=True)
    p.add_argument("--club", required=True)
    p.set_defaults(func=cmd_leads)

    p = sub.add_parser("header", help="session.md up to its first result")
    p.add_argument("--session", required=True)
    p.set_defaults(func=cmd_header)

    p = sub.add_parser("block", help="one block of a practice test, as a JSON line")
    p.add_argument("--session", required=True)
    p.add_argument("--set", action="append", required=True, help="normal:6-10 or cue:11-15")
    p.add_argument("--measure")
    for flag in ("--practice", "--missed", "--unread"):
        p.add_argument(flag, help="swing numbers, such as 7,8 or 7-9")
    p.set_defaults(func=cmd_block)

    p = sub.add_parser("judge", help="the verdict of a practice test")
    p.add_argument("--test", required=True, help="the block lines, 2 to 4")
    p.add_argument("--measure-direction", choices=("up", "down"))
    p.add_argument("--cue-happened", choices=("yes", "no"))
    p.set_defaults(func=cmd_judge)

    p = sub.add_parser("later", help="one later sim session, as a JSON line")
    p.add_argument("--session", required=True)
    p.add_argument("--measure")
    for flag in ("--practice", "--missed", "--unread"):
        p.add_argument(flag, help="swing numbers, such as 7,8 or 7-9")
    p.set_defaults(func=cmd_later)

    p = sub.add_parser("fixed", help="whether a confirmed fault is fixed")
    p.add_argument("--test", required=True)
    p.add_argument("--later", required=True)
    p.add_argument("--measure-direction", choices=("up", "down"))
    p.add_argument("--fault-gone", choices=("yes", "no"))
    p.set_defaults(func=cmd_fixed)

    args = ap.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
