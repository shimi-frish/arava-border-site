# Georef v2: homography from the 4 map-frame corners (read off the scans; frame = exact old-grid km values).
# Replaces the comb/affine v1 (scale wrong on several sheets). ITM = old Israeli grid + (50 km E, -500 km N).
import numpy as np, json
from PIL import Image
from scipy.ndimage import map_coordinates
import rasterio
from rasterio.transform import from_origin
Image.MAX_IMAGE_PIXELS=None
D='/root/.claude/uploads/8a8b4055-416a-5cbc-8406-e05581ae039e/'; O='/mnt/project-files/israeli-50k-sheets/georef/'
# name: file, (E0,E1,N0,N1), corners px TL,TR,BL,BR
C={'Eilat_26-I-II_1992':('bf48a318-1_00062.jpg',(130,152,877,900),[(607,578),(4986,585),(598,5210),(4984,5193)]),
   'Beer_Ora_25-IV_1987':('9c3e5df5-1_00061.jpg',(140,160,900,920),[(601,773),(4573,805),(580,4789),(4554,4815)]),
   'Yotvata_25-II_1990':('6c646982-1_00059.jpg',(140,160,920,940),[(570,479),(4546,489),(571,4521),(4548,4521)]),
   'Arvat_Yafruk_24-IV_1972':('39127066-1_13668.jpg',(160,180,940,960),[(424,844),(3559,850),(415,3994),(3551,4003)]),
   'Beer_Menuha_24-II_1973':('a0ca5f00-1_21543.jpg',(160,180,960,980),[(433,894),(3571,884),(434,4043),(3572,4026)]),
   'Ramat_Zofar_22-IV_1972':('5095c72e-1_21533.jpg',(160,180,980,1000),[(442,832),(3580,831),(438,3980),(3575,3981)]),
   'Ein_Yahav_22-II_1984':('286b449e-1_00004.jpg',(160,180,1000,1020),[(559,760),(4533,769),(548,4777),(4522,4785)])}
def homog(src,dst):
    A=[]
    for (x,y),(u,v) in zip(src,dst):
        A+= [[x,y,1,0,0,0,-u*x,-u*y,-u],[0,0,0,x,y,1,-v*x,-v*y,-v]]
    _,_,Vt=np.linalg.svd(np.array(A,float)); return Vt[-1].reshape(3,3)/Vt[-1][-1]
def apply(H,x,y):
    p=H@np.vstack([x,y,np.ones_like(x)]); return p[0]/p[2],p[1]/p[2]
res={}
for name,(f,(E0,E1,N0,N1),px) in C.items():
    H=homog([(E0,N1),(E1,N1),(E0,N0),(E1,N0)],px); res[name]={'H':H.tolist(),'ext':[E0,E1,N0,N1]}
    R=10; X0=(E0+50)*1000; X1=(E1+50)*1000; Y0=(N0-500)*1000; Y1=(N1-500)*1000
    if name.startswith('Yotvata'): X1=211.8e3
    xs=np.arange(X0+R/2,X1,R); ys=np.arange(Y1-R/2,Y0,-R); XX,YY=np.meshgrid(xs,ys)
    u,v=apply(H,((XX-50000)/1000).ravel(),((YY+500000)/1000).ravel())
    rgb=np.asarray(Image.open(D+f).convert('RGB'))
    out=np.stack([map_coordinates(rgb[...,b],[v.reshape(XX.shape),u.reshape(XX.shape)],order=1,cval=255) for b in range(3)]).astype(np.uint8)
    if name.startswith('Yotvata'): out[:,(XX>210000)&(YY<436000)]=255
    with rasterio.open(O+name+'_ITM.tif','w',driver='GTiff',width=len(xs),height=len(ys),count=3,dtype='uint8',crs='EPSG:2039',
                       transform=from_origin(X0,Y1,R,R),compress='DEFLATE',predictor=2,tiled=True) as d: d.write(out)
    print(name,'ok')
json.dump(res,open(O+'homography_corners.json','w'),indent=1)
