import sys,chars,chars2,anims,anims2,rend,numpy as np,json,pickle,os
from PIL import Image
PX=108.;W,H,OX,OY=560,460,270,420
def run(name,only=None):
    f=chars2.NEW[name]() if name in chars2.NEW else chars.SonTinh() if name=='son' else chars.ThuyTinh(); B,A=anims2.ALL[name]() if name in anims2.ALL else getattr(anims,name)(); out={}
    for n,a in A.items():
        if only and n not in only: continue
        f.reset(); warm=a.n*(3 if a.loop else 1)
        p0=a.fn(0)
        for i in range(40 if not a.loop else 0): f.tick(p0,i)
        if a.loop:
            for i in range(max(warm,80)//a.n*a.n+a.n): f.tick(a.fn(i%a.n),i)
        fr=[];
        for t in range(a.n):
            p=a.fn(t);G,J=f.tick(p,t)
            if t%a.step==0:
                im=f.render(G,J,p,W=W,H=H,ox=OX,oy=OY,px=PX)
                pt=lambda v:[round(float(v[0]*PX),1),round(float(v[2]*PX),1)]
                d={k:pt(J[k]) for k in ('palm.L','palm.R','toe.L','toe.R','kne.L','head','cc','pel','sho.L')}
                if hasattr(f,'tip'):
                    z=f.tip(G,J)
                    if z is not None: d['tip']=pt(z)
                elif 'wd' in J: d['tip']=pt(J['wc']+J['wd']*(f.TL+.04)); d['butt']=pt(J['wc']-J['wd']*f.TB)
                fr.append((im,d))
        out[n]=dict(n=a.n,step=a.step,loop=a.loop,hit=a.hit,frames=fr)
    return out
if __name__=='__main__':
    name=sys.argv[1]; only=sys.argv[2].split(',') if len(sys.argv)>2 else None
    o=run(name,only); pickle.dump(o,open(f'{name}{"_t" if only else ""}.pkl','wb')); print(name,sum(len(v['frames']) for v in o.values()))
