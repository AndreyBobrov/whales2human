"""Do whales and dolphins react more strongly to a closer caller? Raw values of eight studies -> one effect each -> one equal vote for each place.

  analyse.py RAW             the planned score and every check of plan.md. RAW: folder with the eight tables below
  analyse.py --selftest      formulas, made-up raw tables with a known answer, tables that must be refused
  analyse.py --power [SPREAD ...]    what the planned rule can see, from made-up raw tables of the real sizes

rendell.csv     group,date,kind (own|other),before,after                                   66 rows, one for each bout
morgan.csv      series (own1970|own1971|other1970),loop,origin,more,same,fewer             one row for each tape loop and series
sayigh1999.csv, janik2006.csv, sayigh2017.csv   animal,trial,closer,distant,doubtful (0|1)  head turns to the speaker, one row for each trial
kingjanik2013.csv   row,kind (group|stranger|unsure),reply,any                             22 rows. reply: with the played whistle; any: whistling at all; 0|1, any may be empty
king2021.csv    target,kind (closer|looser),response (0|1)                                 40 rows
filatova2011.csv    kind (same|different),playbacks,began                                  2 rows
V1: a vocal reaction is more calls. V2: any change. They differ in rendell and morgan only."""
import csv, os, sys, tempfile
import numpy as np
from scipy import stats
C = .551; LOOPS = np.sqrt(1 / 7 + 1 / 8)
PLACE = {"rendell": "Chile", "morgan": "belugas", "sayigh1999": "Sarasota", "janik2006": "Sarasota", "sayigh2017": "Sarasota", "kingjanik2013": "Scotland", "king2021": "Shark Bay", "filatova2011": "Kamchatka"}
SIZE = {"rendell": 66, "sayigh1999": 16, "janik2006": 14, "sayigh2017": 40, "kingjanik2013": 22, "king2021": 40, "filatova2011": 2}
MIXED = ("Chile", "belugas", "Scotland", "Kamchatka")                    # places where the kind of sound changes together with the caller


def counts(a, n, b, m):
    if a / n == b / m and a / n in (0, 1): t = np.array([a, n - a, b, m - b]) + .5; return 0.0, C * np.sqrt((1 / t).sum())       # nobody or everybody reacts to both
    t = np.array([a, n - a, b, m - b], float); t = t + .5 if (t == 0).any() else t; return C * np.log(t[0] * t[3] / t[1] / t[2]), C * np.sqrt((1 / t).sum())


def means(x, y):
    n, m = len(x), len(y); d = n + m - 2; s = np.sqrt((((x - x.mean()) ** 2).sum() + ((y - y.mean()) ** 2).sum()) / d); J = 1 - 3 / (4 * d - 1); g = J * (x.mean() - y.mean()) / s
    return g, np.sqrt(J ** 2 * (1 / n + 1 / m) + g ** 2 / (2 * (n + m)))


def paired(x, y, r=None):
    n = len(x); s = np.sqrt((x.var(ddof=1) + y.var(ddof=1)) / 2); r = np.corrcoef(x, y)[0, 1] if r is None else r; J = 1 - 3 / (4 * (n - 1) - 1); g = J * (x.mean() - y.mean()) / s
    return g, np.sqrt(J ** 2 * 2 * (1 - r) / n + g ** 2 / (2 * n))


def leave(f, unit):
    """error of f by leaving out one unit (group and day, target) at a time"""
    U = np.unique(unit); g = np.array([f(unit != u) for u in U]); return np.sqrt((len(U) - 1) / len(U) * ((g - g.mean()) ** 2).sum())


def read(folder):
    T = {}
    for k in PLACE:
        p = os.path.join(folder, k + ".csv")
        if os.path.exists(p):
            T[k] = [{a: b.strip() for a, b in q.items()} for q in csv.DictReader(open(p))]
            if k in SIZE: assert len(T[k]) == SIZE[k], f"{k}: {len(T[k])} rows, the plan has {SIZE[k]}"
    if "morgan" in T:
        q = T["morgan"]; n = lambda s: sum(int(r[c]) for r in q if r["series"].startswith(s) for c in ("more", "same", "fewer")); assert (n("own"), n("other")) == (135, 83) and {r["series"] for r in q} == {"own1970", "own1971", "other1970"}, "morgan: the plan has 135 and 83 playbacks"
    return T


def bouts(q, v):
    d = np.array([float(r["after"]) - float(r["before"]) for r in q]); return np.abs(d) if v == "V2" else d


