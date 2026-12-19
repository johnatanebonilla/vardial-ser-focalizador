from pathlib import Path
import numpy as np,pandas as pd
from collections import Counter
import os
os.chdir(Path(__file__).resolve().parent)
def read(f):return pd.read_csv(f+'.csv',keep_default_na=False)
def save(x,f): pd.DataFrame(x).to_csv(f+'.csv',index=False,float_format='%.8f')
S=[42,1337,2024]
C=['COP','EC','SF','SH']
q=read('expert')
assert len(q)==600 and q.template.nunique()==598 and q.groupby('template').fold.nunique().max()==1
assert q.groupby('template').stratum.nunique().max()==1
assert q.eligible.sum()==540 and q.final_ser.sum()==16 and q.human.eq('SF').sum()==124
assert (q.human.ne(q.original)&q.eligible).sum()==75
assert abs(q.w2.sum()-7944)<.001
assert q['sub'].eq('YUXTAPOSICION').sum()==138
assert q.human.ne('DUDOSO').sum()==572 and q.confidence.ne('Baja').sum()==560
def vote(row):
    x,n=Counter(row).most_common(1)[0]
    return x if n>=2 else 'DUDOSO'
def ratio(x,y):return np.divide(x,y,out=np.zeros_like(x,dtype=float),where=np.asarray(y)>0)
def bootstrap(df):
    rng=np.random.default_rng(20261219)
    b=np.zeros((10000,len(df)),np.float32)
    for _,g in df.groupby(['stratum','fold']):
        ix,gr=pd.factorize(g.template)
        z=rng.multinomial(len(gr),np.full(len(gr),1/len(gr)),size=len(b))
        b[:,g.index]=z[:,ix]
    return np.vstack([np.ones(len(df)),b])
B=bootstrap(q)
models={'COL':['COL'],'October':['original']}
for tag in ['AUTO','NEG','V4','SYNTAX','CONTROL','LLM','HUMAN','NEGLLM','NEGHUMAN']:
    if tag+'_42' in q: models[tag]=[tag+'_'+str(s) for s in S]
for v in ['v3','v4']:
    tools=['gemma','mistral','qwen']
    assert q[[v+'_'+m for m in tools]].apply(vote,axis=1).equals(q[v+'_decision'])
    for mod in tools+['decision']:models[v+'_'+mod]=[v+'_'+mod]

def indicators(y,z):
    return np.column_stack([y&z,z,y])
def scores(t):
    tp,p,y=t.T
    return np.array([ratio(tp,p),ratio(tp,y),ratio(2*tp,p+y)]).T
def binary(y,z,w):
    t=w@indicators(y,z)
    return dict(zip(['P','R','F1'],scores(t[None])[0]))|dict(zip(['tp','pred','actual'],t))
def ci(x):
    return dict(estimate=x[0],lo=np.quantile(x[1:],.025),hi=np.quantile(x[1:],.975))
per=[];means=[];interval=[];mat=[];cls=[];changes=[];maj=[];sub=[];folds=[]
human=q.human.to_numpy()
mask=q.eligible.to_numpy()
ju=q['sub'].eq('YUXTAPOSICION').to_numpy()
known=human!='DUDOSO'
groups={'expert':known,'core4':mask,'confidence':q.confidence.ne('Baja').to_numpy(),'weighted':known*q.w2.to_numpy(),'first180':known&q.first180.to_numpy()}
pair=[('NEG','AUTO'),('V4','AUTO'),('SYNTAX','CONTROL'),('SYNTAX','V4'),('LLM','AUTO'),('HUMAN','LLM'),('HUMAN','AUTO'),('HUMAN','NEG'),('HUMAN','V4'),('NEGHUMAN','NEG'),('NEGHUMAN','HUMAN'),('NEGHUMAN','AUTO'),('NEGHUMAN','NEGLLM'),('NEGLLM','NEG')]+[('v4_'+m,'v3_'+m) for m in tools+['decision']]
for pop,w in groups.items():
    by={}
    w=np.asarray(w,float)
    table=[];order=[]
    for name,cols in models.items():
        for col in cols:
            z=q[col].to_numpy()
            t=indicators(human=='SF',z=='SF')*w[:,None]
            table.append(t);order.append(name)
            per.append(dict(sample=pop,model=name,run=col,**binary(human=='SF',z=='SF',w)))

    counts=(B@np.hstack(table)).reshape(len(B),len(order),3)
    sc=scores(counts.reshape(-1,3)).reshape(len(B),len(order),3)
    for name in models:
        arr=sc[:,np.array(order)==name,:].mean(1)
        by[name]=arr
        means.append(dict(sample=pop,model=name,**dict(zip(['P','R','F1'],arr[0]))))
        for j,key in enumerate(['P','R','F1']):
            interval.append(dict(sample=pop,comparison=name,metric=key,**ci(arr[:,j])))
    for n,m in pair:
        if n not in by:continue
        for j,key in enumerate(['P','R','F1']):
            interval.append(dict(sample=pop,comparison=n+'-'+m,metric=key,**ci(by[n][:,j]-by[m][:,j])))
