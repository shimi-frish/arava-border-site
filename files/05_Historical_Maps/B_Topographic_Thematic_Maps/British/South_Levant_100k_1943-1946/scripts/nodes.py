# detect Palestine-grid (2 km) intersections on a South Levant 1:100k sheet
# args: key path bx0 by0 bx1 by1 (thumb 1600px coords of neatline) km_width
import sys, json, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks
Image.MAX_IMAGE_PIXELS=None
key, path = sys.argv[1], sys.argv[2]; bx0,by0,bx1,by1,km = map(float,sys.argv[3:8])
im0=Image.open(path); W,H=im0.size; s=W/1600.0
pxkm_full=(bx1-bx0)*s/km
f=max(1,int(round(pxkm_full/60)))
Hf,Wf=(H//f)*f,(W//f)*f
dark=np.zeros((Hf//f,Wf//f),np.float32)
st=f*200
for y in range(0,Hf,st):
    a=np.asarray(im0.crop((0,y,Wf,min(Hf,y+st)))).astype(np.int16)
    g=a.sum(2)/3; sat=a.max(2)-a.min(2)
    dm=((g<145)&(sat<80)).astype(np.float32)
    h=dm.shape[0]//f
    dark[y//f:y//f+h]=dm[:h*f].reshape(h,f,Wf//f,f).max(axis=(1,3))
    del a,g,sat,dm
k=s/f
X0,Y0,X1,Y1=[int(v*k) for v in (bx0+6,by0+6,bx1-6,by1-6)]
sp=pxkm_full/f
def comb(p, off):
    p=p-gaussian_filter1d(p,sp/2)
    pk,_=find_peaks(p,distance=sp*0.7,prominence=np.percentile(p,90)*0.5)
    pk=pk.astype(float)
    # robust comb fit
    best=None
    for d in np.linspace(sp*0.95,sp*1.05,41):
        ph=np.angle(np.exp(2j*np.pi*pk/d).sum())*d/(2*np.pi)
        fr=((pk-ph)/d); err=np.abs(fr-np.round(fr))
        sc=(err<0.08).sum()
        if best is None or sc>best[0]: best=(sc,d,ph)
    _,d,ph=best
    i0=int(np.ceil((0-ph)/d)); i1=int(np.floor((len(p)-1-ph)/d))
    return [off+ph+i*d for i in range(i0,i1+1)], d
vx,dx=comb(dark[Y0:Y1,X0:X1].sum(0),X0)
hy,dy=comb(dark[Y0:Y1,X0:X1].sum(1),Y0)
print(key,'f',f,'sp',round(sp,1),'dx',round(dx,1),'dy',round(dy,1),'nv',len(vx),'nh',len(hy))
hw=int(sp*0.3)
nodes=[]
for j,y in enumerate(hy):
    for i,x in enumerate(vx):
        ci,ri=int(round(x)),int(round(y))
        if ri-hw<0 or ci-hw<0 or ri+hw>=dark.shape[0] or ci+hw>=dark.shape[1]: continue
        w=dark[ri-hw:ri+hw+1, ci-hw:ci+hw+1]
        res=[]
        for ax in (0,1):
            p=gaussian_filter1d(w.sum(ax),1.0)
            c=int(np.argmax(p))
            if p[c]<0.45*(2*hw+1) or abs(c-hw)>hw*0.8: res=None; break
            lo,hi=max(0,c-3),min(len(p),c+4); q=p[lo:hi]
            res.append(lo+(q*np.arange(len(q))).sum()/q.sum())
        if res is None: continue
        nodes.append([i,j,(ci-hw+res[0]+0.5)*f-0.5,(ri-hw+res[1]+0.5)*f-0.5])
nodes=np.array(nodes)
print('nodes',len(nodes),'of',len(vx)*len(hy))
np.save(f'/tmp/claude-0/s/{key}_nodes_raw.npy',nodes)
# overlay preview on thumb with indices
t=Image.open(f'/tmp/claude-0/s/{key}_t.jpg').convert('RGB'); d=ImageDraw.Draw(t); ts=t.size[0]/W
for i,j,x,y in nodes:
    d.ellipse([x*ts-3,y*ts-3,x*ts+3,y*ts+3],outline=(0,200,0),width=2)
for i,x in enumerate(vx): d.text((x/k*1+0, by0-40),str(i),fill=(255,0,255))
for j,y in enumerate(hy): d.text((bx0-40, y/k),str(j),fill=(255,0,255))
t.save(f'/tmp/claude-0/s/{key}_ov.jpg',quality=85)
