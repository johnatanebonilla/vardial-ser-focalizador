import os, sys, json, importlib.util
from pathlib import Path
import pandas as pd
import train600 as b
def make(j):
    if j<15:
        fold,s=divmod(j,3); df,tag,seed=b.make(fold*6+s); kind='LLM'
    else:
        fold,s=-1,j-15; df,tag,seed=b.make(30+s); kind='FINAL'
    assert tag==f'{kind}_{fold}_{seed}'
    drop=df.split.eq('train')&df.pais.ne('Colombia')&df.label.eq('SF')&~df.id.isin(b.pool.index)
    assert drop.sum()==607
    df=df[~drop].reset_index(drop=True)
    n=(b.e.eligible&b.e.fold.eq(fold)).sum()
    assert df.split.eq('train').sum()==12162+540-n
    return df,f'NEG{kind}_{fold}_{seed}',seed,fold
if __name__=='__main__':
    if 'check' in sys.argv:
        for j in range(18):
            df,tag,*_=make(j)
            print(tag,df[df.split.eq('train')].label.value_counts().to_dict())
        print('18 configurations OK');sys.exit()
    df,tag,seed,fold=make(int(os.environ['SLURM_ARRAY_TASK_ID']))
    spec=importlib.util.spec_from_file_location('trainer',b.VH/'scripts/06_train.py')
    t=importlib.util.module_from_spec(spec);spec.loader.exec_module(t)
    t.MODELS=str(Path('models').resolve());t.OUT=str(Path('predictions').resolve())
    dest=Path(t.MODELS)/tag
    dest.mkdir(parents=True,exist_ok=False);Path(t.OUT).mkdir(exist_ok=True)
    df['label_id']=df.label.map(t.LABEL2ID)
    assert df.label_id.notna().all()
    df[df.split=='train'][['id','label']].to_csv(dest/'train.csv',index=False)
    stats=t.run_one('robertuito',seed,df,tag)
    p=pd.read_parquet(Path(t.OUT)/f'pred_{tag}.parquet')
    assert set(p.id)&set(b.e.index)==set(b.e.index[b.e.fold.eq(fold)])
    p[['id','pred']].to_csv(Path(t.OUT)/(tag+'.csv.gz'),index=False)
    (Path(t.OUT)/(tag+'.json')).write_text(json.dumps(stats,indent=2,default=float))
    print('DONE',tag,flush=True)
