import os,sys,importlib.util
from pathlib import Path
import pandas as pd
import train600 as b
spec=importlib.util.spec_from_file_location('trainer',b.VH/'scripts/06_train.py')
t=importlib.util.module_from_spec(spec);spec.loader.exec_module(t)
t.OUT=str(Path('predictions').resolve())
d=b.a[b.a.split.eq('test_geo')&b.a.pais.eq('Colombia')].copy(); assert len(d)==1493
new=set(b.pool.group_key[b.pool.eligible]); print('shared templates',d.group_key.isin(new).sum())
from sklearn.metrics import precision_recall_fscore_support as f
from transformers import AutoModelForSequenceClassification as A,AutoTokenizer as T
for s in (42,1337,2024):
    m=f'models/NEGFINAL_-1_{s}'; t.predecir(A.from_pretrained(m),T.from_pretrained(m),d,True,f'COLTEST_{s}')
    p=pd.read_parquet(f'predictions/pred_COLTEST_{s}.parquet')
    p[['id','label','pred']].to_csv(f'predictions/COLTEST_{s}.csv',index=False)
    print(s,[round(x,4) for x in f(p.label=='SF',p.pred=='SF',average='binary')[:3]],'acc',round((p.label==p.pred).mean(),4),flush=True)
