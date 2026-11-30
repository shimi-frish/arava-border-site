# Rebuild alt 7 (settlement/agriculture line) on the completed alt 8 v2 map line (2026-11-30).
# Same algorithm as build7b.py: map line, pushed east to the eastern edge of the Israeli field zone where the zone touches the line.
import geopandas as gpd,numpy as np,sys
from shapely.geometry import LineString
B='/mnt/project-files/border-alternatives/'
G7=B+'alt7_settlement/Border_alternative_7_Sharon_line_settlement.gpkg'
Z=gpd.read_file(G7,layer='israeli_zone_east_of_armistice').geometry.iloc[0]
def xs(u,N):
    i=u.intersection(LineString([(150000,N),(300000,N)]))
    if i.is_empty: return []
    out=[]
    for g in getattr(i,'geoms',[i]):
        out+= [g.x] if g.geom_type=='Point' else [c[0] for c in g.coords]
    return out
def build(base):
    ys=np.arange(base.bounds[1]+1,base.bounds[3]-1,25.0); pts=[];src=[]
    for y in ys:
        xo=xs(base,y)
        if not xo: continue
        x=min(xo,key=lambda v:abs(v-np.median(xo)))
        zx=xs(Z,y); s='map_line'
        if zx and max(zx)>x and min(zx)<x+50: x=max(zx); s='fields'
        pts.append((x,y)); src.append(s)
    L=LineString(pts).simplify(10)
    segs=[];cur=[pts[0]];cs=src[0]
    for p,s in zip(pts[1:],src[1:]):
        cur.append(p)
        if s!=cs: segs.append((cs,LineString(cur))); cur=[p]; cs=s
    if len(cur)>1: segs.append((cs,LineString(cur)))
    return L,segs,src
if __name__=='__main__':
    basef=sys.argv[1]; out=sys.argv[2]
    base=gpd.read_file(basef,layer='alt7_sharon_line').to_crs(2039).geometry.iloc[0]
    L,segs,src=build(base)
    print('len km',round(L.length/1000,1),'fields km',round(sum(g.length for s,g in segs if s=='fields')/1000,1))
    gpd.GeoDataFrame({'name':['alt7_sharon_line_settlement']},geometry=[L],crs=2039).to_file(out,layer='alt7_settlement_line',driver='GPKG')
    gpd.GeoDataFrame({'source':[s for s,_ in segs]},geometry=[g for _,g in segs],crs=2039).to_file(out,layer='alt7_settlement_line_by_source',driver='GPKG')
