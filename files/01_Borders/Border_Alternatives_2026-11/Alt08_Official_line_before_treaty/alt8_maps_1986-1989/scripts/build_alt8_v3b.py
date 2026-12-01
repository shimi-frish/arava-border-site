# Alt 8 v3b (2026-12-01, proposed): like v3 but the gap N429-460 is filled ONLY from the 1:50k sheets (Yotvata 1990, Yafruk 1972, Menuha 1973), not from the Yahel/Yotvata maps
# Alt 8 v3 (Shimi 2026-12-01): ceasefire line from Survey of Israel maps 1986-1989 wherever they cover it,
# else alt 8 v2 sources. Priority: 1989 trail maps (explicit "ceasefire-area update 1989") > Paran 1:50k 1987 > Negev NE 1986-87.
import pickle, json, numpy as np, geopandas as gpd, shapely
from scipy.signal import medfilt
from shapely.geometry import LineString, box, Point
P='/mnt/project-files/israeli-maps-1987-1989/'; BA='/mnt/project-files/border-alternatives/'; S50='/mnt/project-files/israeli-50k-sheets/'
B=pickle.load(open(P+'scripts/band_pts.pkl','rb'))
PRI=['trail_Eilat_area_1989','trail_Har_HaNegev_East_1989','Paran_24-I-II_50k_1987-88','trail_Negev_North_East_1986-87']
HE={'trail_Eilat_area_1989':'מפת טיולים וסימון שבילים "אזור אילת" (המרכז למיפוי ישראל, עדכון שטח אש 1989)',
    'trail_Har_HaNegev_East_1989':'מפת טיולים וסימון שבילים "הר הנגב – מזרח" (המרכז למיפוי ישראל, עדכון שטח אש יוני 1989)',
    'Paran_24-I-II_50k_1987-88':'גיליון 1:50,000 פארן 24-I,II (תיקון חלקי יוני 1987, הדפסה 1988)',
    'trail_Negev_North_East_1986-87':'מפת טיולים וסימון שבילים "הנגב הצפוני – מזרח" (המרכז למיפוי ישראל, 1986–1987)'}
parts={}
for k in PRI:
    a=B[k][:,:2]; a=a[np.argsort(-a[:,1])]
    for _ in range(2):
        xm=medfilt(a[:,0],31); a=a[np.abs(a[:,0]-xm)<60]
    br=np.where(np.diff(a[:,1])<-300)[0]+1
    parts[k]=[p for p in np.split(a,br) if len(p)>=30]          # >= ~300 m
C50=gpd.read_file(S50+'ceasefire_line_50k_sheets.gpkg',layer='by_sheet')
PRI2=['Yotvata_25-II_1990','Arvat_Yafruk_24-IV_1972','Beer_Menuha_24-II_1973']
for k in PRI2:
    r=C50[C50.sheet==k].iloc[0]
    a=np.array([c[:2] for q in getattr(r.geometry,'geoms',[r.geometry]) for c in q.coords]); a=a[np.argsort(-a[:,1])]
    parts['sheet50k_'+k]=[a]; HE['sheet50k_'+k]='גיליון 1:50,000 '+r.sheet_he
PRI=PRI+['sheet50k_'+k for k in PRI2]
old=gpd.read_file(S50+'Border_alternative_8_v2_with_50k_sheets.gpkg',layer='alt8_v2_by_source')
A8=shapely.line_merge(old.geometry.union_all())
y0,y1=A8.bounds[1],A8.bounds[3]
ys=np.arange(y1,y0,-10.0)
lab=[]
for y in ys:
    s='old'
    for k in PRI:
        if any(p[:,1].min()-5<=y<=p[:,1].max()+5 for p in parts[k]): s=k; break
    lab.append(s)
# runs
runs=[]; cur=[lab[0],ys[0],ys[0]]
for s,y in zip(lab[1:],ys[1:]):
    if s==cur[0]: cur[2]=y
    else: runs.append(cur); cur=[s,y,y]
runs.append(cur)
segs=[]
for s,top,bot in runs:
    if top-bot<10 and s=='old': continue
    if s!='old':
        a=np.vstack([p for p in parts[s]]); a=a[(a[:,1]<=top+5)&(a[:,1]>=bot-5)]
        if len(a)<2: continue
        segs.append((s,'new',HE[s],[tuple(c) for c in LineString(a).simplify(5).coords]))
    else:
        for _,r in old.iterrows():
            g=r.geometry.intersection(box(0,bot-10,1e7,top+10)) if s=='old' else None
            if g.is_empty: continue
            for q in getattr(g,'geoms',[g]):
                if q.geom_type!='LineString' or q.length<20: continue
                c=list(q.coords); c=c if c[0][1]>c[-1][1] else c[::-1]
                segs.append((r.source,'v2',r.source_he,c))
segs.sort(key=lambda t:-t[3][0][1])
full=LineString([q for *_,c in segs for q in c])
g=gpd.GeoDataFrame({'source':[s for s,*_ in segs],'source_he':[h for _,_,h,_ in segs],
                    'length_km':[round(LineString(c).length/1000,2) for *_,c in segs]},geometry=[LineString(c) for *_,c in segs],crs=2039)
J=[(a[0],b[0],round(Point(a[3][-1]).distance(Point(b[3][0])))) for a,b in zip(segs[:-1],segs[1:])]
by=g.groupby('source').length_km.sum().round(1).sort_values(ascending=False).to_dict()
summ={'length_km':round(full.length/1000,1),'by_source_km':by,'km_from_maps_1986_1989':round(sum(v for k,v in by.items() if k in PRI[:4]),1),
      'junction_jumps_m':[j for j in J if j[2]>30]}
G=P+'v3b/Border_alternative_8_v3b.gpkg'
g.to_file(G,layer='alt8_v3_by_source',driver='GPKG')
NAME_HE='חלופה 8 (גרסה ג) – הקו הרשמי הישראלי טרם ההסכם: קו הפסקת האש במפות המרכז למיפוי ישראל 1986–1989, והשלמה ממפות סימון שבילים 1991/1993, וגיליונות 1:50,000 (1972–1990)'
gpd.GeoDataFrame({'name':['Alt 8 v3 - official Israeli line before the treaty (Survey of Israel maps 1986-1989 + earlier/later pre-treaty fill)'],'name_he':[NAME_HE],
                  'length_km':[summ['length_km']]},geometry=[full],crs=2039).to_file(G,layer='alt8_v3',driver='GPKG')
json.dump(summ,open(P+'v3b/alt8_v3b_summary.json','w'),ensure_ascii=False,indent=1)
print(json.dumps(summ,ensure_ascii=False,indent=1))
