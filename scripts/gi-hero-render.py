import sys, subprocess, numpy as np, math
from PIL import Image
W,H=int(sys.argv[1]),int(sys.argv[2]); out=sys.argv[3]; crf=sys.argv[4]
FPS=60; HOLD=1.85; TR=0.95; STAG=0.035
BG=np.array([29,28,31],np.float32)
names=['mac','phones','display']
L={}
for n in names:
    a=np.asarray(Image.open(f'L_{n}_{W}.png')).astype(np.float32)/255.
    rgb=a[...,:3]*a[...,3:4]   # premultiplied
    L[n]=(np.concatenate([rgb,a[...,3:4]],2), a.shape[1], a.shape[0])
def bez(x1,y1,x2,y2):
    ts=np.linspace(0,1,4001); bx=3*(1-ts)**2*ts*x1+3*(1-ts)*ts**2*x2+ts**3; by=3*(1-ts)**2*ts*y1+3*(1-ts)*ts**2*y2+ts**3
    return lambda u: float(np.interp(min(1,max(0,u)),bx,by))
ease=bez(0.7,0,0.12,1)   # quick, decisive push with a long soft settle
SEG=HOLD+TR; DUR=SEG*3
D=W*0.86
CY=H*0.5
def xs(t):
    """centre x of each device at time t (loop: mac -> phones -> display -> mac)"""
    t%=DUR; pos={}
    i=int(t//SEG); lt=t-i*SEG
    cur=names[i]; nxt=names[(i+1)%3]
    if lt<HOLD: pos[cur]=0.0
    else:
        u=lt-HOLD
        Dp=max((L[cur][1]+L[nxt][1])/2+W*0.10, W/2+L[cur][1]/2+W*0.10)   # one strip; the outgoing device always clears the frame
        pos[cur]=-Dp*ease((u+STAG)/TR)
        pos[nxt]=Dp*(1-ease(u/TR))
    # the device that arrived at the start of this segment during the previous transition's tail is cur (already 0)
    return pos
def comp(frame,t):
    for n,x in xs(t).items():
        arr,w,h=L[n]
        cx=W/2+x; x0=cx-w/2; y0=CY-h/2
        ix=math.floor(x0); fx=x0-ix; iy=round(y0)
        src=arr
        if fx>1e-3:   # subpixel: linear blend of two integer shifts
            s=np.zeros((h,w+1,4),np.float32); s[:,:w]+=src*(1-fx); s[:,1:]+=src*fx; src=s
        sh,sw=src.shape[:2]
        a0=max(0,ix); a1=min(W,ix+sw); 
        if a1<=a0: continue
        b0=max(0,iy); b1=min(H,iy+sh)
        sub=src[b0-iy:b1-iy, a0-ix:a1-ix]
        dst=frame[b0:b1,a0:a1]
        dst*= (1-sub[...,3:4]); dst+=sub[...,:3]
ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
 "-c:v","libx264","-preset","slow","-tune","animation","-crf",crf,"-pix_fmt","yuv420p","-profile:v","high","-g",str(FPS*2),"-movflags","+faststart",out],stdin=subprocess.PIPE)
N=round(DUR*FPS); base=np.empty((H,W,3),np.float32)
def speed(t):
    p1=xs(t); p2=xs(t+1/FPS)
    return max([abs(p2[k]-p1[k]) for k in p1 if k in p2]+[0])
for k in range(N):
    t=k/FPS
    v=speed(t); ns=1 if v<0.75 else min(24,int(math.ceil(v*0.5/3)))   # 180° shutter, one sample per ~3 px of travel
    acc=np.zeros((H,W,3),np.float32)
    for j in range(ns):
        ts=t+(j+0.5)/ns*0.5/FPS-0.25/FPS if ns>1 else t
        base[:]=BG/255.; comp(base,ts); acc+=base
    fr=np.clip(acc/ns*255+0.5,0,255).astype(np.uint8)
    ff.stdin.write(fr.tobytes())
    if k==0: Image.fromarray(fr).save(out+'.poster.png')
    if k%60==0: print(k,ns,flush=True)
ff.stdin.close(); ff.wait()