def effects(T, v, **o):
    """study -> effect and error. Options are the checks of the plan"""
    E = {}
    if "rendell" in T:
        q = T["rendell"]; d, own = bouts(q, v), np.array([r["kind"] == "own" for r in q]); assert {r["kind"] for r in q} == {"own", "other"}; u = np.array([r["group"] + r["date"] for r in q]); g, e = means(d[own], d[~own]); E["rendell"] = g, max(e, leave(lambda k: means(d[k & own], d[k & ~own])[0], u))
    if "morgan" in T:
        q = [r for r in T["morgan"] if not (o.get("only1970") and r["series"] == "own1971") and not (o.get("no_lawrence") and r["series"] == "other1970" and "lawrence" in r["origin"].lower())]
        f = lambda s, c: sum(int(r[k]) for r in q if r["series"].startswith(s) for k in c); a = ("more",) if v == "V1" else ("more", "fewer"); every = ("more", "same", "fewer"); g, e = counts(f("own", a), f("own", every), f("other", a), f("other", every)); E["morgan"] = g, max(e, LOOPS)
    for k in ("sayigh1999", "janik2006", "sayigh2017"):
        if k in T and k not in o.get("drop", ()):
            q = [r for r in T[k] if not (o.get("no_doubtful") and r["doubtful"] == "1")]; A = sorted({r["animal"] for r in q}); f = lambda c: np.array([np.mean([float(r[c]) for r in q if r["animal"] == a]) for a in A]); E[k] = paired(f("closer"), f("distant"), o.get("r"))
    if "kingjanik2013" in T:
        c = "any" if o.get("any_whistle") else "reply"; q = [r for r in T["kingjanik2013"] if r[c] != ""]; kinds = ("group", "unsure") if o.get("with_four") else ("group",); a, b = [r for r in q if r["kind"] in kinds], [r for r in q if r["kind"] == "stranger"]; assert {r["kind"] for r in T["kingjanik2013"]} == {"group", "stranger", "unsure"}; E["kingjanik2013"] = counts(sum(r[c] == "1" for r in a), len(a), sum(r[c] == "1" for r in b), len(b))
    if "king2021" in T:
        q = T["king2021"]; y, near, u = np.array([r["response"] == "1" for r in q]), np.array([r["kind"] == "closer" for r in q]), np.array([r["target"] for r in q]); assert near.sum() == 20; f = lambda k: counts((y & near & k).sum(), (near & k).sum(), (y & ~near & k).sum(), (~near & k).sum()); g, e = f(np.ones(len(q), bool)); E["king2021"] = g, max(e, leave(lambda k: f(k)[0], u))
    if "filatova2011" in T:
        q = {r["kind"]: (int(r["began"]), int(r["playbacks"])) for r in T["filatova2011"]}; assert q["same"][1] == 8 and q["different"][1] == 6; E["filatova2011"] = counts(*q["same"], *q["different"])
    assert all(np.isfinite(x).all() for x in E.values()), "a value is missing or there is no spread"; return E


def places(E):
    G = {}
    for p in dict.fromkeys(PLACE[k] for k in E): x = np.array([E[k] for k in E if PLACE[k] == p]); w = 1 / x[:, 1] ** 2; G[p] = (w * x[:, 0]).sum() / w.sum(), 1 / np.sqrt(w.sum())
    return G


def equal(x):
    """plain mean, t interval, never narrower than the errors allow"""
    x = np.array(list(x)); k, g = len(x), x[:, 0]; s = max(g.std(ddof=1), np.sqrt((x[:, 1] ** 2).mean())) / np.sqrt(k); h = stats.t.ppf(.975, k - 1) * s; return g.mean(), g.mean() - h, g.mean() + h


def weighted(x):
    """random effects (Paule and Mandel), interval of Hartung and Knapp, never narrower than the plain one"""
    x = np.array(list(x)); g, e = x.T; k = len(g); q = lambda t: ((w := 1 / (e ** 2 + t)) * (g - (w * g).sum() / w.sum()) ** 2).sum(); lo, hi = 0.0, 100.0
    if q(0) > k - 1:
        for _ in range(60): t = (lo + hi) / 2; lo, hi = (t, hi) if q(t) > k - 1 else (lo, t)
    w = 1 / (e ** 2 + lo); m = (w * g).sum() / w.sum(); h = stats.t.ppf(.975, k - 1) * np.sqrt(max(1, (w * (g - m) ** 2).sum() / (k - 1)) / w.sum()); return m, m - h, m + h


