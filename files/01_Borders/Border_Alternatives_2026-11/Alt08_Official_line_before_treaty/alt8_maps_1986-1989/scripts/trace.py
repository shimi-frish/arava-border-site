# Trace west (Israeli) edge of the purple "קו הפסקת האש 1967" band on the 4 maps (1986-89), compare to alt 8 v2 and 1994.
import sys, pickle, json, numpy as np, geopandas as gpd, shapely
sys.path.insert(0,'/mnt/project-files/israeli-maps-1987-1989/scripts')
from gridfit import fwd
from PIL import Image
from scipy import ndimage as ndi
from scipy.signal import medfilt
from scipy.interpolate import griddata
from shapely.geometry import LineString, box
Image.MAX_IMAGE_PIXELS=None
P='/mnt/project-files/israeli-maps-1987-1989/'; S=P+'src_scans/'; W='/tmp/claude-0/newmaps/'
ONLY=sys.argv[1:]
MAPS={'trail_Negev_North_East_1986-87':('nne_fit.pkl',(1010,1056)),
      'trail_Har_HaNegev_East_1989':('hhn_fit.pkl',(966,1020)),
      'Paran_24-I-II_50k_1987-88':('paran_fit.pkl',(960,980)),
      'trail_Eilat_area_1989':('eilat_fit.pkl',(877,929))}
A8=gpd.read_file('/mnt/project-files/israeli-50k-sheets/Border_alternative_8_v2_with_50k_sheets.gpkg',layer='alt8_v2').geometry.iloc[0]
A8=shapely.line_merge(A8) if A8.geom_type!='LineString' else A8
def xat(geom,y):
    i=geom.intersection(LineString([(100000,y),(300000,y)]))
    pts=[p.x for p in getattr(i,'geoms',[i]) if not i.is_empty and p.geom_type=='Point']
    return pts
def make_px(m,K,r,keep):
    # polynomial + linear interpolation of residuals at grid nodes
    Kk=K[keep]; px,py=fwd(m,Kk[:,0],Kk[:,1]); rx=Kk[:,2]-px; ry=Kk[:,3]-py
    def f(E,N):
        x,y=fwd(m,E,N)
        dx=griddata(Kk[:,:2],rx,np.c_[E,N],'linear',fill_value=0); dy=griddata(Kk[:,:2],ry,np.c_[E,N],'linear',fill_value=0)
        return x+dx,y+dy
    return f
out={}
for name,(pk,(N0,N1)) in MAPS.items():
    if ONLY and name not in ONLY: continue
    m,K,r,keep=pickle.load(open(W+pk,'rb')); f=make_px(m,K,r,keep)
    im=np.asarray(Image.open(S+name+'.jpg').convert('RGB')).astype(np.float32)/255
    R,G,B=im[...,0],im[...,1],im[...,2]
    mx=im.max(-1); mn=im.min(-1); s=(mx-mn)/(mx+1e-6)
    if name.startswith(('trail_Har','trail_Eilat')):   # lighter pink / hatched purple band
        viol=((R-G)>0.07)&((B-G)>0.03)&(s>0.10)&(mx<0.97)
        viol=ndi.binary_closing(ndi.binary_opening(viol,np.ones((2,2))),np.ones((7,7)))
    else:
        viol=((B-G)>0.10)&((R-G)>0.06)&(s>0.20)&(mx<0.95)
        viol=ndi.binary_opening(viol,np.ones((2,2)))
    del im,R,G,B,mx,mn,s
    pts=[]
    for Nk in np.arange(N0+0.01,N1,0.01):
        Ni=(Nk-500)*1000; xs=xat(A8,Ni)
        if not xs: continue
        Ek=np.median(xs)/1000-50
        Es=np.arange(Ek-2.0,Ek+2.0,0.004)
        xi,yi=f(Es,np.full_like(Es,Nk)); xi=np.round(xi).astype(int); yi=np.round(yi).astype(int)
        ok=(xi>=0)&(xi<viol.shape[1])&(yi>=0)&(yi<viol.shape[0])
        v=np.zeros(len(Es),bool); v[ok]=viol[yi[ok],xi[ok]]
        idx=np.nonzero(v)[0]
        if len(idx)<4: continue
        cl=np.split(idx,np.where(np.diff(idx)>12)[0]+1)       # gaps >48 m split clusters
        cl=[c for c in cl if len(c)>=8]                        # band >= ~32 m wide
        if not cl: continue
        c=max(cl,key=len)
        pts.append(((Es[c[0]]+50)*1000,Ni,len(c)*4,(Es[c[-1]]+50)*1000))
    Pn=np.array(pts)
    if len(Pn)<30: print(name,'few',len(Pn)); continue
    x=Pn[:,0]; xm=medfilt(x,51); g=np.abs(x-xm)<100; Pn=Pn[g]; x=medfilt(Pn[:,0],15)
    out[name]=np.c_[x,Pn[:,1],Pn[:,2]]
    d=np.array([x_-np.median(xat(A8,y_)) for x_,y_ in zip(x[::10],Pn[::10,1])])
    print(f'{name}: pts {len(Pn)} N {Pn[:,1].min()/1000:.1f}-{Pn[:,1].max()/1000:.1f} band width med {np.median(Pn[:,2]):.0f} m; dx vs alt8 med {np.median(d):.0f} |dx| med {np.median(np.abs(d)):.0f} p90 {np.percentile(np.abs(d),90):.0f}',flush=True)
old=pickle.load(open(W+'band_pts.pkl','rb')) if ONLY else {}
old.update(out); pickle.dump(old,open(W+'band_pts.pkl','wb'))
