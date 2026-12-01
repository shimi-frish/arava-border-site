# A4 figure for alt 8 v4 = latest pre-treaty map per stretch (2026-12-01)
# was: alt 8 v3 (2026-12-01): Survey of Israel maps 1986-1989 + remaining earlier/later pre-treaty sources
from base import *
T8='/mnt/user-data/uploads/Israel-Jordan-Arava/99_Archive/_tmp_trail/'
G50='/tmp/claude-0/fix/'      # clean copies of israeli-50k-sheets/georef/*_ITM.tif
G89='/tmp/claude-0/geo/'      # clean copies of israeli-maps-1987-1989/georef/*_ITM.tif
STATS[8]=(349,471)
hs,z=hillshade()
def rgba(f,white_transparent=False):
    a=warp(f,nod=None); m=(a.sum(0)>0)
    if white_transparent: m&=~((a[0]>=250)&(a[1]>=250)&(a[2]>=250))
    return np.dstack([np.moveaxis(a,0,-1)/255,m.astype(float)])
S=rd(P+'Border_alternative_7_Sharon_line.gpkg','alt7_sharon_line_by_source')
# 2026-12-01 v5 (Shimi): in every stretch the LATEST pre-treaty map; one colour per source map, same colour frames its footprint
grp={'armistice_line_gap':'arm','trail_sheet14_1993':'s14','trail_sheet17_1991':'s17','Paran_24-I-II_50k_1987-88':'p87',
     'sheet50k_Arvat_Yafruk_24-IV_1972':'y72','sheet50k_Yotvata_25-II_1990':'y90','trail_Eilat_area_1989':'eil','sheet50k_Eilat_26-I-II_1992':'e92'}
col={'arm':'#757575','s14':'#283593','s17':'#00acc1','p87':'#7b1fa2','y72':'#6d4c41','y90':'#b71c1c','eil':'#e91e63','e92':'#ff8f00'}
S['g']=S.source.map(grp); assert S.g.notna().all(), S.source.unique(); S['km']=S.length/1000
km=S.groupby('g').km.sum()
lab={'arm':'קו שביתת הנשק (אין מפה)','s14':'סימון שבילים 14, 1993','s17':'סימון שבילים 17, 1991','p87':'1:50,000 פארן, 1988',
     'y72':'1:50,000 ערבת יפרוק, 1972','y90':'1:50,000 יטבתה, 1990','eil':'"אזור אילת", 1989','e92':'1:50,000 אילת, 1992'}
order=['arm','s14','s17','p87','y72','y90','eil','e92']   # legend top = north
leg=[Line2D([],[],color=col[k],lw=3.2,label=f'{lab[k]} ({km[k]:.0f} ק"מ)') for k in order if k in km.index]
fig,a=page(8,'קו רשמי ישראלי טרם ההסכם','הגבול כפי שסומן במפות הרשמיות של ישראל לפני הסכם השלום.',
 'בכל קטע נלקחה המפה הרשמית המאוחרת ביותר לפני ההסכם (אוקטובר 1994) שמראה בו את הגבול. המקור של כל קטע מפורט במקרא, מצפון לדרום.',
 'בכל המפות הגבול מסומן בפס סגול, ונלקחה השפה המערבית שלו. לכל מפת מקור צבע משלה: הקטע שנלקח ממנה צבוע בו, והמפה עצמה ממוסגרת בו בקו מקווקו. הקו צמוד לקו שביתת הנשק (חציון 59 מ\').',leg,st(8))
FOOT={'s14':[T8+'sheet14_10m.tif'],'s17':[T8+'sheet17_10m.tif'],'p87':[G89+'Paran_24-I-II_50k_1987-88_ITM.tif'],
      'y72':[G50+'Arvat_Yafruk_24-IV_1972_ITM.tif'],'y90':[G50+'Yotvata_25-II_1990_ITM.tif'],
      'eil':[G89+'trail_Eilat_area_1989_ITM.tif'],'e92':[G50+'Eilat_26-I-II_1992_ITM.tif']}
from scipy.ndimage import binary_fill_holes, binary_opening
MASK={k:[binary_fill_holes(binary_opening(warp(f,nod=None).sum(0)>0,iterations=3)) for f in fs] for k,fs in FOOT.items()}
def D(a):
    a.imshow(hs,extent=EXT,cmap='gray',vmin=0,vmax=1,zorder=1,alpha=.85)
    # oldest at the bottom, newest on top (as in the selection rule)
    for f,w in ((G50+'Arvat_Yafruk_24-IV_1972_ITM.tif',True),(G89+'Paran_24-I-II_50k_1987-88_ITM.tif',True),(G89+'trail_Eilat_area_1989_ITM.tif',True),
                (G50+'Yotvata_25-II_1990_ITM.tif',True),(T8+'sheet17_10m.tif',False),(G50+'Eilat_26-I-II_1992_ITM.tif',True),(T8+'sheet14_10m.tif',False)):
        a.imshow(rgba(f,w),extent=EXT,zorder=2)
    for k,ms in MASK.items():
        for m in ms: a.contour(m.astype(float),levels=[.5],extent=EXT,origin='upper',colors=[col[k]],linewidths=1.5,linestyles=[(0,(4,2))],zorder=5)
    # continuous line: order pieces N->S, merge consecutive pieces of the same colour, and join each run to the next one (no gaps)
    from shapely.geometry import LineString as _LS
    pcs=[]
    for _,r in S.iterrows():
        for q in getattr(r.geometry,'geoms',[r.geometry]):
            c=list(q.coords); c=c if c[0][1]>=c[-1][1] else c[::-1]; pcs.append((c[0][1],r.g,c))
    pcs.sort(key=lambda t:-t[0])
    runs=[]
    for _,g,c in pcs:
        if runs and runs[-1][0]==g: runs[-1][1].extend(c)
        else: runs.append([g,list(c)])
    for i in range(len(runs)-1): runs[i][1].append(runs[i+1][1][0])
    import geopandas as _gpd
    for k,c in col.items():
        L=[_LS(cc) for g,cc in runs if g==k]
        if L: plotline(a,_gpd.GeoDataFrame(geometry=L,crs=2039),c,3.0,z=7)
D(a); zoom(fig,a,D)
places(a); scalebar(a); save(fig,'alt8')
