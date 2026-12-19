"""Country rates from the stratified sample, corrected with the second audit (appendix A.3). Reads ../data, writes ../results.
Cell = number of LLMs that proposed SF x group of countries, apart for stratum E0 (labelled SF by the Colombian detector) and the other strata.
The share of confirmed SF at the same number of votes differs between the groups in both audits, which was seen before the cells were defined."""
from pathlib import Path
import numpy as np,pandas as pd
H=Path(__file__).resolve().parent; D=H.parent/'data'; O=H.parent/'results'; O.mkdir(exist_ok=True)
B=2000; rng=np.random.default_rng(20261219); M=['gemma','mistral','qwen']
CORE=['venezuela','panama']; SEC=['republica_dominicana','ecuador','usa']
rd=lambda f:pd.read_csv(D/f,keep_default_na=False).set_index('id'); k=rd('labels.csv'); k=k[k.in_rates].copy()
k['nsf']=k[M].eq('SF').sum(axis=1); k['noser']=k.majority.isin(['NO_SER','OTHER_LANGUAGE'])
tier=np.where(k.country.isin(CORE),'core',np.where(k.country.isin(SEC),'secondary','other'))
def cell(d,t):
    t=pd.Series(t,index=d.index); e=d.stratum.eq('E0'); two=t.where(t=='core','not core')
    c=np.where(e,'E0 '+d.nsf.astype(str)+' '+t,np.where(d.nsf>0,'rest 1+ ','rest 0 ')+two)
    return np.where(d.stratum.isin(['S4','C0']),'zero',c)
k['cell']=cell(k,tier)
h=rd('second_audit.csv')[['human','pi2','template','group']].join(k[['cell','country','stratum']])
print('audited tweets without cell:',int(h.cell.isna().sum())); h=h[h.cell.notna()&(h.human!='UNDECIDED')].copy()
h['w']=1/h.pi2.astype(float); h['y']=h.human.eq('SF').astype(float); h['wy']=h.w*h.y
CE=[f'E0 {n} {t}' for n in (3,2,1,0) for t in ('core','secondary','other')]+[f'rest {n} {t}' for n in ('1+','0') for t in ('core','not core')]+['zero']
tab=h.groupby('cell').agg(audited=('y','size'),sf=('y','sum'),w=('w','sum'),wy=('wy','sum')).reindex(CE)
tab['share']=tab.wy/tab.w; tab['raw']=tab.sf/tab.audited; tab['sample']=k.cell.value_counts().reindex(CE)
pop=pd.read_csv(D/'population.csv',keep_default_na=False)
pt=tab.share.fillna(0).copy(); pt['zero']=0
arr=[(x.w.to_numpy(),x.y.to_numpy(),pd.Categorical(x.cell,CE).codes) for _,x in h.groupby('group')]; S=np.zeros((B,len(CE)))
for b in range(B):
    n=np.zeros(len(CE)); m=np.zeros(len(CE))
    for w,y,c in arr:
        z=rng.multinomial(len(w),np.full(len(w),1/len(w))); np.add.at(n,c,z*w*y); np.add.at(m,c,z*w)
    S[b]=np.divide(n,m,out=np.full(len(CE),np.nan),where=m>0)
S=np.where(np.isnan(S),pt.to_numpy(),S); S[:,-1]=0
T=CE+['noser']; k['t']=np.where(k.noser,'noser',k.cell)
cnt=k.groupby(['country','stratum','t']).size().unstack(fill_value=0).reindex(columns=T,fill_value=0)
raw_y=k[~k.noser].assign(m=k.majority.eq('SF')).groupby(['country','stratum']).m.mean()
def rates(kind,share,boot,zero=None):
    out={}
    for p,gp in pop.groupby('country'):
        num=np.zeros(B if boot else 1); den=np.zeros_like(num)
        for e,N in zip(gp.stratum,gp.tweets):
            if (p,e) not in cnt.index: den=den+N; continue
            c=cnt.loc[(p,e)].to_numpy(float); n=c.sum(); d=rng.multinomial(int(n),c/n,size=B) if boot else c[None]
            if kind=='sample':
                q=raw_y.get((p,e),0); a=c[:-1].sum(); y=(rng.binomial(int(n),q*a/n,size=B) if boot else np.array([q*a]))/n
            else:
                y=(d[:,:-1]*share).sum(1)/n
                if zero is not None and e in('S4','C0'): y=zero[e]*(1-d[:,-1]/n)
            num=num+N*y; den=den+N*(1-d[:,-1]/n)
        out[p]=1000*num/den
    return out
