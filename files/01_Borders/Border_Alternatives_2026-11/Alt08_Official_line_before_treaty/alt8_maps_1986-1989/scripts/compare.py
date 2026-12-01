import pickle, numpy as np, pandas as pd, geopandas as gpd, shapely
from shapely.geometry import LineString, Point
P='/mnt/project-files/israeli-maps-1987-1989/'; W='/tmp/claude-0/newmaps/'
B=pickle.load(open(W+'band_pts.pkl','rb'))
A8=gpd.read_file('/mnt/project-files/israeli-50k-sheets/Border_alternative_8_v2_with_50k_sheets.gpkg',layer='alt8_v2').geometry.iloc[0]
A8=shapely.line_merge(A8) if A8.geom_type!='LineString' else A8
SRC=gpd.read_file('/mnt/project-files/israeli-50k-sheets/Border_alternative_8_v2_with_50k_sheets.gpkg',layer='alt8_v2_by_source')
B94=gpd.read_file('/mnt/project-files/border-map/border1994.geojson').to_crs(2039).union_all()
def xat(g,y):
    i=g.intersection(LineString([(1e5,y),(3e5,y)])); return [p.x for p in getattr(i,'geoms',[i]) if not i.is_empty and p.geom_type=='Point']
HE={'trail_Negev_North_East_1986-87':'צפון הנגב–מזרח (1986–87)','trail_Har_HaNegev_East_1989':'הר הנגב–מזרח (1989)',
    'Paran_24-I-II_50k_1987-88':'פארן 24-I,II (1987–88)','trail_Eilat_area_1989':'אזור אילת (1989)'}
rows=[]; feats=[]
for k,a in B.items():
    a=a[np.argsort(-a[:,1])]
    # split where gap > 300 m
    br=np.where(np.diff(a[:,1])<-300)[0]+1
    parts=[p for p in np.split(a,br) if len(p)>5]
    for p in parts: feats.append({'map':k,'map_he':HE[k],'length_km':round(LineString(p[:,:2]).length/1000,2),'geometry':LineString(p[:,:2])})
    for x,y,_ in a[::25]:
        xa=xat(A8,y); xc=xat(B94,y)
        if not xa: continue
        xa=min(xa,key=lambda v:abs(v-x)); s=SRC.geometry.distance(Point(xa,y)).idxmin()
        rows.append({'map':k,'N':y,'dx_alt8':x-xa,'dx_1994':(x-min(xc,key=lambda v:abs(v-x))) if xc else np.nan,'alt8_src':SRC.source[s]})
g=gpd.GeoDataFrame(feats,crs=2039); g.to_file(P+'ceasefire_line_maps_1986-1989.gpkg',layer='by_map',driver='GPKG')
df=pd.DataFrame(rows); df.to_csv(P+'compare_alt8_per_250m.csv',index=False)
print(g[['map','length_km']].to_string()); print('gaps',[(f['map'],) for f in feats][:0])
def st(s): return pd.Series({'n_km':len(s)/4,'med_dx':round(s.dx_alt8.median()),'med|dx|':round(s.dx_alt8.abs().median()),'p90|dx|':round(s.dx_alt8.abs().quantile(.9)),'max|dx|':round(s.dx_alt8.abs().max()),'med|dx94|':round(s.dx_1994.abs().median()),'alt8_med|dx94|':np.nan})
print(df.groupby(['map','alt8_src']).apply(st).to_string())
