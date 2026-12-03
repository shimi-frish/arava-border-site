# Trace the ceasefire line ("קו הפסקת האש", purple band) on the 7 uploaded 1:50,000 sheets.
# The boundary is the solid dark violet edge line on the WEST (Israeli) side of the hatched band.
import numpy as np, json, sqlite3
from PIL import Image
from scipy.signal import medfilt
from scipy import ndimage as ndi
import shapely.wkb as w
from shapely.geometry import LineString
from shapely.ops import unary_union, linemerge
Image.MAX_IMAGE_PIXELS=None
D='/root/.claude/uploads/8a8b4055-416a-5cbc-8406-e05581ae039e/'
O='/mnt/project-files/israeli-50k-sheets/'
A=json.load(open(O+'georef/homography_corners.json'))
FILES={'Eilat_26-I-II_1992':'bf48a318-1_00062.jpg','Beer_Ora_25-IV_1987':'9c3e5df5-1_00061.jpg','Yotvata_25-II_1990':'6c646982-1_00059.jpg',
 'Arvat_Yafruk_24-IV_1972':'39127066-1_13668.jpg','Beer_Menuha_24-II_1973':'a0ca5f00-1_21543.jpg','Ramat_Zofar_22-IV_1972':'5095c72e-1_21533.jpg','Ein_Yahav_22-II_1984':'286b449e-1_00004.jpg'}
EXT={'Eilat_26-I-II_1992':(130,152,877,900),'Beer_Ora_25-IV_1987':(140,160,900,920),'Yotvata_25-II_1990':(140,161.7,920,940),
 'Arvat_Yafruk_24-IV_1972':(160,180,940,960),'Beer_Menuha_24-II_1973':(160,180,960,980),'Ramat_Zofar_22-IV_1972':(160,180,980,1000),'Ein_Yahav_22-II_1984':(160,180,1000,1020)}
c=sqlite3.connect('/mnt/project-files/border-alternatives/Border_alternative_7_Sharon_line.gpkg')
L=[]
for g, in c.execute('select geom from alt7_sharon_line_by_source order by fid'):
    env=(g[3]>>1)&7; L.append(w.loads(bytes(g[8+[0,32,48,48,64][env]:])))
ALT8=unary_union(L)
def ref_x(N_itm):   # mean x of alt8 near northing
    from shapely.geometry import box
    seg=ALT8.intersection(box(0,N_itm-150,1e7,N_itm+150))
    if seg.is_empty: return None
    return (seg.bounds[0]+seg.bounds[2])/2
out={}
for name,f in FILES.items():
    M=np.array(A[name]['H'])
    im=np.asarray(Image.open(D+f).convert('RGB')).astype(np.float32)/255
    R,G,B=im[...,0],im[...,1],im[...,2]
    mx=im.max(-1); mn=im.min(-1); s=(mx-mn)/(mx+1e-6)
    # violet: blue & red above green, blue >= red-ish, fairly dark
    viol=((B-G)>0.07)&((R-G)>0.02)&(s>0.18)&(mx<0.80)
    viol=ndi.binary_opening(viol,np.ones((2,2)))
    E0,E1,N0,N1=EXT[name]; pts=[]
    for Nk in np.arange(N0+0.01,N1,0.01):          # every 10 m of old-grid northing
        Ni=(Nk-500)*1000; xr=ref_x(Ni)
        if xr is None: continue
        Ek=xr/1000-50
        # corridor +-1.8 km along this northing line in scan coords
        Es=np.arange(max(E0,Ek-1.8),min(E1,Ek+1.8),0.004)
        if len(Es)<10: continue
        P=M@np.vstack([Es,np.full_like(Es,Nk),np.ones_like(Es)])
        xi=np.round(P[0]/P[2]).astype(int); yi=np.round(P[1]/P[2]).astype(int)
        ok=(xi>=0)&(xi<im.shape[1])&(yi>=0)&(yi<im.shape[0])
        v=np.zeros(len(Es),bool); v[ok]=viol[yi[ok],xi[ok]]
        idx=np.nonzero(v)[0]
        if len(idx)==0: continue
        runs=np.split(idx,np.where(np.diff(idx)>3)[0]+1)
        runs=[r_ for r_ in runs if len(r_)>=2]
        if not runs: continue
        # band = longest run cluster; take the west edge of the widest cluster (solid line + hatch)
        clusters=np.split(idx,np.where(np.diff(idx)>40)[0]+1)   # gaps >160 m separate clusters
        cl=max(clusters,key=len)
        if len(cl)<4: continue
        pts.append(((Es[cl[0]]+50)*1000,(Nk-500)*1000,len(cl)*4))
    P=np.array(pts)
    if len(P)<20: print(name,'few points',len(P)); continue
    x=P[:,0].copy(); xm=medfilt(x,51); good=np.abs(x-xm)<120
    P=P[good]; x=medfilt(P[:,0],21)
    out[name]=np.c_[x,P[:,1]]
    d=[]
    for X,Y in out[name][::20]:
        r=ref_x(Y); d.append(X-r if r else np.nan)
    d=np.array(d); print(name,len(P),'N',round(P[:,1].min()/1000,1),'-',round(P[:,1].max()/1000,1),'band width med m',np.median(P[:,2]),'dx vs alt8 median',round(np.nanmedian(d)),'p90 |dx|',round(np.nanpercentile(np.abs(d),90)))
np.save(O+'scripts/band_points.npy',out,allow_pickle=True)
