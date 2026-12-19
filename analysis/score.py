"""Scores of sections 4 and 5 with bootstrap intervals. Reads ../data, writes ../results. Takes a few minutes."""
from pathlib import Path
import numpy as np,pandas as pd
H=Path(__file__).resolve().parent; D=H.parent/'data'; O=H.parent/'results'; O.mkdir(exist_ok=True)
S=(42,1337,2024); C=['SF','SH','EC','COP']; CL=['COP','EC','SF','SH']; NB=10000
rd=lambda f:pd.read_csv(D/f,keep_default_na=False).set_index('id')
meta=rd('labels.csv'); v=meta[['gemma','mistral','qwen','majority']]; h=rd('second_audit.csv'); aud=rd('first_audit.csv'); a1=aud[aud.scored].copy()
h['eligible']=h.human.isin(C); h['known']=h.human!='UNDECIDED'; h['ju']=h.copular_type.eq('JUXTAPOSED')
p=pd.read_csv(D/'predictions.csv').set_index('id'); f=pd.read_csv(D/'predictions_out_of_fold.csv').set_index('id')
seeds=lambda d,n:[d[f'{n}_{s}'] for s in S]
X={'C':[p.C],'C again':seeds(p,'Cagain')}; X.update({n:seeds(p,n) for n in ('repeated','easy','hard','CN','CNP','BETO','LOCO')})
X.update({n+' cv':seeds(f,n) for n in ('CNHUM','CNLLM','CNPHUM','CNPLLM')}); X.update({n+' final':seeds(p,n) for n in ('CNHUM','CNPHUM')})
def rat(a,b): return np.divide(a,b,out=np.zeros_like(np.asarray(a,float)),where=np.asarray(b)>0)
def boot(g,strata=None,seed=20261219,n=NB):
    """template draws within stratum; first row is the sample"""
    rng=np.random.default_rng(seed); B=np.zeros((n,len(g)),np.float32); st=np.zeros(len(g)) if strata is None else strata
    for k in pd.unique(st):
        i=np.flatnonzero(st==k); c,u=pd.factorize(np.asarray(g)[i]); B[:,i]=rng.multinomial(len(u),np.full(len(u),1/len(u)),size=n)[:,c]
    return np.vstack([np.ones(len(g)),B])
ci=lambda x:dict(estimate=x[0],lo=np.quantile(x[1:],.025),hi=np.quantile(x[1:],.975))
def sample(name,ids,truth,w,B,models,pairs,kn=None):
    t=(truth=='SF').to_numpy(); w=np.asarray(w,float); rows=[]; by={}; kn=np.ones(len(ids),bool) if kn is None else kn
    for m in models:
        if m not in X: continue
        r=[]
        for s,x in zip(S,X[m]):
            z=x.reindex(ids); 
            if z[kn].isna().any(): r=None; break
            y=z.eq('SF').to_numpy(); tp,pp,ac=B@(w*(t&y)),B@(w*y),B@(w*t); q=np.array([rat(tp,pp),rat(tp,ac),rat(2*tp,pp+ac)]); r.append(q); rows.append(dict(sample=name,model=m,seed=s,P=q[0,0],R=q[1,0],F1=q[2,0],tp=tp[0],pred=pp[0],actual=ac[0]))
        if r: by[m]=np.mean(r,0)
    me=[dict(sample=name,model=m,metric=k,**ci(v[i])) for m,v in by.items() for i,k in enumerate(['P','R','F1'])]
    di=[dict(sample=name,model=a+' - '+b,metric=k,**ci(by[a][i]-by[b][i])) for a,b in pairs if a in by and b in by for i,k in enumerate(['P','R','F1'])]
    return rows,me,di
T=['C','C again','repeated','easy','hard','CN','CNP','BETO','LOCO']; F=['CNHUM final','CNPHUM final']; V=['CNHUM cv','CNLLM cv','CNPHUM cv','CNPLLM cv']
pr=[('CN','C'),('CNP','C'),('CNP','CN'),('hard','CN'),('hard','easy'),('LOCO','CNP'),('BETO','CNP'),('repeated','C'),('CNHUM final','CN'),('CNPHUM final','CNP'),('CNHUM cv','CN'),('CNLLM cv','CN'),('CNHUM cv','CNLLM cv'),('CNPHUM cv','CNP'),('CNPLLM cv','CNP'),('CNPHUM cv','CNPLLM cv'),('CNHUM cv','CNPHUM cv')]
R_=[];M_=[];D_=[]
def add(x):
    for a,b in zip((R_,M_,D_),x): a.extend(b)
