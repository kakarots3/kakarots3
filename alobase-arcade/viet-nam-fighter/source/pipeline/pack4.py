import pickle,numpy as np,json,sys,os
from PIL import Image
sys.argv=sys.argv[:1]+sys.argv[1:]
from multiprocessing import Pool
OX,OY=270,420
def pack(items,W):
    order=sorted(range(len(items)),key=lambda i:-items[i].shape[0]); x=y=h=0;pos={}
    for i in order:
        a=items[i]
        if x+a.shape[1]>W: x=0;y+=h;h=0
        pos[i]=(x,y);x+=a.shape[1];h=max(h,a.shape[0])
    im=np.zeros((y+h,W,4),np.uint8)
    for i,(x,y) in pos.items(): a=items[i];im[y:y+a.shape[0],x:x+a.shape[1]]=a
    return im,pos
def save(im,fn,nc=110):
    al=im[...,3]>0; px=im[al][:,:3]; n=len(px)
    # palette learned on opaque pixels only
    s=int(np.ceil(np.sqrt(n)));b=np.zeros((s*s,3),np.uint8);b[:n]=px;b[n:]=px[0];q=Image.fromarray(b.reshape(s,s,3)).quantize(nc,dither=0,method=Image.Quantize.MEDIANCUT,kmeans=2).convert('RGB')
    o=np.zeros_like(im);o[al]=np.dstack([np.asarray(q).reshape(-1,3)[:n],np.full((n,1),255,np.uint8)]).reshape(-1,4) if 0 else np.concatenate([np.asarray(q).reshape(-1,3)[:n],np.full((n,1),255,np.uint8)],1)
    Image.fromarray(o).save(fn,lossless=True,quality=100,method=6)
def one(n):
    o=pickle.load(open(n+'.pkl','rb')); items=[];meta={}
    for k,a in o.items():
        fr=[]
        for im,d in a['frames']:
            im=im.copy();im[:2]=0;im[436:]=0;ys,xs=np.where(im[...,3]>0); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
            if x0==0 or y0<=2 or x1==im.shape[1] : print('CLIP',n,k,x0,y0,x1,y1)
            fr.append([len(items),int(OX-x0),int(OY-y0),d]); items.append(im[y0:y1,x0:x1])
        meta[k]=dict(n=a['n'],s=a['step'],loop=a['loop'],hit=a['hit'],f=fr)
    im,pos=pack(items,2048)
    for a in meta.values(): a['f']=[[*map(int,pos[i]),items[i].shape[1],items[i].shape[0],ax,ay,d] for i,ax,ay,d in a['f']]
    save(im,f'A_{n}.webp'); json.dump(meta,open(f'A_{n}.json','w'),separators=(',',':'))
    return n,im.shape,max(i.shape[0] for i in items),max(i.shape[1] for i in items),os.path.getsize(f'A_{n}.webp')//1024,os.path.getsize(f'A_{n}.json')//1024
if __name__=='__main__':
    with Pool(3) as p:
        for r in p.imap_unordered(one,['giong','quy','sanh','ho','chan','set']): print(*r,flush=True)
