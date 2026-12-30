import numpy as np
from PIL import Image
def cut(fn,key,h,flip=0):
    a=np.asarray(Image.open(fn).convert('RGB')).astype(float); bg=np.median(np.concatenate([a[4],a[-5],a[:,4],a[:,-5]]),0)
    r,g,b=a[...,0],a[...,1],a[...,2]
    k=(g-np.maximum(r,b)) if key=='g' else (np.minimum(r,b)-g); kb=(bg[1]-max(bg[0],bg[2])) if key=='g' else min(bg[0],bg[2])-bg[1]
    al=np.clip(1-(k-kb*.12)/(kb*.55),0,1); s=np.clip(k-kb*.08,0,None); c=a.copy()
    if key=='g': c[...,1]-=s
    else: c[...,0]-=s*.9;c[...,2]-=s*.9
    ys,xs=np.where(al>.6);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    pm=np.dstack([c*al[...,None],al*255])[y0:y1,x0:x1]; w=round(h*(x1-x0)/(y1-y0))
    q=np.stack([np.asarray(Image.fromarray(pm[...,i].astype(np.float32),'F').resize((w,h),Image.LANCZOS)) for i in range(4)],-1);A=q[...,3]/255;c=np.clip(q[...,:3]/np.maximum(A,.05)[...,None],0,255).astype(np.uint8);m=A>.5
    c=np.asarray(Image.fromarray(c).quantize(90,dither=0).convert('RGB'));o=np.dstack([c,m.astype(np.uint8)*255]);o[~m]=0;print(fn,bg,o.shape);return o
def all4(): return {'horse':cut('st/horse.png','g',196),'snake':cut('st/snake.png','m',268),'foxs':cut('st/fox.png','m',74)}
if __name__=='__main__':
    d=all4();v=Image.new('RGBA',(900,300),(70,80,110,255));x=5
    for o in d.values(): i=Image.fromarray(o);v.alpha_composite(i,(x,5));x+=o.shape[1]+10
    v.convert('RGB').save('fx4.png')
