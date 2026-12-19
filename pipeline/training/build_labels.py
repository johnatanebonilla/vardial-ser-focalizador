"""Majority of three open models -> training, validation and test labels. Split membership never changes."""
import os,sys,glob
from pathlib import Path
from collections import Counter
import pandas as pd
VH=Path(os.environ['VH']); sys.path.insert(0,str(VH/'pipeline/corpus'))
from textos import normalize_text,group_key
C=['COP','EC','SF','SH']; M=['gemma','mistral','qwen']
def vote(r):
    k,n=Counter(r).most_common(1)[0]; return k if n>=2 else 'DUDOSO'
def votes(prefix):
    v={}
    for m in M:
        f=sorted(glob.glob(f'votes/{m}_{prefix}*.csv')); d=pd.concat([pd.read_csv(x,keep_default_na=False) for x in f]).set_index('id'); assert d.index.is_unique
        v[m]=d.etiqueta; v[m+'_sub']=d.subtipo; v[m+'_prueba']=d.prueba
    v=pd.DataFrame(v); assert not v[M].isna().any().any()
    v['majority']=v[M].apply(vote,axis=1); return v
if __name__=='__main__':
    v=votes(''); raw=pd.read_csv(VH/'data/sample.csv',dtype=str,keep_default_na=False).set_index('id'); assert set(v.index)==set(raw.index) and len(v)==17268
    a=pd.read_parquet(VH/'data/gold/splits_hisp.parquet'); col=a[a.pais=='Colombia'].copy(); h=a[a.pais!='Colombia'].copy(); assert len(h)==16070
    k=pd.read_csv('ids.csv',keep_default_na=False,low_memory=False).set_index('id')
    h['label']=h.id.map(v.majority)
    flag=lambda s:s.astype(str).eq('True')
    back=k.index[(k.split=='')&~flag(k.fusion)&~flag(k.retweeted)&~flag(k.plantilla_col)&~flag(k.dup_texto)&v.majority.reindex(k.index).isin(C)]
    z=k.loc[back]; n=pd.DataFrame({'id':back,'tweet':raw.tweet.reindex(back).values,'pais':z.country.values,'estrato':z.estrato.values,'pi':z.pi.astype(float).values,'uso':z.uso.values,'label':v.majority.reindex(back).values,'fuente':'sample'})
    n['text']=n.tweet.map(normalize_text); n['group_key']=n.text.map(group_key); n['split']=n.uso.map(lambda u:'test_geo' if u=='validacion' else 'train')
    low=set(a.text.str.lower()); n=n[~n.text.str.lower().isin(low)&~n.text.str.lower().duplicated()]
    own=a.drop_duplicates('group_key').set_index('group_key').split
    audited=set(pd.read_csv('expert.csv').id)|set(k.index[k.human!='']); ag=set(a.group_key[a.id.isin(audited)])|set(raw.loc[list(audited)].tweet.map(normalize_text).map(group_key))
    n['owner']=n.group_key.map(own); ok=(n.owner.isna()|n.owner.eq(n.split))&~(n.split.eq('train')&n.group_key.isin(ag))
    both=n.groupby('group_key').split.transform('nunique').gt(1)&n.split.eq('train')
    n=n[ok&~both].drop(columns='owner')
    s=pd.concat([col,h,n],ignore_index=True); s['ok']=s.label.isin(C)
    tv=s.split.isin(['train','val']); s=s[s.ok|~tv].reset_index(drop=True)
    assert s.id.is_unique and s.groupby('group_key').split.nunique().max()==1 and not (set(s.id[s.split=='train'])&audited-set(h.id))
    s['label_id']=s.label.map({l:i for i,l in enumerate(C)}).fillna(-1).astype(int)
    s.to_parquet('splits_open.parquet',index=False); s['gk']=pd.factorize(s.group_key)[0]; s[['id','pais','split','estrato','pi','label','ok','gk']].to_csv('meta.csv',index=False); v.to_csv('panel.csv')
    x=s[s.pais!='Colombia']; print(pd.crosstab(x.split,x.label.where(x.ok,'none'),margins=True))
    print('unanimous',(v[M].nunique(axis=1)==1).sum(),'no majority',(v.majority=='DUDOSO').sum(),v[M].apply(lambda c:c.value_counts()).fillna(0).astype(int).to_string())