accuracies={}
for name,cols in models.items():
    acc=[]
    for col in cols:
        z=q[col].to_numpy()
        d=dict(model=name,run=col)
        acc.append((z==human)&mask)
        for (u,v),n in Counter(zip(human,z)).items():mat.append(dict(**d,expert=u,prediction=v,n=n))
        for c in C:
            cls.append(dict(**d,target=c,**binary(human==c,z==c,mask.astype(float))))
        for category in ['YUXTAPOSICION','SUJETO_CON_VERBO','OTRA_COP']:
            istype=q['sub'].eq(category).to_numpy()
            sub.append(dict(**d,subtype=category,N=istype.sum(),false_sf=sum(istype&(z=='SF'))))
        for f in range(5):
            folds.append(dict(**d,fold=f,**binary(human=='SF',z=='SF',(known & q.fold.eq(f).to_numpy()).astype(float))))
        nd=dict(**d,accuracy=np.mean(z[mask]==human[mask]),macro4=np.mean([t['F1'] for t in cls[-4:]]),abstentions=sum(z=='DUDOSO'),juxta_false_sf=sum(ju&(z=='SF')))
        if name.startswith(('v3_','v4_')):
            predsub=q[col.replace('_decision','_subtipo') if col.endswith('_decision') else col+'_sub'].to_numpy()
            j=(predsub=='YUXTAPOSICION')&(z=='COP')
            nd.update(juxta_called=sum(j),juxta_true=sum(ju&j),juxta_doubt=sum(j&~known))
        maj.append(nd)
    ac=np.mean(acc,axis=0)
    accuracies[name]=ratio(B@ac,B@mask.astype(float))
for n,m in pair:
    if n not in accuracies:continue
    interval.append(dict(sample='core4',comparison=n+'-'+m,metric='accuracy',**ci(accuracies[n]-accuracies[m])))
    for x,y in zip(models[n],models[m]):
        a=q[x].eq('SF').to_numpy();b=q[y].eq('SF').to_numpy()
        changes.append(dict(new=x,base=y,fp_removed=sum(known&(human!='SF')&b&~a),fp_added=sum(known&(human!='SF')&~b&a),tp_lost=sum((human=='SF')&b&~a),tp_gained=sum((human=='SF')&~b&a),fixed=sum(mask&(q[x]==human)&(q[y]!=human)),broken=sum(mask&(q[x]!=human)&(q[y]==human))))
for rows,file in [(per,'runs'),(means,'means'),(interval,'intervals'),(mat,'confusion'),(cls,'classes'),(changes,'changes'),(sub,'subtypes'),(maj,'multi'),(folds,'by_fold')]:save(rows,file)
print(read('means').query("sample=='expert'").round(3).to_string(index=False))
print(pd.DataFrame(maj).groupby('model').mean(numeric_only=True).round(3).to_string())
print(read('intervals').query("sample=='expert' and metric=='F1' and comparison.str.contains('-')",engine='python').round(3).to_string(index=False))
print('Diagnostic only: seed majority on first 180 determined examples')
for tag in ['AUTO','NEG']:
    z=q[models[tag]].eq('SF').sum(axis=1).ge(2)
    print(tag,int((ju&z&q.first180).sum()),'juxtaposed positives')
if Path('audit115.csv').exists():
    a=read('audit115')
    assert len(a)==115 and a.human.eq('SF').sum()==19
    rr=[]
    for name in ['AUTO','NEG','FINAL','NEGFINAL']:
        for seed in S:
            rr.append(dict(model=name,seed=seed,**binary(a.human.eq('SF').to_numpy(),a[f'{name}_{seed}'].eq('SF').to_numpy(),np.ones(len(a)))))
    save(rr,'history')
    print(pd.DataFrame(rr).groupby('model').mean().round(3))
    g=a.human.eq('SF').to_numpy();rng=np.random.default_rng(20261219);ix=[np.flatnonzero(a.group==k) for k in a.group.unique()] if 'group' in a else [np.arange(len(a))]
    W=np.ones((10001,len(a)))
    for i in ix:W[1:,i]=rng.multinomial(len(i),np.full(len(i),1/len(i)),10000)
    def avg(m):
        o=[]
        for s in S:
            z=a[f'{m}_{s}'].eq('SF').to_numpy();o.append(ratio(2*(W@(g&z)),W@g+W@z))
        return np.mean(o,0)
    save([dict(comparison=n+'-'+m,**ci(avg(n)-avg(m))) for n,m in [('FINAL','AUTO'),('FINAL','NEG'),('NEGFINAL','NEG'),('NEGFINAL','AUTO'),('NEGFINAL','FINAL')]],'history_intervals')
    print(read('history_intervals').to_string())
    print('Best final by validation only:',read('fits').query("tag.str.startswith('FINAL')",engine='python').sort_values(['val_macro_f1','seed'],ascending=[False,True]).iloc[0].to_dict())
