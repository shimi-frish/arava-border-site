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
import trace as TR
from trace import P
T=TR.T; CRS='EPSG:32636'
def tr(x,y): pth=TR.trace(x,y); return np.array([T*(c+.5,r+.5) for r,c in pth])
def sm(xy,k=2):
    l=LineString(xy).simplify(45); a=np.array(l.coords)
    return LineString(np.vstack([a[0]]+[a[max(0,i-k):i+k+1].mean(0) for i in range(1,len(a)-1)]+[a[-1]]))
old=gpd.read_file('alt5b.gpkg',layer='alt5b_parts').to_crs(CRS)
S=old.geometry.iloc[0]
meta=json.load(open('alt5b_meta.json')); sx,sy=meta['divide_start_utm']
J=json.load(open('alt5ab_meta.json'))['junction_utm']
# red: south-draining path from the Qa' (last part of S, from where it leaves alt5)
A5=gpd.read_file('/mnt/project-files/valley-final/Arava_valley_final_2026-11-17.gpkg',layer='thalweg_line').to_crs(CRS).geometry.iloc[0]
rx=tr(*P(166,950)); yS=P(160,936.5)[1]; jr=next(i for i in range(len(rx)) if rx[i,1]<yS)
red=sm(rx[:jr+1]); json.dump({'red_join_alt5_km':A5.project(Point(rx[jr]))/1000},open('red_meta.json','w'))
# solid: from its SW end northwards to the junction and on
s0=P(160.2,955.5); xy=tr(*s0); jn=np.argmin(np.hypot(xy[:,0]-J[0],xy[:,1]-J[1]))
k=np.argmax(xy[:,1]>3.372e6); solid=sm(xy[:jn+1]); north=sm(xy[jn:k])
# dashed: divide near Jebel er-Risha; the south part flows to the Qa', the north part flows north
D=[(168.8,952.1),(171,955.5),(172.7,959.8),(174.7,962.8),(174.7,964.9),(173.7,967.3),(171,970),(168.5,971.4)]
L=LineString([P(*p) for p in D]); q=L.interpolate(.5,normalized=True); q2=L.interpolate(.55,normalized=True)
ds=tr(q.x,q.y); ds=ds[:np.argmin(np.hypot(ds[:,0]-sx,ds[:,1]-sy)+np.where(ds[:,1]<sy-4000,1e9,0))+1]
dn=tr(q2.x,q2.y); jn2=np.argmin(np.hypot(dn[:,0]-J[0],dn[:,1]-J[1])); dn=dn[:jn2+1]
dS=sm(ds); dN=sm(dn)
print('red km',round(red.length/1000,1),'solid km',round(solid.length/1000,1),'dashed S km',round(dS.length/1000,1),'dashed N km',round(dN.length/1000,1))
print('dashed S end',np.round(ds[-1]),'dist to Qa centre',round(np.hypot(*(ds[-1]-P(165,953)))),'solid start to divide pt',round(np.hypot(s0[0]-sx,s0[1]-sy)))
gdf=gpd.GeoDataFrame({'line':['red','solid','north','dashed_S','dashed_N'],
  'name':['קו הזרימה הדרומי: מקאע א-סעידיין לכיוון מפרץ אילת','הקו הרציף: זורם צפונה אל ואדי אל-ג\'ייב','ההמשך צפונה בוואדי אל-ג\'ייב',"קו הזרימה ליד ג'בל א-רישא, חלק דרומי: זורם דרומה אל קאע א-סעידיין","קו הזרימה ליד ג'בל א-רישא, חלק צפוני: זורם צפונה"]},
  geometry=[red,solid,north,dS,dN],crs=CRS)
gdf.to_crs(2039).to_file('flowlines.gpkg',layer='flow_lines',driver='GPKG')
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

