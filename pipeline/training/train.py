"""All classifiers of the paper. CN is C+N, CNP is C+N+P, CNHUM_-1 is C+N+H. Array order is priority order."""
import os,sys,json,importlib.util,shutil
from pathlib import Path
import pandas as pd
VH=Path(os.environ['VH']); sys.path.insert(0,str(VH/'pipeline/corpus'))
S=(42,1337,2024)
L=['Venezuela','Panama','Ecuador','Republica Dominicana','USA','Puerto Rico','Spain','Costa Rica','Uruguay','Argentina','Peru','Mexico','Chile','Honduras','Nicaragua','Guatemala','El Salvador','Paraguay','Bolivia','Cuba']
J=[('CNP',-2,s) for s in S]+[('CN',-2,s) for s in S]
J+=[(k,-1,s) for k in ('CNHUM','CNPHUM') for s in S]
J+=[(k,f,s) for k in ('CNHUM','CNLLM','CNPHUM','CNPLLM') for f in range(5) for s in S]
J+=[(k,-2,s) for k in ('neg_dificiles','neg_faciles','col_prior','BETO') for s in S]
J+=[('LOCO_'+c.replace(' ','_'),-2,s) for c in L for s in S]
def load(name,p):
    sp=importlib.util.spec_from_file_location(name,p); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
a=pd.read_parquet('splits_open.parquet'); e=pd.read_csv('expert.csv',keep_default_na=False).set_index('id'); e['eligible']=e.human.isin(['SF','SH','EC','COP'])
hist=set(pd.read_csv('audit_ids_eval.csv').id); assert len(e)==600 and e.eligible.sum()==540 and len(hist)==115 and not hist&set(e.index)
def control(d,k):
    """If a class has fewer easy than hard examples, both controls are cut to the smaller number."""
    import numpy as np
    tv=d.split.isin(['train','val']); col=d.pais=='Colombia'; neg=tv&~col&d.label.ne('SF'); hard=neg&d.estrato.isin(['E0','S1','S2']); easy=neg&~d.estrato.isin(['E0','S1','S2'])
    rng=np.random.default_rng(0); parts=[]
    for (s,l),g in d[neg if k=='col_prior' else hard].groupby(['split','label'],sort=True):
        seed=int(rng.integers(1_000_000_000)); pool=d[(col if k=='col_prior' else easy)&d.split.eq(s)&d.label.eq(l)]
        if k=='col_prior': parts.append(pool.sample(len(g),replace=True,random_state=seed)); continue
        n=min(len(g),len(pool))
        if n<len(g): print('cut',s,l,len(g),'->',n)
        parts.append(pool.sample(n,random_state=seed) if k=='neg_faciles' else g if n==len(g) else g.sample(n,random_state=seed))
    return pd.concat([d[col|~tv]]+parts,ignore_index=True)
def make(j):
    k,fold,s=J[j]; d=a.copy(); nonc=d.pais!='Colombia'; tv=d.split.isin(['train','val'])
    if k.startswith('LOCO_'): d=d[~((d.pais==k[5:].replace('_',' '))&tv)]
    elif k in ('neg_dificiles','neg_faciles','col_prior'): d=control(d,k)
    elif k.startswith('CN') and not k.startswith('CNP'): d=d[~(nonc&d.split.eq('train')&d.label.eq('SF'))]
    if k[-3:] in ('HUM','LLM'):
        p=a.set_index('id').loc[e.index].join(e[['human','fold','eligible']]); assert p.split.eq('test_geo').all()
        use=p.eligible&p.fold.ne(fold)
        if fold>=0: use&=p.ok             # both kinds of label on the same tweets
        add=p[use].copy()
        if k.endswith('HUM'): add['label']=add.human
        add['split']='train'; add=add.reset_index()[a.columns]; add['label_id']=add.label.map({'COP':0,'EC':1,'SF':2,'SH':3})
        tr=pd.concat([d[d.split=='train'],add],ignore_index=True)
        keep=d.id.isin(hist)|d.split.eq('val')
        if fold>=0: keep|=d.id.isin(p.index[p.fold.eq(fold)])
        else: keep|=d.split.eq('test_geo')&d.pais.eq('Colombia')&~d.group_key.isin(set(add.group_key))
        d=pd.concat([tr,d[keep&d.split.ne('train')]],ignore_index=True)
    t=d[d.split=='train']; r=d[d.split!='train']
    assert not set(t.id)&set(r.id) and not set(t.group_key)&set(r.group_key) and t.label.isin(['SF','SH','EC','COP']).all() and not set(t.id)&hist
    return d,f'{k}_{fold}_{s}' if fold>=-1 else f'{k}_{s}',s
if __name__=='__main__':
    if 'check' in sys.argv:
        for j in range(len(J)):
            if J[j][2]==42:
                d,tag,_=make(j); t=d[d.split=='train']; print(j,tag,len(t),t.label.value_counts().to_dict(),'val',(d.split=='val').sum(),flush=True)
        print('configurations',len(J)); sys.exit()
    j=int(os.environ['SLURM_ARRAY_TASK_ID']); d,tag,s=make(j)
    if Path(f'pred/{tag}.json').exists(): print('exists',tag); sys.exit()
    t=load('trainer',VH/'pipeline/training/06_train.py'); t.MODELS=str(Path('models').resolve()); t.OUT=str(Path('tmp').resolve())
    for x in ('models','tmp','pred'): Path(x).mkdir(exist_ok=True)
    shutil.rmtree(Path('models')/tag,ignore_errors=True)
    st=t.run_one('beto' if tag.startswith('BETO') else 'robertuito',s,d,tag)
    p=pd.read_parquet(f'tmp/pred_{tag}.parquet'); p[['id','pred','p_SF']].to_csv(f'pred/{tag}.csv.gz',index=False)
    Path(f'pred/{tag}.json').write_text(json.dumps(st,indent=2,default=float))
    if not tag.startswith(('CNP_42','CNP_1337','CNP_2024','CN_42','CN_1337','CN_2024','CNHUM_-1','CNPHUM_-1')): shutil.rmtree(Path('models')/tag)
    print('DONE',tag,flush=True)
