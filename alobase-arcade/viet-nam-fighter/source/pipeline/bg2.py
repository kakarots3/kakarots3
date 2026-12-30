import numpy as np
from PIL import Image
v=Image.new('RGB',(1020*2,360*2))
for i,n in enumerate(('ho','lang','hang','troi')):
    f=Image.open(f'st/{n}_far.png').convert('RGB').resize((860,430),Image.LANCZOS).quantize(120,dither=0).convert('RGB');f.save(f'L_{n}_far.webp',lossless=True,method=6)
    a0=np.asarray(Image.open(f'st/{n}_near.png').convert('RGB')).astype(float);r,g,b=a0[...,0],a0[...,1],a0[...,2];H=a0.shape[0];mg=np.minimum(r,b)-g;fl=int(H*.805)
    a=np.clip(1-(mg-26)/60,0,1);a[fl:]=1;rgb=a0.copy();sp=np.clip(mg-14,0,None);sp[fl:]=0;rgb[...,0]-=sp*.9;rgb[...,2]-=sp*.9
    pm=np.dstack([rgb*a[...,None],a*255]);q=np.stack([np.asarray(Image.fromarray(pm[...,k].astype(np.float32),'F').resize((1020,510),Image.LANCZOS)) for k in range(4)],-1);al=q[...,3]/255;c=np.clip(q[...,:3]/np.maximum(al,.05)[...,None],0,255).astype(np.uint8);m=al>.62
    c=np.asarray(Image.fromarray(c).quantize(140,dither=0).convert('RGB'));o=np.dstack([c,(m*255).astype(np.uint8)]);o[~m]=0;I=Image.fromarray(o);I.save(f'L_{n}_near.webp',lossless=True,method=6)
    t=Image.new('RGB',(1020,360));t.paste(f,(80,-20));k=I.crop((0,150,1020,510));t.paste(k,(0,0),k);v.paste(t,((i%2)*1020,(i//2)*360))
v.save('stages.png')
