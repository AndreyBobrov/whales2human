"""Made-up tags for three.py: links that are there must be found, links that are not must not, and the printout must not name anything."""
import contextlib, csv, io, tempfile
from pathlib import Path

import numpy as np

import three as T

SHAPE = ((1200, 10, 10, -10), (400, 10, 610, -70), (1500, 610, 610, 0), (500, 610, 10, 60), (900, 10, 10, -10), (900, 12, 12, 80), (180, 5, 5, 0), (900, 12, 12, 80), (900, 10, 10, -10))
# awake, down, bottom, up, awake, rest, breath, rest, awake: seconds, depth from, depth to, pitch


def tag(rng, longer, steep, asleep, rest=900, talks=6, size=12):
    """One tag. longer: ln duration of 1+1+3 rising minus sinking. steep: 5R1 on the way down only. asleep: no codas in rests."""
    z, q, part = [], [], []
    for i, (n, a, b, p) in enumerate(SHAPE):
        n = rest if i in (5, 7) else n
        z.append(np.linspace(a, b, n)), q.append(np.full(n, p, float)), part.append(np.full(n, i))
    z, q, part = map(np.concatenate, (z, q, part))
    z, q = z + rng.normal(0, .1, len(z)), q + rng.normal(0, 3, len(q))
    codas, day = [], .1 * rng.normal()
    for i, n in ((1, 16), (3, 16)):
        for s in rng.choice(np.flatnonzero(part == i)[20:-20], n, replace=False):
            kind = "5R1" if rng.random() < (i == 1 if steep else .5) * (.5 if steep else 1) else "1+1+3"
            codas.append((s, np.exp(day + .12 * rng.normal() + longer * (i == 3)), kind, 1))
    wet = np.flatnonzero((z > 2) & (z < 40))
    for _ in range(talks):                                              # talks of size codas, twelve unless said
        while True:
            s = rng.choice(wet[:-90]) + np.sort(rng.uniform(0, 80, size))
            if not asleep or not np.isin(part[s.astype(int)], (5, 7)).any():
                break
        codas += [(x, np.exp(day + .12 * rng.normal()), "1+1+3", 0) for x in s]
    return codas, (0, z, q), part


def world(rng, days=8, **k):
    C, M, P = {}, {}, {}
    for d in range(days):
        C[f"t{d}"], M[f"t{d}"], P[f"t{d}"] = tag(rng, **k)
    return C, M, {t: np.ones(len(m[1]), bool) for t, m in M.items()}, {t: "day" + t for t in M}, P


def words(rng, n, **k):
    out = []
    for _ in range(n):
        C, M, heard, day, _ = world(rng, **k)
        z = {t: (np.arange(len(m[1])), m[1]) for t, m in M.items()}
        one = T.first.verdict([v[0] for v in T.first.days([(day[t], t, s, d) for t, v in C.items() for s, d, kind, _ in v if kind == "1+1+3"], z).values()])[0]
        out.append((one, T.second_verdict(*T.second(C, M, day))[0], T.third_verdict(T.third(C, M, heard, day))))
    return [np.mean([w[i] == "HOLDS" for w in out]) for i in range(3)]


def said(*data):
    """What report returns and everything it prints."""
    with contextlib.redirect_stdout(io.StringIO()) as f:
        got = T.report(*data)
    return got, f.getvalue()


def main():
    rng = np.random.default_rng(24)
    there, none = words(rng, 40, longer=.29, steep=True, asleep=True), words(rng, 150, longer=0., steep=False, asleep=False)
    print("share of worlds that read HOLDS, predictions 1, 2, 3")
    print("   links planted:", ", ".join(f"{x:.0%}" for x in there), "| no links:", ", ".join(f"{x:.0%}" for x in none))
    assert min(there) > .9 and max(none) < .1
    for rest, talks in ((900, 2), (330, 2)):
        luck = words(rng, 60, longer=0., steep=False, asleep=False, rest=rest, talks=talks)[2]
        print(f"   prediction 3 with no link, {2 * rest / 60:.0f} minutes of rest and {talks} talks a day: {luck:.0%}")

    by = lambda *odds, codas=0: {i: (codas if i < bad else 0, 20., p, 40, 30.) for i, p in enumerate(odds)}
    for want, bad, days in (("TOO FEW DAYS", 0, (.01,) * 3), ("HOLDS", 0, (.01,) * 4), ("HOLDS", 1, (.01,) * 5), ("FAILS", 1, (.01,) * 4), ("FAILS", 2, (.01,) * 6),
                            ("NOT SHOWN", 0, (.3,) * 5), ("HOLDS", 0, (.143,) * 4), ("NOT SHOWN", 0, (.145,) * 4)):       # four equal odds give .05 at .1439
        assert T.third_verdict(by(*days, codas=2)) == want, (want, days)      # 2 is a tenth of 20, and it must be under a tenth
    print("prediction 3, each of its four words where it belongs: ok")
    seen = {}
    for link in (True, False):                                           # one long talk a day lies in a rest or outside it as a whole
        seen[link] = [T.third_verdict(T.third(*world(rng, 5, longer=0., steep=False, asleep=link, talks=1, size=40)[:4])) for _ in range(60)]
        assert "HOLDS" not in seen[link]
    assert set(seen[True]) == {"NOT SHOWN"} and {"NOT SHOWN", "FAILS"} == set(seen[False])
    print(f"one long talk a day never reads HOLDS: ok. With no link {np.mean([w == 'NOT SHOWN' for w in seen[False]]):.0%} of worlds pass the first rule by luck")

    C, M, heard, day, P = world(rng, longer=.29, steep=True, asleep=True)
    awake = {t: ~np.isin(P[t], (5, 7)) for t in M}                       # whoever marked the codas skipped the rests
    assert not T.third(C, M, awake, day), "rests nobody listened to must not count"
    print("rests that nobody listened to are not scored: ok")

    with tempfile.TemporaryDirectory() as d:                             # through files, rows in any order
        d = Path(d)
        put = lambda name, head, rows: csv.writer(open(d / name, "w", newline="")).writerows([head] + [list(rows[i]) for i in rng.permutation(len(rows))])
        put("c.csv", ("day", "tag", "start_s", "duration_s", "kind", "wearer"), [(day[t], t, s, x, k, w) for t, v in C.items() for s, x, k, w in v])
        put("m.csv", ("tag", "second", "depth_m", "pitch_deg"), [(t, i, a, b) for t, (_, z, q) in M.items() for i, (a, b) in enumerate(zip(z, q))])
        put("l.csv", ("tag", "start_s", "end_s"), [(t, 0, len(m[1])) for t, m in M.items()])
        got, text = said(*T.load(d / "c.csv", d / "m.csv", d / "l.csv"))
        assert got == said(C, M, heard, day, 0)[0] == ("HOLDS", "HOLDS") and "p = 0.004" in text
        assert not any(t in text or day[t] in text for t in M), "a label in the printout"
        assert said(*T.load(d / "c.csv", d / "m.csv"))[0][1] is None
    print("through files the same words, no label of a tag or day printed, prediction 3 not scored without listened stretches: ok")
    print("selftest passed")
