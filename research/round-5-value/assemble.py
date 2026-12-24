"""Pure descriptive assembly, after the one run. See AMENDMENTS.md."""
from swings import *
from thresholds import moments,erf
from grid import metrics
J=lambda f:json.load(open(f+'.json'))
g=J('grid');t=J('thresholds'); scores=J('scores'); first=J('decision'); flip=J('attribution'); vc=J('value-curve')
with open('inputs.pkl','rb') as file:saved=pickle.load(file)
summary={};fails=[];extra={};qc={};cross={}
for h,(m,f,parts) in saved.items():
    # Supplement the development sample, not the A/B tests, with the early published forecasts.
    ii=bounds(m,h,"dev"); ydev=fc.later_mean(m.var,h)[ii]; pub=f["model"][ii]; full=dict(idx=ii,y=ydev,y1=m.var[ii+1],r=np.expm1(m.ret[ii+1]),fs={"model":pub,"synthetic5":exact(pub,ydev,5,SEED+ii[0]+h)});start=blockstarts(len(ii),999)
    early=exposure(full); base,ref=metrics(full,early['model'],10,.4,start);other=metrics(full,early['synthetic5'],10,.4,start,ref)[0]
    extra[h]=dict(n=len(full['r']),full_dev_published=base[0],synthetic5=other[0],diffCI=ci(other[1:]-base[1:]))
    for p,s in {**parts,'AB':join(parts['A'],parts['B'])}.items():
        tag=str(h)+p;x=g['data'][tag];summary[tag]={};cross[tag]={}
        for c in COST:
            y=x['40/1/0/'+str(c)];rec=summary[tag][c]={}; ladder=['model',*['synthetic'+str(i) for i in DROPS]]
            for k,idx in [('cash',0),('matched',7),('published',0),('zero_compound',1)]:
                limit=y['model'][0][idx] if k=='published' else 0
                rec[k]=next((a for a,z in zip([0,*DROPS],ladder) if y[z][0][idx]>limit),None)
            rec['net']={k:y[k][0][0] for k in ('model','synthetic5','stress5','hold','constant','perfect1','30-day mean',*R4)}
        for name,i in [('net',0),('compound',1),('matched',7)]:
            cross[tag][name]={k:dict(published=y['model'][0][i],synthetic=y['synthetic5'][0][i],diff_CI=y['synthetic5'][2][i]) for k,y in x.items() if y['model'][0][i]<=0<y['synthetic5'][0][i]}
        for z in ladder[1:]:
            a=int(z[9:]);assert abs(1-fc.qlike(s['y'],s['fs'][z]).mean()/fc.qlike(s['y'],s['fs']['model']).mean()-a/100)<1e-10
        assert np.allclose(fc.qlike(s['y'],s['fs']['stress5']),fc.qlike(s['y'],s['fs']['synthetic5']),atol=1e-10)
        if p=='dev':continue
        idx=np.concatenate([bounds(m,h,k,h) for k in p]);r=np.expm1(m.close[idx+h]-m.close[idx]);mx=0;zmax=0
        for c in COST:
            cost=c/1e4
            for flat in (0,1):
                pos='LF' if flat else 'LS'; row=t[tag]['costs'][str(c)][pos];p0=row['hit_both'][0];q=row['R2_both'][0]
                for name,signal in [('direction',(2*p0-1)*np.where(r>=0,1.,-1.)),('price_change',erf(np.sqrt(q/(1-q)/2)*r/np.sqrt((r*r).mean())))]:
                    # exact analytic target and simulation proximity at the boundary
                    gross,u=moments(r,signal,flat);target=max(0,r.mean()-cost/len(r));mx=max(mx,abs(gross-cost*u-target))
                    gross,u,se=row['MC_at_both_threshold'][name][pos];zmax=max(zmax,abs(gross-cost*u-target)/se)
        qc[tag]=dict(max_estimated_threshold_residual=mx,max_MC_residual_in_gross_SE=zmax)
        assert mx<1e-8
reasons=['MEASURED: already above zero in A and B; 30-day rule beats it in B.', 'MEASURED: adverse exposure timing (−1.43 pp) absorbs cost savings (+0.48 pp) and higher mean exposure (+0.64 pp).','MEASURED: already above zero in A and B; 30-day rule beats it in B.', 'MEASURED: 0.77 pp annual trading-cost savings, yet 9.34 pp behind the 30-day rule in B.']
for row,reason in zip(first['tests'],reasons):
    h=str(row['h']);k=row['candidate']; cmp=row['comparisons'];name=row['best_rule']['AB'];v=cmp[name]
    gains={p:cmp[row['best_rule'][p]]['periods'][p] for p in 'AB'}|{'AB':v['gain']}
    q={p:scores['data'][h+p][k]['QLIKE_gain_pct'] if k in R4 else 5 for p in ['A','B','AB']}
    fails.append(dict(target='S'+h,candidate=k,verdict='failed',reason=reason,QLIKE_gain_pct=q,raw=row['raw'],holm=row['holm'],published=cmp['model'],best_rule_name=row['best_rule'],best_rule_gain=gains,against_AB_best_rule=v,all_raw_p={o:info['p'] for o,info in cmp.items()},all_detect80={o:info['detect80'] for o,info in cmp.items()}))
