import numpy as np, rend, chars, pickle
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, binary_dilation as dil
W5=[rend.hexrgb(c) for c in ['#0c1c50','#14408c','#1c70b8','#30a4d4','#70d8ec','#c8f8fc','#ffffff']]
RS=np.random.RandomState(7); N0=gf(RS.rand(512,512),(3,3),mode='wrap'); N0=(N0-N0.min())/(N0.max()-N0.min()); N1=gf(RS.rand(512,512),(1.2,1.2),mode='wrap');N1=(N1-N1.min())/(N1.max()-N1.min())
def nz2(N,u,v): return N[np.floor(v).astype(int)%512,np.floor(u).astype(int)%512]
def paint(mask,t):
    H,W=mask.shape;o=np.zeros((H,W,4),np.uint8);k=np.clip(np.floor(t),0,6).astype(int); o[...,:3]=np.array(W5)[k]; o[...,3]=mask*255
    e=dil(mask)&~mask; o[e]=[10,18,56,255]; o[~mask&~e]=0; return o
def wave(W,H,ph,sc=1.):
    y,x=np.mgrid[0:H,0:W].astype(float); y=H-1-y; px=x/W;py=y/H
    xc=.56+.02*np.sin(ph); top=np.where(px<xc,.10+.82*np.clip(px/xc,0,1)**1.35,.92*np.sqrt(np.clip(1-((px-xc)/.36)**2,0,1)))
    top=top+.03*(nz2(N0,x*2/sc+ph*24,y*0+9)-.5)
    cx,cy=xc+.18,.40; q=((px-cx)/.27)**2+((py-cy)/.36)**2
    m=(py<top)&~((q<1)|((px>cx)&(py<cy+.10)&(px>cx-.04))); m|=(py<(.07+.10*nz2(N0,x*2.4/sc-ph*30,y*0+80))*np.sqrt(np.clip(1-((px-.5)/.49)**4,0,1)))
    d=edt(m); th=np.arctan2(py-cy,px-cx); rr=np.sqrt(q)
    t=1.2+2.3*(.5+.5*np.sin(rr*13/1+nz2(N0,th*60+ph*26,rr*40)*5))+1.1*py+ (nz2(N1,th*70/1+ph*40,rr*90)-.5)*1.6
    foam=(d<(2.5+5*nz2(N0,x*2/sc+ph*40,y*2/sc))*sc)&((py>top-.16)|((px>.8)&(py>.3)))|((py<.05+.10*nz2(N0,x*2.2/sc+ph*36,y*2.6/sc+30))&(nz2(N0,x*2.6/sc-ph*30,y*3/sc)>.40))
    t=np.where(foam,5.2+nz2(N1,x*2,y*2)*2,t); 
    o=paint(m,t); # spray
    r=np.random.RandomState(int(ph*100)); 
    for _ in range(int(22*sc)):
        a=r.uniform(-.4,1.2);X=int((xc+.2+np.cos(a)*r.uniform(.05,.22))*W);Y=int(H-1-(.72+np.sin(a)*r.uniform(.05,.2))*H)
        if 0<=X<W-2 and 1<=Y<H-2: o[Y:Y+(2 if sc>1.5 else 1),X:X+(2 if sc>1.5 else 1)]=[220,250,255,255]
    return o
def spout(W,H,ph):
    y,x=np.mgrid[0:H,0:W].astype(float);y=H-1-y;u=y/H; c=W/2+np.sin(u*7+ph)*6*(.3+u); w=11+30*u**1.3+5*np.exp(-(u/.06)**2)*2+2*np.sin(y*.35+ph*2)
    s=(x-c)/w; m=(np.abs(s)<1)&(u<.97+.03*np.sin(x*.4+ph))
    b=np.sin((y*.24+np.arcsin(np.clip(s,-1,1))*2.1)-ph*2+nz2(N0,s*30+ph*20,y)*2.2); t=2.4+1.7*b+1.2*np.sqrt(np.clip(1-s*s,0,1))+(-.8*s)
    t=np.where((np.abs(s)>.82)&(nz2(N1,x*2+ph*20,y*2+ph*60)>.42),5.6,t); t=np.where(b>.93,5.8,t); return paint(m,t)
def drill(W,H,ph):
    y,x=np.mgrid[0:H,0:W].astype(float);u=x/W;w=(H*.46)*np.clip(1-u,0,1)**.55*np.clip(u*3.2,0,1)**.6; c=H/2+np.sin(u*8-ph*2)*2; s=(y-c)/np.maximum(w,.1)
    m=(np.abs(s)<1)&(w>1)&~((u<.45)&(nz2(N0,x*2+ph*40,y*4)>.35+u*1.5)); b=np.sin(x*.20-np.arcsin(np.clip(s,-1,1))*2.4+ph*2); t=2.6+1.8*b+1.6*u; t=np.where((np.abs(s)>.75)&(nz2(N1,x*2+ph*60,y*2)>.4),5.8,t);t=np.where(b>.9,5.6,t); return paint(m,t)
def crack(R):
    a=nz2(N0,R[:,0]*150+R[:,1]*90+99,R[:,2]*46+R[:,1]*70+50); b=nz2(N0,R[:,0]*60+200,R[:,2]*150+R[:,1]*60); return -1.7*(np.abs(a-.5)<.022)-1.0*(np.abs(b-.47)<.02)+(a-.5)*2.2+(b-.5)*1.6
