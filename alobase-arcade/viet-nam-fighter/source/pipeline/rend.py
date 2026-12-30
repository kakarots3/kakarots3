# Tiny software rasteriser + pixel-art shader (numba). Outputs palette-ramped sprites with outlines.
import numpy as np, numba as nb
@nb.njit(cache=True,fastmath=True)
def raster(P,N,R,T,MT,W,H):
    # P: screen x,y,depth (depth larger=farther); N normals; R rest coords; T tris; MT mat per tri
    Z=np.full((H,W),1e9,np.float32); M=np.full((H,W),-1,np.int16)
    NO=np.zeros((H,W,3),np.float32); RO=np.zeros((H,W,3),np.float32)
    for t in range(T.shape[0]):
        a,b,c=T[t]; ax,ay,az=P[a];bx,by,bz=P[b];cx,cy,cz=P[c]
        x0=max(0,int(np.floor(min(ax,bx,cx))));x1=min(W-1,int(np.ceil(max(ax,bx,cx))))
        y0=max(0,int(np.floor(min(ay,by,cy))));y1=min(H-1,int(np.ceil(max(ay,by,cy))))
        d=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(d)<1e-9: continue
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                u=((by-cy)*(x-cx)+(cx-bx)*(y-cy))/d; v=((cy-ay)*(x-cx)+(ax-cx)*(y-cy))/d; w=1-u-v
                if u<-1e-4 or v<-1e-4 or w<-1e-4: continue
                z=u*az+v*bz+w*cz
                if z<Z[y,x]:
                    Z[y,x]=z;M[y,x]=MT[t]
                    for k in range(3):
                        NO[y,x,k]=u*N[a,k]+v*N[b,k]+w*N[c,k]; RO[y,x,k]=u*R[a,k]+v*R[b,k]+w*R[c,k]
    return Z,M,NO,RO
@nb.njit(cache=True,fastmath=True)
def zonly(P,T,W,H):
    Z=np.full((H,W),1e9,np.float32)
    for t in range(T.shape[0]):
        a,b,c=T[t]; ax,ay,az=P[a];bx,by,bz=P[b];cx,cy,cz=P[c]
        d=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(d)<1e-9: continue
        for y in range(max(0,int(min(ay,by,cy))),min(H-1,int(max(ay,by,cy))+1)+1):
            for x in range(max(0,int(min(ax,bx,cx))),min(W-1,int(max(ax,bx,cx))+1)+1):
                u=((by-cy)*(x-cx)+(cx-bx)*(y-cy))/d; v=((cy-ay)*(x-cx)+(ax-cx)*(y-cy))/d; w=1-u-v
                if u<-1e-3 or v<-1e-3 or w<-1e-3: continue
                z=u*az+v*bz+w*cz
                if z<Z[y,x]: Z[y,x]=z
    return Z
@nb.njit(cache=True)
def vnorm(V,T):
    N=np.zeros_like(V)
    for t in range(T.shape[0]):
        a,b,c=T[t]; n=np.cross(V[b]-V[a],V[c]-V[a]); N[a]+=n;N[b]+=n;N[c]+=n
    for i in range(len(N)):
        l=np.sqrt((N[i]**2).sum())+1e-12; N[i]/=l
    return N
