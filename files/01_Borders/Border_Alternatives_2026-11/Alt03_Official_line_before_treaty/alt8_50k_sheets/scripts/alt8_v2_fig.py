# v3: completed alt 8 (v2) drawn over trail-sheet background. v2 (trail sheets as background, new series frames on top). Based on: the 7 uploaded Israeli 1:50,000 sheets (georeferenced) as background, frames of the earlier trail-marking
# sheets 19/20, and alt 8 coloured by coverage status after adding the new sheets. Two panels (south / north).
import sqlite3, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.patheffects as pe
from matplotlib import font_manager as fm
from matplotlib.patches import Rectangle, Patch, Polygon
from matplotlib.lines import Line2D
import shapely.wkb as w
from shapely.geometry import box, MultiPoint
from shapely.ops import unary_union
import rasterio
from rasterio.enums import Resampling
from rasterio.warp import reproject
from rasterio.transform import from_origin
from pyproj import Transformer

for f in ['DavidCLM-Medium.otf','DavidCLM-Bold.otf']: fm.fontManager.addfont('/usr/share/fonts/truetype/culmus/'+f)
plt.rcParams['font.family']='David CLM'
P='/mnt/project-files/border-alternatives/'; G='/mnt/project-files/israeli-50k-sheets/georef/'; OUT='/mnt/project-files/israeli-50k-sheets/'
H=[pe.withStroke(linewidth=3,foreground='white')]

c=sqlite3.connect(P+'Border_alternative_7_Sharon_line.gpkg')
segs=[]
for g,src in c.execute('select geom,source from alt7_sharon_line_by_source order by fid'):
    env=(g[3]>>1)&7; segs.append((src,w.loads(bytes(g[8+[0,32,48,48,64][env]:]))))
PRE={'trail_sheet14_1993','trail_sheet17_1991','yahel_before_treaty','yotvata_before_treaty'}

SHEETS=[('אילת','26-I,II','1992','Eilat_26-I-II_1992',130,151.3,877,900,'new'),
        ('באר אורה','25-IV','1987','Beer_Ora_25-IV_1987',140,160,900,920,'new'),
        ('יטבתה','25-II','1990','Yotvata_25-II_1990',140,160,920,940,'new'),
        ('ערבת יפרוק','24-IV','1972','Arvat_Yafruk_24-IV_1972',160,180,940,960,'old'),
        ('באר מנוחה','24-II','1973','Beer_Menuha_24-II_1973',160,180,960,980,'old'),
        ('רמת צופר','22-IV','1972','Ramat_Zofar_22-IV_1972',160,180,980,1000,'old'),
        ('עין יהב','22-II','1984','Ein_Yahav_22-II_1984',160,180,1000,1020,'new')]
def itm(e0,e1,n0,n1): return (e0+50)*1000,(e1+50)*1000,(n0-500)*1000,(n1-500)*1000
new_cov=unary_union([box(0,itm(*s[4:8])[2],1e7,itm(*s[4:8])[3]) for s in SHEETS if s[8]=='new'])
old_cov=unary_union([box(0,itm(*s[4:8])[2],1e7,itm(*s[4:8])[3]) for s in SHEETS if s[8]=='old'])
after=[]
for s,g in segs:
    if s in PRE: after.append(('pre',g)); continue
    a=g.intersection(new_cov); r=g.difference(new_cov); b=r.intersection(old_cov); r=r.difference(old_cov)
    for cat,x in [('new',a),('old',b),('miss',r)]:
        if not x.is_empty and x.length>50: after.append((cat,x))
km={}
for cat,g in after: km[cat]=km.get(cat,0)+g.length/1000
ACOL={'pre':'#1b8a2f','new':'#1557d6','old':'#f07c00','miss':'#555555'}
SCOL={'new':'#1557d6','old':'#f07c00'}

