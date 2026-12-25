"""Three predictions about new tags, scored in one run on the holder's own machine. DRAFT, for @boris-timofeenko to look at. Not for use yet.

  three.py CODAS.csv MOVE.csv [LISTENED.csv]     prints totals by day and three verdicts. No times, depths, tag names or day labels
  three.py --selftest                            made-up tags, under a minute

CODAS.csv     day, tag, start_s, duration_s, kind, wearer     one row for each coda on the record of a tag, whoever made it
              day: any label, tags worn at the same time share it. kind: 1+1+3, 5R1, ... as in the 2014-2016 table.
              wearer: 1 the wearer made it, 0 another whale, empty not known, or claimed by two tags
MOVE.csv      tag, second, depth_m, pitch_deg                 a row a second, only while the tag was on the whale. pitch: nose down is minus
LISTENED.csv  tag, start_s, end_s                             every stretch that was searched for codas. Rests count only there. Without it prediction 3 reads NOT KNOWN
All times of a tag count from the same start.

1  1+1+3 lasts longer while the whale rises than while it sinks    @AndreyBobrov, #1895. Scored by new_tags.py, unchanged
2  5R1 belongs to the steep way down                               @boris-timofeenko, #1947
3  no codas while a sperm whale rests upright                      @boris-timofeenko, #2447
"""
import csv, hashlib, sys
from collections import defaultdict
from itertools import product
from math import factorial
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import new_tags as first

FROZEN = "bfa52259bf144dfc02e94ef293c12ec09c71c4f6d2a5a2fffa571be1cb235da8"
Q = "1+1+3", "5R1"
UP, LEAST, DATES, ODDS = 20, 10, 4, .05        # settled with @boris-timofeenko in #2447 on 24 December 2026: calls going up, calls expected in rests, dates that count, joint odds


def table(path, need):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    miss = [c for c in need if not rows or c not in rows[0]]
    if miss:
        sys.exit(f"{Path(path).name}: no rows or no column {', '.join(miss)}")
    return rows


def number(x):
    return float(x) if x not in ("", None) else np.nan


def load(codas, move, listened=None):
    """codas: {tag: [(start, duration, kind, wearer)]}, move: {tag: (first second, depth, pitch)} once a second, heard: {tag: bool a second} or None, day: {tag: label}"""
    C, M, day, raw = defaultdict(list), {}, {}, defaultdict(list)
    for r in table(move, ("tag", "second", "depth_m", "pitch_deg")):
        raw[r["tag"]].append((number(r["second"]), number(r["depth_m"]), number(r["pitch_deg"])))
    for tag, v in raw.items():
        v = np.array(sorted(v))
        v = v[np.isfinite(v[:, 0]) & np.isfinite(v[:, 1])]
        t = np.arange(int(np.ceil(v[0, 0])), int(v[-1, 0]) + 1)
        near = np.abs(v[np.clip(np.searchsorted(v[:, 0], t), 0, len(v) - 1), 0] - t)
        near = np.minimum(near, np.abs(v[np.clip(np.searchsorted(v[:, 0], t) - 1, 0, len(v) - 1), 0] - t))
        z, q = (np.where(near <= 2, np.interp(t, v[:, 0], v[:, i]), np.nan) for i in (1, 2))     # gaps in the record stay gaps
        if np.nanmax(z) < 0 or np.nanmedian(z) < -5:
            sys.exit("MOVE.csv: depth must be positive downwards")
        if np.isfinite(q).any() and np.nanmax(np.abs(q)) < 1.6:
            sys.exit("MOVE.csv: pitch_deg looks like radians")
        M[tag] = t[0], z, q
    lost = 0
    for r in table(codas, ("day", "tag", "start_s", "duration_s", "kind", "wearer")):
        s, d = number(r["start_s"]), number(r["duration_s"])
        if r["tag"] not in M or not (M[r["tag"]][0] <= s < M[r["tag"]][0] + len(M[r["tag"]][1])):
            lost += 1
            continue
        if day.setdefault(r["tag"], r["day"]) != r["day"]:
            sys.exit("CODAS.csv: one tag has two days")
        C[r["tag"]].append((s, d, r["kind"].strip(), {"1": 1, "1.0": 1, "0": 0, "0.0": 0}.get(r["wearer"].strip())))
    heard = None
    if listened:
        heard = {k: np.zeros(len(z), bool) for k, (_, z, _) in M.items()}
        for r in table(listened, ("tag", "start_s", "end_s")):
            if r["tag"] in M:
                a, b = (int(number(r[k]) - M[r["tag"]][0]) for k in ("start_s", "end_s"))
                heard[r["tag"]][max(0, a):max(0, b)] = True
    return dict(C), M, heard, day, lost


