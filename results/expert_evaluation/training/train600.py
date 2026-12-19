import os, sys, json, importlib.util
from pathlib import Path
import pandas as pd
VH=Path(os.environ['VH'])
sys.path.insert(0,str(VH/'scripts'))
seeds=(42,1337,2024)
a=pd.read_parquet(VH/'data/gold/splits_hisp.parquet')
e=pd.read_csv('expert.csv').set_index('id')
assert e.index.is_unique
historic=set(pd.read_csv('audit_ids_eval.csv').id)
assert len(historic)==115 and not historic & set(e.index)
assert len(e)==600 and e.eligible.sum()==540 and len(a)==a.id.nunique()==27519
assert set(e.index)==set(pd.read_csv('../labels/eval_ids.csv').id)
orig=a[a.split=='train']
val=a[a.split=='val']
pool=a.set_index('id').loc[e.index].join(e)
assert pool.split.eq('test_geo').all() and len(orig)==12769 and len(val)==2563
assert pool.groupby('group_key').fold.nunique().max()==1
assert not set(pool.group_key)&(set(orig.group_key)|set(val.group_key))
assert pool.eligible.equals(pool.human.isin(['SF','COP','EC','SH']))
assert (pool.label.ne(pool.human)&pool.eligible).sum()==75
def make(i):
    seed=seeds[i%3]
    fold=i//6 if i<30 else -1
    kind='FINAL' if fold<0 else ('HUMAN' if (i//3)%2 else 'LLM')
    tag=f'{kind}_{fold}_{seed}'
    add=pool[pool.eligible & pool.fold.ne(fold)].copy()
    if kind!='LLM':add['label']=add.human
    add['split']='train'
    train=pd.concat([orig,add.reset_index()[orig.columns]],ignore_index=True)


    mask=a.id.isin(historic)|a.split.eq('val')
    if fold>=0:mask |= a.id.isin(pool.index[pool.fold.eq(fold)])
    test=a[mask].copy()
    assert not set(train.id)&set(test.id)
    for split,part in test.groupby('split'):
        assert not set(train.group_key)&set(part.group_key),(tag,split,len(set(train.group_key)&set(part.group_key)))
    assert len(train)==12769+540-(e.eligible&e.fold.eq(fold)).sum()
    assert len(test[test.split.eq('val')])==2563
    return pd.concat([train,test],ignore_index=True),tag,seed
if __name__=='__main__':
    if 'check' in sys.argv:
        for i in range(33):make(i)
        print('33 configurations OK',pool.groupby('fold').eligible.sum().to_dict(),flush=True)
        sys.exit()
    i=int(os.environ['SLURM_ARRAY_TASK_ID'])
    df,tag,seed=make(i)
    spec=importlib.util.spec_from_file_location('trainer',VH/'scripts/06_train.py')
    t=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(t)
    t.MODELS=str(Path('models').resolve())
    t.OUT=str(Path('predictions').resolve())
    dest=Path(t.MODELS)/tag
    dest.mkdir(parents=True,exist_ok=False)
    Path(t.OUT).mkdir(exist_ok=True)
    df['label_id']=df.label.map(t.LABEL2ID)
    assert df.label_id.notna().all()
    df[df.split=='train'][['id','label']].to_csv(dest/'train.csv',index=False)
    stats=t.run_one('robertuito',seed,df,tag)

    p=pd.read_parquet(Path(t.OUT)/f'pred_{tag}.parquet')
    assert set(p.id)&set(e.index)==set(e.index[e.fold.eq(i//6)]) if i<30 else not set(p.id)&set(e.index)
    p[['id','pred']].to_csv(Path(t.OUT)/(tag+'.csv.gz'),index=False)
    (Path(t.OUT)/(tag+'.json')).write_text(json.dumps(stats,indent=2,default=float))
    print('DONE',tag,flush=True)
