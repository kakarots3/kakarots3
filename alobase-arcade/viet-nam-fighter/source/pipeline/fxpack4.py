import pickle,json,numpy as np,chars,anims,anims2,chars2,fx4,inspect
from pack4 import pack,save
from PIL import Image
S=pickle.load(open('fx.pkl','rb')); items=[];meta={}
for k,l in S.items(): meta[k]=[[len(items)+i,ax,ay] for i,(a,ax,ay) in enumerate(l)]; items+=[a for a,_,_ in l]
for k,a in fx4.all4().items(): meta[k]=[[len(items),a.shape[1]//2,a.shape[0] if k!='foxs' else a.shape[0]//2]]; items.append(a)
P={'son':(chars.SonTinh,anims.son,dict(cp=6,fp=4,cy=-50,fy=-34)),'thuy':(chars.ThuyTinh,anims.thuy,dict(cp=2,fp=2,cy=-50,fy=-34))}
for n,C in chars2.NEW.items(): P[n]=(C,None,dict(cp=4,fp=3,cy=-50,fy=-34))
for n,(C,A,ps) in P.items():
    f=C(); r=A() if A else anims2.ALL[n](); B=r[0] if isinstance(r,tuple) and isinstance(r[0],dict) and 'cp' in r[0] else None
    if B is None: print(n,type(r),[type(x) for x in r][:3], list(r[0])[:5] if isinstance(r,tuple) else list(r)[:5]); raise SystemExit
    p=dict(B);p.update(ps)
    for i in range(80):G,J=f.tick(p,i)
    c=J['head']; px={'chan':250,'quy':300,'giong':310,'set':285}.get(n,330)
    im=f.render(G,J,p,W=240,H=240,ox=110-c[0]*px,oy=(118 if px==330 else 128)+c[2]*px,px=px); im[0]=0;im[-1]=0;im[:,0]=0;im[:,-1]=0; meta['p_'+n]=[[len(items),0,0]]; items.append(im)
im,pos=pack(items,1280)
for k in meta: meta[k]=[[*map(int,pos[i]),items[i].shape[1],items[i].shape[0],int(ax),int(ay)] for i,ax,ay in meta[k]]
save(im,'A_fx.webp',256);json.dump(meta,open('A_fx.json','w'),separators=(',',':'));print(im.shape,__import__('os').path.getsize('A_fx.webp')//1024)
b=Image.new('RGBA',(960,480),(60,64,90,255))
for i,a in enumerate(items[-8:]): b.alpha_composite(Image.fromarray(a),(i%4*240,i//4*240))
b.save('port.png')