def way(z, q, i):
    """Steep way down, steep way up or neither, over 20 s around second i. As in way-down/score.py of #1947."""
    if i < 10 or i + 10 >= len(z):
        return None
    v, tilt = (z[i + 10] - z[i - 10]) / 20, np.median(q[i - 10:i + 10])
    return None if not np.isfinite(v + tilt) else "down" if tilt < -45 and v > .5 else "up" if tilt > 45 and v < -.5 else "other"


def flips(x):
    """One-sided p when whole days change sign."""
    x = np.asarray(x, float)
    s = np.array(list(product((1, -1), repeat=len(x)))) if len(x) <= 14 else np.random.default_rng(1).choice((1, -1), (20000, len(x)))
    return np.mean((s * np.abs(x)).mean(1) >= x.mean() - 1e-12)


def second(C, M, day):
    """By day: share of calls on the steep way down, 5R1 less 1+1+3, wearers with three own calls of each. And 5R1 at 60 to 250 m by the way."""
    by, deep = defaultdict(list), {"down": [0, 0], "up": [0, 0]}
    for tag, calls in C.items():
        t0, z, q = M[tag]
        own = [(k, way(z, q, int(s - t0)), z[int(s - t0)]) for s, _, k, w in calls if w == 1]
        own = [c for c in own if c[1]]
        for k, w, depth in own:
            if w in deep and 60 < depth < 250:
                deep[w][0] += k == "5R1"
                deep[w][1] += 1
        a, b = ([w == "down" for k, w, _ in own if k == kind] for kind in ("5R1", "1+1+3"))
        if min(len(a), len(b)) >= 3:
            by[day[tag]].append((np.mean(a) - np.mean(b), len(a), len(b)))
    return by, deep


def second_verdict(by, deep):
    x, (n, of) = [np.mean([v[0] for v in d]) for d in by.values()], deep["up"]
    p = flips(x) if x else np.nan
    if of >= UP and n / of > .1:
        return "FAILS", p                                               # whales going up at 60 to 250 m make it too. Under 20 calls this clause is silent
    return ("TOO FEW DAYS" if len(x) < 6 else "HOLDS" if p < .05 else "NOT SHOWN"), p


def rests(z, q):
    """Upright rests as in experiments/asleep/rest.py (T-1621): steeper than 50 degrees, 2 to 40 m, pieces of 3 minutes joined over 2, five minutes or more."""
    v = np.full(len(q), np.nan)
    if len(q) >= 60:
        v[30:len(q) - 29] = np.median(np.lib.stride_tricks.sliding_window_view(q, 60), axis=1)
    with np.errstate(invalid="ignore"):
        ok = (np.abs(v) > 50) & (z > 2) & (z < 40)
    e, out = np.diff(np.r_[0, ok.astype(int), 0]), []
    for a, b in zip(np.flatnonzero(e == 1), np.flatnonzero(e == -1)):
        if b - a >= 180:
            if out and a - out[-1][1] <= 120:
                out[-1][1] = b
            else:
                out.append([a, b])
    on = np.zeros(len(z), bool)
    for a, b in out:
        on[a:b] = b - a >= 300 and b < len(z)
    return on


def third(C, M, heard, day):
    """By day: calls in rests, calls expected when all calls of a tag move round together, chance of so few, calls and minutes. Only listened time at 2 to 40 m."""
    by = defaultdict(list)
    for tag, calls in C.items():
        t0, z, q = M[tag]
        rest, k = rests(z, q), np.array([int(s - t0) for s, *_ in calls])
        with np.errstate(invalid="ignore"):
            wet = np.flatnonzero((z > 2) & (z < 40) & (heard[tag] if heard else True))
        if not len(wet) or not rest[wet].any():
            continue
        i = np.searchsorted(wet, k)
        ok = i < len(wet)
        ok[ok] &= np.abs(wet[i[ok]] - k[ok]) <= 2
        i, m = i[ok], rest[wet]
        if len(i) >= 20:
            moved = np.array([m[(i + h) % len(m)].sum() for h in range(0, len(m), 5)])
            if moved.mean() >= LEAST:
                by[day[tag]].append((int(m[i].sum()), moved.mean(), np.mean(moved <= m[i].sum()), len(i), m.sum() / 60))
    return {d: max(v, key=lambda r: (r[0] / r[1], r[2])) for d, v in by.items()}      # of two tags the one that speaks more against us


