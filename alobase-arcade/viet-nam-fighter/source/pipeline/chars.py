# Costume + props + cloth simulation for the two fighters. All geometry original, built in code on the CC0 body.
import numpy as np, rig, rend
from rig import nz,Rx,Ry,Rz
rs=np.random.RandomState
class Mesh:
    def __init__(s): s.V=[];s.T=[];s.MT=[];s.R=[];s.n=0
    def add(s,V,T,m,R=None):
        V=np.asarray(V,float);T=np.asarray(T,np.int64); s.V.append(V);s.T.append(T+s.n);s.MT.append(np.full(len(T),m) if np.isscalar(m) else m);s.R.append(V if R is None else np.asarray(R,float));s.n+=len(V)
    def get(s): return np.concatenate(s.V),np.concatenate(s.T),np.concatenate(s.MT).astype(np.int64),np.concatenate(s.R)
def ico(sub=2):
    p=(1+5**.5)/2; V=[(-1,p,0),(1,p,0),(-1,-p,0),(1,-p,0),(0,-1,p),(0,1,p),(0,-1,-p),(0,1,-p),(p,0,-1),(p,0,1),(-p,0,-1),(-p,0,1)]
    F=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    V=[nz(v) for v in V]
    for _ in range(sub):
        c={};N=[]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in c: V.append(nz(V[a]+V[b])); c[k]=len(V)-1
            return c[k]
        for a,b,d in F: x,y,z=mid(a,b),mid(b,d),mid(d,a); N+=[(a,x,z),(b,y,x),(d,z,y),(x,y,z)]
        F=N
    return np.array(V),np.array(F)
def rock(seed,sub=2,facets=14,rough=.25):
    V,F=ico(sub);r=rs(seed); 
    D=np.array([nz(r.normal(size=3)) for _ in range(facets)]); h=1-r.uniform(0,rough,facets)
    k=np.min(np.where(V@D.T>.05,h/np.maximum(V@D.T,.05),9),1); V=V*np.minimum(k,1.0)[:,None]
    # flat shading: split verts
    return V[F].reshape(-1,3),np.arange(len(F)*3).reshape(-1,3)
def tube(pts,rad,seg=7,flat=None):
    pts=np.asarray(pts,float);n=len(pts);rad=np.broadcast_to(rad,(n,)); V=[];T=[]
    up=np.array([0,1.,0])
    for i in range(n):
        d=nz(pts[min(i+1,n-1)]-pts[max(i-1,0)]); a=np.cross(d,up); a=nz(a) if np.linalg.norm(a)>.05 else nz(np.cross(d,[1,0,.1])); b=np.cross(d,a)
        for k in range(seg):
            t=2*np.pi*k/seg; V.append(pts[i]+rad[i]*(np.cos(t)*a+np.sin(t)*b*(flat or 1)))
    for i in range(n-1):
        for k in range(seg):
            a=i*seg+k;b=i*seg+(k+1)%seg; T+=[(a,b,a+seg),(b,b+seg,a+seg)]
    V.append(pts[0]);V.append(pts[-1]);c0=n*seg;c1=c0+1
    for k in range(seg): T+=[(c0,(k+1)%seg,k),(c1,(n-1)*seg+k,(n-1)*seg+(k+1)%seg)]
    return np.array(V),np.array(T)
def lathe(prof,axis,org,seg=16):
    """prof: (h,r) list along axis"""
    a=nz(axis); u=nz(np.cross(a,[0.1,.3,1]));v=np.cross(a,u);V=[];T=[]
    for h,r in prof:
        for k in range(seg): t=2*np.pi*k/seg; V.append(np.asarray(org)+a*h+r*(np.cos(t)*u+np.sin(t)*v))
    for i in range(len(prof)-1):
        for k in range(seg): p=i*seg+k;q=i*seg+(k+1)%seg;T+=[(p,q,p+seg),(q,q+seg,p+seg)]
    return np.array(V),np.array(T)
def sheet(P):
    """P (rows,cols,3) double sided handled by shader"""
    r,c=P.shape[:2];T=[]
    for i in range(r-1):
        for j in range(c-1): a=i*c+j;T+=[(a,a+1,a+c),(a+1,a+c+1,a+c)]
    return P.reshape(-1,3),np.array(T)
