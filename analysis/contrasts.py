"""Ratios between places. SF: speaker bootstrap interval of each city; SH and EC: binomial. Combined on the log scale."""
import os,sys,numpy as np,pandas as pd
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1]/'results'/sys.argv[1])
c=pd.read_csv('constructions_cities.csv').set_index(['country','city'])
b=pd.read_csv('city_boot.csv').set_index(['country','city'])
P=[('Colombia','Cucuta','Venezuela','San Cristobal'),('Colombia','Riohacha','Venezuela','Maracaibo'),('Colombia','Barranquilla','Venezuela','Maracaibo'),('Colombia','Pasto','Ecuador','Quito'),('Ecuador','Quito','Ecuador','Loja'),('Colombia','Quibdo','Ecuador','Esmeraldas'),('Panama','David','Costa Rica','San Jose'),('USA','Miami','USA','Los Angeles'),('USA','New York','USA','Los Angeles'),('USA','Miami','USA','San Antonio'),('USA','Orlando','USA','San Diego')]
R=6371; h=lambda a,d:2*R*np.arcsin(np.sqrt(np.sin(np.radians(d.lat-a.lat)/2)**2+np.cos(np.radians(a.lat))*np.cos(np.radians(d.lat))*np.sin(np.radians(d.lon-a.lon)/2)**2))
o=[]
for x,y,u,v in P:
    r=dict(A=y,B=v,km=h(b.loc[(x,y)],b.loc[(u,v)]))
    for k in ['SF','SH','EC']:
        p,q=c.loc[(x,y),k],c.loc[(u,v),k]
        if k=='SF': s=[(np.log(b.loc[z,'boot_hi'])-np.log(max(b.loc[z,'boot_lo'],1e-3)))/3.92 for z in [(x,y),(u,v)]]
        else: s=[1/np.sqrt(c.loc[z,k]*c.loc[z,'tweets_A']/1000) for z in [(x,y),(u,v)]]
        e=1.96*np.hypot(*s); r.update({k+'_A':p,k+'_B':q,k+'_ratio':p/q,k+'_lo':p/q*np.exp(-e),k+'_hi':p/q*np.exp(e)})
    o.append(r)
o=pd.DataFrame(o); o.to_csv('contrasts.csv',index=False,float_format='%.4f'); print(o.round(2).to_string(index=False))