def verdict(T):
    if set(T) != set(PLACE): return "NO VERDICT, fewer than eight studies"
    s = [1 if a[1] > 0 else -1 if a[2] < 0 else 0 for a in (equal(places(effects(T, v)).values()) for v in ("V1", "V2"))]
    return "UNDECIDED" if s[0] != s[1] or s[0] == 0 else "CLOSER CALLER, STRONGER REACTION" if s[0] > 0 else "MORE DISTANT CALLER, STRONGER REACTION"


def further(G):
    """places with no difference and the mean error of the others, added until the interval holds 0"""
    x = list(G.values()); a = equal(x); e = np.mean([q[1] for q in x])
    if a[1] <= 0 <= a[2]: return 0
    for n in range(1, 400):
        a = equal(x + [(0.0, e)] * n)
        if a[1] <= 0 <= a[2]: return n
    return 400


def report(T):
    t = lambda a: f"{a[0]:+.2f} ({a[1]:+.2f} to {a[2]:+.2f})"; print("VERDICT:", verdict(T))
    for v in ("V1", "V2"):
        E = effects(T, v); G = places(E); print(f"\n{v}  PLANNED, six equal votes: {t(equal(G.values()))}   places above 0: {sum(g > 0 for g, _ in G.values())} of {len(G)}   places without a difference that would undo it: {further(G)}")
        for k, (g, e) in E.items(): print(f"    {k:14s} {PLACE[k]:10s} {g:+.2f} (error {e:.2f})")
        print("    by place:", *(f"{p} {g:+.2f}" for p, (g, _) in G.items())); print("  no vote:")
        for p in G: print(f"    without {p:10s} {t(equal(x for q, x in G.items() if q != p))}")
        print("    places weighted by error ", t(weighted(G.values()))); print("    one vote for each study  ", t(equal(E.values())))
        print("    other kind of sound too  ", t(equal(x for p, x in G.items() if p in MIXED)), "Chile, belugas, Scotland, Kamchatka"); print("    kind of sound matched    ", *(f"{p} {G[p][0]:+.2f} (error {G[p][1]:.2f})" for p in ("Sarasota", "Shark Bay") if p in G))
        for name, o in (("Sayigh 2017 without doubtful trials", dict(no_doubtful=1)), ("without Sayigh 2017", dict(drop=("sayigh2017",))), ("King and Janik, any whistling", dict(any_whistle=1)), ("King and Janik with the four", dict(with_four=1)), ("belugas, summer of 1970 only", dict(only1970=1)), ("belugas without St Lawrence sounds", dict(no_lawrence=1)), ("link of the pairs 0", dict(r=0.0)), ("link of the pairs .8", dict(r=.8))):
            try: print(f"    {name:36s} {t(equal(places(effects(T, v, **o)).values()))}")
            except (AssertionError, ZeroDivisionError, FloatingPointError): print(f"    {name:36s} not given")
    if "rendell" in T: print("\nCalls before the sound, mean per bout:", *(f"{k} {np.mean([float(r['before']) for r in T['rendell'] if r['kind'] == k]):.2f}" for k in ("own", "other")), "(V2 also grows when whales call more anyway)")