class Chain:
    """verlet strand / cloth strip. rest offsets hang along `dirv` in bone space"""
    def __init__(s,bone,root,dirv,n,seg,width=None,stiff=.12,damp=.93,grav=-.0011,wind=.0,hair=False):
        s.hair=hair;s.bone=bone;s.root=np.array(root,float);s.d=nz(dirv);s.n=n;s.seg=seg;s.w=None if width is None else np.array(width,float);s.st=stiff;s.damp=damp;s.g=grav;s.wind=wind;s.p=None;s.k=0
        s.rest=np.array([s.root+s.d*seg*i for i in range(n)])
    def step(s,G,J,ph,floor=.02):
        R,t=G[s.bone]; tgt=s.rest@R.T+t
        if s.p is None or np.linalg.norm(s.p[0]-tgt[0])>1.2: s.p=tgt.copy();s.q=tgt.copy()
        v=(s.p-s.q)*s.damp; s.q=s.p.copy(); s.p=s.p+v; s.p[:,2]+=s.g; s.p[:,0]-=s.wind*(1+.7*np.sin(ph*.21+np.arange(s.n)*.8)); s.p[:,1]+=.0002*np.sin(ph*.13+np.arange(s.n))
        st=s.st*np.linspace(1,.15,s.n)[:,None]; s.p+=(tgt-s.p)*st
        for _ in range(5):
            s.p[0]=tgt[0]
            for i in range(1,s.n):
                d=s.p[i]-s.p[i-1];l=np.linalg.norm(d)+1e-9;e=(l-s.seg)/l
                if i==1: s.p[i]-=d*e
                else: s.p[i]-=d*e*.5;s.p[i-1]+=d*e*.5
            for a,b,r in s.caps(J):
                ab=b-a;u=np.clip((s.p-a)@ab/(ab@ab),0,1)[:,None];c=a+ab*u;d=s.p-c;l=np.linalg.norm(d,axis=1)+1e-9;h=l<r
                h[0]=False; s.p[h]=c[h]+d[h]/l[h][:,None]*r
            s.p[:,2]=np.maximum(s.p[:,2],floor)
    def caps(s,J):
        if s.hair: return [(J['head'],J['head']+np.array([.045,0,.0]),.115),(J['cc']-[.03,0,.02],J['pel'],.12)]
        o=[]
        for S in 'LR': o+=[(J['hip.'+S],J['kne.'+S],.095),(J['kne.'+S],J['ank.'+S],.07)]
        o.append((J['pel'],J['cc'],.13)); return o
def sheet_from(chs,G,taper=None):
    return np.stack([c.p for c in chs],1)
class Fighter:
    def region(s,g,mask,off,mat,extra=None,smooth=0):
        F=[f for f in s.r.F[g]]; F=np.array([f if len(f)==4 else f+[f[2]] for f in F]); c=s.r.V[F].mean(1); F=F[mask(c)]
        u,inv=np.unique(F.ravel(),return_inverse=True); F=inv.reshape(F.shape); V=s.r.V[u].copy();M=s.r.M[u]
        T=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); N=rend.vnorm(V,np.asarray(T,np.int64))
        for _ in range(smooth):
            A=np.zeros_like(V);n=np.zeros(len(V))
            for a,b in ((0,1),(1,2),(2,3),(3,0)): np.add.at(A,F[:,a],V[F[:,b]]);np.add.at(A,F[:,b],V[F[:,a]]);np.add.at(n,F[:,a],1);np.add.at(n,F[:,b],1)
            V=.4*V+.6*A/np.maximum(n,1)[:,None]
        o=off(V) if callable(off) else off
        V=V+N*(np.asarray(o).reshape(-1,1) if np.ndim(o) else o)
        if extra: V=extra(V)
        s.sk.append((V,M,T,s.mi[mat]))
    def rigid(s,bone,V,T,mat): s.rg.append((bone,np.asarray(V),np.asarray(T),s.mi[mat]))
    def reset(s):
        for c in s.ch: c.p=None
    def tick(s,p,ph):
        G,J=s.r.pose(p)
        for c in s.ch: c.step(G,J,ph)
        return G,J
    def mesh(s,G,J,p):
        m=Mesh()
        for V,M,T,i in s.sk: m.add(s.r.skin(G,V,M),T,i,V)
        for b,V,T,i in s.rg: R,t=G[b]; m.add(V@R.T+t,T,i,V)
        s.dyn(m,G,J,p); return m.get()
    def render(s,G,J,p,**k):
        V,T,MT,R=s.mesh(G,J,p); return rend.shade(V,T,MT,R,s.mats,**k)
    def setm(s,mats): s.mats=[m for _,m in mats]; s.mi={n:i for i,(n,_) in enumerate(mats)}