failed=['# Failed economic tests','', 'Annual arithmetic net differences in percentage points, 40% target, cap 1, no band, cost 10 bp. Best simple rule by period: expanding mean / 30-day / 30-day. Intervals against published, paired 95%; detectable at nominal one-sided 5%, 80% power, versus published / best pooled rule. Raw p is the maximum over opponents.','', '| Target and forecast | vs published A / B / pooled | pooled interval | vs best rule A / B / pooled | raw / Holm p | detectable | reason |','|---|---:|---:|---:|---:|---:|---|']
fmt=lambda a:' / '.join('%+.2f'%(z*100) for z in a)
for r in fails:
    pub=r['published'];failed.append('| %s %s | %s | %s | %s | %.4g / %.2g | %.2f / %.2f | %s |'%(r['target'],r['candidate'],fmt([*pub['periods'].values(),pub['gain']]),fmt(pub['interval']),fmt(r['best_rule_gain'].values()),r['raw'],r['holm'],100*pub['detect80'],100*r['against_AB_best_rule']['detect80'],r['reason']))
failed+=['','All four tests failed; none proves absence. `decision.json` holds each contrast and first-step family power. `worked.md` enumerates descriptive outcomes, including the other horizon of each stored model.','', 'Development-only failure: `sim.log` stopped on a read-only pandas view when corrupting future values. Copied before changing it, then passed all simulation assertions (`sim2.log`). No real run crashed. No nonconvergence or abandoned model. Literature lookup: one Duke directory request timed out; an AQR page was unavailable; bibliographic link verified via the author’s page, not a replication of either utility paper.']
Path('failed.md').write_text('\n'.join(failed)+'\n')
worked=['# Descriptive evidence, not verdicts','', 'S1/S7, pooled. Annual arithmetic net, minus published and paired 95% block interval in percentage points at 40% target, cap 1, 10 bp, no band. Exact decomposition of that difference: change in mean exposure × historical drift, covariance difference, trading cost saved. Each reason is **measured**, not a causal explanation. Synthetic, stress and perfect use unavailable outcomes. Every combination and its uncertainty: `grid.json`.','', '| Horizon / rule | net | Δ [95%] | drift | timing | cost saved |','|---|---:|---:|---:|---:|---:|']
for h in ('1AB','7AB'):
    for k,v in g['data'][h]['40/1/0/10'].items():
        a=flip[h][k];worked.append('| S%s %s | %.2f | %+.2f [%+.2f, %+.2f] | %+.2f | %+.2f | %+.2f |'%(h[0],k,*(100*u for u in [v[0][0],v[1][0],*v[2][0],a['drift'],a['timing'],a['negative_cost']])))
worked+=['','## Synthetic sign and price-change channels','', 'Net advantage over better of cash and holding, annual arithmetic points [95%] at 10 bp. MEASURED conditional expectation: forecast sign × move minus turnover and benchmark; not achievable forecasts. `thresholds.json` gives the five costs for every row.','', '| signal / strategy | horizon | A | B | pooled |','|---|---|---:|---:|---:|']
for name,title in [('direction','direction hits 55%'),('price_change','price-change R² 5%')]:
    for typ in ['LS','LF']:
        for h in '17':worked.append('| '+title+' '+typ+' | '+h+' d | '+' | '.join('%.2f [%.2f, %.2f]'%tuple(100*i for i in t[h+p]['costs']['10'][typ][name]['excess_both']) for p in ['A','B','AB'])+' |')
worked+=['','Variance exploration: `variance-private.json`, including paired differences vs HAR for fixed sides and synthetic lower swing loss.']
Path('worked.md').write_text('\n'.join(worked)+'\n')
dump('failures.json',dict(units='returns as fractions, positive favors named candidate',tests=fails,development_failure='sim.log read-only view, fixed before sealing; no real crash'))
dump('results.json',dict(answer='No general profitability threshold. None of four preplanned economic comparisons passed. No ex-ante return or sign forecast tested.',first_run='decision.json',verdicts=first['tests'],repair_same_to_reported_precision=first['tests']==first['repair'],checks=first['check'],grid_first_positive_QLIKE_drop_pct=summary,grid_key='0 means positive without improvement; null means none through 40%; core 40/1/0. Net reported separately as decimal.',thresholds=t,threshold_units='All fractions, triples estimate and marginal 95% interval. LS long/short, LF long/flat; both = beat cash and buy & hold. MC moments [gross per step, turnover per step, MC SE gross].',posthoc=dict(full_July_development=extra,crossing_at_synthetic5_by_grid=cross,threshold_validation=qc),details=dict(grid='grid.json',swing_quality='scores.json',attribution='attribution.json',curve='value-curve.json',variance='variance-private.json')))
print('checks',qc,'main S1 CAGR crossing',cross['1A']['compound'])
