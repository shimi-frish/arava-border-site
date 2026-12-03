# summary of the rebuilt alt 7 vs armistice line, vs previous alt 7, vs 1994 (from explainer col 6)
import geopandas as gpd,numpy as np,pandas as pd,json
from shapely.geometry import LineString
B='/mnt/project-files/border-alternatives/'; U='/mnt/user-data/uploads/Israel-Jordan-Arava/'
r=lambda f,l=None: gpd.read_file(f,layer=l).to_crs(2039).geometry.union_all()
new=r(B+'alt7_settlement/Border_alternative_7_Sharon_line_settlement.gpkg','alt7_settlement_line')
old=r(B+'backup_before_alt7_on_50k_2026-11-30/alt7_settlement/Border_alternative_7_Sharon_line_settlement.gpkg','alt7_settlement_line')
arm=r(U+'01_Borders/Armistice_line_hist_maps_grid_ITM.gpkg')
E=pd.read_csv(B+'explainer/alts9_x_per_250m.csv').set_index('N')['6']
def xs(u,N,ref):
    i=u.intersection(LineString([(150000,N),(300000,N)]))
    if i.is_empty: return np.nan
    p=[g.x for g in getattr(i,'geoms',[i]) if g.geom_type=='Point'] or [c[0] for g in getattr(i,'geoms',[i]) for c in g.coords]
    return min(p,key=lambda v:abs(v-ref))
rows=[]
for N in np.arange(385000,540001,250):
    a=xs(arm,N,0) if False else None
    i=arm.intersection(LineString([(150000,N),(300000,N)]))
    if i.is_empty: continue
    p=[g.x for g in getattr(i,'geoms',[i]) if g.geom_type=='Point']; a=np.median(p)
    rows.append(dict(N=N,arm=a,new=xs(new,N,a),old=xs(old,N,a),b94=E.get(N,np.nan)))
D=pd.DataFrame(rows).dropna(subset=['arm','new','old']); d=D.new-D.arm
S=dict(n=len(D),length_km=round(new.length/1000,1),new_minus_arm_median_m=round(d.median()),share_east_gt100m_pct=round(100*(d>100).mean(),1),max_east_m=round(d.max()),
 area_east_of_arm_km2=round(d.clip(lower=0).sum()*250/1e6,1),area_west_of_arm_km2=round(-d.clip(upper=0).sum()*250/1e6,1),
 new_vs_1994_median_abs_m=round((D.new-D.b94).abs().median()),new_vs_prev7_median_abs_m=round((D.new-D.old).abs().median()),
 new_vs_prev7_p90_abs_m=round((D.new-D.old).abs().quantile(.9)),share_changed_gt50m_pct=round(100*((D.new-D.old).abs()>50).mean(),1),
 prev7_area_east_of_arm_km2=round((D.old-D.arm).clip(lower=0).sum()*250/1e6,1),prev7_area_west_of_arm_km2=round(-(D.old-D.arm).clip(upper=0).sum()*250/1e6,1),
 note='2026-11-30: base map line = alt 8 v2 (Israeli 1:50k sheets 1972-1992 replace the armistice-line fill, 64 km); field-zone push unchanged')
prev=json.load(open(B+'backup_before_alt7_on_50k_2026-11-30/alt7_settlement/alt7_new_summary.json')); S['timeline']=prev['timeline']
json.dump(S,open(B+'alt7_settlement/alt7_new_summary.json','w'),indent=1); D.to_csv(B+'alt7_settlement/alt7_new_offsets_per_250m.csv',index=False)
print(json.dumps({k:v for k,v in S.items() if k!='timeline'},indent=0))
