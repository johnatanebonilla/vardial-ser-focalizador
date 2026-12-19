"""Form of ser (regular expression), type of focus and tense of the preceding verb (spaCy) in the SF of the stratified sample.
Reads texts locally, writes counts only. Usage: structure.py SAMPLE_WITH_TEXTS"""
from pathlib import Path
import re,sys,unicodedata,numpy as np,pandas as pd,spacy
D=Path(__file__).resolve().parents[2]/'data'; O=D.parent/'results'; rd=lambda f:pd.read_csv(D/f,keep_default_na=False).set_index('id')
k=rd('labels.csv'); t=pd.read_csv(sys.argv[1],dtype=str,keep_default_na=False).set_index('id').tweet   # sample.csv with the texts, not released
h=rd('second_audit.csv').human; a=rd('first_audit.csv').human; hu=pd.concat([h,a[~a.index.isin(h.index)]])
d=pd.DataFrame({'pais':k.country,'estrato':k.stratum,'auto':k.majority,'three':k[['gemma','mistral','qwen']].eq('SF').all(axis=1),'human':hu.reindex(k.index),'tweet':t.reindex(k.index)})[k.in_rates]
d=d[d.auto.eq('SF')|d.human.eq('SF')].copy(); low=lambda s:''.join(c for c in unicodedata.normalize('NFD',str(s).lower()) if unicodedata.category(c)!='Mn')
PRES={'es','son','soy','eres','somos','sos'}; PAST={'fue','era','fueron','eran','fui','eras','fuimos'}; OTH={'sera','seria','serian','sea','sean','fuera','fuese','seran'}
nlp=spacy.load('es_dep_news_trf') if spacy.util.is_package('es_dep_news_trf') else spacy.load('es_core_news_md'); o=[]
for doc in nlp.pipe(d.tweet.astype(str),batch_size=32):
    q=[w.i for w in doc if low(w.text) in PRES|PAST|OTH]; r=dict(n_ser=len(q),ser=None,verb_t=None,focus=None)
    if len(q)==1:
        i=q[0]; r['ser']=low(doc[i].text); p=[w for w in doc[max(0,i-5):i] if w.pos_ in('VERB','AUX') and 'Fin' in w.morph.get('VerbForm')]
        if p:
            m=p[-1].morph; te=(m.get('Tense') or [''])[0]; r['verb_t']={'Past':'past','Imp':'past','Pres':'pres'}.get(te,'other') if (m.get('Mood') or [''])[0]=='Ind' else 'other'
        n=[w for w in doc[i+1:i+5] if not w.is_punct and w.pos_ not in('INTJ','SPACE') and low(w.text) not in('pero','como','puro','pura','solo')]
        if n:
            w=n[0]; r['focus']='infinitive' if 'Inf' in w.morph.get('VerbForm') else 'gerund' if 'Ger' in w.morph.get('VerbForm') else {'ADP':'prepositional phrase','ADV':'adverb','ADJ':'adjective or participle','DET':'noun phrase','NOUN':'noun phrase','PROPN':'noun phrase','NUM':'noun phrase','PRON':'pronoun','SCONJ':'clause'}.get(w.pos_,'adjective or participle' if 'Part' in w.morph.get('VerbForm') else 'other')
    o.append(r)
d=pd.concat([d.drop(columns='tweet'),pd.DataFrame(o,index=d.index)],axis=1); d['area']=np.where(d.pais.isin(['venezuela','panama']),'VE+PA',np.where(d.pais.isin(['ecuador','usa','republica_dominicana']),'DR+EC+US','other'))
out=[]
for nm,x in (('majority',d[d.auto.eq('SF')]),('three',d[d.auto.eq('SF')&d.three]),('human',d[d.human.eq('SF')])):
    y=x[x.n_ser.eq(1)]; print('==',nm,len(x),'single form',len(y)); print((100*y.ser.value_counts(normalize=True)).round(1).head(8).to_dict())
    print((100*pd.crosstab(y.area,y.focus,normalize='index')).round(0).to_string()); print(y.groupby('area').size().to_dict())
    z=y[y.verb_t.eq('past')]; z=z.assign(pres=z.ser.isin(PRES)).groupby('area').pres.agg(['sum','size']); print('es/son after a past tense',z.to_dict('index'))
    for c in ('ser','focus'): out.append(y.groupby(['area',c]).size().rename('n').reset_index().rename(columns={c:'value'}).assign(set=nm,what=c))
    out.append(y.assign(value=y.verb_t.fillna('none')+'>'+np.where(y.ser.isin(PRES),'pres',np.where(y.ser.isin(PAST),'past','other'))).groupby(['area','value']).size().rename('n').reset_index().assign(set=nm,what='tense'))
pd.concat(out).to_csv(O/'structure.csv',index=False)
