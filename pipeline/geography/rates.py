"""Cleaning, deduplication and cap of 07_agregar.py. rates.py CNH|CNP  -> rates/{tag}_{country,adm1,city}{0,1}.csv and cells."""
from pathlib import Path
import os,sys,importlib.util,numpy as np,pandas as pd,pyarrow.parquet as pq
root=Path(os.environ['VH']); sp=importlib.util.spec_from_file_location('aggregate',root/'pipeline/geography/07_agregar.py'); ag=importlib.util.module_from_spec(sp); sp.loader.exec_module(ag)
ag.GEO=str(root/'data/geo/ciudad_adm1.csv'); tag=sys.argv[1]
src=Path('labeled')/tag/'hisp'; out=Path('rates'); out.mkdir(exist_ok=True)
H=[];name={};ex=[]
for p in sorted(src.glob('*.parquet')):
    d,r=ag.resumir(str(p),'hisp'); H.append(d); ex.append(r); name[p.stem]=pq.read_table(p,columns=['country']).slice(0,1).column(0)[0].as_py(); print(p.stem,len(d),flush=True)
assert len(H)==21
h=pd.concat(H,ignore_index=True); del H
geo=pd.read_csv(ag.GEO).query("fuente=='hisp'")[['country','city','adm1']]; h['country']=h.pais.map(name); n=len(h); h=h.merge(geo,on=['country','city'],how='left',validate='m:1'); assert len(h)==n
pd.DataFrame(ex).to_csv(out/f'{tag}_summary.csv',index=False)
for rep in (0,1):
    a=ag.esquema_a(h,bool(rep),np.random.default_rng(42))
    a.groupby(['pais','n_A','sf_A','sh_A','ec_A']).size().rename('freq').to_csv(out/f'{tag}_cells{rep}.csv')
    for k,s in ((['pais','country'],'country'),(['pais','country','adm1'],'adm1'),(['pais','country','adm1','city'],'city')):
        if rep and s!='country': continue
        ag.agregar(a.dropna(subset=['adm1']) if s=='adm1' else a,k,np.random.default_rng(42)).assign(fuente='hisp').to_csv(out/f'{tag}_{s}{rep}.csv',index=False)
    print(rep,a[['n_A','sf_A','sh_A','ec_A']].sum().to_dict(),flush=True)