ax.plot(q.x,q.y,'^',ms=8,mfc='yellow',mec='k',zorder=7); ax.text(q.x+700,q.y,'התפצלות פשט זרימת\nהנחל ממזרח',fontsize=10,ha='left',va='center',zorder=8,path_effects=hl)
cx,cy=P(165,953); qx,qy=P(167.4,950.9); ax.text(qx+300,qy+300,'קאע א-סעידיין',fontsize=10.5,color='#7a0000',ha='left',zorder=8,path_effects=hl)
jx,jy=P(172.8,966.3); ax.text(jx+600,jy,"ג'בל א-רישא",fontsize=10,style='italic',ha='left',zorder=8,path_effects=hl)
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([],[],color='#d00000',lw=2.6,label='הקו הדרומי: זורם דרומה, לכיוון מפרץ אילת'),
 Line2D([],[],color='#0d47a1',lw=2.6,label="הקו הרציף: זורם צפונה, אל ואדי אל-ג'ייב"),
 Line2D([],[],color='#00acc1',lw=2.6,ls='--',label="קו הזרימה ליד ג'בל א-רישא: מההתפצלות דרומה אל הקאע, וצפונה"),
 Line2D([],[],marker='>',ls='',color='.3',label='כיוון הזרימה לפי מודל הגובה SRTM')],loc='lower right',fontsize=9.5,framealpha=.95,alignment='right',markerfirst=False)
ax.set_xlim(xa,xb); ax.set_ylim(ya,yb); ax.set_xticks([]); ax.set_yticks([])
ax.set_title("קווי הזרימה בגב הערבה, כפי שחושבו מ-SRTM\nרקע: גיליון ע'רנדל 1:100,000 (1944)",fontsize=13)
fig.text(.5,.012,CR,ha='center',fontsize=7.5,color='.35')
plt.tight_layout(rect=(0,.02,1,1)); fig.savefig('קווי_זרימה_גב_הערבה.png',dpi=170)
# ---- the two versions as continuous lines (south: alt5 + red; connectors marked)
from shapely.ops import substring
rj=red.coords[-1]; s5=A5.project(Point(rj)); south=substring(A5,0,s5)
qa=np.array(red.coords[0])
mid=0.5
def build(parts):
    pts=[]
    for g in parts:
        c=list(g.coords) if hasattr(g,'coords') else g
        pts+= c if not pts else c[1:] if np.hypot(c[0][0]-pts[-1][0],c[0][1]-pts[-1][1])<1 else c
    return LineString(pts)
# north rejoin with alt5 on Sedom flats
xyN=tr(*J); bi=max(i for i in range(len(xyN)) if 3.40e6<=xyN[i,1]<=3.425e6 and Point(xyN[i]).distance(A5)<60)
NN=sm(xyN[:bi+1]); sN=A5.project(Point(xyN[bi])); N5=substring(A5,sN,A5.length)
redr=LineString(list(red.coords)[::-1])            # south->north order
conn_solid=LineString([qa,solid.coords[0]])
vS=build([south,redr,conn_solid,solid,LineString([solid.coords[-1],J]),NN,N5])
dSr=dS  # flows into Qa': reverse to go from Qa' upstream
dS_up=LineString(list(dS.coords)[::-1]); conn_d1=LineString([qa,dS_up.coords[0]]); conn_d2=LineString([dS_up.coords[-1],dN.coords[0]])
vD=build([south,redr,conn_d1,dS_up,conn_d2,dN,LineString([dN.coords[-1],J]),NN,N5])
print('version solid km',round(vS.length/1000,1),'connector',round(conn_solid.length),'m; version dashed km',round(vD.length/1000,1),'connectors',round(conn_d1.length),round(conn_d2.length))
gpd.GeoDataFrame({'name':['גרסה א','גרסה ב']},geometry=[vS,vD],crs=CRS).to_crs(2039).to_file('flowlines.gpkg',layer='alt5_versions',driver='GPKG')
gpd.GeoDataFrame({'name':['חיבור ישר: מהקאע לתחילת הקו הרציף','חיבור ישר: מהקאע לקו המקווקו','חיבור ישר: על פרשת המים בקו המקווקו']},geometry=[conn_solid,conn_d1,conn_d2],crs=CRS).to_crs(2039).to_file('flowlines.gpkg',layer='connectors',driver='GPKG')