GR=[[i for i,c in enumerate(CE) if c.rsplit(' ',2)[0]==g or c.startswith(g+' ')] for g in ('E0 3','E0 2','E0 1','E0 0','rest 1+','rest 0')]; W_=tab.w.fillna(0).to_numpy()
def one(A):   # one share for all countries at the same number of votes
    A=A.copy()
    for g in GR: A[:,g]=(A[:,g]*W_[g]).sum(1,keepdims=True)/W_[g].sum()
    return A
a=rd('first_audit.csv')[['human']].join(k[['cell']]); a=a[a.cell.notna()&a.human.ne('UNDECIDED')]; a['y']=a.human.eq('SF')
g1=a.groupby('cell').y.agg(['sum','size']).reindex(CE).fillna(0); tab['audit1_sf'],tab['audit1_n']=g1['sum'],g1['size']; s1=(g1['sum']/g1['size'].where(g1['size']>0)).where(g1['size']>=5).fillna(pt).to_numpy(); s1[-1]=0
S1=np.where(g1['size'].to_numpy()>=5,rng.beta(g1['sum']+.5,g1['size']-g1['sum']+.5,size=(B,len(CE))),S)   # cells with fewer than 5 tweets keep the second audit; S1[:,-1]=0
p0=pt.to_numpy()[None]; zero={e:rng.beta(.5,(k.stratum==e).sum()+.5,B) for e in('S4','C0')}
res={'sample':(rates('sample',None,0),rates('sample',None,1)),'corrected':(rates('c',p0,0),rates('c',S,1)),
     'one_share':(rates('c',one(p0),0),rates('c',one(S),1)),'free_zero':(rates('c',p0,0),rates('c',S,1,zero)),'audit1':(rates('c',s1[None],0),rates('c',S1,1))}
q=lambda x:(np.quantile(x,.025),np.quantile(x,.975)); rows=[]
name=pd.read_csv(D/'countries.csv').set_index('country').name; C=[p for p in res['sample'][0] if p in name.index]
for p in C:
    r=dict(country=p,name=name[p])
    for n,(a,b) in res.items(): lo,hi=q(b[p]); r.update({n:a[p][0],n+'_lo':lo,n+'_hi':hi})
    r['minus_spain_lo']=q(res['corrected'][1][p]-res['corrected'][1]['spain'])[0]; rows.append(r)
rows=pd.DataFrame(rows).sort_values('corrected',ascending=False); rows.to_csv(O/'corrected.csv',index=False); tab.to_csv(O/'cells.csv')
rest=[p for p in C if p not in CORE+SEC+['cuba','bolivia']]; sep=[]
for lab,A,Z in (('core-second',CORE,SEC),('second-rest',SEC,rest),('core-all others',CORE,SEC+rest)):
    for n,(a,b) in res.items():
        x=np.min([b[p] for p in A],0)-np.max([b[p] for p in Z],0)
        sep.append(dict(contrast=lab,rate=n,diff=min(a[p][0] for p in A)-max(a[p][0] for p in Z),lo=q(x)[0],hi=q(x)[1]))
sep=pd.DataFrame(sep); sep.to_csv(O/'separation.csv',index=False)
print(tab.round(3).to_string()); print(rows.round(2).to_string(index=False)); print(sep.round(2).to_string(index=False))
z=k.stratum.isin(['S4','C0'])
print('SF majority in S4/C0:',int((z&k.majority.eq('SF')).sum()),'of',int(z.sum()),'| audited there',int(h.cell.eq('zero').sum()),'human SF',int((h.cell.eq('zero')&h.y.eq(1)).sum()))