g=meta[meta.split.eq('test')&meta.used].copy(); g['label']=g.majority; print('LLM majority test',len(g),g.label.value_counts().to_dict())
add(sample('LLM majority weighted',g.index,g.label,1/g.pi,boot(g.template.to_numpy(),(g.country+g.stratum).to_numpy(),n=1000),T,pr))
BG=boot(g.template.to_numpy(),(g.country+g.stratum).to_numpy(),n=1000); add(sample('LLM majority',g.index,g.label,np.ones(len(g)),BG,T,pr))
a1['template']=meta.template.reindex(a1.index); add(sample('audit1',a1.index,a1.human,np.ones(115),boot(a1.template.fillna(-1).to_numpy()),T+F,pr))
B2=boot(h.template.to_numpy(),(h.group+h.fold.astype(str)).to_numpy()); add(sample('audit2',h.index,h.human,h.known.astype(float),B2,T+V,pr))
add(sample('audit2 weighted',h.index,h.human,h.known/h.pi2,B2,T+V,pr))
R_+=pd.read_csv(D/'colombian_test_scores.csv').assign(sample='Colombia').replace({'model':{'CNHUM_-1':'CNHUM final','CNPHUM_-1':'CNPHUM final'}}).to_dict('records')   # tweets of the Colombian study, scores only
R_=pd.DataFrame(R_); M_=pd.DataFrame(M_); D_=pd.DataFrame(D_); R_.to_csv(O/'runs.csv',index=False); M_.to_csv(O/'means.csv',index=False); D_.to_csv(O/'differences.csv',index=False)
tab=R_.groupby(['model','sample'],sort=False)[['P','R','F1']].mean().unstack(); print(tab.round(3).to_string())
# four classes, juxtaposed clauses, classes
e=h.eligible.to_numpy(); acc=[]; A={}
for m in T+V:
    if m not in X: continue
    q=[]
    for s,x in zip(S,X[m]):
        z=x.reindex(h.index)
        if z.isna().any(): break
        ok=(z==h.human).to_numpy()&e; q.append(ok); d=dict(model=m,seed=s,acc=ok.sum()/e.sum(),juxt_SF=int((h.ju&z.eq('SF')).sum()),fp=int((h.known&z.eq('SF')&h.human.ne('SF')).sum()))
        for k in C: t=h.human.eq(k)&h.eligible; p=z.eq(k)&h.eligible; d['R_'+k]=(t&p).sum()/t.sum(); d['P_'+k]=(t&p).sum()/max(p.sum(),1)
        acc.append(d)
    if q: A[m]=rat(B2@np.mean(q,0),B2@e.astype(float))
acc=pd.DataFrame(acc); acc.to_csv(O/'classes.csv',index=False); print(acc.groupby('model',sort=False).mean(numeric_only=True).drop(columns='seed').round(3).to_string())
ad=pd.DataFrame([dict(model=a+' - '+b,**ci(A[a]-A[b])) for a,b in pr if a in A and b in A]); ad.to_csv(O/'accuracy_differences.csv',index=False)
if len(D_): print(D_[D_.metric.eq('F1')].round(3).to_string(index=False))
print('accuracy'); print(ad.round(3).to_string(index=False))
# the voters themselves
o=[]
for m in ['gemma','mistral','qwen','majority']:
    z=v[m].reindex(h.index); k=h.known; tp=(z.eq('SF')&h.human.eq('SF')&k).sum(); p=tp/(z.eq('SF')&k).sum(); r=tp/124
    y=v[m].reindex(a1.index); t1=(y.eq('SF')&a1.human.eq('SF')).sum(); o.append(dict(voter=m,P=p,R=r,F1=2*p*r/(p+r),acc=((z==h.human)&h.eligible).sum()/540,no_label=int((~z.isin(C)).sum()),differs=int(((z!=h.human)&h.eligible&z.isin(C)).sum()),juxt_SF=int((h.ju&z.eq('SF')).sum()),a1_P=t1/max(y.eq('SF').sum(),1),a1_R=t1/19))
