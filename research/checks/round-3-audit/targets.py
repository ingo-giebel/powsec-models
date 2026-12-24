from audit import *
sys.path.insert(0,str(a/'scripts'))
import panel,run,warnings
warnings.filterwarnings('ignore');raw=panel.load(a/'data',lambda *args:None);_,u=run.forecasts(raw);dates=pd.to_datetime(raw['dates']);ps=[]
for h,part in [(1,u['T1']),(30,u['T2']),(14,u['T4'][0]),(14,u['T4'][1]),(1,u['T5'][1]),(7,u['T5'][7])]:
 y,r,models=part[:3];t=dates+pd.Timedelta(days=h);sel=((dates.year>=2020)&(t.year<=2022))|((dates.year>=2023)&(t<=dates[-1]));
 def L(f):
  if h==30:return part[3](f)
  return abs(y-f) if part is u['T1'] else (y-f)**2
 for j,f in models.items():
  ds=[(L(v)-L(f))[sel] for v in r.values()];ps.append(max(max(nw(d[np.isfinite(d)],h),boot(d[np.isfinite(d)],max(28,2*h),False,20261223)) for d in ds))
d=u['T3'];start=dates[d.day.to_numpy(int)];end=pd.to_datetime(d.end,unit='s');d=d[((start.year>=2020)&(end.dt.year<=2022))|((start.year>=2023)&(end<='2026-12-22 23:59:59'))].dropna(subset=['y','pace','A1','A2'])
for j in ['A1','A2']:
 ds=[(abs(d[k]-d.y)-abs(d[j]-d.y)).values for k in ['none','allmean','last','last6','pace']];ps.append(max(max(stats.wilcoxon(x,alternative='greater').pvalue,boot(x,4,False,20261223)) for x in ds))
print(holm(ps));assert np.allclose(ps,[t['p'] for t in load(a/'results.json')['targets']]);
