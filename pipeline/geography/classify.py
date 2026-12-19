"""Full corpus with 02_classify.py. Array 0-20: C+N+P (CNP); 21-41: C+N+H (CNHUM_-1). Seed by validation macro-F1."""
import json,os,sys,importlib.util
from pathlib import Path
VH=Path(os.environ['VH']); sys.path.insert(0,str(VH/'pipeline/corpus')); i=int(os.environ['SLURM_ARRAY_TASK_ID'])
tag,stem=(('CNP','CNP'),('CNH','CNHUM_-1'))[i//21]
r=[json.loads(Path(f'pred/{stem}_{s}.json').read_text()) for s in (42,1337,2024)]
best=max(r,key=lambda x:(x['val_macro_f1'],-x['seed'])); print('chosen',best['tag'],[(x['seed'],round(x['val_macro_f1'],4)) for x in r],flush=True)
sp=importlib.util.spec_from_file_location('clf',VH/'pipeline/corpus/02_classify.py'); c=importlib.util.module_from_spec(sp); sp.loader.exec_module(c)
c.LABELED=str(Path('labeled').resolve()); c.OUT=str(Path('out').resolve())
m=Path('models',best['tag']).resolve(); assert m.is_dir()
sys.argv=['x','--modelo',str(m),'--tag',tag,'--fuente','hisp','--tarea',str(i%21)]; c.main()
