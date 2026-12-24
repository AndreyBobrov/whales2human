"""Rates of the rest rule with and without joint odds. Light simulator, shares no code with three.py. Shallow line of L seconds: awake, rest, 180 s awake, rest, 900 s awake."""
import sys
from math import factorial
from concurrent.futures import ProcessPoolExecutor
import numpy as np
def date(r,L,rest,talks,size,link):
    m=np.zeros(L,bool); b=L-900; m[b-rest:b]=True; m[b-2*rest-180:b-rest-180]=True; k=[]
    for _ in range(talks):
        while True:
            s=(r.integers(0,L-80)+np.sort(r.uniform(0,80,size))).astype(int)
            if not link or not m[s].any(): break
        k.append(s)
    k=np.concatenate(k); h=np.arange(0,L,5); z=m[(k[:,None]+h)%L].sum(0); o=int(m[k].sum()); e=z.mean()
    return (o<.1*e,np.mean(z<=o)) if len(k)>=20 and e>=10 else None
def sets(a):
    days,L,rest,talks,size,link,seed,n=a; r=np.random.default_rng([seed,days,L,rest,talks,size,link]); out=np.zeros(5)
    for _ in range(n):
        d=[x for x in (date(r,L,rest,talks,size,link) for _ in range(days)) if x]; out[4]+=len(d)
        if len(d)<4: out[3]+=1; continue
        ok=5*sum(x[0] for x in d)>=4*len(d); x=-sum(np.log(x[1]) for x in d if x[1]>0); p=np.exp(-x)*sum(x**i/factorial(i) for i in range(len(d)))
        out[0]+=ok; out[1]+=ok and p<=.05; out[2]+=not ok
    return out
if __name__=="__main__":
    N=2000; P=8; C=[(8,3840,330,2,12,0)]+[(d,L,900,t,s,0) for d in (5,8) for L in (4000,5000,7000) for t,s in ((1,40),(2,24),(4,12),(6,12),(10,12))]+[(d,L,900,t,s,1) for d in (5,8) for L in (4000,5000,7000) for t,s in ((2,24),(4,12),(6,12),(10,12))]
    with ProcessPoolExecutor(P) as ex: R=np.array(list(ex.map(sets,[(*c,k,N//P) for c in C for k in range(P)]))).reshape(len(C),P,5).sum(1)/N
    print("link  dates  shallow min  rest min  talks x calls | settled rule  with joint odds  fails  no verdict | dates that count")
    for c,x in zip(C,R): print(f"{'quiet' if c[5] else 'none ':5s} {c[0]:4d} {c[1]/60:10.0f} {2*c[2]/60:10.0f} {c[3]:6d} x {c[4]:2d}     | {x[0]:8.1%} {x[1]:14.1%} {x[2]:10.1%} {x[3]:9.1%} | {x[4]:.1f}")