def nz(v): v=np.array(v,float); return v/np.linalg.norm(v)
BAY=np.array([[0,2],[3,1]])/4.0-0.375
def hexrgb(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
# light dirs in world (x fwd/right on screen, y away from camera, z up)
KEY=nz([0.45,-0.75,0.85]); FILL=nz([-0.6,-0.6,0.1]); RIM=nz([-0.55,0.75,0.55])
def shade(V,T,MT,R,mats,W=320,H=256,ox=160,oy=236,px=108.,ss=3,flip=False):
    """V world verts. returns RGBA uint8 (H,W,4)"""
    N=vnorm(V,T)
    tilt=0.10
    S=np.empty_like(V); S[:,0]=(ox+V[:,0]*px)*ss; S[:,1]=(oy-(V[:,2]*np.cos(tilt)+V[:,1]*np.sin(tilt)*0.6)*px)*ss; S[:,2]=V[:,1]-V[:,2]*0.0
    Z,M,NO,RO=raster(S,N,R,T,MT,W*ss,H*ss)
    # normals: two-sided toward the camera (-y)
    l=np.linalg.norm(NO,axis=2,keepdims=True)+1e-9; NO/=l
    back=NO[...,1:2]>0.15; NO=np.where(back&(np.abs(NO[...,1:2])>0.35),-NO,NO)
    # shadow map from key light
    up=nz(np.cross(KEY,[0,1,0])); rt=np.cross(up,KEY); sp=70.
    LP=np.stack([V@rt*sp+300,V@up*sp+300,-(V@KEY)],1); LZ=zonly(LP,T,600,600)
    yy,xx=np.mgrid[0:H*ss,0:W*ss]; wx=(xx/ss-ox)/px; wy=Z; wz=((oy-yy/ss)/px-wy*np.sin(tilt)*0.6)/np.cos(tilt)
    WP=np.stack([wx,np.where(M>=0,wy,0),wz],-1)+NO*0.012
    lx=np.clip((WP@rt*sp+300).astype(int),0,599); ly=np.clip((WP@up*sp+300).astype(int),0,599)
    sh=(-(WP@KEY)-LZ[ly,lx])<0.018
    nk=np.clip(NO@KEY,0,1)*sh; nf=np.clip(NO@FILL,0,1); nr=np.clip(NO@RIM,0,1)**2
    lum=0.13+0.60*nk+0.15*nf+0.09*(NO[...,2]*0.5+0.5)
    # reduce
    Mb=M.reshape(H,ss,W,ss).transpose(0,2,1,3).reshape(H,W,ss*ss)
    cov=(Mb>=0).sum(2); alpha=cov>=(ss*ss+1)//2
    nm=len(mats); cnt=np.zeros((H,W,nm),np.int16)
    for i in range(nm): cnt[...,i]=(Mb==i).sum(2)*(mats[i].get('w',1))
    mid=cnt.argmax(2)
    sel=(Mb==mid[...,None]); sn=sel.sum(2)+1e-6
    def red(a):
        b=a.reshape(H,ss,W,ss).transpose(0,2,1,3).reshape(H,W,ss*ss); return (b*sel).sum(2)/sn
    L=red(lum); RM=red(nr); Zr=red(np.where(M>=0,Z,0)); Ro=np.stack([red(RO[...,k]) for k in range(3)],-1); NY=red(NO[...,1]); NX=red(NO[...,0]); NZ=red(NO[...,2])
    out=np.zeros((H,W,4),np.uint8)
    by=np.tile(BAY,(H//2+1,W//2+1))[:H,:W]
    # inner contour lines: pixel is behind a neighbour by > thr
    Zp=np.where(alpha,Zr,9.); edge=np.zeros((H,W),bool)
    for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
        Zs=np.roll(Zp,(dy,dx),(0,1)); As=np.roll(alpha,(dy,dx),(0,1))
        edge|=alpha&As&(Zr-Zs>0.055)
    for i,m in enumerate(mats):
        q=alpha&(mid==i)
        if not q.any(): continue
        ramp=np.array([hexrgb(c) for c in m['ramp']]); n=len(ramp)
        v=L[q].copy()
        if 'spec' in m: v+=m['spec']*np.clip(NX[q]*0.35-NY[q]*0.72+NZ[q]*0.6,0,1)**12
        t=np.clip(v*1.12-0.08,0,0.999)*n
        t=t+by[q]*m.get('dith',0.22)
        if 'tex' in m:
            d=m['tex'](Ro[q]); 
            if isinstance(d,tuple): d,alt=d
            else: alt=None
            t=t+d
        else: alt=None
        k=np.clip(np.floor(t),0,n-1).astype(int)
        k=np.where(edge[q],np.maximum(0,np.minimum(k,1)-0),k)
        col=ramp[k]
        if alt is not None:
            mask,rn=alt; r2=np.array([hexrgb(c) for c in rn]); k2=np.clip(np.floor(t/n*len(r2)),0,len(r2)-1).astype(int); col=np.where(mask[:,None],r2[k2],col)
        rim=(RM[q]>0.30)&(~edge[q])
        if m.get('rim'): col=np.where(rim[:,None],col*0.35+hexrgb(m['rim'])*0.65,col)
        out[q,:3]=np.clip(col,0,255); out[q,3]=255
    # silhouette outline (outside)
    a=alpha; o=np.zeros_like(a)
    for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)): o|=np.roll(a,(dy,dx),(0,1))
    o&=~a; out[o]=[22,14,28,255]
    return out
