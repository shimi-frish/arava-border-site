# Alt 8 v4 (Shimi 2026-12-01 20:32): in every stretch the LATEST pre-treaty (Oct 1994) map that shows the line.
# Candidates sorted by date (newest first); 1986-89 SoI maps used only where nothing later covers the stretch.
import pickle, json, numpy as np, geopandas as gpd, shapely
from scipy.signal import medfilt
from shapely.geometry import LineString, box, Point
P='/mnt/project-files/israeli-maps-1987-1989/'; S50='/mnt/project-files/israeli-50k-sheets/'
B=pickle.load(open(P+'scripts/band_pts.pkl','rb'))
old=gpd.read_file(S50+'Border_alternative_8_v2_with_50k_sheets.gpkg',layer='alt8_v2_by_source')
C50=gpd.read_file(S50+'ceasefire_line_50k_sheets.gpkg',layer='by_sheet')
def arr(geoms):
    a=np.array([c[:2] for g in geoms for q in getattr(g,'geoms',[g]) for c in q.coords]); return a[np.argsort(-a[:,1])]
parts={}; HE={}; DATE={}
# trail-marking sheets 14/17 (traced 2026-11-24)
for k,d,h in [('trail_sheet14_1993',1993.8,'מפת סימון שבילים 1:50,000 גיליון 14 (אוקטובר 1993)'),
              ('trail_sheet17_1991',1991.9,'מפת סימון שבילים 1:50,000 גיליון 17 (נובמבר 1991)')]:
    parts[k]=[arr(old[old.source==k].geometry)]; HE[k]=h; DATE[k]=d
# 1:50k sheets
for k,d in [('Eilat_26-I-II_1992',1992.0),('Yotvata_25-II_1990',1990.0),('Beer_Ora_25-IV_1987',1987.0),('Ein_Yahav_22-II_1984',1984.0),
            ('Beer_Menuha_24-II_1973',1973.0),('Arvat_Yafruk_24-IV_1972',1972.0),('Ramat_Zofar_22-IV_1972',1972.0)]:
    r=C50[C50.sheet==k].iloc[0]; kk='sheet50k_'+k
    parts[kk]=[arr([r.geometry])]; HE[kk]='גיליון 1:50,000 '+r.sheet_he; DATE[kk]=d
# SoI maps 1986-89 (band traces)
for k,d,h in [('trail_Eilat_area_1989',1989.7,'מפת טיולים "אזור אילת" (המרכז למיפוי ישראל, עדכון שטח אש 1989)'),
              ('trail_Har_HaNegev_East_1989',1989.5,'מפת טיולים "הר הנגב – מזרח" (המרכז למיפוי ישראל, עדכון שטח אש יוני 1989)'),
              ('Paran_24-I-II_50k_1987-88',1988.7,'גיליון 1:50,000 פארן 24-I,II (תיקון חלקי 1987, הדפסה 1988)'),
              ('trail_Negev_North_East_1986-87',1986.9,'מפת טיולים "הנגב הצפוני – מזרח" (המרכז למיפוי ישראל, 1986–1987)')]:
    a=B[k][:,:2]; a=a[np.argsort(-a[:,1])]
    for _ in range(2):
        xm=medfilt(a[:,0],31); a=a[np.abs(a[:,0]-xm)<60]
    br=np.where(np.diff(a[:,1])<-300)[0]+1
    parts[k]=[p for p in np.split(a,br) if len(p)>=30]; HE[k]=h; DATE[k]=d
PRI=sorted(parts,key=lambda k:-DATE[k])
A8=shapely.line_merge(old.geometry.union_all()); y0,y1=A8.bounds[1],A8.bounds[3]
ys=np.arange(y1,y0,-10.0); lab=[]
for y in ys:
    s='old'
    for k in PRI:
        if any(p[:,1].min()-5<=y<=p[:,1].max()+5 for p in parts[k]): s=k; break
    lab.append(s)
runs=[]; cur=[lab[0],ys[0],ys[0]]
for s,y in zip(lab[1:],ys[1:]):
    if s==cur[0]: cur[2]=y
    else: runs.append(cur); cur=[s,y,y]
runs.append(cur)
segs=[]
runs=[r for i,r in enumerate(runs) if r[1]-r[2]>=500 or i==0]   # drop slivers <0.5 km at junctions (line bridges them)
for s,top,bot in runs:
    if s!='old':
        a=np.vstack(parts[s]); a=a[(a[:,1]<=top+5)&(a[:,1]>=bot-5)]
        if len(a)<2: continue
        segs.append((s,HE[s],[tuple(c) for c in LineString(a).simplify(5).coords]))
    else:
        for _,r in old.iterrows():
            g=r.geometry.intersection(box(0,bot-10,1e7,top+10))
            if g.is_empty: continue
            for q in getattr(g,'geoms',[g]):
                if q.geom_type!='LineString' or q.length<20: continue
                assert r.source=='armistice_line_gap', (r.source,top,bot)
                c=list(q.coords); c=c if c[0][1]>c[-1][1] else c[::-1]
                segs.append((r.source,r.source_he,c))
segs.sort(key=lambda t:-t[2][0][1])
full=LineString([q for *_,c in segs for q in c])
g=gpd.GeoDataFrame({'source':[s for s,*_ in segs],'source_he':[h for _,h,_ in segs],
                    'length_km':[round(LineString(c).length/1000,2) for *_,c in segs]},geometry=[LineString(c) for *_,c in segs],crs=2039)
J=[(a[0],b[0],round(Point(a[2][-1]).distance(Point(b[2][0])))) for a,b in zip(segs[:-1],segs[1:])]
by=g.groupby('source').length_km.sum().round(1).sort_values(ascending=False).to_dict()
rng=[(s,round(top/1000,1),round(bot/1000,1)) for s,top,bot in runs]
summ={'rule':'latest pre-treaty map per stretch','length_km':round(full.length/1000,1),'by_source_km':by,'runs_N_km':rng,'junction_jumps_m':[j for j in J if j[2]>30]}
G=P+'v4/Border_alternative_8_v4.gpkg'
g.to_file(G,layer='alt8_v4_by_source',driver='GPKG')
NAME_HE='חלופה 8 – הקו הרשמי הישראלי טרם ההסכם: בכל קטע, קו הפסקת האש במפה המאוחרת ביותר לפני אוקטובר 1994'
gpd.GeoDataFrame({'name':['Alt 8 v4 - official Israeli line before the treaty (latest pre-treaty map per stretch)'],'name_he':[NAME_HE],
                  'length_km':[summ['length_km']]},geometry=[full],crs=2039).to_file(G,layer='alt8_v4',driver='GPKG')
json.dump(summ,open(P+'v4/alt8_v4_summary.json','w'),ensure_ascii=False,indent=1)
print(json.dumps(summ,ensure_ascii=False,indent=1))