def bandtex(lo,hi,ramp,ax=2,f=None):
    def t(R):
        m=(R[:,ax]>lo)&(R[:,ax]<hi); 
        return np.zeros(len(R)),(m,ramp)
    return t
GOLD=['#4a2410','#8a4a16','#c8841e','#f0c040','#fff3a8']
class SonTinh(Fighter):
    name='son'
    def __init__(s):
        D='macrodetails/'; g=1.02
        s.r=rig.Rig([(D+'universal-male-young-maxmuscle-averageweight',.4),(D+'universal-male-young-maxmuscle-maxweight',.6),(D+'asian-male-young',1),
            ('torso/torso-vshape-incr',.9),('torso/torso-scale-horiz-incr',.55),('torso/torso-muscle-pectoral-incr',.8),('torso/torso-muscle-dorsi-incr',.8),
            ('armslegs/l-upperarm-muscle-incr',.8),('armslegs/r-upperarm-muscle-incr',.8),('armslegs/l-upperarm-shoulder-muscle-incr',.9),('armslegs/r-upperarm-shoulder-muscle-incr',.9),
            ('armslegs/l-lowerleg-muscle-incr',.7),('armslegs/r-lowerleg-muscle-incr',.7),('chin/chin-width-incr',.6),('head/head-square',.5),('eyebrows/eyebrows-angle-down',1),('armslegs/l-foot-scale-incr',.6),('armslegs/r-foot-scale-incr',.6)],1.06)
        V=s.r.V; z=lambda q:q*1.0
        H=s.r.rj
        def tattoo(R):
            # Dong Son sun on chest + arm bands
            d=np.zeros(len(R)); c=(H['chest'][2]+.145)
            y,zz=R[:,1],R[:,2]-c; rr=np.hypot(y,zz); an=np.arctan2(zz,y)
            fr=R[:,0]>.03
            m=fr&(((rr>.062)&(rr<.078))|((rr<.052)&(rr<.026+.026*np.abs(np.cos(an*4)))))
            ua=(np.abs(R[:,1])>.23)&(np.abs(R[:,1])<.262)
            return d,(m,['#2a1c2c','#3c2430','#5a3030','#7a4236'])
        s.setm([('skin',dict(ramp=['#451c28','#74302f','#a34f38','#cc7a48','#eaa768','#ffd498'],rim='#ffb45c',tex=tattoo)),
          ('pants',dict(ramp=['#1a1c22','#2c332c','#43503a','#5f6e48','#84925c'],rim='#e8a850',tex=lambda R:((np.sin(R[:,2]*95)>.86)*-.6,((R[:,2]<.335),GOLD)))),
          ('wrap',dict(ramp=['#3a2220','#6a4430','#9c6c44','#c89a60','#ecc88c'],tex=lambda R:((np.sin(R[:,2]*170+R[:,1]*40)>.35)*-1.3+.3))),
          ('stone',dict(ramp=['#20222c','#3a3e48','#5a6064','#838a84','#b0b4a0','#dcdcc0'],rim='#ffc070',dith=.15,w=1.2)),
          ('glow',dict(ramp=['#ff6a10','#ffb020','#ffe060','#ffffc0'],w=2.2)),
          ('red',dict(ramp=['#3c0c1c','#6e1420','#a82424','#d8442c','#f87c44'],rim='#ffc070')),
          ('gold',dict(ramp=GOLD,spec=.5,w=1.4)),
          ('hair',dict(ramp=['#100c18','#1e1624','#3a2830','#6a4840'],rim='#c07848')),
          ('leather',dict(ramp=['#241418','#44241e','#6c3c26','#98603a'],rim='#e0a050')),
          ('eye',dict(ramp=['#f8f0e0','#f8f0e0'],w=2.5)),('pupil',dict(ramp=['#180c10','#180c10'],w=3)),
          ('feath',dict(ramp=['#5a1a10','#b03a18','#e87a24','#ffc04c','#fff0a0'],rim='#ffe090')),
          ('tusk',dict(ramp=['#6a5040','#b8a080','#f0e4c0','#fffaf0'],w=1.5))])
        s.sk=[];s.rg=[];s.ch=[]
        kn=H['kne.L'][2]; an=H['ank.L'][2]; hip=H['hip.L'][2]
        s.region('body',lambda c:np.ones(len(c),bool),0,'skin')
        s.region('helper-tights',lambda c:(c[:,2]<hip+.10)&(c[:,2]>kn-.13)&(np.abs(c[:,1])<.42),lambda V:.016+.030*np.exp(-((V[:,2]-kn-.04)/.10)**2),'pants',smooth=1)
        s.region('body',lambda c:(c[:,2]<kn-.10)&(c[:,2]>an+.01)&(np.abs(c[:,1])<.42),.011,'wrap')
        s.region('helper-tights',lambda c:(c[:,2]<hip+.145)&(c[:,2]>hip+.045)&(np.abs(c[:,1])<.42),.030,'leather',smooth=1)
        # belt buckle: bronze drum
        fx=V[(np.abs(V[:,1])<.03)&(np.abs(V[:,2]-hip-.09)<.03),0].max()
        A,T=lathe([(0,.085),(.02,.085),(.032,.07),(.03,.05),(.04,.045),(.036,.02),(.05,.0)],[1,0,0],[fx+.004,0,hip+.085],18); s.rigid('pelvis',A,T,'gold')
        # stone gauntlets
        for S,sg in (('L',1),('R',-1)):
            e,w,pm=H['elb.'+S],H['wri.'+S],H['palm.'+S]; ax=nz(w-e); 
            A,T=rock(3 if sg>0 else 8,2,26,.20); 
            u=nz(np.cross(ax,[0,0,1])); fr=np.stack([ax,u,np.cross(ax,u)],1)
            s.rigid('hand.'+S,(A*[.140,.125,.130])@fr.T+w+ax*.11,T,'stone')
            A,T=rock(5+sg,1,16,.18); s.rigid('farm2.'+S,(A*[.105,.078,.080])@fr.T+w-ax*.055,T,'stone')
            # glowing cracks
            for k in range(3):
                th=k*2.1+.7; c=w+ax*(.03)+(u*np.cos(th)+np.cross(ax,u)*np.sin(th))*.112
                A,T=ico(1); s.rigid('hand.'+S,(A*[.034,.016,.016])@fr.T+c,T,'glow')
            for q in range(4): # knuckles
                c=w+ax*.205+u*(q-1.5)*.054; A,T=rock(q+20,1,10,.2); s.rigid('hand.'+S,A*.042+c,T,'stone')
        # shoulder stone (lead side) + strap
        sh=H['sho.L']; A,T=rock(31,2,20,.22); s.rigid('uarm1.L',A*[.105,.105,.085]+sh+[0,.035,.045],T,'stone')
        A,T=rock(33,1,14,.2); s.rigid('uarm1.L',A*[.075,.06,.06]+sh+[.0,.085,-.03],T,'stone')
        sh=H['sho.R']; A,T=rock(35,1,14,.2); s.rigid('uarm1.R',A*[.08,.07,.06]+sh+[0,-.03,.045],T,'stone')
        # necklace of tusks
        nk=H['neck']; 
        for k in range(-3,4):
            a=k*.33; y=np.sin(a)*.115; zt=nk[2]+.0-.075*np.cos(a); xf=V[(np.abs(V[:,1]-y)<.018)&(np.abs(V[:,2]-zt)<.018)&(np.abs(V[:,1])<.2),0].max()
            A,T=tube([[xf+.004,y,zt+.012],[xf+.018,y*1.03,zt-.018],[xf+.016,y*1.05,zt-.05]],[.013,.012,.002],6); s.rigid('chest',A,T,'tusk')
        s.head(H)
        # cloth: front/back flap + sash tails + headband tails
        s.front=[];s.back=[]
        for j in range(5):
            y=(j-2)*.034; c=Chain('pelvis',[fx+.022,y,hip+.03],[.10,0,-1],8,.066,stiff=.11,damp=.87,grav=-.0024);s.front.append(c)
            c=Chain('pelvis',[-.135,y*1.25,hip+.05],[-.22,0,-1],8,.072,stiff=.08,damp=.88,grav=-.0021,wind=.0002);s.back.append(c)
        hb=H['head']; s.tails=[Chain('head',[hb[0]-.085,-.02+.04*i,hb[2]+.115],[-1,.1*i,-.35],8,.048,stiff=.05,damp=.88,grav=-.0011,wind=.0016) for i in range(2)]
        s.ch=s.front+s.back+s.tails
    def head(s,H):
        r=s.r;V=r.V;hb=H['head'];top=V[np.unique(np.array(r.F['body']).ravel()),2].max()
        ey=r.J['eye.L'][0]; ez=ey[2]
        hairline=ez+.055
        # hair cap
        s.region('body',lambda c:(c[:,2]>ez-.03)&((c[:,2]>hairline+.012)|(c[:,0]<hb[0]+.018))&(c[:,2]>ez-.05),.012,'hair')
        # sideburn+beard
        s.region('body',lambda c:(c[:,2]<ez-.062)&(c[:,2]>ez-.135)&(c[:,0]>hb[0]+.005)&(np.abs(c[:,1])<.09)&~((c[:,2]>ez-.092)&(np.abs(c[:,1])<.024)&(c[:,2]<ez-.07)),.010,'hair')
        A,T=tube([[ey[0]+.012,0,ez-.115],[ey[0]+.020,0,ez-.145],[ey[0]+.012,0,ez-.185]],[.030,.022,.004],8); s.rigid('head',A,T,'hair')
        # headband
        s.region('body',lambda c:(c[:,2]>ez+.028)&(c[:,2]<ez+.064),.017,'red')
        A,T=lathe([(0,.026),(.012,.026),(.018,.014),(.02,.0)],[1,0,0],[ey[0]+.014,0,ez+.047],10); s.rigid('head',A,T,'gold')
        # eyes & brows
        for sg in (1,-1):
            y=abs(ey[1])*sg; x=ey[0]+.0145
            A,T=ico(1); s.rigid('head',A*[.006,.0155,.0085]+[x,y,ez],T,'eye'); s.rigid('head',A*[.006,.0065,.009]+[x+.0045,y-.003,ez],T,'pupil')
            A,T=tube([[x+.010,y-.018*sg,ez+.012],[x+.011,y,ez+.020],[x-.001,y+.024*sg,ez+.028]],[.0075,.008,.005],6); s.rigid('head',A,T,'hair')
        # topknot + feather crest
        c=np.array([hb[0]-.03,0,top+.01]); A,T=ico(2); s.rigid('head',A*[.05,.048,.045]+c+[0,0,.02],T,'hair')
        A,T=lathe([(0,.04),(.015,.046),(.03,.04)],[-.25,0,1],c-[0,0,.012],12); s.rigid('head',A,T,'gold')
        for k in range(5):
            a=np.radians(-8+k*24); L=.30-.035*abs(k-1.6); d=np.array([-np.sin(a),0,np.cos(a)]); y=(k%2-.5)*.022
            q=np.linspace(0,1,8); pts=c+[0,y,.0]+np.outer(q*L,d)+np.outer(q**2*.05,[-np.cos(a),0,-np.sin(a)])
            w=np.sin(np.clip(q*1.02+.06,0,1)*np.pi)**.6*.026+.003; A,T=tube(pts,w,6,flat=.35)
            s.rigid('head',A,T,'feath')
    def dyn(s,m,G,J,p):
        def cloth(chs,mat,taper,trim,hl):
            P=sheet_from(chs,G).copy(); n=P.shape[0]; mid=P[:,P.shape[1]//2:P.shape[1]//2+1]
            P=mid+(P-mid)*np.linspace(1,taper,n)[:,None,None]
            A,T=sheet(P); row=np.repeat(np.arange(n-1),2*(P.shape[1]-1)); col=np.tile(np.repeat(np.arange(P.shape[1]-1),2),n-1)
            mt=np.where((row==n-2)|(col==0)|(col==P.shape[1]-2),s.mi[trim],s.mi[mat]); m.add(A,T,mt)
        cloth(s.front,'red',1.25,'gold',0);cloth(s.back,'red',1.5,'gold',0)
        for c in s.tails: A,T=tube(c.p,np.linspace(.014,.02,c.n),5,flat=.3); m.add(A,T,s.mi['red'])
CY=['#0c1c3c','#12406a','#1a7898','#34b4c0','#80e8dc','#e0fff4']
class ThuyTinh(Fighter):
    name='thuy'
    def __init__(s):
        D='macrodetails/'
        s.r=rig.Rig([(D+'universal-male-young-maxmuscle-minweight',.55),(D+'universal-male-young-averagemuscle-averageweight',.45),(D+'asian-male-young',1),(D+'height/male-young-averagemuscle-averageweight-maxheight',.35),
            ('torso/torso-vshape-incr',.7),('armslegs/l-upperarm-shoulder-muscle-incr',.5),('armslegs/r-upperarm-shoulder-muscle-incr',.5),('head/head-invertedtriangular',.6),('chin/chin-triangle',.5),('eyebrows/eyebrows-angle-down',1),('head/head-scale-vert-incr',.3)],1.07)
        V=s.r.V;H=s.r.rj
        def scale(R):
            a=R[:,1]*62;b=R[:,2]*62; r=np.floor(b); q=np.hypot(((a+.5*(r%2))%1)-.5,(b%1)-.9); return (q>.52)*-1.1+(q<.25)*.5
        s.setm([('skin',dict(ramp=['#2c2a50','#4e4c80','#7a80ac','#a8b8d0','#d4e4e8','#f8ffff'],rim='#ffc890')),
          ('scale',dict(ramp=CY,rim='#ffd8a0',tex=scale,spec=.3)),
          ('robe',dict(ramp=['#10103a','#1c2264','#2c4094','#4870c4','#80aee8'],rim='#ffb878',tex=lambda R:(np.zeros(len(R)),((R[:,2]<.17),GOLD)))),
          ('cloth',dict(ramp=['#0e1444','#1a2c78','#2a58b0','#48a0dc','#a0e8f8'],rim='#ffd0a0')),
          ('white',dict(ramp=['#4a64a0','#88a8d0','#c4e0f0','#f4ffff'],rim='#ffe0b8')),
          ('gold',dict(ramp=GOLD,spec=.5,w=1.4)),
          ('hair',dict(ramp=['#0a0a28','#141848','#20347c','#3468b0','#68b8e0'],rim='#ffb080',dith=.2)),
          ('eye',dict(ramp=['#f0ffff','#f0ffff'],w=2.5)),('pupil',dict(ramp=['#0090c0','#0090c0'],w=3)),('brow',dict(ramp=['#101840','#101840'],w=2)),
          ('gem',dict(ramp=['#0890c8','#30e0f0','#c0ffff','#ffffff'],w=2)),
          ('pole',dict(ramp=['#2a1830','#5a3040','#8c5848','#c89060'],w=1.3)),
          ('fin',dict(ramp=['#1a3c78','#2888b8','#58d8d8','#c8fff0'],rim='#ffd8a0'))])
        s.sk=[];s.rg=[]
        kn=H['kne.L'][2];an=H['ank.L'][2];hip=H['hip.L'][2];ch=H['chest'][2];sho=H['sho.L'][2]
        s.region('body',lambda c:np.ones(len(c),bool),0,'skin')
        s.region('helper-tights',lambda c:(c[:,2]<hip+.10)&(c[:,2]>an+.035)&(np.abs(c[:,1])<.42),lambda V:.014+.028*np.exp(-((V[:,2]-an-.12)/.10)**2),'robe',smooth=1)
        s.region('body',lambda c:(c[:,2]<an+.075)&(np.abs(c[:,1])<.42),.010,'scale')
        s.region('helper-tights',lambda c:(c[:,2]>hip+.06)&(c[:,2]<sho+.045)&(np.abs(c[:,1])<.215)&~((c[:,2]>sho-.03)&(np.abs(c[:,1])<.055)&(c[:,0]>.0)),.013,'scale')
        s.region('helper-tights',lambda c:(c[:,2]<hip+.135)&(c[:,2]>hip+.06)&(np.abs(c[:,1])<.42),.030,'gold',smooth=1)
        for S,sg in (('L',1),('R',-1)):
            e,w,sh=H['elb.'+S],H['wri.'+S],H['sho.'+S]; ax=nz(w-e)
            A,T=lathe([(-.005,.040),(.0,.052),(.07,.050),(.14,.040),(.145,.030)],ax,w-ax*.155,12); s.rigid('farm2.'+S,A,T,'gold')
            u=nz(np.cross(ax,[1,0,.2]))*sg  # forearm fin
            P=np.array([[w-ax*.02,w-ax*.05,w-ax*.10,w-ax*.15],[w-ax*.05+u*.05,w-ax*.12+u*.085,w-ax*.19+u*.10,w-ax*.24+u*.07]]); A,T=sheet(P); s.rigid('farm2.'+S,A,T,'fin')
            for k in range(3): # layered pauldron
                A,T=ico(2); A=A[:,:]; A=A*[.088-.008*k,.078,.052]+sh+[0,sg*(.018+.03*k),.045-.034*k]; s.rigid('uarm1.'+S,A,T,'gold' if k==0 else 'scale')
            A,T=tube([sh+[0,sg*.02,.07],sh+[-.05,sg*.07,.14],sh+[-.12,sg*.10,.18]],[.03,.02,.002],6,flat=.5); s.rigid('uarm1.'+S,A,T,'gold')
        fx=V[(np.abs(V[:,1])<.03)&(np.abs(V[:,2]-hip-.09)<.03),0].max(); s.fx=fx
        A,T=ico(2); s.rigid('pelvis',A*[.02,.04,.04]+[fx+.034,0,hip+.095],T,'gem')
        cx=V[(np.abs(V[:,1])<.03)&(np.abs(V[:,2]-sho+.09)<.03),0].max(); s.rigid('chest',A*[.018,.032,.036]+[cx+.016,0,sho-.09],T,'gem')
        s.head(H)
        # robe panels: ring of strips round the hips
        s.panels=[]
        for a0,a1,L,w in ((-28,28,9,0),(48,132,9,.0002),(-132,-48,9,.0002),(145,215,9,.0004)):
            col=[]
            for j in range(5):
                a=np.radians(a0+(a1-a0)*j/4); rx,ry=(.135,.165); o=[np.cos(a),np.sin(a)]
                col.append(Chain('pelvis',[o[0]*rx+.0,o[1]*ry,hip+.075],[o[0]*.30,o[1]*.26,-1],L,.078,stiff=.07,damp=.87,grav=-.0022,wind=w))
            s.panels.append(col)
        hb=H['head'];s.strands=[]
        r=rs(4)
        for k in range(13):
            a=np.radians(108+k*144/12); root=[hb[0]+.0+np.cos(a)*.085,np.sin(a)*.078,hb[2]+.10+.05*r.rand()]
            s.strands.append(Chain('head',root,[-.75,np.sin(a)*.35,-.72],10,.052+.012*r.rand(),stiff=.085,damp=.86,grav=-.0010,wind=.0016,hair=True))
        s.sash=[Chain('pelvis',[-.11,-.10+.2*i,hip+.10],[-1,(i-.5)*.5,-.4],12,.062,stiff=.03,damp=.92,grav=-.0009,wind=.0013) for i in range(2)]
        s.ch=sum(s.panels,[])+s.strands+s.sash
    def head(s,H):
        r=s.r;V=r.V;hb=H['head'];top=V[np.unique(np.array(r.F['body']).ravel()),2].max(); ey=r.J['eye.L'][0]; ez=ey[2]
        s.region('body',lambda c:((c[:,2]>ez+.066)|((c[:,0]<hb[0]+.018)&(c[:,2]>ez-.07))|((c[:,0]<hb[0]+.052)&(np.abs(c[:,1])>.050)&(c[:,2]>ez+.005))),.016,'hair')
        for sg in (1,-1):
            y=abs(ey[1])*sg;x=ey[0]+.0145; A,T=ico(1)
            s.rigid('head',A*[.006,.016,.0075]+[x,y,ez],T,'eye'); s.rigid('head',A*[.006,.007,.0085]+[x+.0045,y-.003,ez],T,'pupil')
            B,U=tube([[x+.010,y-.018*sg,ez+.011],[x+.010,y,ez+.017],[x-.004,y+.028*sg,ez+.032]],[.005,.0055,.003],6); s.rigid('head',B,U,'brow')
            # side fin ears
            c=np.array([hb[0]+.02,sg*.078,ez+.0]); P=np.array([[c+[.0,0,.03],c+[-.005,0,0],c+[0,0,-.03]],[c+[-.10,sg*.035,.11],c+[-.13,sg*.045,.02],c+[-.08,sg*.03,-.05]]]);A,T=sheet(P); s.rigid('head',A,T,'fin')
            # bangs
            B,U=tube([[ey[0]-.02,sg*.03,ez+.095],[ey[0]+.012,sg*.05,ez+.06],[ey[0]+.0,sg*.072,ez-.01],[ey[0]-.012,sg*.076,ez-.09]],[.018,.016,.011,.002],6); s.rigid('head',B,U,'hair')
        # crown: 5 wave spikes
        for k in range(-2,3):
            a=k*.62; c=np.array([hb[0]+.012+np.cos(a)*.092,np.sin(a)*.083,ez+.078]); h=.13-.025*abs(k); o=np.array([np.cos(a),np.sin(a),0])
            A,T=tube([c-[0,0,.012],c+o*.012+[0,0,h*.5],c-o*.004+[-.02,0,h]],[.021,.016,.002],6,flat=.55); s.rigid('head',A,T,'gold')
        A,T=ico(1); s.rigid('head',A*[.012,.016,.018]+[hb[0]+.115,0,ez+.082],T,'gem')
    TL=1.02;TB=.62   # trident forward / back length from grip centre
    def dyn(s,m,G,J,p):
        for col in s.panels:
            P=sheet_from(col,G); n=P.shape[0];A,T=sheet(P); row=np.repeat(np.arange(n-1),2*(P.shape[1]-1)); cc=np.tile(np.repeat(np.arange(P.shape[1]-1),2),n-1)
            m.add(A,T,np.where((row>=n-2),s.mi['gold'],np.where((cc==0)|(cc==P.shape[1]-2),s.mi['white'],s.mi['cloth'])))
        for i,c in enumerate(s.strands): A,T=tube(c.p,np.concatenate([np.linspace(.026,.028,c.n-4),[.025,.019,.011,.002]]),6); m.add(A,T,s.mi['hair'])
        for c in s.sash: A,T=tube(c.p,np.linspace(.02,.036,c.n),6,flat=.25); m.add(A,T,s.mi['white'])
        if 'wd' in J and not p.get('wx'):
            c,d=J['wc'],nz(J['wd']); A,T=tube([c-d*s.TB,c,c+d*(s.TL-.30)],[.013,.014,.014],7); m.add(A,T,s.mi['pole'])
            A,T=tube([c-d*(s.TB+.07),c-d*(s.TB+.02),c-d*(s.TB-.02)],[.002,.026,.014],7);m.add(A,T,s.mi['gold'])
            b=c+d*(s.TL-.30); u=np.array([-d[2],0,d[0]]); u=nz(u) if np.linalg.norm(u)>.1 else np.array([0,0,1.])
            A,T=tube([b-d*.05,b,b+d*.04],[.016,.034,.02],8);m.add(A,T,s.mi['gold'])
            for k,(o,L) in enumerate(((0,.34),(1,.26),(-1,.26))):
                pts=[b,b+u*o*.095+d*.03,b+u*o*.105+d*.12,b+u*o*.085+d*L] if o else [b,b+d*.1,b+d*.2,b+d*L]
                A,T=tube(pts,[.016,.018,.019,.001],7);m.add(A,T,s.mi['gold'])
            A,T=ico(1);m.add(A*.030+b+d*.012,T,s.mi['gem'])
