from reconciled import *
def many(x,L=28):
    n=len(x);k,r=divmod(n,L);cs=np.r_[0.,x.cumsum()];rng=np.random.default_rng(591);s=cs[L:]-cs[:-L];s-=s.mean(); hits=0
    for _ in range(100):
        draws=s[rng.integers(len(s),size=(1000,k))].sum(1)
        if r:
            t=cs[r:]-cs[:-r];draws+=t[rng.integers(len(t),size=len(draws))]-t.mean()
        hits+=np.sum(draws>=x.sum())
    return (1+hits)/100001
out={};r1(out,'CB',False,20000,False);r2(out,False,20000,False)
for name in ['CB:R','S10']:
    d=out[name][0]
    for size in [14,28,56]:print(name,size,{key:float(many((d[key]-d.model).values,size)) for key in d.columns[1:]})
