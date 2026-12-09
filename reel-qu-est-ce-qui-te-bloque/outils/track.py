import numpy as np, subprocess, sys, json
from numpy.lib.stride_tricks import sliding_window_view as swv
F=sys.argv[1]; out=sys.argv[2]
W,H=720,1184
raw=subprocess.run(['ffmpeg','-v','error','-i',F,'-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W)
N=len(fr); print('frames',N)
REF=300; eyes0=[(243,461),(354,423)]
tw,th=36,22  # half sizes
def ncc_search(img,tpl,cx,cy,r):
    x0,y0=cx-tw-r,cy-th-r
    reg=img[y0:y0+2*th+2*r+1, x0:x0+2*tw+2*r+1].astype(np.float32)
    win=swv(reg,(2*th+1,2*tw+1))
    t=tpl-tpl.mean(); t/=np.linalg.norm(t)+1e-6
    wm=win.mean(axis=(2,3),keepdims=True); wc=win-wm
    num=(wc*t).sum(axis=(2,3)); den=np.sqrt((wc**2).sum(axis=(2,3)))+1e-6
    s=num/den; iy,ix=np.unravel_index(np.argmax(s),s.shape)
    return cx+ix-r, cy+iy-r, float(s[iy,ix])
def patch(img,cx,cy): return img[cy-th:cy+th+1,cx-tw:cx+tw+1].astype(np.float32)
pos=np.zeros((N,2,2)); score=np.zeros((N,2))
for e,(cx,cy) in enumerate(eyes0):
    pos[REF,e]=(cx,cy); score[REF,e]=1
    reft=patch(fr[REF],cx,cy)
    for direction in (1,-1):
        x,y=cx,cy; tpl=reft.copy()
        i=REF+direction
        while 0<=i<N:
            # search vs running template (frame-to-frame), then blend
            x2,y2,s=ncc_search(fr[i],tpl,x,y,14)
            x,y=x2,y2
            pos[i,e]=(x,y); score[i,e]=s
            tpl=0.7*tpl+0.3*patch(fr[i],x,y) if s>0.6 else tpl
            i+=direction
json.dump({'pos':pos.tolist(),'score':score.tolist()},open(out,'w'))
print('min score',score.min(axis=0), (score<0.6).sum(axis=0))
