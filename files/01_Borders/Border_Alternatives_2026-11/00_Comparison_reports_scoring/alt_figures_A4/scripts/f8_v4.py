# A4 figure for alt 8 v3 (2026-12-01): Survey of Israel maps 1986-1989 + remaining earlier/later pre-treaty sources
from base import *
T8='/mnt/user-data/uploads/Israel-Jordan-Arava/99_Archive/_tmp_trail/'
G50='/tmp/claude-0/fix/'      # clean copies of israeli-50k-sheets/georef/*_ITM.tif
G89='/tmp/claude-0/geo/'      # clean copies of israeli-maps-1987-1989/georef/*_ITM.tif
STATS[8]=(357,473)
hs,z=hillshade()
def rgba(f,white_transparent=False):
    a=warp(f,nod=None); m=(a.sum(0)>0)
    if white_transparent: m&=~((a[0]>=250)&(a[1]>=250)&(a[2]>=250))
    return np.dstack([np.moveaxis(a,0,-1)/255,m.astype(float)])
S=rd(P+'Border_alternative_7_Sharon_line.gpkg','alt7_sharon_line_by_source')
# 2026-12-01 v4 (Shimi): one colour per source map; same colour frames that map's footprint on the background
grp={'trail_Eilat_area_1989':'eil','sheet50k_Yotvata_25-II_1990':'gap','yotvata_before_treaty':'gap',
     'sheet50k_Arvat_Yafruk_24-IV_1972':'gap','sheet50k_Beer_Menuha_24-II_1973':'gap','yahel_before_treaty':'gap',
     'Paran_24-I-II_50k_1987-88':'p87','trail_Har_HaNegev_East_1989':'hhn','trail_Negev_North_East_1986-87':'n86',
     'trail_sheet14_1993':'n86','trail_sheet17_1991':'n86','armistice_line_gap':'arm'}
col={'eil':'#e91e63','ytm':'#827717','y90':'#b71c1c','s70':'#ff8f00','yah':'#6d4c41','gap':'#6d4c41','p87':'#7b1fa2',
     'hhn':'#00acc1','n86':'#283593','t14':'#2e7d32','arm':'#757575'}
S['g']=S.source.map(grp); S['km']=S.length/1000
km=S.groupby('g').km.sum()
lab={'eil':'"אזור אילת" 1989','ytm':'"הגבול ליד יטבתה"','y90':'1:50,000 יטבתה 1990',
     's70':'1:50,000 יפרוק 1972, מנוחה 1973','yah':'"הגבול ליד יהל"','p87':'1:50,000 פארן 1987',
     'hhn':'"הר הנגב – מזרח" 1989','n86':'"הנגב הצפוני – מזרח" 1986','t14':'סימון שבילים 14, 1993','arm':'קו שביתת הנשק','gap':'1:50,000 ערבת יפרוק 1972 ויטבתה 1990 (קטע ללא מפות 1986–1989)'}
order=['arm','n86','hhn','p87','gap','eil']   # legend top = north
leg=[Line2D([],[],color=col[k],lw=3.2,label=(f'{lab[k]} ({km[k]:.0f} ק"מ, מהם 8 שהושלמו ממפת סימון שבילים 14, 1993, במקום שבו המקרא מסתיר את הגבול)' if k=='n86' else f'{lab[k]} ({km[k]:.0f} ק"מ)')) for k in order if k in km.index]
fig,a=page(8,'קו רשמי ישראלי טרם ההסכם','הגבול כפי שסומן במפות הרשמיות של ישראל לפני הסכם השלום.',
 'מפות המרכז למיפוי ישראל מ-1986–1989; בקטע שאינו מכוסה, גיליונות 1:50,000 מ-1972 ו-1990. המקור של כל קטע מפורט במקרא, מצפון לדרום.',
 'בכל המפות הגבול מסומן בפס סגול, ונלקחה השפה המערבית שלו. 130 מתוך 176 ק"מ נלקחו ממפות 1986–1989. לכל מפת מקור צבע משלה: הקטע שנלקח ממנה צבוע בו, והמפה עצמה ממוסגרת בו בקו מקווקו. הקו צמוד לקו שביתת הנשק (חציון 51 מ\').',leg,st(8))
FOOT={'gap':[G50+'Yotvata_25-II_1990_ITM.tif',G50+'Arvat_Yafruk_24-IV_1972_ITM.tif'],
'n86':[G89+'trail_Negev_North_East_1986-87_ITM.tif'],'p87':[G89+'Paran_24-I-II_50k_1987-88_ITM.tif'],
      'hhn':[G89+'trail_Har_HaNegev_East_1989_ITM.tif'],'eil':[G89+'trail_Eilat_area_1989_ITM.tif']}
from scipy.ndimage import binary_fill_holes, binary_opening
MASK={k:[binary_fill_holes(binary_opening(warp(f,nod=None).sum(0)>0,iterations=3)) for f in fs] for k,fs in FOOT.items()}
def D(a):
    a.imshow(hs,extent=EXT,cmap='gray',vmin=0,vmax=1,zorder=1,alpha=.85)
    for f in ('Yotvata_25-II_1990','Arvat_Yafruk_24-IV_1972','Beer_Menuha_24-II_1973'):
        a.imshow(rgba(G50+f+'_ITM.tif',True),extent=EXT,zorder=2)
    a.imshow(rgba(T8+'sheet14_10m.tif'),extent=EXT,zorder=2.5)
    for f in ('trail_Negev_North_East_1986-87','Paran_24-I-II_50k_1987-88','trail_Har_HaNegev_East_1989','trail_Eilat_area_1989'):
        a.imshow(rgba(G89+f+'_ITM.tif',True),extent=EXT,zorder=3)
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
