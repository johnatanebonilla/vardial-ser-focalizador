from pathlib import Path
from collections import Counter
import json, hashlib, sys, random
import pandas as pd
from openpyxl import load_workbook
import os
P=Path(os.environ["PRIV"]).resolve()
R=Path(os.environ.get("RELEASE_ROOT",Path(__file__).resolve().parents[3])).resolve()
W=P/'h600'
V=P/'v4_control'
sys.path.insert(0,str(R/'scripts'))
from textos import normalize_text, group_key
def prepare():
    f=P/'outputs/vardial_evaluacion/Evaluacion_A.xlsx'
    digest=hashlib.sha256(f.read_bytes()).hexdigest()
    assert digest=='423ea489de3d67eb9f7d39621f211887b450aa449ce58b25eae8b7ec1eaa5e38', 'Changed sheet: version separately'
    ref=dict(json.loads((V/'A.json').read_text(encoding='utf8')))
    data=[]
    for i,rec in enumerate(load_workbook(f,read_only=True,data_only=True)['Anotación'].iter_rows(min_row=8,max_col=10,values_only=True),8):
        _,ident,text,y,sub,conf,*_,note=rec
        assert ref[ident]==text and conf in ('Alta','Media','Baja'),i
        assert sub in (['YUXTAPOSICION','SUJETO_CON_VERBO','OTRA_COP'] if y=='COP' else ['NA']),i
        data.append((ident,y,sub,conf,'ser final' in str(note).lower()))
    a=pd.DataFrame(data,columns=['blind','human','sub','confidence','final_ser'])
    assert Counter(a.human)==dict(COP=354,SF=124,EC=31,SH=31,ERRATA=31,SIN_SER=1,DUDOSO=28)
    assert a['sub'].eq('YUXTAPOSICION').sum()==138 and a.final_ser.sum()==16
    assert a.loc[a.final_ser,'human'].eq('DUDOSO').all()
    key=pd.read_csv(V/'04_clave_privada.csv').query("split=='test_geo'")
    a=a.merge(key,on='blind',validate='1:1').merge(pd.read_csv(P/'ciega.csv',keep_default_na=False),on='id',validate='1:1')
    a['group']=a.pop('tweet').map(normalize_text).map(group_key)
    assert len(a)==a.id.nunique()==600 and a.group.nunique()==598
    assert set(a.id)==set(pd.read_csv(V/'eval_ids.csv').id)
    assert not set(a.id)&(set(pd.read_csv(V/'historical.csv').id)|set(pd.read_csv(R/'data/human_audit_labels.csv').id))
    assert abs((1/a.pi2).sum()-7944)<1e-6
    a['eligible']=a.human.isin(['COP','EC','SH','SF'])
    assert a.eligible.sum()==540
    rng=random.Random(20261219)

    blocks=list(a.groupby('group').indices.values())
    rng.shuffle(blocks)
    blocks.sort(key=lambda ix:(-len(ix),a.human.value_counts()[a.human.iloc[ix[0]]]))
    buckets=[Counter() for _ in range(5)]
    a['fold']=-1
    for ix in blocks:
        keys=Counter()
        for row in a.iloc[ix].itertuples():
            keys.update([('class',row.human),('country',row.pais),('source',row.grupo_v4),('use',row.eligible),('total',0)])
        weights={'class':300,'country':1,'source':2,'use':40,'total':10}
        def cost(i):
            return sum(weights[k[0]]*v*(2*buckets[i][k]+v) for k,v in keys.items()),rng.random()
        fold=min(range(5),key=cost)
        buckets[fold].update(keys)
        a.loc[ix,'fold']=fold
    a['template']=pd.factorize(a.pop('group'))[0]
    assert a.groupby('template').fold.nunique().max()==1
    assert a.eligible.groupby(a.fold).sum().between(107,109).all()
    print(pd.crosstab(a.fold,a.human,margins=True))
    print('eligible',a.eligible.groupby(a.fold).sum().tolist())
    W.mkdir(exist_ok=True)
    a.to_csv(W/'linked.csv',index=False)
    a[['id','human','fold','eligible']].sort_values('id').to_csv(W/'expert.csv',index=False)
    (W/'source.sha256').write_text(digest)
if __name__=='__main__':prepare()
