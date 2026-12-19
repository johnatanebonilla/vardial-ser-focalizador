"""Distribution of SF, SH and EC across countries and cities. Classifier output, tweets capped at 10 per speaker.
Speaker bootstrap: cells are identical speakers, so Poisson(1) weights per speaker sum to Poisson(freq)."""
from pathlib import Path
import os,sys, numpy as np, pandas as pd
os.chdir(Path(__file__).resolve().parents[1]/'results'/sys.argv[1])   # CNH (main map) or CNP (check)
K=['sf','sh','ec']; B=5000
rng=np.random.default_rng(20261219)
names=pd.read_csv('countries.csv').set_index('pais').country
def load(rep):
    c=pd.read_csv(f'cells{rep}.csv'); ps=sorted(c.pais.unique()); T=np.zeros((B+1,len(ps),4))
    for i,p in enumerate(ps):
        g=c[c.pais==p]; V=g[['n_A','sf_A','sh_A','ec_A']].to_numpy(float)
        T[0,i]=g.freq.to_numpy()@V
        for s in range(0,B,250):
            T[1+s:1+s+250,i]=rng.poisson(g.freq.to_numpy(),size=(250,len(g)))@V
    return ps,T
def cv(r,ax=-1): return r.std(axis=ax,ddof=1)/r.mean(axis=ax)
q=lambda x:(np.quantile(x,.025),np.quantile(x,.975))
rows=[];out=[]
for rep in (0,1):
    ps,T=load(rep); ps=np.array(ps); R=1000*T[:,:,1:]/T[:,:,:1]; n=T[0,:,0]
    if not rep:
        for i,p in enumerate(ps):
            d=dict(country=names[p],tweets=int(n[i]))
            for k,c in enumerate(K):
                lo,hi=q(R[1:,i,k]); d.update({c:R[0,i,k],c+'_lo':lo,c+'_hi':hi,c+'_rel':R[0,i,k]/R[0,:,k].mean()})
            x=np.divide(R[:,i,1],R[:,i,0],out=np.full(B+1,np.inf),where=R[:,i,0]>0); lo,hi=np.quantile(x[1:],[.025,.975],method='nearest'); d.update(sh_per_sf=x[0],sh_per_sf_lo=lo,sh_per_sf_hi=hi); rows.append(d)
        a,b=list(ps).index('panama'),[i for i,p in enumerate(ps) if names[p]=='Spain'][0]
        for k,c in enumerate(K):
            x=R[:,a,k]/R[:,b,k]; print('Panama/Spain',c,x[0].round(2),np.round(q(x[1:]),2))
    sets={'all':np.ones(len(ps),bool),'no Cuba':ps!='cuba','no Colombia':ps!='colombia','>=100k tweets':n>=1e5,'>=300k tweets':n>=3e5,
          'no Colombia, Venezuela, Panama':~np.isin(ps,['colombia','venezuela','panama']),
          'no Cuba, Colombia, Venezuela, Panama':~np.isin(ps,['cuba','colombia','venezuela','panama'])}
    for s,m in sets.items():
        for k,c in enumerate(K):
            x=R[:,m,k]; v=cv(x); noise=x[1:].var(axis=0,ddof=1).mean()
            ex=np.sqrt(max(x[0].var(ddof=1)-noise,0))/x[0].mean(); lo,hi=q(v[1:])
            out.append(dict(replies=bool(rep),countries=s,n=int(m.sum()),construction=c,cv=v[0],lo=lo,hi=hi,cv_minus_sampling=ex))
        # SH and EC thinned to the overall frequency of SF
        for k,c in ((1,'sh'),(2,'ec')):
            f=T[0,m,1].sum()/T[0,m,k+1].sum()
            th=rng.binomial(T[0,m,k+1].astype(int),min(f,1),size=(B,m.sum()))/n[m]; v=cv(th); lo,hi=q(v)
            out.append(dict(replies=bool(rep),countries=s,n=int(m.sum()),construction=c+' thinned to SF',cv=np.median(v),lo=lo,hi=hi))
pd.DataFrame(rows).sort_values('sf',ascending=False).to_csv('constructions_country.csv',index=False,float_format='%.4f')
pd.DataFrame(out).to_csv('constructions_cv.csv',index=False,float_format='%.4f')
# design-weighted LLM majority on the geographic test sample, 20 countries
g=pd.read_csv('llm_majority.csv'); g['w']=g.n/g.pi
t=g.pivot_table(index='pais',columns='label',values='w',aggfunc='sum').fillna(0); r=1000*t.div(t.sum(axis=1),axis=0)
m=g.groupby('pais').n.sum(); r['n']=m; r['n_sf']=g[g.label=='SF'].groupby('pais').n.sum(); r.to_csv('constructions_llm_majority.csv',float_format='%.3f')
print(pd.DataFrame(rows).sort_values('sf',ascending=False).round(2).to_string(index=False))
print(pd.DataFrame(out).round(3).to_string(index=False))
print(r.round(2).to_string()); print('LLM majority CV',{c:round(cv(r[c].to_numpy()),2) for c in ['SF','SH','EC']})
def wilson(x,n,z=1.96):
    p=x/n;d=1+z*z/n;c=(p+z*z/2/n)/d;h=z*np.sqrt(p*(1-p)/n+z*z/4/n/n)/d;return 1000*(c-h),1000*(c+h)
c=pd.read_csv('cities.csv')
for k in ['SF','SH','EC']:
    c[k]=1000*c[k+'_A']/c.tweets_A; c[k+'_lo'],c[k+'_hi']=wilson(c[k+'_A'],c.tweets_A)
want=[('Colombia',x) for x in ['Cucuta','Pasto','Barranquilla','Quibdo','Riohacha']]+[('Venezuela','San Cristobal'),('Venezuela','Maracaibo'),('Ecuador','Quito'),('Ecuador','Loja'),('Ecuador','Esmeraldas'),('Panama','David'),('Costa Rica','San Jose')]
have=set(zip(c.country,c.city)); assert set(want)<=have,set(want)-have
b=c[pd.Series([x in want for x in zip(c.country,c.city)],index=c.index)|c.country.eq('USA')]
b=b[['country','adm1','city','tweets_A','SF_A','SF','SF_lo','SF_hi','SH','SH_lo','SH_hi','EC','EC_lo','EC_hi','fiable','amb_lejos_%']]
b.to_csv('constructions_cities.csv',index=False,float_format='%.4f'); print(b.round(2).to_string(index=False))
