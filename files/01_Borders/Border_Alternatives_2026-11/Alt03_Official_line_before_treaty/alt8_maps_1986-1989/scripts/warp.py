# Warp the 4 scans to ITM (EPSG:2039) GeoTIFFs, 10 m, using the cubic grid model + interpolated node residuals.
import sys, pickle, numpy as np, rasterio
sys.path.insert(0,'/mnt/project-files/israeli-maps-1987-1989/scripts')
from gridfit import fwd
from PIL import Image
from scipy.interpolate import griddata
from scipy.ndimage import map_coordinates, zoom
from rasterio.transform import from_origin
Image.MAX_IMAGE_PIXELS=None
P='/mnt/project-files/israeli-maps-1987-1989/'; O=P+'georef/'
import os; os.makedirs(O,exist_ok=True)
MAPS={'trail_Negev_North_East_1986-87':('nne_fit.pkl',(150,188,1010,1056)),
      'trail_Har_HaNegev_East_1989':('hhn_fit.pkl',(138,175,966,1021)),
      'Paran_24-I-II_50k_1987-88':('paran_fit.pkl',(140,170,960,980)),
      'trail_Eilat_area_1989':('eilat_fit.pkl',(127,161,877,929))}
for name,(pk,(E0,E1,N0,N1)) in MAPS.items():
    if len(sys.argv)>1 and name not in sys.argv[1:]: continue
    m,K,r,keep=pickle.load(open(P+'scripts/'+pk,'rb')); Kk=K[keep]
    px,py=fwd(m,Kk[:,0],Kk[:,1]); rx=Kk[:,2]-px; ry=Kk[:,3]-py
    R=10; X0=(E0+50)*1000; Y1=(N1-500)*1000; W=int((E1-E0)*100); H=int((N1-N0)*100)
    c=10   # coarse factor (100 m)
    xs=X0+(np.arange(0,W,c)+0.5)*R; ys=Y1-(np.arange(0,H,c)+0.5)*R
    XX,YY=np.meshgrid(xs,ys); E=XX/1000-50; N=YY/1000+500
    u,v=fwd(m,E.ravel(),N.ravel())
    du=griddata(Kk[:,:2],rx,np.c_[E.ravel(),N.ravel()],'linear',fill_value=0); dv=griddata(Kk[:,:2],ry,np.c_[E.ravel(),N.ravel()],'linear',fill_value=0)
    U=(u+du).reshape(XX.shape); V=(v+dv).reshape(XX.shape)
    U=zoom(U,c,order=1)[:H,:W]; V=zoom(V,c,order=1)[:H,:W]
    rgb=np.asarray(Image.open(P+'src_scans/'+name+'.jpg').convert('RGB'))
    out=np.stack([map_coordinates(rgb[...,b],[V,U],order=1,cval=255) for b in range(3)]).astype(np.uint8)
    # keep only the map face: within 0.75 km of a detected grid node (drops legend, margins, insets on the blank Jordan side)
    from scipy.spatial import cKDTree
    d,_=cKDTree(Kk[:,:2]).query(np.c_[E.ravel(),N.ravel()]); from scipy.ndimage import binary_fill_holes
    face=zoom(binary_fill_holes(d.reshape(E.shape)<=1.2).astype(np.uint8),c,order=0)[:H,:W].astype(bool)
    out[:,~face]=255
    with rasterio.open(O+name+'_ITM.tif','w',driver='GTiff',width=W,height=H,count=3,dtype='uint8',crs='EPSG:2039',
                       transform=from_origin(X0,Y1,R,R),compress='JPEG',jpeg_quality=85,photometric='YCBCR',tiled=True) as d:
        d.write(out); d.build_overviews([2,4,8,16]); 
    print(name,W,H,flush=True)
