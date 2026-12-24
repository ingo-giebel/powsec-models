"""RMSE of realized variance against HAR-RV; ratio outcome over forecast; loss of someone who knew the realized variance."""
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()): exec(open('check_neural.py').read().split('allp={}')[0])
for h in ('rv1','rv7'):
    A,B=per(h); e=lambda m,i:np.sqrt(((Y[h]-F[h][m])[i]**2).mean())
    for m in ('C1','C2','C3','C4','C5','C6','img-s','img-m','arch 5'): print(h,m,*['%+.1f'%(100*(1-e(m,i)/e('HAR-RV',i))) for i in (A,B,A|B)])
A,B=per('gk7'); print('seven days, outcome over published forecast',*['%.2f'%(Y['gk7'][i].mean()/F['gk7']['published formula'][i].mean()) for i in (A,B)])
for h,s in (('gk1','rv1'),('gk7','rv7')):
    i=np.logical_or(*per(h)); x=Y[s][i]; y=Y[h][i]; k=(y/x).mean(); print(h,'loss published %.3f, loss with known realized variance %.3f'%(ql(y,F[h]['published formula'][i]).mean(),ql(y,k*x).mean()))
lg=lambda h,m,i:np.log(Y[h][i]/F[h][m][i])
for h in ('gk1','gk7'):
    i=np.logical_or(*per(h)); nn=[f'arch {j}' for j in range(1,7)]; C_=np.corrcoef([lg(h,m,i) for m in nn]); S_=np.corrcoef([lg(h,m,i) for m in G9]); u=lambda M:M[np.triu_indices(len(M),1)].mean(); print(h,'mean correlation of log errors: networks %.3f, statistical %.3f'%(u(C_),u(S_)))
