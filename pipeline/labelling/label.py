"""Label with one open model. Usage: label.py MODEL SHARD NSHARDS. Same guideline for the three models, blocks of ten, temperature 0. sample.csv (id, tweet) is not released."""
import sys,json,os,re,random
from pathlib import Path
from collections import Counter
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'corpus'))
from textos import normalize_text
TYPES='EC SH SF COP SIN_SER ERRATA OTRA_LENGUA DUDOSO'.split()
def mask(t):
    t=normalize_text(t)
    t=re.sub(r'[\w.+-]+@[\w.-]+','[correo]',t); t=re.sub(r'\b\d{8,}\b','[número]',t)
    return re.sub(r'^([=+@-])','\u200b\\1',t)
def block(rows,i):
    return dict(bloque=i,ids=[r[0] for r in rows],user=json.dumps([dict(id=a,texto=b) for a,b in rows],ensure_ascii=False))
def full():
    a=pd.read_csv('sample.csv',dtype=str,keep_default_na=False)
    assert len(a)==a.id.nunique()==17268
    rows=list(zip(a.id,a.tweet.map(mask))); random.Random(20261219).shuffle(rows)
    return [block(rows[i:i+10],i//10) for i in range(0,len(rows),10)]
def valid(x,p2):
    if x.get('etiqueta') not in TYPES:return False
    if not p2:return True
    return x.get('subtipo') in (['YUXTAPOSICION','SUJETO_CON_VERBO','OTRA_COP'] if x['etiqueta']=='COP' else ['NA']) and isinstance(x.get('prueba'),str) and (x['etiqueta']!='SF' or bool(x['prueba'].strip()))
def parse(text,ids,p2):
    """Return the valid items of the first array that answers exactly the ids asked."""
    raw=re.sub(r'<think>.*?</think>|\[THINK\].*?\[/THINK\]|<\|channel>thought.*?<channel\|>','',text,flags=re.S)
    for pos,c in enumerate(raw):
        if c!='[':continue
        try:
            a=json.JSONDecoder().raw_decode(raw[pos:])[0]
            if Counter(x['id'] for x in a)==Counter(ids):return {x['id']:x for x in a if valid(x,p2)}
        except (KeyError,TypeError,ValueError,AttributeError):continue
    return {}
REM=['','Revisa todos los campos. Si eliges SF, prueba debe contener el fragmento sin ser y la función de X.','Recuerda completar prueba antes de indicar la etiqueta. No dejes prueba vacía para SF.']
def run(name,blocks,sis,p2,call,tag):
    dst=Path('votes')/f'{name}_{tag}.csv'
    if dst.exists():print('exists',dst,flush=True);return
    log=(Path('raw')/f'{name}_{tag}.jsonl'); good={}
    if log.exists():
        for l in log.read_text(encoding='utf8').splitlines():
            z=json.loads(l); good.update(parse(z['text'],z['ids'],p2))
    with log.open('a',encoding='utf8') as fh:
        def go(todo,retry):
            for s in range(0,len(todo),256):
                part=todo[s:s+256]
                for b,t in zip(part,call(sis,[b['user']+('\n'+REM[retry] if retry else '') for b in part]),strict=True):
                    fh.write(json.dumps(dict(ids=b['ids'],retry=retry,text=t),ensure_ascii=False)+'\n'); good.update(parse(t,b['ids'],p2))
                fh.flush(); print(name,tag,'retry',retry,s+len(part),'/',len(todo),'good',len(good),flush=True)
        go([b for b in blocks if not set(b['ids'])<=set(good)],0)
        for retry in (1,2):
            single=[dict(ids=[z['id']],user=json.dumps([z],ensure_ascii=False)) for b in blocks for z in json.loads(b['user']) if z['id'] not in good]
            go(single,retry)
    ids=[i for b in blocks for i in b['ids']]
    pd.DataFrame([dict(id=i,etiqueta=good.get(i,{}).get('etiqueta','ERROR'),subtipo=good.get(i,{}).get('subtipo',''),prueba=good.get(i,{}).get('prueba','')) for i in ids]).to_csv(dst,index=False)
    print('DONE',dst,len(ids),'errors',sum(i not in good for i in ids),flush=True)
if __name__=='__main__':
    blocks=full(); prompt=Path('../../data/guideline_es.txt').read_text(encoding='utf8')
    m,shard,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
    Path('votes').mkdir(exist_ok=True);Path('raw').mkdir(exist_ok=True)
    from vllm import LLM,SamplingParams
    model,tp,kw={'gemma':('gemma-4-31B-it',1,dict(enable_thinking=False)),'qwen':('Qwen3.8-27B',1,dict(enable_thinking=False)),'mistral':('Mistral-Medium-3.5-128B',2,dict(reasoning_effort='none'))}[m]
    tp=int(os.environ.get('TP',tp))
    llm=LLM(model=str(Path(os.environ['VH'])/'models/hf'/model),max_model_len=12288 if m=='gemma' and tp==1 else 16384,max_num_seqs=64,gpu_memory_utilization=.92,tensor_parallel_size=tp,enable_prefix_caching=True)
    def call(sis,users):
        conv=[[dict(role='system',content=sis),dict(role='user',content=u)] for u in users]
        return [o.outputs[0].text for o in llm.chat(conv,SamplingParams(temperature=0,top_p=1,max_tokens=4096,seed=42),chat_template_kwargs=kw)]
    run(m,blocks[shard::n],prompt,True,call,f'{shard}of{n}')