# earlier trail-marking sheets 19/20: footprint = convex hull of non-blank pixels
def footprint(f):
    with rasterio.open(f) as d:
        a=d.read(out_shape=(3,d.height//20,d.width//20),resampling=Resampling.nearest); T=d.transform*d.transform.scale(20,20)
    m=(a.sum(0)>0)&(a.min(0)<245)
    rr,cc=np.nonzero(m); pts=[T*(c_+.5,r_+.5) for r_,c_ in zip(rr[::7],cc[::7])]
    return MultiPoint(pts).convex_hull.simplify(300)
from PIL import Image as _I
_a=np.asarray(_I.open(OUT+'trail_bg/trail_sheets_14_17_19_20_90m.png').convert('RGB'))/255.
_m=np.asarray(_I.open(OUT+'trail_bg/trail_sheets_mask.png').convert('L'))/255.
TRAIL=np.dstack([_a,_m])
TR={'19':footprint(P+'trail_sheets_19_20/sheet19_grid_ITM.tif'),'20':footprint(P+'trail_sheets_19_20/sheet20_grid_ITM.tif')}

# hillshade
def hillshade(X0,X1,Y0,Y1,R=60):
    W_,H_=int((X1-X0)/R),int((Y1-Y0)/R); z=np.zeros((H_,W_),np.float32)
    with rasterio.open('/mnt/project-files/non-israeli-maps/Copernicus_DEM_GLO30_Arava_60m_UTM36.tif') as s:
        reproject(rasterio.band(s,1),z,src_transform=s.transform,src_crs=s.crs,dst_transform=from_origin(X0,Y1,R,R),dst_crs='EPSG:2039',resampling=Resampling.bilinear,dst_nodata=0)
    gy,gx=np.gradient(z,R); sl=np.arctan(np.hypot(gx,gy)*1.5); asp=np.arctan2(-gx,gy)
    return np.clip(np.sin(np.radians(45))*np.cos(sl)+np.cos(np.radians(45))*np.sin(sl)*np.cos(np.radians(315)-asp),0,1)

tr=Transformer.from_crs(4326,2039,always_xy=True)
import geopandas as gpd
V2=gpd.read_file(OUT+'Border_alternative_8_v2_with_50k_sheets.gpkg',layer='alt8_v2_by_source')
V2FULL=gpd.read_file(OUT+'Border_alternative_8_v2_with_50k_sheets.gpkg',layer='alt8_v2').geometry.iloc[0]
def vcat(s_):
    if s_.startswith('trail_sheet'): return 'trail'
    if s_.endswith('before_treaty'): return 'local'
    if s_.startswith('sheet50k_'): return 'new' if any(y in s_ for y in ('1984','1987','1990','1992')) else 'old'
    return 'miss'
VCOL={'trail':'#1b8a2f','local':'#00a3a3','new':'#1557d6','old':'#f07c00','miss':'#555555'}
vkm=V2.assign(c=V2.source.map(vcat)).groupby('c').length_km.sum().to_dict()
b19=TR['19'].bounds; b20=TR['20'].bounds
TRF=[('14',(198900,238800,508700,550000),'#7b1fa2'),('17',(186200,226100,463900,522300),'#7b1fa2'),
     ('19',(b19[0],b19[2],b19[1],b19[3]),'#c40000'),('20',(b20[0],b20[2],b20[1],b20[3]),'#c40000')]
PLACES=[('אילת',34.951,29.557),('באר אורה',35.007,29.709),('יטבתה',35.061,29.897),('יהל',35.127,30.064),
        ('פארן',35.153,30.357),('צופר',35.183,30.553),('עין יהב',35.241,30.660),('חצבה',35.253,30.778)]
PANELS=[('דרום: אילת עד יהל',(172000,232000,375000,463000)),('צפון: יהל עד ים המלח',(192000,252000,458000,546000))]

fig,axs=plt.subplots(1,2,figsize=(15,16))
fig.subplots_adjust(left=.02,right=.98,top=.9,bottom=.215,wspace=.05)
for ax,(ttl,(X0,X1,Y0,Y1)) in zip(axs,PANELS):
    ax.imshow(hillshade(X0,X1,Y0,Y1),extent=(X0,X1,Y0,Y1),cmap='gray',vmin=-.3,vmax=1.2,alpha=.6,zorder=0)
    ax.imshow(TRAIL,extent=(180000,262000,380000,548000),zorder=1,interpolation='antialiased')
    # earlier trail-marking sheets frames
    for nm,(x0,x1,y0,y1),col_ in TRF:
        ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fill=False,ec=col_,lw=1.8,ls=(0,(6,3)),zorder=3))
    # new sheet frames
    for he,no,yr,fn,e0,e1,n0,n1,k in SHEETS:
        x0,x1,y0,y1=itm(e0,e1,n0,n1)
        ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fill=True,fc=SCOL[k],alpha=.22,ec='none',zorder=4))
        ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fill=False,ec=SCOL[k],lw=2.6,zorder=4))
        if Y0<(y0+y1)/2<Y1:
            ax.text(x0+500,y1-500,f'{he}\n{no}   {yr}',ha='left',va='top',fontsize=9.5,color=SCOL[k],zorder=9,linespacing=1.1,
                    bbox=dict(fc='white',ec=SCOL[k],lw=.8,alpha=.9,pad=2))
    # previous alt 8 pieces from post-treaty sheets 19/20 (replaced)
    for s_,g_ in segs:
        if s_ in ('trail_sheet19_1998','trail_sheet20_1996'):
            xs,ys=g_.xy; ax.plot(xs,ys,color='#c40000',lw=1.6,ls=(0,(3,2)),zorder=5)
    # completed alt 8 (v2): full line (joins) + coloured pieces
    xs,ys=V2FULL.xy; ax.plot(xs,ys,color='white',lw=6.5,alpha=.85,zorder=5); ax.plot(xs,ys,color='k',lw=1.2,zorder=6)
    for _,r in V2.iterrows():
        xs,ys=r.geometry.xy
        ax.plot(xs,ys,color=VCOL[vcat(r.source)],lw=3.6,solid_capstyle='butt',zorder=7)
    for n,lo,la in PLACES:
        x,y=tr.transform(lo,la)
        if X0<x<X1 and Y0<y<Y1:
            ax.plot(x,y,'o',ms=4,color='k',mec='white',mew=.8,zorder=10)
            ax.text(x-1100,y,n,ha='right',va='center',fontsize=11,zorder=10,path_effects=H)
    ax.set_xlim(X0,X1); ax.set_ylim(Y0,Y1); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(ttl,fontsize=13)
    ax.plot([X1-14000,X1-4000],[Y0+3000,Y0+3000],'k',lw=3,zorder=11)
    ax.text(X1-9000,Y0+4100,'10 ק"מ',ha='center',fontsize=9.5,zorder=11,path_effects=H)
    ax.annotate('',xy=(X1-2500,Y0+11000),xytext=(X1-2500,Y0+5500),arrowprops=dict(arrowstyle='-|>',color='k',lw=1.3),zorder=11)
    ax.text(X1-2500,Y0+11700,'צ',ha='center',fontsize=11,zorder=11,path_effects=H)
