from pathlib import Path
import pandas as pd,numpy as np,os,importlib.util,sys
root=Path(os.environ['VH'])
spec=importlib.util.spec_from_file_location('aggregate',root/'scripts/07_agregar.py')
ag=importlib.util.module_from_spec(spec);spec.loader.exec_module(ag)
ag.GEO=str(root/'data/geo/ciudad_adm1.csv')
tag=sys.argv[1]
src={'full':root/'data/labeled/hisp/hisp','neg':Path('labeled/neg/hisp')}[tag]
groups=[]
for path in sorted(src.glob('*.parquet')):
    d,_=ag.resumir(str(path),'hisp'); print(path.stem,len(d),flush=True); groups.append(d)
assert len(groups)==21
h=pd.concat(groups,ignore_index=True); del groups
for replies in (False,True):
    a=ag.esquema_a(h,replies,np.random.default_rng(42))
    a.groupby(['pais','n_A','sf_A','sh_A','ec_A']).size().rename('freq').to_csv(f'{tag}_cells{int(replies)}.csv')
    for k,n in [(['pais'],'country'),(['pais','city'],'city')]:
        ag.agregar(a,k,np.random.default_rng(42)).to_csv(f'{tag}_{n}{int(replies)}.csv',index=False)
    print(replies,a[['n_A','sf_A','sh_A','ec_A']].sum().to_dict(),flush=True)
