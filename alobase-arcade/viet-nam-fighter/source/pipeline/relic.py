import numpy as np
from PIL import Image
a=np.asarray(Image.open('st/relic.png').convert('RGB')).astype(float);H,W=a.shape[:2];print(W,H);bg=np.median(a[3:12,3:-3].reshape(-1,3),0)
r,g,b=a[...,0],a[...,1],a[...,2];k=np.minimum(r,b)-g;kb=min(bg[0],bg[2])-bg[1];al=np.clip(1-(k-kb*.12)/(kb*.5),0,1);s=np.clip(k-kb*.06,0,None);c=a.copy();c[...,0]-=s*.9;c[...,2]-=s*.9
o=np.zeros((288,384,4),np.uint8)
# whole-page margins may vary: cell borders from the empty valleys
m=al>.6;ys,xs=np.where(m);Y=np.linspace(0,H,4).astype(int);X=np.linspace(0,W,5).astype(int)
def valley(p,x0): 
    n=len(p);w=n//10;q=p[max(0,x0-w):x0+w];return max(0,x0-w)+int(np.argmin(np.convolve(q,np.ones(9),'same')))
Y=[0]+[valley(m.sum(1),y) for y in Y[1:-1]]+[H];X=[0]+[valley(m.sum(0),x) for x in X[1:-1]]+[W]
for j in range(3):
    for i in range(4):
        M=m[Y[j]:Y[j+1],X[i]:X[i+1]];ys,xs=np.where(M);y0,y1,x0,x1=Y[j]+ys.min(),Y[j]+ys.max()+1,X[i]+xs.min(),X[i]+xs.max()+1
        pm=np.dstack([c*al[...,None],al*255])[y0:y1,x0:x1];z=90/max(y1-y0,x1-x0);w,h=round((x1-x0)*z),round((y1-y0)*z)
        q=np.stack([np.asarray(Image.fromarray(pm[...,t].astype(np.float32),'F').resize((w,h),Image.LANCZOS)) for t in range(4)],-1);A=np.clip(q[...,3]/255,0,1);C=np.clip(q[...,:3]/np.maximum(A,.05)[...,None],0,255)
        oy,ox=j*96+(96-h)//2,i*96+(96-w)//2;o[oy:oy+h,ox:ox+w]=np.dstack([C,(A>.5)*255]).astype(np.uint8)
o[o[...,3]==0]=0;Image.fromarray(o).save('A_rel.webp',lossless=True,method=6)
v=Image.new('RGBA',(384,288),(43,21,48,255));v.alpha_composite(Image.fromarray(o));v.resize((768,576),0).save('relic_v.png')