o=pd.DataFrame(o); o.to_csv(O/'voters.csv',index=False); print(o.round(3).to_string(index=False))
u=v[['gemma','mistral','qwen']].eq('SF').all(axis=1)
core={'venezuela','panama'}; print('three SF: first audit (200)',int(u.reindex(aud.index).sum()),'confirmed',int((u.reindex(aud.index)&aud.human.eq('SF')).sum()),'| second',int((u.reindex(h.index)&h.known).sum()),'confirmed',int((u.reindex(h.index)&h.human.eq('SF')).sum()))
for nm,d in (('first',aud),('second',h[h.known])):
    z=u.reindex(d.index); g_=np.where(d.country.isin(core),'VE+PA',np.where(d.country.isin(['ecuador','usa','republica_dominicana']),'DR+EC+US','other')); print(nm,pd.DataFrame({'g':g_[z],'ok':d.human[z].eq('SF')}).groupby('g').ok.agg(['sum','size']).to_dict('index'))
# threshold and prior of the Colombian detector
q=pd.read_csv(D/'detector_probabilities.csv').set_index('id'); q['pred']=q[['p_'+k for k in CL]].idxmax(axis=1).str[2:]; va=q[q.split=='val'].copy(); va=va[meta.used.reindex(va.index)]; va['label']=meta.majority.reindex(va.index); va['w']=1/meta.pi.reindex(va.index)
thr=lambda x,u:(x.p_SF>=u)&x.pred.eq('SF') if u>=.5 else x.p_SF>=u
f1=lambda t,z,w:2*(w*(t&z)).sum()/((w*t).sum()+(w*z).sum())
best=max(np.arange(.5,.999,.005),key=lambda u:f1(va.label.eq('SF'),thr(va,u),va.w)); gg=q[q.split=='test'].copy(); gg['pi']=meta.pi.reindex(gg.index)
p0=np.array([.36,.17,.30,.16]); em={}; EM=pd.Series(index=q.index,dtype=object)
for c_,d in gg.groupby('country'):
    Z=d[['p_'+k for k in CL]].to_numpy(); Z=Z/Z.sum(1,keepdims=True); pp=p0.copy()
    for _ in range(100):
        Q=Z*(pp/p0); Q/=Q.sum(1,keepdims=True); n=np.average(Q,axis=0,weights=1/d.pi)
        if np.abs(n-pp).max()<1e-6: break
        pp=n
    em[c_]=pp
w=np.array([em.get(c_,p0) for c_ in q.country]); Z=q[['p_'+k for k in CL]].to_numpy(); EM[:]=np.array(CL)[(Z*w/p0).argmax(1)]
for nm,ids,t in (('audit1',a1.index,a1.human),('audit2',h.index[h.known],h.human[h.known])):
    d=q.loc[ids]; one=np.ones(len(ids)); y=t.eq('SF').to_numpy(); fp=d[d.pred.eq('SF')&~y]
    print(nm,'base',round(f1(y,d.pred.eq('SF').to_numpy(),one),3),'threshold',round(best,3),round(f1(y,thr(d,best).to_numpy(),one),3),'prior',round(f1(y,EM.reindex(ids).eq('SF').to_numpy(),one),3),'median p of false positives',round(fp.p_SF.median(),4))
# precision of C over all tweets it labels SF, second audit, both selection stages
e0=h[(h.stratum=='E0')&h.known].copy(); e0['w']=1/(e0.pi*e0.pi2); Be=B2[:,h.index.get_indexer(e0.index)]
for nm,k in (('all',np.ones(len(e0),bool)),('VE+PA',e0.country.isin(core)),('DR+EC+US',e0.country.isin(['ecuador','usa','republica_dominicana'])),('other',~e0.country.isin(core|{'ecuador','usa','republica_dominicana'}))):
    y=e0.human.eq('SF').to_numpy(); ww=e0.w.to_numpy()*np.asarray(k); r=rat(Be@(ww*y),Be@ww); print('precision of C over the corpus',nm,{a:round(float(b),3) for a,b in ci(r).items()},'n',int(np.sum(k)))
