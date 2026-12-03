# Semi-automatic georef of a scanned map with a printed 1-km old-Israeli grid.
# Start from a rough affine, detect every grid intersection by BFS (local prediction from detected neighbours),
# then fit a cubic polynomial (E,N)->(px,py). ITM = old grid + 50 km E, -500 km N.
import numpy as np, json, sys
from PIL import Image
from scipy.ndimage import uniform_filter1d
from collections import deque
Image.MAX_IMAGE_PIXELS=None
def load_dark(path):
    g=np.asarray(Image.open(path).convert('L')).astype(np.float32)
    return np.clip(175-g,0,None)
def detect(dark,x,y,ppk,dirx,diry,half=0.3,arm=0.35):
    """find intersection near (x,y): vertical line = integrate along diry over +-arm, search across dirx +-half"""
    H,W=dark.shape; n=int(arm*ppk); s=int(half*ppk)
    ts=np.arange(-n,n+1); off=np.arange(-s,s+1)
    def prof(a,b):  # a=search direction, b=integration direction
        X=x+off[:,None]*a[0]+ts[None,:]*b[0]; Y=y+off[:,None]*a[1]+ts[None,:]*b[1]
        X=np.clip(np.round(X).astype(int),0,W-1); Y=np.clip(np.round(Y).astype(int),0,H-1)
        p=dark[Y,X]
        p=np.where(np.abs(ts)[None,:]<0.04*ppk,np.nan,p)   # ignore centre
        return uniform_filter1d(np.nanmean(p,1),3)
    pv=prof(dirx,diry); ph=prof(diry,dirx)
    iv=np.argmax(pv); ih=np.argmax(ph)
    okv=pv[iv]>np.median(pv)+6 and pv[iv]>1.6*np.median(pv)+2
    okh=ph[ih]>np.median(ph)+6 and ph[ih]>1.6*np.median(ph)+2
    if not(okv and okh): return None
    dv=off[iv]; dh=off[ih]
    return (x+dv*dirx[0]+dh*diry[0], y+dv*dirx[1]+dh*diry[1])
def run(path,E_rng,N_rng,anchor,ppk_x,ppk_y,valid=None):
    dark=load_dark(path); H,W=dark.shape
    (E0,N0,x0,y0)=anchor
    found={}
    q=deque([(E0,N0,x0,y0)]); seen={(E0,N0)}
    while q:
        E,N,px,py=q.popleft()
        # local direction from neighbours
        dx=np.array([ppk_x,0.]); dy=np.array([0.,-ppk_y])
        nb=[(e,n) for e in (E-1,E+1) for n in (N,) if (e,n) in found]+[(e,n) for e in (E,) for n in (N-1,N+1) if (e,n) in found]
        if (E+1,N) in found and (E,N) in found: pass
        r=detect(dark,px,py,(ppk_x+ppk_y)/2,dx/np.linalg.norm(dx),dy/np.linalg.norm(dy))
        if r is None: continue
        if valid is not None and not valid(r[0],r[1]): continue
        found[(E,N)]=r
        for de,dn in ((1,0),(-1,0),(0,1),(0,-1)):
            e,n=E+de,N+dn
            if (e,n) in seen or not(E_rng[0]<=e<=E_rng[1] and N_rng[0]<=n<=N_rng[1]): continue
            # predict from local neighbours: use found(E,N) + step estimated from found pairs
            sx=np.array([ppk_x,0.]); sy=np.array([0.,-ppk_y])
            if (E-de,N-dn) in found and (de,dn)!=(0,0):
                prev=found[(E-de,N-dn)]; step=np.array(r)-np.array(prev)
            else:
                step=sx*de+sy*dn
            p=np.array(r)+step
            if not(0<=p[0]<W and 0<=p[1]<H): continue
            seen.add((e,n)); q.append((e,n,p[0],p[1]))
    return found
