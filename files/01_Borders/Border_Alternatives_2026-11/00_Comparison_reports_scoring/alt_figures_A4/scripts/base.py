import sys; sys.path.insert(0,'/tmp/claude-0/heb'); from heb import CR
import numpy as np, rasterio, geopandas as gpd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
matplotlib.rcParams['font.family']=['David CLM','DejaVu Sans']   # fallback for the arrow glyph
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from shapely.geometry import Point, box
from matplotlib.lines import Line2D; from matplotlib.patches import Patch
import matplotlib.patheffects as pe
X0,X1,Y0,Y1,RES=170000,270000,375000,560000,40
W,H=int((X1-X0)/RES),int((Y1-Y0)/RES); T=from_origin(X0,Y1,RES,RES)
EXT=(X0,X1,Y0,Y1)
VX=(180000,262000); VY=(380000,548000)   # view
U='/mnt/user-data/uploads/Israel-Jordan-Arava/'; P='/mnt/project-files/border-alternatives/'; V='/mnt/project-files/valley-final/Arava_valley_final_2026-11-17.gpkg'
TMP=U+'99_Archive/_tmp_alt_figs/'
def warp(f,bands=None,rs=Resampling.bilinear,nod=None):
    with rasterio.open(f) as s:
        bands=bands or list(range(1,s.count+1)); out=np.zeros((len(bands),H,W),np.float32)
        for i,b in enumerate(bands):
            reproject(rasterio.band(s,b),out[i],src_transform=s.transform,src_crs=s.crs,dst_transform=T,dst_crs='EPSG:2039',resampling=rs,src_nodata=nod,dst_nodata=0)
    return out
def rgb(f): a=warp(f); return np.moveaxis(a,0,-1).astype(np.uint8)
_hs=None
def hillshade():
    global _hs
    if _hs is None:
        z=warp('/mnt/project-files/non-israeli-maps/Copernicus_DEM_GLO30_Arava_60m_UTM36.tif')[0]
        gy,gx=np.gradient(z,RES); sl=np.arctan(np.hypot(gx,gy)*1.5); asp=np.arctan2(-gx,gy)
        hs=np.sin(np.radians(45))*np.cos(sl)+np.cos(np.radians(45))*np.sin(sl)*np.cos(np.radians(315)-asp)
        _hs=(np.clip(hs,0,1),z)
    return _hs
def rd(f,l=None): return gpd.read_file(f,layer=l).to_crs(2039)
def ll(lon,lat): p=gpd.GeoSeries([Point(lon,lat)],crs=4326).to_crs(2039)[0]; return p.x,p.y
PLACES=[('אילת',34.951,29.557,'w'),('עקבה',35.006,29.527,'e'),('יטבתה',35.061,29.897,'w'),('יהל',35.127,30.064,'w'),('פארן',35.153,30.357,'w'),
        ('צופר',35.183,30.553,'w'),('עין יהב',35.241,30.660,'w'),('חצבה',35.253,30.778,'w'),('נאות הכיכר',35.368,30.935,'w')]
def places(a,color='k',halo='white'):
    for n,lo,la,side in PLACES:
        x,y=ll(lo,la); a.plot(x,y,'o',ms=3.2,color=color,zorder=8,mec=halo,mew=.6)
        a.text(x+(-1400 if side=='w' else 1400),y,n,ha='right' if side=='w' else 'left',va='center',fontsize=9,color=color,zorder=9,
               path_effects=[pe.withStroke(linewidth=2.6,foreground=halo)])
    x,y=ll(35.40,31.0); a.text(x,VY[1]-3000,'ים המלח ↑',ha='center',fontsize=9,style='italic',color='#1f4e79',zorder=9,path_effects=[pe.withStroke(linewidth=2.6,foreground=halo)])
def scalebar(a,color='k',halo='white'):
    x0,y0=VX[1]-27000,VY[0]+5000
    a.plot([x0,x0+20000],[y0,y0],color=color,lw=3,solid_capstyle='butt',zorder=9,path_effects=[pe.withStroke(linewidth=5,foreground=halo)])
    a.text(x0+10000,y0+1800,'20 ק"מ',ha='center',fontsize=8.5,color=color,zorder=9,path_effects=[pe.withStroke(linewidth=2.6,foreground=halo)])
    a.annotate('',xy=(VX[1]-5000,VY[0]+19000),xytext=(VX[1]-5000,VY[0]+11000),arrowprops=dict(arrowstyle='-|>',color=color,lw=1.6),zorder=9)
    a.text(VX[1]-5000,VY[0]+20500,'צ',ha='center',fontsize=10,weight='bold',color=color,zorder=9,path_effects=[pe.withStroke(linewidth=2.6,foreground=halo)])
def plotline(a,g,color,lw=2.2,ls='-',z=6,halo=True,alpha=1):
    for geom in g.geometry:
        for ln in getattr(geom,'geoms',[geom]):
            if ln.geom_type=='Polygon': ln=ln.exterior
            x,y=ln.xy
            kw=dict(path_effects=[pe.withStroke(linewidth=lw+2.2,foreground='white')]) if halo else {}
            a.plot(x,y,color=color,lw=lw,ls=ls,zorder=z,alpha=alpha,solid_capstyle='round',**kw)