def together(by):
    """Fisher's method over the days: how often so few calls in rests come by chance on all of them."""
    x = -sum(np.log(max(r[2], 1e-12)) for r in by.values())
    return float(np.exp(-x) * sum(x ** k / factorial(k) for k in range(len(by)))) if by else np.nan


def third_verdict(by):
    """The wording of silent-sleep.md: few calls in rests on 80 % of the dates, rounded up, and so few on all of them together seldom by chance."""
    few = [r[0] < .1 * r[1] for r in by.values()]
    if len(few) < DATES:
        return "TOO FEW DAYS"
    if 5 * sum(few) < 4 * len(few):
        return "FAILS"
    return "HOLDS" if together(by) <= ODDS else "NOT SHOWN"


def report(C, M, heard, day, lost):
    say = print
    say(f"{len(M)} tags, {len(set(day.values()))} days with codas, {sum(map(len, C.values()))} codas; left out, no movement at that time: {lost}\nDays are numbered afresh in each part.")
    have = {k: sum(c[2] == k for v in C.values() for c in v) for k in Q}
    say("of the kinds asked for: " + ", ".join(f"{k} {n}" for k, n in have.items()) + ("" if min(have.values()) else "   <- none: check how kinds are named"))
    say("\n1. 1+1+3 LASTS LONGER WHILE THE WHALE RISES THAN WHILE IT SINKS (#1895)")
    c = [(day[t], t, s, d) for t, v in C.items() for s, d, k, _ in v if k == first.KIND]
    z = {t: (np.flatnonzero(np.isfinite(z)) + t0, z[np.isfinite(z)]) for t, (t0, z, _) in M.items()}
    first.show(first.days(c, z))
    say("beside it, level whales, a verdict of its own")
    first.show(first.days(c, z, first.STILL), ("at the surface", "hanging"))
    say("\n2. 5R1 BELONGS TO THE STEEP WAY DOWN (#1947)")
    by, deep = second(C, M, day)
    for i, v in enumerate(by.values(), 1):
        say(f"day {i}: on the way down 5R1 less 1+1+3 {100 * np.mean([x[0] for x in v]):+.0f} points ({', '.join(f'{a} and {b} calls' for _, a, b in v)})")
    word, p = second_verdict(by, deep)
    say(f"at 60 to 250 m 5R1 makes {deep['down'][0]} of {deep['down'][1]} own calls going down and {deep['up'][0]} of {deep['up'][1]} going up" + ("" if deep["up"][1] >= UP else f". Fewer than {UP} going up: that clause gives no verdict"))
    say(f"VERDICT: {word}" + (f", p = {p:.3f}" if by else ""))
    say("\n3. NO CODAS WHILE A SPERM WHALE RESTS UPRIGHT (#2447)")
    if heard is None:
        say("VERDICT: NOT KNOWN, the searched stretches are not given. A missing coda is not silence")
        return word, None
    by = third(C, M, heard, day)
    for i, (n, e, none, of, minutes) in enumerate(by.values(), 1):
        say(f"day {i}: {n} codas in {minutes:.0f} min of rest, {e:.0f} expected of {of}, so few by chance in {none:.1%}")
    if by:
        say(f"so few on all these days together by chance: p = {together(by):.2g}. HOLDS needs {ODDS} or less")
    last = third_verdict(by)
    say(f"VERDICT: {last}" + (". Few codas in rests, but that could be luck" if last == "NOT SHOWN" else ""))
    return word, last


if __name__ == "__main__":
    assert hashlib.sha256((HERE / "new_tags.py").read_bytes()).hexdigest() == FROZEN, "new_tags.py is not the frozen version"
    if sys.argv[1:] == ["--selftest"]:
        import three_test
        three_test.main()
    elif len(sys.argv) in (3, 4):
        report(*load(*sys.argv[1:]))
    else:
        sys.exit(__doc__)