ST=dict(tex=crack,ramp=['#231c28','#3e3440','#62544e','#8c7a60','#b8a47c','#e4d4a4'],rim='#ffc070',dith=.15)
GR=dict(tex=lambda R:(nz2(N0,R[:,0]*200+5,R[:,2]*200+R[:,1]*100)-.5)*5,ramp=['#122418','#1e4428','#347034','#64a040','#a8cc58'],rim='#ffe080')
GL=dict(ramp=['#ff5a10','#ff9818','#ffd850','#ffffc0'],w=2)
def spike(seed,h,w):
    V,F=chars.ico(4); r=np.random.RandomState(seed); D=np.array([rend.nz([a,b,.25]) for a,b in r.normal(size=(15,2))]); hh=1-r.uniform(0,.5,15)
    k=np.min(np.where(V@D.T>.05,hh/np.maximum(V@D.T,.05),9),1); V=V*np.minimum(k,1)[:,None]; z=(V[:,2]+1)/2; V=V*np.array([w,w*.7,0])*(1-.72*z**1.2)[:,None]; V[:,2]=z*h; V[:,0]+=z*h*.16; return V[F].reshape(-1,3),np.arange(len(F)*3).reshape(-1,3)
def pillar(v):
    m=chars.Mesh(); r=np.random.RandomState(v)
    for i,(x,h,w) in enumerate([(0,1.15,.20),(-.18,.72,.15),(.19,.82,.15),(-.30,.40,.12),(.33,.46,.12),(.06,.6,.16)]):
        A,T=spike(v*10+i,h*(1+.1*r.randn()),w); A=A+[x,-.12+.05*(i%3)*(-1),0]; A[:,0]+=(x*.35)*A[:,2]; m.add(A,T,0)
    for i in range(5): A,T=chars.ico(1); m.add(A*[.012,.02,.05]+[r.uniform(-.2,.2),-.24,r.uniform(.1,.5)],T,2)
    V,T,MT,R=m.get(); return rend.shade(V,T,MT,R,[ST,GR,GL],W=130,H=170,ox=65,oy=160,px=108.)
def mountain():
    m=chars.Mesh(); r=np.random.RandomState(5)
    for i,(x,y,h,w) in enumerate([(0,0,1.75,.62),(-.58,.0,1.30,.50),(.58,.0,1.38,.52),(-.28,-.35,.75,.48),(.32,-.35,.70,.46),(-.9,-.1,.6,.34),(.92,-.1,.62,.34)]):
        V,F=chars.ico(4); D=np.array([rend.nz([a,b,.3]) for a,b in r.normal(size=(26,2))]);hh=1-r.uniform(0,.42,26); k=np.min(np.where(V@D.T>.05,hh/np.maximum(V@D.T,.05),9),1); V=V*np.minimum(k,1)[:,None]
        z=(V[:,2]+1)/2; V=np.c_[V[:,0]*w*(1-.55*z**1.6)+x,V[:,1]*w*.6*(1-.55*z**1.6)+y,z*h]; V=V[F].reshape(-1,3);T=np.arange(len(V)).reshape(-1,3)
        n=np.cross(V[1::3]-V[::3],V[2::3]-V[::3]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; m.add(V,T,np.where(n[:,2]>.42,1,0))
    for i in range(16): A,T=chars.rock(i+50,2,16,.25); s=r.uniform(.12,.24); m.add(A*[s*1.3,s,s]+[r.uniform(-1.0,1.0),-.25+r.uniform(-.1,.1),-.05-.15*r.rand()],T,0)
    for i in range(46):
        x,z=r.uniform(-1,1),r.uniform(.05,.6); A,T=chars.ico(1); m.add(A*[.05,.05,.045]+[x,-.52,z*.9],T,1)
    V,T,MT,R=m.get(); return rend.shade(V,T,MT,R,[ST,GR,GL],W=300,H=260,ox=150,oy=215,px=112.)
def chunk(s,sz):
    A,T=chars.rock(s,2,16,.28); m=chars.Mesh(); m.add(A*[sz,sz*.8,sz*.85],T,0); V,T,MT,R=m.get(); q=int(sz*108*2+6)//2*2; return rend.shade(V,T,MT,R,[ST],W=q,H=q,ox=q/2,oy=q/2)
S={}
n=8
S['wave']=[(wave(116,84,i*2*np.pi/n,1.),58,82) for i in range(n)]
S['tsu']=[(wave(330,270,i*2*np.pi/n,2.4),165,268) for i in range(n)]
S['spout']=[(spout(110,220,i*2*np.pi/n),55,218) for i in range(n)]
S['drill']=[(drill(170,64,i*2*np.pi/6),85,32) for i in range(6)]
S['pillar']=[(pillar(i),65,160) for i in range(3)]
S['mount']=[(mountain(),150,215)]
S['chunk']=[(chunk(i,[.05,.07,.10,.14,.18][i]),None,None) for i in range(5)]
S['chunk']=[(a,a.shape[1]//2,a.shape[0]//2) for a,_,_ in S['chunk']]
pickle.dump(S,open('fx.pkl','wb'))
im=Image.new('RGBA',(1500,620),(96,104,116,255)); X=0
for k in ('wave','spout','drill','pillar'):
    for a,_,_ in S[k][:3]: im.alpha_composite(Image.fromarray(a),(X,0)); X+=a.shape[1]+4
im.alpha_composite(Image.fromarray(S['tsu'][0][0]),(0,300));im.alpha_composite(Image.fromarray(S['tsu'][3][0]),(340,300));im.alpha_composite(Image.fromarray(S['mount'][0][0]),(700,300)); X=1010
for a,_,_ in S['chunk']: im.alpha_composite(Image.fromarray(a),(X,400)); X+=50
im.save('fx.png')
