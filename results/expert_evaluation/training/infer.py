import json, os, sys, importlib.util
from pathlib import Path
VH=Path(os.environ['VH']); sys.path.insert(0,str(VH/'scripts'))
r=[json.loads(Path(f'predictions/NEGFINAL_-1_{s}.json').read_text()) for s in (42,1337,2024)]
best=max(r,key=lambda x:(x['val_macro_f1'],-x['seed']))
print('chosen',best['tag'],best['val_macro_f1'],flush=True)
spec=importlib.util.spec_from_file_location('clf',VH/'scripts/02_classify.py')
c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
c.LABELED=str(Path('labeled').resolve());c.OUT=str(Path('out').resolve())
sys.argv=['x','--modelo',str(Path('models',best['tag']).resolve()),'--tag','neg','--fuente','hisp']
c.main()