def page(num,title,principle,source,body,legend,stats=None):
    # 2026-12-01 (Shimi): map as large as possible -> map uses the full page height; text column beside it
    fig=plt.figure(figsize=(8.27,11.69))
    ay,ah=0.012,0.976; aw=ah*(11.69/8.27)*((VX[1]-VX[0])/(VY[1]-VY[0])); ax_=0.012
    a=fig.add_axes([ax_,ay,aw,ah])
    a.set_xlim(*VX); a.set_ylim(*VY); a.set_aspect('equal'); a.set_xticks([]); a.set_yticks([])
    for s in a.spines.values(): s.set_color('.5'); s.set_linewidth(.6)
    cx=ax_+aw+0.014; cw=0.988-cx
    tx=fig.add_axes([cx,ay,cw,ah]); tx.axis('off'); fig._col=(cx,cw)
    y=1.0
    for k,line in enumerate(wrap(f'חלופה {num}: {title}',24)):
        tx.text(1,y,line,ha='right',va='top',fontsize=14,weight='bold',transform=tx.transAxes); y-=0.021
    tx.plot([0,1],[y-0.004,y-0.004],color='.6',lw=.8,transform=tx.transAxes); y-=0.016
    def para(h,t,y,fs=9.3):
        tx.text(1,y,h,ha='right',va='top',fontsize=10.3,weight='bold',transform=tx.transAxes); y-=0.0175
        for line in wrap(t,37): tx.text(1,y,line,ha='right',va='top',fontsize=fs,transform=tx.transAxes); y-=0.0152
        return y-0.009
    y=para('העיקרון',principle,y); y=para('מקור עיקרי',source,y); y=para('מה רואים במפה',body,y)
    if stats: y=para('השוואה לגבול 1994',stats,y)
    for h in legend: h.set_label('\n'.join(wrap(h.get_label(),34)))
    tx.legend(handles=legend,loc='upper right',bbox_to_anchor=(1.0,y),fontsize=8.2,frameon=True,framealpha=1,edgecolor='.7',title='מקרא',title_fontsize=9.5,alignment='right',borderaxespad=0,markerfirst=False,handlelength=1.8,labelspacing=.45)
    # 2026-12-01 Shimi: no grid/credit footnote on the A4 figures
    return fig,a
def wrap(t,n):
    out=[]
    for par in t.split('\n'):
        w=par.split(' '); line=''
        for x in w:
            if len(line)+len(x)+1>n and line: out.append(line); line=x
            else: line=(line+' '+x).strip()
        out.append(line)
    return out
def save(fig,name):
    for ax in fig.axes: ax.set_xlabel(''); ax.set_ylabel('')
    fig.savefig(f'/tmp/claude-0/a4/{name}.png',dpi=200); fig.savefig(f'/tmp/claude-0/a4/{name}.pdf'); plt.close(fig)
STATS={1:(542,1360),2:(1319,2711),3:(2657,2374),4:(879,1218),5:(437,732),7:(278,427),8:(357,473),9:(365,469)}
def st(k): m,s=STATS[k]; return f"מרחק חציוני {m:,} מ', סטיית תקן {s:,} מ' (דגימה כל 250 מ' לאורך הערבה)."

# 2026-12-01 Shimi: zoom map of Gav HaArava (the Arava divide) in the white space of every A4 figure
ZX=(207000,232000); ZY=(436500,475500)
def zoom(fig,a,D):
    cx,cw=fig._col
    b=fig.add_axes([cx,0.012,cw,0.305]); b.set_xlim(*ZX); b.set_ylim(*ZY); b.set_aspect('equal',adjustable='box',anchor='S')
    b.set_xticks([]); b.set_yticks([])
    for s_ in b.spines.values(): s_.set_color('.2'); s_.set_linewidth(.9)
    D(b)
    hl=[pe.withStroke(linewidth=2.6,foreground='white')]
    for n,lo,la,side in PLACES:
        x,y=ll(lo,la)
        if ZX[0]<x<ZX[1] and ZY[0]<y<ZY[1]:
            b.plot(x,y,'o',ms=3,color='k',zorder=8,mec='white',mew=.6)
            b.text(x-700,y,n,ha='right',va='center',fontsize=8,zorder=9,path_effects=hl)
    b.text(216500,450400,'קאע א-סעידיין',fontsize=7.5,color='#5d0000',ha='center',va='center',zorder=9,path_effects=hl)
    b.text(221300,462500,"ג'בל א-רישא",fontsize=7.2,style='italic',ha='center',va='center',rotation=78,zorder=9,path_effects=hl)
    x0,y0=ZX[1]-7000,ZY[0]+1800
    b.plot([x0,x0+5000],[y0,y0],'k',lw=2.6,solid_capstyle='butt',zorder=9,path_effects=[pe.withStroke(linewidth=4.4,foreground='white')])
    b.text(x0+2500,y0+700,'5 ק"מ',ha='center',fontsize=7.5,zorder=9,path_effects=hl)
    b.text(ZX[0]+800,ZY[1]-800,'הגדלה: גב הערבה',ha='left',va='top',fontsize=9.5,weight='bold',zorder=10,
           bbox=dict(boxstyle='round,pad=.25',fc='white',ec='.5',lw=.6,alpha=.92))
    b.text(ZX[0]+800,ZY[1]-3300,'פרשת המים בין הנחלים\nשזורמים דרומה למפרץ אילת\nלבין הזורמים צפונה לים המלח',ha='left',va='top',fontsize=7,zorder=10,linespacing=1.15,
           bbox=dict(boxstyle='round,pad=.25',fc='white',ec='none',alpha=.85))
    from matplotlib.patches import Rectangle
    a.add_patch(Rectangle((ZX[0],ZY[0]),ZX[1]-ZX[0],ZY[1]-ZY[0],fill=False,ec='k',lw=1.3,ls='-',zorder=11))
    a.text(ZX[1]+600,ZY[1]-600,'הגדלה',fontsize=8,ha='left',va='top',zorder=11,path_effects=hl)
    return b