# trail-sheet labels
def tl(ax,x,y,t,c_):
    ax.text(x,y,t,fontsize=9.5,color=c_,ha='left',va='top',zorder=9,bbox=dict(fc='white',ec=c_,lw=.9,ls='--',alpha=.92,pad=2))
tl(axs[0],175300,418000,'סימון שבילים 20\n1996, אחרי ההסכם','#c40000')
tl(axs[0],173500,455000,'סימון שבילים 19\n1998, אחרי ההסכם','#c40000')
tl(axs[1],193500,466500,'סימון שבילים 19\n1998, אחרי ההסכם','#c40000')
tl(axs[1],193500,494000,'סימון שבילים 17\n1991, לפני ההסכם','#7b1fa2')
tl(axs[1],226800,544500,'סימון שבילים 14\n1993, לפני ההסכם','#7b1fa2')
L=[Line2D([],[],color=VCOL['trail'],lw=5,label=f'מפות סימון שבילים 14 (1993) ו-17 (1991), לפני ההסכם ({vkm["trail"]:.0f} ק"מ)'),
   Line2D([],[],color=VCOL['local'],lw=5,label=f'מפות יהל ויטבתה "לפני ההסכם" ({vkm["local"]:.0f} ק"מ)'),
   Line2D([],[],color=VCOL['new'],lw=5,label=f'חדש: קו הפסקת האש מגיליונות 1:50,000 משנות 1984 עד 1992 ({vkm["new"]:.0f} ק"מ)'),
   Line2D([],[],color=VCOL['old'],lw=5,label=f'חדש: קו הפסקת האש מגיליונות 1:50,000 משנות 1972 עד 1973 ({vkm["old"]:.0f} ק"מ)'),
   Line2D([],[],color=VCOL['miss'],lw=5,label=f'עדיין חסר: השלמה מקו שביתת הנשק ({vkm["miss"]:.1f} ק"מ)'),
   Line2D([],[],color='#c40000',lw=1.6,ls=(0,(3,2)),label='הקו הקודם מגיליונות 19/20 (אחרי ההסכם), שהוחלף'),
   Patch(fc=SCOL['new'],alpha=.35,ec=SCOL['new'],lw=2,label='הסדרה החדשה: גיליון 1:50,000 משנות 1984 עד 1992'),
   Patch(fc=SCOL['old'],alpha=.35,ec=SCOL['old'],lw=2,label='הסדרה החדשה: גיליון 1:50,000 משנות 1972 עד 1973'),
   Line2D([],[],color='#7b1fa2',lw=1.8,ls=(0,(6,3)),label='ברקע: גיליונות סימון שבילים 14 ו-17 (לפני ההסכם)'),
   Line2D([],[],color='#c40000',lw=1.8,ls=(0,(6,3)),label='ברקע: גיליונות סימון שבילים 19 ו-20 (אחרי ההסכם)')]
fig.legend(handles=L,loc='lower center',ncol=1,fontsize=10.5,frameon=False,bbox_to_anchor=(0.5,0.012))
fig.suptitle('חלופה 8 מושלמת: הקו הרשמי הישראלי טרם ההסכם, עם השלמה מגיליונות 1:50,000',fontsize=16,y=0.965)
fig.text(0.5,0.925,'ברקע: מפות סימון השבילים 14, 17, 19 ו-20 ומסגרות שבעת הגיליונות החדשים. הקו הצבעוני: חלופה 8 המושלמת, לפי מקור.',ha='center',fontsize=11,color='#333')
fig.text(0.98,0.004,'עיבוד: שמעון פריש, דוקטורט, הטכניון (מנחים: פרופ\' מקסים שושני ופרופ\' אביעד שפירא). כל הזכויות שמורות.',ha='right',fontsize=8,color='#555')
fig.savefig(OUT+'חלופה_8_מושלמת_מגיליונות_1-50000_2026-11-30.png',dpi=200)
fig.savefig(OUT+'חלופה_8_מושלמת_מגיליונות_1-50000_2026-11-30.pdf',dpi=200)
print(vkm)
