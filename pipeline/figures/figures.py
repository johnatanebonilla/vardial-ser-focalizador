"""Map, relative rates and atlases. Needs geopandas and the Natural Earth 1:10m country and first-level boundaries (see geo.py).
Set NE_DIR to the folder with the boundaries."""
import importlib,os,sys
from pathlib import Path
import numpy as np,pandas as pd
H=Path(__file__).resolve().parent; REL=H.parents[1]
sys.dont_write_bytecode=True; sys.path.insert(0,str(H))
M=importlib.import_module('08c_mapa_circulos'); F,B=M.F,M.B
import geopandas as gpd, matplotlib.pyplot as plt, matplotlib as mpl
from shapely.geometry import box
F.FIG=str(REL/'results/figures'); F.guardar.__defaults__=(F.FIG,True)   # default argument is bound at import
mpl.rcParams['pdf.fonttype']=42
def body_map():
    """(a) overview, (b) core area with border pairs, (c) Greater Antilles."""
    t,w,paises,estudio=B.datos(); adm1=w[['admin','name','geometry']]; esc=M.escala_mapas(); c=M.ciudades('hisp')
    W=F.ANCHO_PAG; tit=.16; wa=2.32; xb=2.5; wb=2.72
    ll=(-126,6,-56.5,50.5); x0,y0,x1,y1=gpd.GeoSeries([B.rect_lonlat(*ll)],crs=4326).to_crs(B.ROBIN).total_bounds
    ha=wa*(y1-y0)/(x1-x0); hb=wb*M.proporcion(B.EXT['e']); hc=wb*M.proporcion(B.EXT['d'])
    Ht=max(ha+tit,hb+hc+2*tit+.1)+.02; fig=plt.figure(figsize=(W,Ht)); top=Ht-tit
    a=M.ejes(fig,0,top-ha,wa,ha); b=M.ejes(fig,xb,top-hb,wb,hb); d=M.ejes(fig,xb,top-hb-tit-.08-hc,wb,hc)
    pr=M.recortar(paises,box(ll[0]-25,ll[2]-5,ll[1]+25,ll[3]+5)).to_crs(B.ROBIN)
    pr.plot(ax=a,color=M.TIERRA_FUERA,edgecolor='white',lw=.2); s=pr[pr.ADMIN.isin(estudio)]
    s.plot(ax=a,color=M.TIERRA_ESTUDIO,edgecolor='none'); s.boundary.plot(ax=a,color=F.FRONTERA,lw=.3)
    p=gpd.GeoSeries(gpd.points_from_xy(c.lon,c.lat),crs=4326).to_crs(B.ROBIN); M.simbolos(a,c,esc,p.x.values,p.y.values,ms=1.9)
    a.set_axis_off(); a.set_title('(a) Cities of the corpus',fontsize=M.FS,color=F.TINTA,loc='left',pad=2.5,y=1.0)
    for k in 'edbc':
        lo0,lo1,la0,la1=B.EXT[k]; gpd.GeoSeries([B.rect_lonlat(lo0,lo1,la0,la1)],crs=4326).to_crs(B.ROBIN).boundary.plot(ax=a,color=B.LINEA,lw=.6,zorder=10)
        q={n:B.proyectar_punto(x,y) for n,(x,y) in {'ne':(lo1,la1),'so':(lo0,la0)}.items()}
        west=k in 'bc'; z=q['so'] if west else q['ne']
        a.text(z.x+(-2.5e5 if west else 2.5e5),z.y+(2.5e5 if west else -2.5e5),{'e':'b','d':'c','b':'d','c':'e'}[k],fontsize=M.FS,fontweight='bold',color=B.LINEA,ha='right' if west else 'left',va='center',zorder=11)
    a.set_xlim(x0,x1); a.set_ylim(y0,y1); a.set_aspect('auto')
    M.panel(b,B.EXT['e'],c,paises,adm1,estudio,esc,lw=.55,titulo='(b) Northern South America and Panama'); M.rotular_nucleo(b,c)
    M.panel(d,B.EXT['d'],c,paises,adm1,estudio,esc,lw=.55,titulo='(c) Greater Antilles')
    ws=1.14; hs=ws*M.proporcion(B.EXT['b']); wk=1.08; hk=wk*M.proporcion(B.EXT['c'])
    M.panel(M.ejes(fig,.01,.01,ws,hs),B.EXT['b'],c,paises,adm1,estudio,esc,lw=.45,titulo='(d) Spain')
    M.panel(M.ejes(fig,ws+.12,.01+hs-hk,wk,hk),B.EXT['c'],c,paises,adm1,estudio,esc,lw=.5,titulo='(e) Canary Islands')
    M.leyenda_v(fig,xb+wb+.1,top,W-xb-wb-.1); F.guardar(fig,'fig_map',ajustar=False)
def relative():
    """Rates of SF, SH and EC divided by the mean of each construction across 20 countries (Cuba left out)."""
    t=pd.read_csv(REL/'results/CNH/constructions_country.csv'); t=t[t.country!='Cuba'].sort_values('sf').reset_index(drop=True)
    y=np.arange(len(t)); fig,ax=plt.subplots(figsize=(F.ANCHO_COL,2.75)); ax.axvline(1,color=F.GRIS,lw=.7,zorder=1); ax.grid(axis='x',color=F.REJILLA,lw=.5); ax.set_axisbelow(True)
    for k,col,mk,z in (('sh',F.NARANJA,'s',3),('ec',F.AQUA,'^',3),('sf',F.AZUL,'o',4)):
        m=t[k].mean(); v=t[k]/m
        ax.hlines(y,t[k+'_lo']/m,t[k+'_hi']/m,color=col,lw=.8,zorder=2)
        ax.plot(v,y,mk,ms=3.6,color=col,mec='white',mew=.5,zorder=z,label=f'{k.upper()} (CV {v.std(ddof=1):.2f})')
        print(k,round(v.std(ddof=1),3),round(v.max()/v.min(),2))
    ax.set_yticks(y,t.country.replace({'USA':'United States','Republica Dominicana':'Dominican Rep.'}),fontsize=6); ax.tick_params(axis='y',length=0); ax.tick_params(axis='x',labelsize=6)
    ax.set_ylim(-.7,len(t)-.3); ax.set_xlabel('Rate relative to the mean of the construction',fontsize=6.5)
    h,l=ax.get_legend_handles_labels(); o=[2,0,1]; ax.legend([h[i] for i in o],[l[i] for i in o],loc='lower right',fontsize=6.3,handletextpad=.2)
    fig.subplots_adjust(left=.27,right=.985,top=.99,bottom=.125); F.guardar(fig,'fig_constructions',ajustar=False)
import matplotlib.text as T
_g=F.guardar
def save(fig,name,*a,**k):   # labels of the paper, FS and PC
    for x in fig.findobj(T.Text): x.set_text(x.get_text().replace('SF','FS').replace('SH','PC'))
    return _g(fig,name,*a,**k)
F.guardar=save
if __name__=='__main__':
    for tag in ('CNH','CNP'):
        F.TAB=str(REL/'results'/tag/'tables')
        if tag=='CNH': relative(); body_map()
        M.atlas(nombre='atlas_'+tag)
