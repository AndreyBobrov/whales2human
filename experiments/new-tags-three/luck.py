"""How often prediction 3 reads HOLDS: by its first rule alone, and with the joint odds that #2447 asks for since 24 December 2026. Made-up dates, 200 sets a line.

  luck.py         under a minute on eight cores
"""
import os,sys; os.environ["OPENBLAS_NUM_THREADS"]="1"; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np, three as T, three_test as S
def one(a):
    days,rest,talks,size,link,seed=a; rng=np.random.default_rng([seed,talks,size,rest,days,link]); C,M,h,d,_=S.world(rng,days,longer=0.,steep=False,asleep=bool(link),rest=rest,talks=talks,size=size)
    by=T.third(C,M,h,d); w=T.third_verdict(by); return w in ("HOLDS","NOT SHOWN"), w=="HOLDS"
if __name__=="__main__":
    N=200; cells=[(5,900,1,40,0),(5,2400,1,40,0),(5,900,2,24,0),(8,900,1,40,0),(5,900,6,12,0),(5,900,1,40,1),(5,900,2,24,1),(8,900,2,24,1),(5,900,6,12,1),(5,2400,2,24,1)]
    with ProcessPoolExecutor(8) as p: x=np.array(list(p.map(one,[(*c,k) for c in cells for k in range(N)],chunksize=10))).reshape(len(cells),N,2).mean(1)
    for c,(a,b) in zip(cells,x): print(f"{'LINK   ' if c[4] else 'no link'} {c[0]} days, rest {c[1]//30} min, {c[2]} talks of {c[3]}: agreed rule {a:.0%}, with joint odds {b:.0%}")