def made(mu, tau, rng, way="adds", base=.3):
    """raw tables of the real sizes. mu: true difference in spreads, places differ by tau, studies of one place by half of it. way: the closer caller adds calls, or changes calling either way"""
    d = {p: rng.normal(mu, tau) for p in dict.fromkeys(PLACE.values())}; one = lambda p: d[p] + rng.normal(0, tau / 2); odds = lambda x, b=base: (o := b / (1 - b) * np.exp(x / C)) / (1 + o); T = {}
    x, q = one("Chile"), []; day = {i: rng.normal(0, .35) for i in range(5)}
    for i in range(66):
        own = i < 45; j = int(rng.integers(5)); s = (x + day[j]) * own; s = s * rng.choice([-1, 1]) if way != "adds" else s; b = rng.poisson(4); q.append(dict(group="g", date=str(j), kind="own" if own else "other", before=b, after=b + round(2.5 * rng.normal(s, 1))))
    T["rendell"] = q; x, q = one("belugas"), []
    for s, n, m in (("own1970", 64, 7), ("own1971", 71, 7), ("other1970", 83, 8)):
        for l, k in enumerate(np.bincount(rng.integers(m, size=n), minlength=m)):
            y = x + rng.normal(0, .35) if s[:3] == "own" else 0; up, down = odds(y, .35), .3
            if way != "adds": z = odds(y, .65); up, down = z / 2, z / 2
            else: down = (1 - up) * .3 / .65
            a, b, c = rng.multinomial(k, [up, 1 - up - down, down]); q.append(dict(series=s, loop=str(l), origin="", more=a, same=b, fewer=c))
    T["morgan"] = q
    for k, n, A in (("sayigh1999", 16, 14), ("janik2006", 14, 14), ("sayigh2017", 40, 37)):
        x = one("Sarasota"); c = rng.normal(0, np.sqrt(.5), A); T[k] = [dict(animal=str(i % A), trial=str(i), closer=c[i % A] + rng.normal(x, np.sqrt(.5)), distant=c[i % A] + rng.normal(0, np.sqrt(.5)), doubtful=str(int(i < 14))) for i in range(n)]
    x = one("Scotland"); T["kingjanik2013"] = [dict(row=str(i), kind=k, reply=str(int(rng.random() < odds(x * (k != "stranger")))), any=str(int(rng.random() < .6))) for i, k in enumerate(["group"] * 8 + ["stranger"] * 10 + ["unsure"] * 4)]
    x = one("Shark Bay"); T["king2021"] = [dict(target=str(i % 12), kind="closer" if i < 20 else "looser", response=str(int(rng.random() < odds(x * (i < 20))))) for i in range(40)]
    x = one("Kamchatka"); T["filatova2011"] = [dict(kind="same", playbacks=8, began=rng.binomial(8, odds(x))), dict(kind="different", playbacks=6, began=rng.binomial(6, base))]
    return T


def main():
    rng = np.random.default_rng(20261225)
    if sys.argv[1] == "--power":
        for tau in map(float, sys.argv[2:] or (0, .3, .6)):
            for way in ("adds", "either"):
                out = []
                for g in (0, .3, .5, .8, 1.2): v = [verdict(made(g, tau, rng, way))[0] for _ in range(500)]; out.append((v.count("C") / 5, v.count("M") / 5))
                print(f"places differ by {tau}, the closer caller {'adds calls' if way == 'adds' else 'changes calling either way'}: closer", " ".join(f"{a:.0f}%" for a, _ in out), f"| wrong side with no difference {out[0][1]:.1f}%", flush=True)
        return
    if sys.argv[1] == "--selftest":
        x, y = np.array([3., 5, 4, 6]), np.array([1., 2, 2, 5]); assert abs(counts(14, 20, 6, 20)[0] - C * np.log(196 / 36)) < 1e-12 and counts(0, 8, 0, 6)[0] == 0 == counts(8, 8, 6, 6)[0] and abs(counts(8, 8, 0, 6)[0] - C * np.log(8.5 * 6.5 / .25)) < 1e-12
        assert abs(means(x, y)[0] - (1 - 3 / 23) * 2 / np.sqrt((5 + 9) / 6)) < 1e-12 and abs(paired(x, y)[0] - (1 - 3 / 11) * 2 / np.sqrt((5 / 3 + 3) / 2)) < 1e-12 and np.allclose(equal([(.5, .2)] * 6), (.5, .5 - stats.t.ppf(.975, 5) * .2 / np.sqrt(6), .5 + stats.t.ppf(.975, 5) * .2 / np.sqrt(6)))
        assert abs(leave(lambda k: np.arange(5.)[k].mean(), np.arange(5)) - np.arange(5.).std(ddof=1) / np.sqrt(5)) < 1e-12
        T = made(3, 0, rng); assert verdict(T).startswith("CLOSER"); assert verdict({k: v for k, v in T.items() if k != "morgan"}).startswith("NO"); assert verdict(made(-3, 0, rng, "adds"))[0] in "MU"
        with tempfile.TemporaryDirectory() as d:
            for k, q in T.items():
                with open(f"{d}/{k}.csv", "w", newline="") as f: w = csv.DictWriter(f, q[0]); w.writeheader(); w.writerows(q)
            assert all(np.allclose(effects(read(d), v)[k], effects(T, v)[k]) for v in ("V1", "V2") for k in PLACE)
            with open(f"{d}/king2021.csv", "a") as f: f.write("1,closer,1\n")
            try: read(d); raise SystemExit("a wrong number of rows was not refused")
            except AssertionError: pass
        T = made(.6, .2, rng); a, b = effects(T, "V1"), effects(T, "V2"); assert {k for k in PLACE if a[k] != b[k]} == {"rendell", "morgan"}; print("selftest passed"); return
    report(read(sys.argv[1]))


if __name__ == "__main__": main()
