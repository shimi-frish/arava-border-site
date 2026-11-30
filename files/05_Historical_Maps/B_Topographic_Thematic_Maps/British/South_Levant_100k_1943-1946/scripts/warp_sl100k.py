# Georeference a South Levant 1:100,000 sheet (1943-46): auto-detected 1-km Palestine-grid nodes (EPSG:28191)
# -> thin-plate spline -> ITM (EPSG:2039), 10 m, JPEG GeoTIFF + mask, masked to the sheet neatline.
# args: SRC GCPS.npy OUT.tif lon0 lat0 lon1 lat1 (sheet neatline, Palestine 1923 geographic EPSG:4281) [Emin]
import numpy as np, rasterio, sys, json
from rasterio.transform import from_origin
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import map_coordinates
from pyproj import Transformer
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
SRC,GCP,OUT=sys.argv[1:4]; lo0,la0,lo1,la1=map(float,sys.argv[4:8]); EMIN=float(sys.argv[8]) if len(sys.argv)>8 else -1e9
tg=Transformer.from_crs(28191,4281,always_xy=True)
g=np.load(GCP); P=g[:,:2]*1000
rx=RBFInterpolator(P,g[:,2],kernel='thin_plate_spline',smoothing=20.0)
ry=RBFInterpolator(P,g[:,3],kernel='thin_plate_spline',smoothing=20.0)
res=np.hypot(rx(P)-g[:,2],ry(P)-g[:,3])
# hold-out check: every 10th node
ho=np.arange(len(g))%10==0
rx2=RBFInterpolator(P[~ho],g[~ho,2],kernel='thin_plate_spline',smoothing=20.0)
ry2=RBFInterpolator(P[~ho],g[~ho,3],kernel='thin_plate_spline',smoothing=20.0)
hres=np.hypot(rx2(P[ho])-g[ho,2],ry2(P[ho])-g[ho,3])
# px per metre
pxm=np.median(np.hypot(np.diff(g[:,2]),np.diff(g[:,3]))[np.abs(np.diff(g[:,0]))+np.abs(np.diff(g[:,1]))==1])/1000
print('fit rms m',round(np.sqrt((res**2).mean())/pxm,1),' holdout rms m',round(np.sqrt((hres**2).mean())/pxm,1),' max',round(hres.max()/pxm,1))
img=np.asarray(Image.open(SRC).convert('RGB'))
t=Transformer.from_crs(28191,2039,always_xy=True); ti=Transformer.from_crs(2039,28191,always_xy=True)
e0,e1=P[:,0].min()-3000,P[:,0].max()+3000; n0,n1=P[:,1].min()-3000,P[:,1].max()+3000
cx,cy=t.transform([e0,e1,e0,e1],[n0,n0,n1,n1])
RES=10.0
x0=np.floor(min(cx)/RES)*RES; x1=np.ceil(max(cx)/RES)*RES; y0=np.floor(min(cy)/RES)*RES; y1=np.ceil(max(cy)/RES)*RES
W=int((x1-x0)/RES); H=int((y1-y0)/RES); print('out',W,H)
step=20
gx=np.arange(0,W+step,step); gy=np.arange(0,H+step,step)
GX,GY=np.meshgrid(x0+(gx+0.5)*RES, y1-(gy+0.5)*RES)
pe,pn=ti.transform(GX.ravel(),GY.ravel()); Q=np.c_[pe,pn]
mx=rx(Q).reshape(GX.shape); my=ry(Q).reshape(GX.shape)
lo,la=tg.transform(pe,pn)
ins=((lo>=lo0)&(lo<=lo1)&(la>=la0)&(la<=la1)&(pe>=EMIN)).reshape(GX.shape).astype(np.float32)
rr,cc=np.mgrid[0:H,0:W].astype(np.float32); rr/=step; cc/=step
MX=map_coordinates(mx,[rr,cc],order=1); MY=map_coordinates(my,[rr,cc],order=1); IN=map_coordinates(ins,[rr,cc],order=1)>0.5; del rr,cc
# trim to rows/cols with data
ys=np.where(IN.any(1))[0]; xs=np.where(IN.any(0))[0]
a,b,c,d=ys[0],ys[-1]+1,xs[0],xs[-1]+1
MX,MY,IN=MX[a:b,c:d],MY[a:b,c:d],IN[a:b,c:d]
out=np.zeros((3,)+MX.shape,np.uint8)
for k in range(3): out[k]=map_coordinates(img[...,k],[MY,MX],order=1,cval=0); out[k][~IN]=0
with rasterio.Env(GDAL_TIFF_INTERNAL_MASK=True):
    with rasterio.open(OUT,'w',driver='GTiff',width=out.shape[2],height=out.shape[1],count=3,dtype='uint8',crs='EPSG:2039',
        transform=from_origin(x0+c*RES,y1-a*RES,RES,RES),compress='JPEG',jpeg_quality=88,photometric='YCBCR',tiled=True,blockxsize=256,blockysize=256) as dd:
        dd.write(out); dd.write_mask(IN)
with rasterio.Env(GDAL_TIFF_INTERNAL_MASK=True):
    with rasterio.open(OUT,'r+') as dd: dd.build_overviews([2,4,8,16],rasterio.enums.Resampling.average)
json.dump({'n_gcps':int(len(g)),'fit_rms_m':float(np.sqrt((res**2).mean())/pxm),'holdout_rms_m':float(np.sqrt((hres**2).mean())/pxm),'holdout_max_m':float(hres.max()/pxm),'res_m':RES},open(OUT+'.info.json','w'),indent=1)
print('ok')
