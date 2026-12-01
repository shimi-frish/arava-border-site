import numpy as np, geopandas as gpd, json, rasterio, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import LineString, Point
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
import matplotlib.patheffects as pe
from matplotlib import font_manager as fm
for x in ('Medium','Bold'): fm.fontManager.addfont('/usr/share/fonts/truetype/culmus/DavidCLM-'+x+'.otf')
plt.rcParams['font.family']=['David CLM','DejaVu Sans']
import sys; sys.path.insert(0,'/tmp/claude-0/heb'); from heb import CR
from pyproj import Transformer
_pal=Transformer.from_crs(28191,32636,always_xy=True)
def P(e,n): return _pal.transform(e*1000,(n-1000)*1000)
CRS='EPSG:32636'
def sm(xy,k=2):
    l=LineString(xy).simplify(45); a=np.array(l.coords)
    return LineString(np.vstack([a[0]]+[a[max(0,i-k):i+k+1].mean(0) for i in range(1,len(a)-1)]+[a[-1]]))
gdf=gpd.read_file('/mnt/project-files/border-alternatives/alt5_flowlines/flowlines.gpkg',layer='flow_lines').to_crs(CRS)
D=[(168.8,952.1),(171,955.5),(172.7,959.8),(174.7,962.8),(174.7,964.9),(173.7,967.3),(171,970),(168.5,971.4)]
L=LineString([P(*p) for p in D]); q=L.interpolate(.5,normalized=True)
# figure
xa,ya=P(155,936); xb,yb=P(181,976); px=20; W=int((xb-xa)/px); H=int((yb-ya)/px); TT=from_origin(xa,yb,px,px)
img=np.full((3,H,W),255,'float32')
for f in ['SL100k_NH36-L5_Gharandal_1944_ITM.tif','SL100k_NH36-L3_Ein_el_Weiba_1946_ITM.tif']:
    with rasterio.open('/mnt/project-files/south-levant-100k/georef/'+f) as s:
        a=np.zeros((s.count,H,W),'float32')
        for b in range(s.count): reproject(rasterio.band(s,b+1),a[b],dst_transform=TT,dst_crs=CRS,resampling=Resampling.bilinear)
        m=a[:3].sum(0)>0
        if s.count==4: m&=a[3]>0
        img[:,m]=a[:3,m]
img=255-(255-img)*.55
fig,ax=plt.subplots(figsize=(8.27,11.0))
ax.imshow(np.moveaxis(img,0,-1).astype('uint8'),extent=[xa,xb,ya,yb])
STY={'red':('#d00000','-'),'solid':('#0d47a1','-'),'north':('#0d47a1','-'),'dashed_S':('#00acc1','--'),'dashed_N':('#00acc1','--')}
for _,r in gdf.iterrows():
    col,ls=STY[r.line]; x,y=r.geometry.xy
    ax.plot(x,y,color=col,ls=ls,lw=2.6,path_effects=[pe.withStroke(linewidth=4.5,foreground='white')],zorder=5)
    g=r.geometry
    for f in ([.35,.75] if g.length>8000 else [.5]):
        p1=g.interpolate(f,normalized=True); p2=g.interpolate(min(1,f+.02),normalized=True)
        ax.annotate('',xy=(p2.x,p2.y),xytext=(p1.x,p1.y),arrowprops=dict(arrowstyle='-|>,head_width=.45,head_length=.9',color=col,lw=0),zorder=6)
hl=[pe.withStroke(linewidth=3,foreground='white')]
# 2026-12-01 Shimi: show the alt 5 thalweg line
A5=gpd.read_file('/mnt/user-data/uploads/Israel-Jordan-Arava/01_Borders/Border_Alternatives_2026-11/Alt05_Thalweg_SRTM/alt5_thalweg/alt5_thalweg_SRTM.gpkg',layer='alt5_thalweg_line').to_crs(CRS)
for g5 in A5.geometry:
    for ln in getattr(g5,'geoms',[g5]):
        x,y=ln.xy; ax.plot(x,y,color='#7b1fa2',lw=3.0,ls=(0,(1.2,1.0)),path_effects=[pe.withStroke(linewidth=5.2,foreground='white')],zorder=6.5,solid_capstyle='round',dash_capstyle='round')

ax.plot(q.x,q.y,'^',ms=8,mfc='yellow',mec='k',zorder=7)
ax.text(q.x+3400,q.y+900,'התפצלות פשט זרימת\nהנחל ממזרח',fontsize=10,ha='center',va='center',multialignment='center',zorder=8,path_effects=hl)
qx,qy=P(168.9,950.6); ax.text(qx,qy,'קאע א-סעידיין',fontsize=10.5,color='#7a0000',ha='left',va='center',zorder=8,path_effects=hl)
jx,jy=P(171.25,962.9); ax.text(jx,jy,"ג'בל א-רישא",fontsize=10,style='italic',ha='center',va='center',rotation=78,rotation_mode='anchor',zorder=8,path_effects=hl)
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([],[],color='#d00000',lw=2.6,label='הקו הדרומי: זורם דרומה, לכיוון מפרץ אילת'),
 Line2D([],[],color='#0d47a1',lw=2.6,label="הקו הרציף: זורם צפונה, אל ואדי אל-ג'ייב"),
 Line2D([],[],color='#00acc1',lw=2.6,ls='--',label="קו הזרימה ליד ג'בל א-רישא: מההתפצלות דרומה אל הקאע, וצפונה"),
 Line2D([],[],color='#7b1fa2',lw=3.0,ls=(0,(1.2,1.0)),label='חלופה 5: קו התלווג לפי SRTM (רצף הערוצים העמוקים)'),
 Line2D([],[],marker='>',ls='',color='.3',label='כיוון הזרימה לפי מודל הגובה SRTM')],loc='lower right',fontsize=9.5,framealpha=.95,alignment='right',markerfirst=False)
ax.set_xlim(xa,xb); ax.set_ylim(ya,yb); ax.set_xticks([]); ax.set_yticks([])
ax.set_title("קווי הזרימה בגב הערבה, כפי שחושבו מ-SRTM\nרקע: גיליון ע'רנדל 1:100,000 (1944)",fontsize=13)
plt.tight_layout(rect=(0,.02,1,1)); fig.savefig('/mnt/project-files/border-alternatives/alt5_flowlines/קווי_זרימה_גב_הערבה_עם_חלופה_5.png',dpi=170)
