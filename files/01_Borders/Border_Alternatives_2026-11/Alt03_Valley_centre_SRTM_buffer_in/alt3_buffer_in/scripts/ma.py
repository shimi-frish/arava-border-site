import geopandas as gpd, numpy as np, networkx as nx, rasterio.features as rf
from rasterio.transform import from_origin
from skimage.morphology import medial_axis
from shapely.geometry import LineString, Point
V='/mnt/project-files/valley-final/Arava_valley_final_2026-11-17.gpkg'
P=gpd.read_file(V,layer='valley_polygon_auto_rule').geometry.iloc[0]
R=20.0; x0,y0,x1,y1=P.bounds; x0-=200;y0-=200;x1+=200;y1+=200
W=int((x1-x0)/R)+1; H=int((y1-y0)/R)+1; T=from_origin(x0,y1,R,R)
M=rf.rasterize([(P,1)],out_shape=(H,W),transform=T).astype(bool)
sk,dist=medial_axis(M,return_distance=True)
print('pixels',M.sum(),'skel',sk.sum(),'max half-width km',dist.max()*R/1000)
ys,xs=np.nonzero(sk); idx={(y,x):i for i,(y,x) in enumerate(zip(ys,xs))}
G=nx.Graph()
for (y,x),i in idx.items():
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if (dy or dx) and (y+dy,x+dx) in idx: G.add_edge(i,idx[(y+dy,x+dx)],weight=np.hypot(dy,dx))
def to_xy(i): return x0+(xs[i]+.5)*R, y1-(ys[i]+.5)*R
# endpoints: skeleton nodes closest to the southernmost and northernmost polygon vertices
c=np.array(P.exterior.coords); s=c[c[:,1].argmin()]; n=c[c[:,1].argmax()]
XY=np.array([to_xy(i) for i in range(len(xs))])
comp=max(nx.connected_components(G),key=len)
ci=np.array(sorted(comp))
a=ci[np.argmin(np.hypot(*(XY[ci]-s).T))]; b=ci[np.argmin(np.hypot(*(XY[ci]-n).T))]
path=nx.shortest_path(G,a,b,weight='weight')
L=LineString([to_xy(i) for i in path]).simplify(R)
# extend to the polygon tips (medial axis stops short of a pointed end)
print('south tip',s,'north tip',n,'line len km',L.length/1000)
hw=np.array([dist[ys[i],xs[i]]*R for i in path])
np.save('halfwidth.npy',hw)
g=gpd.GeoDataFrame({'name':['חלופה 3: קו מרכז העמק לפי SRTM – כיווץ פנימי (Buffer In) של התיחום הסופי'],'method':['medial axis = locus where repeated inward buffers collapse; raster 20 m']},geometry=[L],crs=32636)
g.to_file('alt3_buffer_in.gpkg',layer='alt3_valley_centre_buffer_in',driver='GPKG')
# inward buffer rings for illustration
rings=[]
for d in range(1000,int(dist.max()*R),1000):
    b_=P.buffer(-d)
    if not b_.is_empty: rings.append((d,b_))
gpd.GeoDataFrame({'d_m':[d for d,_ in rings]},geometry=[g_ for _,g_ in rings],crs=32636).to_file('alt3_buffer_in.gpkg',layer='inward_buffers_1km',driver='GPKG')
print('rings',len(rings))
