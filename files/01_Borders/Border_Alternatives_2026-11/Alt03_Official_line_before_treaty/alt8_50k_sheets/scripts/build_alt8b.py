# Build the ceasefire line from the 7 sheets and "alt 8 v2": alt 8 where the post-treaty trail sheets 19/20 and the
# armistice fill are replaced by the line traced from the Israeli 1:50,000 sheets (1984-1992 first, else 1972-1973).
import numpy as np, geopandas as gpd, json
from shapely.geometry import LineString, box, Point
from shapely.ops import substring
O='/mnt/project-files/israeli-50k-sheets/'; P='/mnt/project-files/border-alternatives/'
T=np.load(O+'scripts/band_points.npy',allow_pickle=True).item()
YEAR={'Eilat_26-I-II_1992':1992,'Beer_Ora_25-IV_1987':1987,'Yotvata_25-II_1990':1990,'Arvat_Yafruk_24-IV_1972':1972,
      'Beer_Menuha_24-II_1973':1973,'Ramat_Zofar_22-IV_1972':1972,'Ein_Yahav_22-II_1984':1984}
HE={'Eilat_26-I-II_1992':'אילת 26-I,II (1992)','Beer_Ora_25-IV_1987':'באר אורה 25-IV (1987)','Yotvata_25-II_1990':'יטבתה 25-II (1990)',
    'Arvat_Yafruk_24-IV_1972':'ערבת יפרוק 24-IV (1972)','Beer_Menuha_24-II_1973':'באר מנוחה 24-II (1973)','Ramat_Zofar_22-IV_1972':'רמת צופר 22-IV (1972)',
    'Ein_Yahav_22-II_1984':'עין יהב 22-II (1984)'}
rows=[]
for n,p in T.items():
    p=p[np.argsort(-p[:,1])]                       # N->S
    from scipy.signal import medfilt
    for _ in range(2):
        xm=medfilt(p[:,0],31); p=p[np.abs(p[:,0]-xm)<60]   # drop sheet-edge / hand-drawing artefacts
    if n.startswith('Arvat_Yafruk'): p=p[p[:,1]<459450]   # hand-drawn circle + frame at the top edge
    L=LineString(p).simplify(5)
    rows.append({'sheet':n,'sheet_he':HE[n],'year':YEAR[n],'period':'1984-1992' if YEAR[n]>=1984 else '1972-1973','geometry':L})
sheets=gpd.GeoDataFrame(rows,crs=2039)
sheets['ymax']=sheets.geometry.bounds.maxy; sheets=sheets.sort_values('ymax',ascending=False).drop(columns='ymax')
# continuous ceasefire line N->S (join sheet pieces end-to-start)
coords=[c for g in sheets.geometry for c in g.coords]
CF=LineString(coords)
sheets.to_file(O+'ceasefire_line_50k_sheets.gpkg',layer='by_sheet',driver='GPKG')
gpd.GeoDataFrame({'name':['Ceasefire line on Israeli 1:50,000 sheets (1972-1992)'],'name_he':['קו הפסקת האש לפי גיליונות 1:50,000 ישראליים (1972–1992)'],
                  'length_km':[round(CF.length/1000,1)]},geometry=[CF],crs=2039).to_file(O+'ceasefire_line_50k_sheets.gpkg',layer='ceasefire_line',driver='GPKG')
def piece(y_top,y_bot):
    out=[]
    for _,r in sheets.iterrows():
        # extend each sheet piece to meet the next sheet (close the seam) using the continuous line CF
        b=r.geometry.bounds; g=CF.intersection(box(0,max(y_bot,b[1]-400 if b[1]>384500 else b[1]),1e7,min(y_top,b[3]))) if False else r.geometry.intersection(box(0,y_bot,1e7,y_top))
        if g.is_empty: continue
        for q in getattr(g,'geoms',[g]):
            if q.length>30:
                c=list(q.coords); c=c if c[0][1]>c[-1][1] else c[::-1]; out.append((r.sheet,r.period,c))
    out.sort(key=lambda t:-t[2][0][1]); return out
# alt 8 original pieces
old=gpd.read_file(P+'Border_alternative_7_Sharon_line.gpkg',layer='alt7_sharon_line_by_source')
PRE={'trail_sheet14_1993','trail_sheet17_1991','yahel_before_treaty','yotvata_before_treaty'}
SRC_HE={'trail_sheet14_1993':'מפת סימון שבילים 14 (אוקטובר 1993)','trail_sheet17_1991':'מפת סימון שבילים 17 (נובמבר 1991)',
        'yahel_before_treaty':'מפת יהל "לפני ההסכם"','yotvata_before_treaty':'מפת יטבתה "לפני ההסכם"','armistice_line_gap':'קו שביתת הנשק (השלמה, אין מקור)'}
segs=[]
for _,r in old.iterrows():
    c=list(r.geometry.coords); c=c if c[0][1]>c[-1][1] else c[::-1]
    if r.source in PRE or (r.source=='armistice_line_gap' and c[-1][1]>530000):
        segs.append((r.source,SRC_HE[r.source],c)); continue
    y_top,y_bot=c[0][1],c[-1][1]
    pcs=piece(y_top,y_bot)
    covered=sum(abs(p[2][0][1]-p[2][-1][1]) for p in pcs)
    if covered<0.8*(y_top-y_bot): print('WARN incomplete',r.source,y_top,y_bot,covered)
    for sh,per,cc in pcs: segs.append(('sheet50k_'+sh,'גיליון 1:50,000 '+HE[sh]+' – קו הפסקת האש',cc))
segs.sort(key=lambda t:-t[2][0][1])
full=LineString([q for _,_,c in segs for q in c])
g=gpd.GeoDataFrame({'source':[s for s,_,_ in segs],'source_he':[h for _,h,_ in segs],'length_km':[round(LineString(c).length/1000,2) for *_,c in segs]},
                   geometry=[LineString(c) for *_,c in segs],crs=2039)
G=O+'Border_alternative_8_v2_with_50k_sheets.gpkg'
g.to_file(G,layer='alt8_v2_by_source',driver='GPKG')
gpd.GeoDataFrame({'name':['Alt 8 v2 - official Israeli line before the treaty (trail maps 1991/93 + Israeli 1:50,000 sheets 1972-1992)'],
                  'name_he':['חלופה 8 (גרסה ב) – הקו הרשמי הישראלי טרם ההסכם: מפות סימון שבילים 1991/1993, מפות יהל ויטבתה, והשלמה מגיליונות 1:50,000 ישראליים (1972–1992)'],
                  'length_km':[round(full.length/1000,1)]},geometry=[full],crs=2039).to_file(G,layer='alt8_v2',driver='GPKG')
# junction jumps
J=[]
for (s1,_,c1),(s2,_,c2) in zip(segs[:-1],segs[1:]):
    J.append((s1,s2,round(Point(c1[-1]).distance(Point(c2[0])))))
summ={'length_km':round(full.length/1000,1),'by_source_km':g.groupby('source').length_km.sum().round(1).to_dict(),'junction_jumps_m':J,
      'ceasefire_line_km':round(CF.length/1000,1)}
json.dump(summ,open(O+'alt8_v2_summary.json','w'),ensure_ascii=False,indent=1)
print(json.dumps(summ,ensure_ascii=False,indent=1))
