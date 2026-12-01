exec(open('load.py').read())
import pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D; from matplotlib.patches import Patch
from shapely.geometry import Point, box
df=pd.read_csv('alts_x_per_250m.csv')
STY={1:('#8c564b','-',1.4,'1  Mandate line (1942 map)'),2:('#1b7a3a','-',1.5,'2  Valley centre, foreign sources (Jordanian + intl.)'),3:('#1f5fbf','-',1.2,'3  Valley centre, SRTM'),
4:('#d95f02','-',1.5,'4  Thalweg, historical maps'),5:('#56b4e9','--',1.2,'5  Thalweg, SRTM'),6:('#dc2626','-',2.0,'6  1994 peace treaty border'),
7:('#7b2cbf','-',1.3,'7  Sharon line (de facto, 1980s-early 1990s)'),8:('#111111',':',1.6,'8  Green line (1949 armistice)')}
Hv=gpd.read_file(P+'Border_alternatives_2_4_historical.gpkg',layer='historical_valley_polygon').to_crs(2039)
Vv=gpd.read_file(V,layer='valley_polygon_auto_rule').to_crs(2039)
pl=[('Eilat',34.951,29.557,-1),('Aqaba',35.006,29.53,1),('Yotvata',35.06,29.89,-1),('Gharandal',35.18,30.03,1),('Yahel',35.13,30.06,-1),('Paran',35.15,30.35,-1),('Ein Yahav',35.23,30.65,-1),('Wadi Fidan',35.37,30.65,1),('Hatzeva',35.25,30.78,-1),('Dead Sea',35.42,31.08,1)]
PP=gpd.GeoSeries([Point(x,y) for _,x,y,_ in pl],crs=4326).to_crs(2039)
def draw(a,clip=None,lw=1):
    Hv.plot(ax=a,color='#efe6c8',lw=0); Vv.boundary.plot(ax=a,color='#9e9e9e',lw=.6,ls=':')
    for k in [2,3,4,5,1,8,7,6]:
        c,ls,w,l=STY[k]; g=ALTS[k][1]
        g.plot(ax=a,color=c,ls=ls,lw=w*lw,zorder=3+(k==6))
# fig 1 overview + 2 zooms
fig=plt.figure(figsize=(10.5,11))
a=fig.add_axes([0.01,0.03,0.45,0.94]); draw(a)
for (n,_,_,s),p in zip(pl,PP):
    a.plot(p.x,p.y,'ko',ms=2.5,zorder=6); a.annotate(n,(p.x,p.y),xytext=(5*s,1),textcoords='offset points',ha='left' if s>0 else 'right',fontsize=7.5,bbox=dict(fc='white',ec='none',alpha=.8,pad=.4),zorder=7)
Z=[(218000,240000,490000,522000,'B'),(205000,225000,425000,455000,'C')]
for x0,x1,y0,y1,t in Z:
    a.add_patch(plt.Rectangle((x0,y0),x1-x0,y1-y0,fill=False,ec='k',lw=.8,zorder=8)); a.text(x1+700,y1-1500,t,fontsize=10,weight='bold')
a.set_xlim(186000,252000); a.set_ylim(380000,560000); a.set_aspect('equal'); a.set_xticks([]); a.set_yticks([]); a.set_xlabel(''); a.set_ylabel(''); a.set_title('A  All eight alternatives, Dead Sea - Eilat',fontsize=10)
a.legend(handles=[Line2D([],[],color=c,ls=ls,lw=w,label=l) for c,ls,w,l in STY.values()]+[Patch(color='#efe6c8',label='Valley per foreign sources'),Line2D([],[],color='#9e9e9e',ls=':',label='Final valley (SRTM)')],loc='lower right',fontsize=6.6,framealpha=.92)
for (x0,x1,y0,y1,t),pos in zip(Z,[[0.49,0.525,0.50,0.43],[0.49,0.03,0.50,0.43]]):
    c=fig.add_axes(pos); draw(c,lw=1.3)
    for (n,_,_,s),p in zip(pl,PP):
        if x0<p.x<x1 and y0<p.y<y1: c.plot(p.x,p.y,'ko',ms=3,zorder=6); c.annotate(n,(p.x,p.y),xytext=(5*s,1),textcoords='offset points',ha='left' if s>0 else 'right',fontsize=8,bbox=dict(fc='white',ec='none',alpha=.8,pad=.4),zorder=7)
    c.set_xlim(x0,x1); c.set_ylim(y0,y1); c.set_aspect('equal'); c.set_xticks([]); c.set_yticks([]); c.set_xlabel(''); c.set_ylabel('')
    c.add_artist(plt.Line2D([x0+1000,x0+6000],[y0+1200,y0+1200],color='k',lw=2)); c.text(x0+3500,y0+1700,'5 km',ha='center',fontsize=7)
    c.set_title(t+'  '+('Ein Yahav - Hatzeva - Wadi Fidan' if t=='B' else 'Yahel - Gharandal - Paran (south)'),fontsize=9)
fig.text(.5,.008,'PhD research of Shimon Frish, Technion (supervisors Prof. Maxim Shoshany, Prof. Aviad Shapira). All rights reserved.',ha='center',fontsize=7,color='0.4')
plt.savefig('fig1_alternatives_map.png',dpi=150)
# fig 2 offsets
fig,ax=plt.subplots(1,2,figsize=(11,8),sharey=True)
y=df.N/1000
for a,ks,t in [(ax[0],[2,3,4,5],'Geographic alternatives (valley centre / thalweg)'),(ax[1],[1,7,8],'Historical-political alternatives')]:
    a.axvspan(-.5,.5,color='0.92'); a.axvline(0,color=STY[6][0],lw=1.5)
    for k in ks:
        c,ls,w,l=STY[k]; a.plot((df[str(k)]-df['6'])/1000,y,color=c,ls=ls if k!=8 else '-',lw=1,label=l)
    a.set_title(t,fontsize=10); a.set_xlabel('Distance from 1994 border (km); + = east of it (more land for Israel)'); a.grid(alpha=.3); a.legend(fontsize=8,loc='lower right',framealpha=.95)
ax[0].set_xlim(-6,10); ax[1].set_xlim(-3,7); ax[0].set_ylabel('ITM northing (km): Eilat (bottom) to Dead Sea (top)'); ax[0].set_ylim(385,540)
for n,yy in [('Eilat',387),('Yotvata',422.4),('Yahel',441.2),('Paran',473.4),('Ein Yahav',506.6),('Hatzeva',521)]:
    ax[1].axhline(yy,color='0.6',lw=.5,ls='--'); ax[0].axhline(yy,color='0.6',lw=.5,ls='--'); ax[0].text(-5.9,yy+.6,n,fontsize=7.5,color='0.3'); ax[1].text(6.9,yy+.6,n,ha='right',va='bottom',fontsize=7.5,color='0.3')
fig.text(.5,.005,'PhD research of Shimon Frish, Technion (supervisors Prof. Maxim Shoshany, Prof. Aviad Shapira). All rights reserved.',ha='center',fontsize=7,color='0.4')
plt.tight_layout(rect=(0,.015,1,1)); plt.savefig('fig2_offsets_vs_1994.png',dpi=150)
