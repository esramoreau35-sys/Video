import numpy as np, subprocess, sys, json
F,TRACK,OUT=sys.argv[1:4]; STRENGTH=float(sys.argv[4]) if len(sys.argv)>4 else 0.38
W,H=720,1184
pos=np.array(json.load(open(TRACK))['pos'],float)  # N,2,2
N=len(pos)
# lissage temporel des positions (moyenne glissante 5 images)
k=np.ones(5)/5
sm=pos.copy()
for e in range(2):
    for c in range(2):
        p=np.pad(pos[:,e,c],2,mode='edge'); sm[:,e,c]=np.convolve(p,k,'valid')
def gk(s):
    r=int(3*s)+1; x=np.arange(-r,r+1); g=np.exp(-x*x/(2*s*s)); return g/g.sum()
def blur(a,s):
    g=gk(s); r=len(g)//2
    a=np.pad(a,r,mode='edge')
    a=np.apply_along_axis(lambda v:np.convolve(v,g,'valid'),0,a)
    return np.apply_along_axis(lambda v:np.convolve(v,g,'valid'),1,a)
def maxf(a):
    p=np.pad(a,1,mode='edge'); out=a.copy()
    for dy in (0,1,2):
        for dx in (0,1,2): out=np.maximum(out,p[dy:dy+a.shape[0],dx:dx+a.shape[1]])
    return out
dec=subprocess.Popen(['ffmpeg','-v','error','-i',F,'-vf','scale=in_color_matrix=bt709:in_range=pc:out_range=pc','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:in_range=pc:out_range=tv',
    '-c:v','libx264','-crf','12','-preset','medium','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',OUT],stdin=subprocess.PIPE)
RX,RY=44,32
for i in range(N):
    buf=dec.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    img=np.frombuffer(buf,np.uint8).reshape(H,W,3).astype(np.float32)
    (lx,ly),(rx,ry)=sm[i]
    ang=np.arctan2(ry-ly,rx-lx)
    ca,sa=np.cos(ang),np.sin(ang)
    for (ex,ey) in sm[i]:
        x0,y0=int(ex)-RX,int(ey)-RY
        crop=img[y0:y0+2*RY,x0:x0+2*RX]
        yy,xx=np.mgrid[0:2*RY,0:2*RX].astype(np.float32)
        dx=xx+x0-ex; dy=yy+y0-ey
        u= dx*ca+dy*sa; v=-dx*sa+dy*ca      # repère aligné sur l'axe des yeux
        v=v+2.0                              # centre légèrement sous le pli
        ell=(u/27)**2+(v/15)**2
        m=np.clip((1.25-ell)/0.5,0,1)        # ellipse douce
        upper=1/(1+np.exp(v/2.5))            # paupière supérieure surtout
        m=m*(0.25+0.75*upper)
        R,G,B=crop[...,0],crop[...,1],crop[...,2]
        L=0.299*R+0.587*G+0.114*B
        Lb=blur(L,5)
        dark=np.clip((Lb-L-2)/22,0,1)
        notiris=np.clip(1-(B-R+4)/14,0,1)     # l'iris bleu/gris n'est pas assombri
        d=maxf(dark*notiris)                 # épaissit d'un pixel, comme un cil fin
        d=blur(d,0.8)
        f=1-STRENGTH*d*m
        out=crop*f[...,None]
        img[y0:y0+2*RY,x0:x0+2*RX]=out
    enc.stdin.write(np.clip(img+0.5,0,255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print('done',i+1)
