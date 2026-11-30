# 2026-11-30: replace one explainer column (argv: key, gpkg rel. to border-alternatives, layer) and recompute pairwise + vs-1994 stats (logic of comp2.py)
import geopandas as gpd, numpy as np, pandas as pd, json
from shapely.geometry import LineString
P='/mnt/project-files/border-alternatives/'
import sys
COLK,SRC,LAY=sys.argv[1],sys.argv[2],sys.argv[3]   # e.g. 3 alt3_buffer_in/alt3_buffer_in.gpkg alt3_valley_centre_buffer_in
g=gpd.read_file(P+SRC,layer=LAY).to_crs(2039).geometry.union_all()
def xs(u,N,ref=None):
    i=u.intersection(LineString([(150000,N),(300000,N)]))
    if i.is_empty: return np.nan
    pts=[p.x for p in getattr(i,'geoms',[i]) if p.geom_type=='Point'] or [c[0] for gg in getattr(i,'geoms',[i]) for c in gg.coords]
    if ref is None or np.isnan(ref): return np.median(pts)
    return min(pts,key=lambda x:abs(x-ref))
df=pd.read_csv('alts9_x_per_250m.csv',dtype={'N':int}); df.columns=[str(c) for c in df.columns]
df[COLK]=[xs(g,N,r) for N,r in zip(df.N,df['6'])]
df.to_csv('alts9_x_per_250m.csv',index=False)
J=json.load(open('alts9_compare.json'))
ks=['6','1','2','3','4','5','7','7a','8']; ks=[k for k in ['1','2','3','4','5','6','7','7a','8']]
pairs=[]
for i,a in enumerate(ks):
    for b in ks[i+1:]:
        d=(df[a]-df[b]).dropna().abs()
        pairs.append(dict(a=a,b=b,n=len(d),median=round(d.median()),mean=round(d.mean()),std=round(d.std()),p90=round(d.quantile(.9)),signed_median=round((df[a]-df[b]).dropna().median())))
S={}
for k in ks:
    if k=='6': continue
    d=(df[k]-df['6']).dropna()
    S[k]=dict(n=len(d),median_abs_m=round(d.abs().median()),mean_abs_m=round(d.abs().mean()),std_abs_m=round(d.abs().std()),median_m=round(d.median()),
      max_east_m=round(d.max()),max_west_m=round(d.min()),within500_pct=round((d.abs()<=500).mean()*100,1),
      area_east_km2=round(d.clip(lower=0).sum()*250/1e6,1),area_west_km2=round(-d.clip(upper=0).sum()*250/1e6,1))
J['vs1994']=S; J['pairs']=pairs
json.dump(J,open('alts9_compare.json','w'),ensure_ascii=False,indent=1)
pd.DataFrame(pairs).to_csv('alts9_pairwise.csv',index=False)
print(pd.DataFrame(S).T)
# matrix of pairwise medians + row stats (diagonal excluded)
ks=['1','2','3','4','5','6','7','7a','8']
M=pd.DataFrame(0.0,index=ks,columns=ks)
for p in pairs: M.loc[p['a'],p['b']]=M.loc[p['b'],p['a']]=p['median']
M.to_csv('alts9_matrix_median.csv')
R=pd.DataFrame({k:dict(row_median=round(M.loc[k].drop(k).median()),row_mean=round(M.loc[k].drop(k).mean()),row_std=round(M.loc[k].drop(k).std())) for k in ks}).T
R.to_csv('alts9_row_stats.csv'); print(R)
