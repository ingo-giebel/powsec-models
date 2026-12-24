import os,sys
sys.dont_write_bytecode=True
sys.path.insert(0,'../repository/programs/python')
from pathlib import Path
import figures
R=Path(sys.argv[1]); out={}
for n in sorted(os.listdir(R)):
    if not (R/n/'table3-scorecard.json').exists(): continue
    try: out[n]=dict(figures.benchmark_rows(figures.Study(R/n)))
    except Exception as e: print(n,'ERR',type(e).__name__,e)
keys=list(next(iter(out.values())))
short=[k.split(' · ')[0][:13] for k in keys]
print(f"{'run':12}"+''.join(f"{s:>14}" for s in short)+f"{'rule wins':>10}")
for n,d in sorted(out.items(),key=lambda x:(x[0].split('-s')[0],x[0])):
    print(f"{n:12}"+''.join(f"{d[k]:14.3f}" for k in keys)+f"{sum(d[k]>1 for k in keys):7d}/{len(keys)}")
