import numpy as np, json
from pyproj import Transformer
t=Transformer.from_crs(4281,28191,always_xy=True)
S={'0003':(8000,100,160,35,29+40/60,2),'0007':(8000,80,105,35,30+40/60,2),'0008':(16663,140,255,35,30+57.025/60,4),
   '0011':(14729,57,125,35,30+20/60,4),'0015':(15776,98,160,35,30,4),'0020':(14718,262,150,35+41.45/60,33,4)}
out={}
for k,(W,fx,fy,lon,lat,f) in S.items():
    n=np.load(f'/tmp/claude-0/s/{k}_nodes_raw.npy'); s=W/1600
    E0,N0=t.transform(lon,lat); E0/=1000; N0/=1000
    # px per km (full) from robust spacing
    cx=np.array([np.median(n[n[:,0]==i,2]) for i in range(int(n[:,0].max())+1) if (n[:,0]==i).sum()>3])
    ci=np.array([i for i in range(int(n[:,0].max())+1) if (n[:,0]==i).sum()>3])
    ry=np.array([np.median(n[n[:,1]==j,3]) for j in range(int(n[:,1].max())+1) if (n[:,1]==j).sum()>3])
    rj=np.array([j for j in range(int(n[:,1].max())+1) if (n[:,1]==j).sum()>3])
    px=np.polyfit(ci,cx,1); py=np.polyfit(rj,ry,1)
    pk=px[0]  # full px per km
    eA=E0+(px[1]-fx*s)/pk; nA=N0-(py[1]-fy*s)/py[0]
    eL=round(eA); nL=round(nA)
    print(k,'col0 E est',round(eA,2),'->',eL,' row0 N est',round(nA,2),'->',nL,' px/km',round(pk,1),round(py[0],1))
    E=(eL+n[:,0])*1000; N=(nL-n[:,1])*1000
    # robust quadratic fit E,N -> px
    def A(E,N):
        e=(E-E.mean())/1e4 if False else (E-150000)/1e4; m=(N)/1e4
        return np.c_[np.ones_like(e),e,m,e*e,e*m,m*m]
    keep=np.ones(len(n),bool)
    for it in range(6):
        M=A(E[keep],N[keep]); cxf=np.linalg.lstsq(M,n[keep,2],rcond=None)[0]; cyf=np.linalg.lstsq(M,n[keep,3],rcond=None)[0]
        r=np.hypot(A(E,N)@cxf-n[:,2],A(E,N)@cyf-n[:,3])
        thr=max(3*np.median(r[keep])*1.4826,0.08*pk)
        keep=r<thr
    rm=r[keep]
    print('   inliers',keep.sum(),'/',len(n),' rms px',round(np.sqrt((rm**2).mean()),2),' = m',round(np.sqrt((rm**2).mean())/pk*1000,1),' max m',round(rm.max()/pk*1000,1))
    g=np.c_[E[keep]/1000,N[keep]/1000,n[keep,2],n[keep,3]]
    np.save(f'/tmp/claude-0/s/{k}_gcps.npy',g)
    out[k]={'col0E':eL,'row0N':nL,'n':int(keep.sum()),'rms_m':float(np.sqrt((rm**2).mean())/pk*1000),'pxkm':float(pk)}
json.dump(out,open('/tmp/claude-0/s/fit_summary.json','w'),indent=1)