def fit(found,deg=3,thr_px=None):
    K=np.array([[e,n,x,y] for (e,n),(x,y) in found.items()],float)
    e0,n0=K[:,0].mean(),K[:,1].mean()
    def T(E,N):
        a=(np.asarray(E)-e0)/10; b=(np.asarray(N)-n0)/10
        return np.vstack([a**i*b**j for i in range(deg+1) for j in range(deg+1-i)]).T
    keep=np.ones(len(K),bool)
    for it in range(5):
        cx,*_=np.linalg.lstsq(T(K[keep,0],K[keep,1]),K[keep,2],rcond=None)
        cy,*_=np.linalg.lstsq(T(K[keep,0],K[keep,1]),K[keep,3],rcond=None)
        r=np.hypot(T(K[:,0],K[:,1])@cx-K[:,2],T(K[:,0],K[:,1])@cy-K[:,3])
        thr=max(3*np.median(r[keep]),3); keep=r<thr
    return dict(cx=cx.tolist(),cy=cy.tolist(),e0=e0,n0=n0,deg=deg),K,r,keep
def fwd(m,E,N):
    a=(np.asarray(E,float)-m['e0'])/10; b=(np.asarray(N,float)-m['n0'])/10; d=m['deg']
    T=np.vstack([a.ravel()**i*b.ravel()**j for i in range(d+1) for j in range(d+1-i)]).T
    return (T@m['cx']).reshape(np.shape(E)),(T@m['cy']).reshape(np.shape(E))

def homog(src,dst):
    A=[]
    for (x,y),(u,v) in zip(src,dst):
        A+= [[x,y,1,0,0,0,-u*x,-u*y,-u],[0,0,0,x,y,1,-v*x,-v*y,-v]]
    _,_,Vt=np.linalg.svd(np.array(A,float)); return Vt[-1].reshape(3,3)/Vt[-1][-1]
def run2(path,anchors,E_rng,N_rng,valid=None,halves=(0.25,0.15,0.1,0.08),degs=(1,2,3,3),verbose=True):
    dark=load_dark(path); H,W=dark.shape
    Hm=homog([(a[0],a[1]) for a in anchors],[(a[2],a[3]) for a in anchors])
    def pred0(E,N):
        p=Hm@np.vstack([E,N,np.ones_like(E)]); return p[0]/p[2],p[1]/p[2]
    pred=pred0
    EE,NN=np.meshgrid(np.arange(E_rng[0],E_rng[1]+1),np.arange(N_rng[0],N_rng[1]+1)); EE=EE.ravel().astype(float); NN=NN.ravel().astype(float)
    m=None
    for half,deg in zip(halves,degs):
        X,Y=pred(EE,NN)
        # local directions from model
        X1,_=pred(EE+0.1,NN); _,Y1=pred(EE,NN+0.1)
        X1b,Y1b=pred(EE+0.1,NN); X2b,Y2b=pred(EE,NN+0.1)
        found={}
        for e,n,x,y,ax,ay,bx,by in zip(EE,NN,X,Y,X1b-X,Y1b-Y,X2b-X,Y2b-Y):
            if not(5<x<W-5 and 5<y<H-5): continue
            if valid is not None and not valid(x,y): continue
            ppk=np.hypot(ax,ay)*10
            r=detect(dark,x,y,ppk,np.array([ax,ay])/np.hypot(ax,ay),np.array([bx,by])/np.hypot(bx,by),half=half)
            if r is not None: found[(int(e),int(n))]=r
        m,K,r,keep=fit(found,deg=deg)
        pred=lambda E,N,m=m: fwd(m,E,N)
        ppk=np.hypot(*np.subtract(fwd(m,np.array([E_rng[0]+1.0]),np.array([N_rng[0]+1.0])),fwd(m,np.array([E_rng[0]+0.0]),np.array([N_rng[0]+1.0])))).item()
        if verbose: print(f' half {half} deg {deg}: nodes {len(found)} kept {keep.sum()} rms {np.sqrt(np.mean(r[keep]**2))/ppk*1000:.0f} m  med {np.median(r[keep])/ppk*1000:.0f} m')
    m['ppk']=ppk; return m,K,r,keep
