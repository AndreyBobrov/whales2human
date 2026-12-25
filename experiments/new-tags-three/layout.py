"""Why does a real quiet come out in 58% of sets in one simulator and 85% in the other? One switch at a time. Five dates, 83 min shallow, 30 min rest, 6 talks of 12."""
import sys
from math import factorial
from concurrent.futures import ProcessPoolExecutor
import numpy as np
L = 4980
def date(r, two, fixed, loose, talks, L, gap=180):
    m = np.zeros(L, bool)
    span = 2 * 900 + gap if two else 1800
    a = L - 900 - span if fixed else r.integers(0, L - span + 1)
    if two: m[a:a + 900] = True; m[a + 900 + gap:a + span] = True
    else: m[a:a + 1800] = True
    k = []
    for _ in range(talks):
        while True:
            s = r.integers(0, L - 80) + (np.sort(r.uniform(0, 80, 12)) if loose else 5. * np.arange(12))
            s = s.astype(int)
            if not m[s].any(): break
        k.append(s)
    k = np.concatenate(k)
    z = m[(k[:, None] + np.arange(0, L, 5)) % L].sum(0)
    return np.mean(z <= 0), z.mean()
def job(a):
    two, fixed, loose, talks, L, gap, seed, n = a
    r = np.random.default_rng([seed, two, fixed, loose, talks, L, gap]); hit = 0; ps = []
    for _ in range(n):
        p = [date(r, two, fixed, loose, talks, L, gap)[0] for _ in range(5)]; ps += p
        x = -np.log(p).sum(); hit += np.exp(-x) * sum(x ** i / factorial(i) for i in range(5)) <= .05
    return hit, np.exp(np.mean(np.log(ps)))
if __name__ == "__main__":
    N, P = 2000, 8
    cells = [(t, f, l, k, x, 180) for k, x in ((6, 4980), (4, 4020)) for t in (0, 1) for f in (0, 1) for l in (0, 1)] + [(1, 1, 1, 6, 4980, g) for g in (5, 60, 600)]
    with ProcessPoolExecutor(P) as ex: R = list(ex.map(job, [(*c, s, N // P) for c in cells for s in range(P)]))
    for i, c in enumerate(cells):
        q = R[i * P:(i + 1) * P]; h = sum(x[0] for x in q) / N
        print(f"{c[4]/60:.0f} min, {c[3]} talks | {'two of 15, ' + str(c[5]) + ' s between' if c[0] else 'one of 30'} | {'fixed place ' if c[1] else 'random place'} | {'over 80 s' if c[2] else '5 s apart'} | found {h:.1%} (+-{1.96*(h*(1-h)/N)**.5:.1%}), typical odds of a date {np.mean([x[1] for x in q]):.3f}")
