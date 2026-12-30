# Six more legendary fighters. Original costumes built in code on the CC0 body.
import numpy as np, rig, rend
from chars import *
from chars import GOLD,CY
D='macrodetails/'
def blade(org,up,fwd,outline,th):
    """flat extruded polygon; outline in (fwd,up) units, fan from centroid"""
    up=nz(up);fwd=nz(fwd-up*np.dot(fwd,up));sd=np.cross(fwd,up);O=np.array(outline,float);c=O.mean(0);n=len(O);P=lambda q,s:org+fwd*q[0]+up*q[1]+sd*s
    V=[P(c,th),P(c,-th)]+[P(q,th*.25) for q in O]+[P(q,-th*.25) for q in O];T=[]
    for i in range(n): j=(i+1)%n;T+=[(0,2+i,2+j),(1,2+n+j,2+n+i),(2+i,2+n+i,2+j),(2+j,2+n+i,2+n+j)]
    return np.array(V),np.array(T)
AXE=[(-.03,-.05),(.05,-.05),(.15,-.13),(.185,-.02),(.17,.10),(.10,.16),(.05,.06),(-.03,.06),(-.085,.03),(-.085,-.02)]
class Hero(Fighter):
    TL=1.0;TB=.6;prop=None
    def init(s,mods,scale):
        s.r=rig.Rig(mods,scale);s.sk=[];s.rg=[];s.cl=[];s.tb=[];H=s.H=s.r.rj;V=s.V=s.r.V;s.kn=H['kne.L'][2];s.an=H['ank.L'][2];s.hip=H['hip.L'][2];s.sho=H['sho.L'][2];s.hb=H['head'];s.ey=s.r.J['eye.L'][0];s.ez=s.ey[2]
        s.top=V[np.unique(np.array(s.r.F['body']).ravel()),2].max(); q=(np.abs(V[:,1])<.03); s.fx=V[q&(np.abs(V[:,2]-s.hip-.09)<.03),0].max(); s.bx=V[q&(np.abs(V[:,2]-s.hip-.09)<.03),0].min(); s.cx=V[q&(np.abs(V[:,2]-s.sho+.09)<.03),0].max()
        s.hd=scale/1.06
    def frame(s,S):
        e,w=s.H['elb.'+S],s.H['wri.'+S];ax=nz(w-e);u=s.r.J[f'finger2-1.{S}'][0]-s.r.J[f'finger5-1.{S}'][0];u=nz(u-ax*np.dot(u,ax));return w,ax,u,np.cross(ax,u)
    def skin(s,m='skin'): s.region('body',lambda c:np.ones(len(c),bool),0,m)
    def pants(s,m,lo,puff=.03,at=None,off=.015): 
        at=at or s.kn+.04; s.region('helper-tights',lambda c:(c[:,2]<s.hip+.10)&(c[:,2]>lo)&(np.abs(c[:,1])<.42),lambda V:off+puff*np.exp(-((V[:,2]-at)/.10)**2),m,smooth=1)
    def belt(s,m,off=.030,lo=.05,hi=.14): s.region('helper-tights',lambda c:(c[:,2]<s.hip+hi)&(c[:,2]>s.hip+lo)&(np.abs(c[:,1])<.42),off,m,smooth=1)
    def torso(s,m,off=.014,lo=.06,hi=.045,w=.215,neck=True): s.region('helper-tights',lambda c:(c[:,2]>s.hip+lo)&(c[:,2]<s.sho+hi)&(np.abs(c[:,1])<w)&~(neck&(c[:,2]>s.sho-.03)&(np.abs(c[:,1])<.055)&(c[:,0]>.0)),off,m)
    def shins(s,m,off=.012,hi=-.08): s.region('body',lambda c:(c[:,2]<s.kn+hi)&(c[:,2]>s.an+.005)&(np.abs(c[:,1])<.42),off,m)
    def boots(s,m,off=.012,hi=.05): s.region('body',lambda c:(c[:,2]<s.an+hi)&(np.abs(c[:,1])<.42),off,m)
    def face(s,eye='eye',pup='pupil',brow='hair',tilt=.028,k=1.,thick=1.):
        for sg in (1,-1):
            y=abs(s.ey[1])*sg;x=s.ey[0]+.0145*k;A,T=ico(1);s.rigid('head',A*[.006,.0165*k,.009*k]+[x,y,s.ez],T,eye);s.rigid('head',A*[.006,.0075*k,.0095*k]+[x+.0045,y-.003,s.ez],T,pup)
            if brow: A,T=tube([[x+.010,y-.018*sg*k,s.ez+.012],[x+.011,y,s.ez+.020],[x-.002,y+.026*sg*k,s.ez+tilt]],[.0075*thick,.008*thick,.004],6);s.rigid('head',A,T,brow)
    def cap(s,m,line=.066,back=.018,off=.014,low=-.06): s.region('body',lambda c:((c[:,2]>s.ez+line)|((c[:,0]<s.hb[0]+back)&(c[:,2]>s.ez+low))|((c[:,0]<s.hb[0]+.052)&(np.abs(c[:,1])>.050)&(c[:,2]>s.ez+.01))),off,m)
    def buckle(s,m,r=.05,z=.09): A,T=lathe([(0,r),(.02,r),(.03,r*.7),(.028,r*.5),(.04,r*.35),(.045,0)],[1,0,0],[s.fx+.012,0,s.hip+z],16);s.rigid('pelvis',A,T,m)
    def bracer(s,m,L=.15,r=.05):
        for S in 'LR': w,ax,u,v=s.frame(S);A,T=lathe([(-.005,r*.8),(0,r),(L*.5,r*.96),(L-.005,r*.82),(L,r*.6)],ax,w-ax*(L+.015),12);s.rigid('farm2.'+S,A,T,m)
    def pauldron(s,m1,m2,n=3,r=.09,spike=None):
        for S,sg in (('L',1),('R',-1)):
            sh=s.H['sho.'+S]
            for k in range(n): A,T=ico(2);s.rigid('uarm1.'+S,A*[r*(1-.09*k),r*.88,r*.6]+sh+[0,sg*(.018+.03*k),.045-.034*k],T,m1 if k==0 else m2)
            if spike: A,T=tube([sh+[0,sg*.02,.07],sh+[-.05,sg*.07,.14],sh+[-.12,sg*.10,.19]],[.03,.02,.002],6,flat=.5);s.rigid('uarm1.'+S,A,T,spike)
    def flap(s,bone,x,z,dirv,n,seg,cols,w,mat,trim,taper=1.2,**k):
        c=[Chain(bone,[x,(j-(cols-1)/2)*w,z],dirv,n,seg,1,**k) for j in range(cols)];s.cl.append((c,mat,trim,taper));return c
    def skirt(s,arcs,n,seg,mat,trim,rx=.135,ry=.165,z=.075,out=.28,**k):
        for a0,a1 in arcs:
            col=[]
            for j in range(5): a=np.radians(a0+(a1-a0)*j/4);o=[np.cos(a),np.sin(a)];col.append(Chain('pelvis',[o[0]*rx,o[1]*ry,s.hip+z],[o[0]*out,o[1]*out*.9,-1],n,seg,1,**k))
            s.cl.append((col,mat,trim,1.))
    def strand(s,bone,root,dirv,n,seg,rad,mat,flat=None,tip=None,**k): c=Chain(bone,root,dirv,n,seg,**k);s.tb.append((c,np.asarray(rad,float),mat,flat,tip));return c
    def done(s): s.ch=sum([c for c,_,_,_ in s.cl],[])+[t[0] for t in s.tb]
    def dyn(s,m,G,J,p):
        for chs,mat,trim,taper in s.cl:
            P=sheet_from(chs,G).copy();n=P.shape[0];mid=P[:,P.shape[1]//2:P.shape[1]//2+1];P=mid+(P-mid)*np.linspace(1,taper,n)[:,None,None];A,T=sheet(P);row=np.repeat(np.arange(n-1),2*(P.shape[1]-1));cc=np.tile(np.repeat(np.arange(P.shape[1]-1),2),n-1)
            m.add(A,T,np.where((row==n-2)|((cc==0)|(cc==P.shape[1]-2))&(P.shape[1]>3),s.mi[trim],s.mi[mat]))
        for c,rad,mat,flat,tip in s.tb:
            r=np.interp(np.linspace(0,1,c.n),np.linspace(0,1,len(rad)),rad)
            if tip: k=int(c.n*.68);A,T=tube(c.p[:k+1],r[:k+1],8,flat);m.add(A,T,s.mi[mat]);A,T=tube(c.p[k:],r[k:]*1.04,8,flat);m.add(A,T,s.mi[tip])
            else: A,T=tube(c.p,r,7,flat);m.add(A,T,s.mi[mat])
        if s.prop and 'wd' in J and not p.get('wx'): s.prop(m,J['wc'],nz(J['wd']))
        s.extra(m,G,J,p)
    def extra(s,m,G,J,p): pass
    def mesh(s,G,J,p):
        if not p.get('np'): return Fighter.mesh(s,G,J,p)
        rg=s.rg;s.rg=[r for i,r in enumerate(rg) if i not in s.props]
        try: return Fighter.mesh(s,G,J,p)
        finally: s.rg=rg
    props=()
    def tip(s,G,J):
        if s.prop: return J['wc']+J['wd']*(s.TL+.02)
        if hasattr(s,'tipR'): R,t=G['hand.R'];return R@s.tipR+t
        return None
RED=['#3c0c1c','#6e1420','#a82424','#d8442c','#f87c44'];SK=['#4c2028','#7c3a34','#ac5c40','#d48a58','#f0b880','#ffe0b0'];EYE=[('eye',dict(ramp=['#f8f4e8']*2,w=2.5)),('pupil',dict(ramp=['#140a14']*2,w=3))]
class Giong(Hero):
    name='giong';TL=.92;TB=.55
    def __init__(s):
        s.init([(D+'universal-male-young-maxmuscle-averageweight',.8),(D+'universal-male-young-averagemuscle-averageweight',.2),(D+'asian-male-young',1),('torso/torso-vshape-incr',.7),('armslegs/l-upperarm-shoulder-muscle-incr',.7),('armslegs/r-upperarm-shoulder-muscle-incr',.7),('eyebrows/eyebrows-angle-down',.8),('chin/chin-width-incr',.3)],1.11)
        IR=['#12141e','#262c3c','#46526a','#7484a0','#b4c4d8','#f4fcff']
        lam=lambda R:((np.sin(R[:,2]*150)>.72)*-1.6+((np.sin(R[:,2]*150)<-.6)&(np.sin((R[:,1]+R[:,0])*140)>.8))*1.4)
        s.setm([('skin',dict(ramp=SK,rim='#ffd080')),('iron',dict(ramp=IR,rim='#ffb050',tex=lam,spec=.55)),('steel',dict(ramp=IR,rim='#ffc070',spec=.6)),('gold',dict(ramp=GOLD,spec=.5,w=1.4)),('red',dict(ramp=RED,rim='#ffd080')),('pants',dict(ramp=['#2c1424','#5a1c28','#8c3030','#bc5440'],rim='#ffb060')),('hair',dict(ramp=['#100c18','#241a24','#44302c'])),*EYE,
          ('bam',dict(ramp=['#5c3a08','#a06c10','#d8a820','#f8dc50','#fff8b0'],w=1.4,rim='#ffffc0')),('node',dict(ramp=['#4c3008','#7c5810','#b08c20'],w=1.6)),('leaf',dict(ramp=['#143c1c','#2c7428','#5cb038','#b0e868'],w=1.3))])
        s.skin();s.pants('pants',s.an+.05,.02);s.shins('steel',.016,-.03);s.boots('steel',.014);s.torso('iron',.024);s.belt('gold',.036,.07,.125);s.buckle('gold',.055,.10);s.bracer('steel',.17,.054);s.pauldron('steel','iron',3,.105)
        for S in 'LR': A,T=ico(2);s.rigid('shin.'+S,A*[.05,.052,.055]+s.H['kne.'+S]+[.03,0,.0],T,'gold')
        A,T=lathe([(0,.075),(.012,.075),(.02,.055),(.024,.03),(.034,0)],[1,0,0],[s.cx+.02,0,s.sho-.10],16);s.rigid('chest',A,T,'gold')
        s.cap('hair',.09);s.face(tilt=.030,thick=1.1);c=[s.hb[0]+.012,0,s.ez+.035]
        A,T=lathe([(0,.112),(.018,.120),(.03,.108),(.07,.100),(.11,.078),(.145,.045),(.17,.018),(.21,.008),(.23,0)],[-.05,0,1],c,18);s.rigid('head',A,T,'steel');A,T=lathe([(.0,.114),(.0,.124),(.022,.124),(.022,.112)],[-.05,0,1],c,18);s.rigid('head',A,T,'gold')
        A,T=lathe([(0,.026),(.012,.022),(.02,0)],[1,0,0],[s.hb[0]+.128,0,s.ez+.055],8);s.rigid('head',A,T,'red')
        for sg in (1,-1): A,T=sheet(np.array([[[s.hb[0]+.06,sg*.10,s.ez+.04],[s.hb[0]-.05,sg*.102,s.ez+.04]],[[s.hb[0]+.05,sg*.094,s.ez-.08],[s.hb[0]-.03,sg*.10,s.ez-.06]]]));s.rigid('head',A,T,'steel')
        for i in range(3): s.strand('head',[s.hb[0]-.0,(i-1)*.012,s.ez+.235],[-.7,(i-1)*.25,.45],8,.045,[.012,.022,.020,.003],'red',stiff=.05,damp=.88,grav=-.0010,wind=.0016)
        s.skirt([(-38,38),(48,132),(-132,-48),(145,215)],6,.066,'iron','gold',rx=.15,ry=.18,out=.34,stiff=.12,damp=.85,grav=-.0024)
        s.flap('chest',-.13,s.sho+.02,[-.35,0,-1],9,.085,6,.062,'red','gold',1.35,stiff=.05,damp=.9,grav=-.0017,wind=.0010);s.done()
    def prop(s,m,c,d):
        u=np.array([-d[2],0,d[0]]);u=nz(u) if np.linalg.norm(u)>.1 else np.array([0,0,1.]);L=s.TL+s.TB;n=9
        for i in range(n): a=c-d*s.TB+d*L*i/n;b=a+d*L/n;A,T=tube([a,a+d*.02,b-d*.02,b],[.024,.021,.021,.024],8);m.add(A,T,s.mi['bam']);A,T=tube([b-d*.008,b+d*.008],[.027,.027],8);m.add(A,T,s.mi['node'])
        for k,(at,sg,l) in enumerate(((.98,1,.17),(1.,-1,.18),(.88,1,.15),(.80,-1,.16),(1.02,.2,.2),(.70,1,.12))): r=c+d*(L*at-s.TB);q=nz(d*.75+u*sg*.8+np.array([0,.25*(-1)**k,0]));A,T=tube([r,r+q*l*.4,r+q*l*.75,r+q*l],[.006,.026,.018,.001],5,flat=.3);m.add(A,T,s.mi['leaf'])
class KimQuy(Hero):
    name='quy'
    def __init__(s):
        s.init([(D+'universal-male-young-maxmuscle-maxweight',.6),(D+'universal-male-young-averagemuscle-maxweight',.4),(D+'asian-male-young',1),('torso/torso-scale-horiz-incr',.8),('armslegs/l-foot-scale-incr',.9),('armslegs/r-foot-scale-incr',.9)],1.0)
        def hexa(R):
            a=R[:,1]*15;b=R[:,2]*13;r=np.floor(b);dx=np.abs(((a+.5*(r%2))%1)-.5);dz=np.abs((b%1)-.5);e=np.maximum(dx*1.7+dz*.5,dz*1.6);return (e>.72)*-2.2+(e<.35)*.7
        sc=lambda R:(np.sin(R[:,2]*120+np.sin(R[:,1]*90)*1.2)*np.sin(R[:,1]*130+R[:,0]*90)>.55)*-.9
        GR=['#0e2c2c','#1a504a','#2c8064','#58b07c','#a0dc98','#e4ffc8']
        s.setm([('skin',dict(ramp=GR,rim='#ffe090',tex=sc)),('shell',dict(ramp=['#2a1410','#5c2c14','#94541c','#cc8c2c','#f4c850','#fff4a8'],rim='#ffe890',tex=hexa,spec=.35)),('rim',dict(ramp=['#4c2c10','#906020','#d0a040','#f8e080'],w=1.4,rim='#ffffc0')),('plast',dict(ramp=['#5c4420','#9c7c3c','#d4b868','#f8e8a8','#fffce0'],tex=lambda R:(np.sin(R[:,2]*78)>.80)*-1.8)),
          ('gold',dict(ramp=GOLD,spec=.6,w=1.5)),('white',dict(ramp=['#6c80a0','#a8bcd0','#e0ecf4','#ffffff'],w=1.4)),('cloth',dict(ramp=['#401028','#7c1c30','#b83834','#e87048'],rim='#ffc080')),('eye',dict(ramp=['#ffe860']*2,w=2.6)),('pupil',dict(ramp=['#101010']*2,w=3)),('gem',dict(ramp=['#ff8010','#ffd040','#ffffc0'],w=2)),('wood',dict(ramp=['#3c1c14','#743c20','#b06c34','#e0a860'],w=1.4))])
        nk=s.H['neck'][2];s.region('body',lambda c:(c[:,2]<nk+.045)|(np.abs(c[:,1])>.12),0,'skin');s.pants('cloth',s.kn-.02,.02);s.belt('gold',.034,.05,.12);s.buckle('gem',.045,.085)
        s.region('helper-tights',lambda c:(c[:,2]>s.hip+.11)&(c[:,2]<s.sho+.01)&(np.abs(c[:,1])<.15)&(c[:,0]>-.01),.026,'plast',smooth=1)
        A,T=ico(3);A=A.copy();A[:,0]=np.where(A[:,0]>0,A[:,0]*.35,A[:,0]);A=A*[.215,.275,.355]+[-.115,0,s.hip+.31];s.rigid('chest',A,T,'shell')
        q=np.linspace(0,2*np.pi,25);A,T=tube(np.stack([np.full(25,-.10),.275*np.cos(q),s.hip+.31+.355*np.sin(q)],1),.030,7);s.rigid('chest',A,T,'rim')
        for a,z in ((0,.30),(-.02,.08),(-.02,-.14)): A,T=lathe([(0,.045),(.035,.028),(.06,0)],[-1,0,.2],[-.315+abs(z-.1)*.18,0,s.hip+.31+z*.8],7);s.rigid('chest',A,T,'rim')
        h=s.hb+np.array([.055,0,.075]);A,T=tube([[s.H['neck'][0]-.03,0,nk-.03],[s.hb[0]-.01,0,s.hb[2]+.0],h-[.02,0,0]],[.088,.078,.07],12);s.rigid('neck',A,T,'skin')
        A,T=ico(3);B=A.copy();f=B[:,0]>0;B[f,1:]*=(1-.38*B[f,0]**1.5)[:,None];s.rigid('head',B*[.135,.092,.090]+h,T,'skin')
        A,T=tube([h+[.10,0,.012],h+[.150,0,-.004],h+[.162,0,-.045]],[.045,.030,.003],8);s.rigid('head',A,T,'plast');A,T=tube([h+[.07,0,-.045],h+[.135,0,-.048]],[.036,.016],8);s.rigid('head',A,T,'plast')
        for sg in (1,-1): A,T=ico(1);s.rigid('head',A*[.022,.014,.021]+h+[.062,sg*.066,.026],T,'eye');s.rigid('head',A*[.011,.010,.014]+h+[.070,sg*.076,.026],T,'pupil');A,T=tube([h+[.095,sg*.055,.050],h+[.05,sg*.078,.062],h+[.0,sg*.085,.050]],[.012,.017,.008],6);s.rigid('head',A,T,'white');s.strand('head',h+[.04,sg*.082,.055],[-.55,sg*.3,-.6],6,.036,[.012,.010,.003],'white',stiff=.1,damp=.86,grav=-.0010)
        for k in range(5): s.strand('head',h+[.075-.018*abs(k-2),(k-2)*.020,-.060],[.05,(k-2)*.06,-1],7,.040,[.020,.022,.014,.003],'white',stiff=.12,damp=.85,grav=-.0014)
        A,T=lathe([(0,.055),(.02,.062),(.028,.05)],[-.25,0,1],h+[-.025,0,.068],12);s.rigid('head',A,T,'gold')
        for k in range(-1,2): A,T=tube([h+[-.02+.03*(k==0),k*.045,.085],h+[-.035,k*.055,.14+.03*(k==0)]],[.018,.002],6);s.rigid('head',A,T,'gold')
        s.bracer('gold',.12,.062);w,ax,u,v=s.frame('R') # nỏ thần: vertical prod so the silhouette reads side-on
        o=w+ax*.06;A,T=tube([o-ax*.14,o+ax*.10,o+ax*.40],[.026,.030,.020],8);s.rigid('hand.R',A,T,'wood');z=o+ax*.34;q=np.linspace(-1,1,13);pts=np.array([z+u*t*.30-ax*(.16*t*t)+ax*.05*(abs(t)>.9) for t in q]);A,T=tube(pts,.012+.016*(1-np.abs(q)),7);s.rigid('hand.R',A,T,'gold');A,T=tube([pts[0],o+ax*.06,pts[-1]],.005,4);s.rigid('hand.R',A,T,'white');A,T=tube([o+ax*.02,o+ax*.46,o+ax*.54],[.008,.008,.018],6);s.rigid('hand.R',A,T,'gem');s.tipR=o+ax*.56
        s.flap('pelvis',s.fx+.02,s.hip+.03,[.1,0,-1],6,.062,5,.036,'cloth','gold',1.25,stiff=.11,damp=.87,grav=-.0024);s.done()
class ThachSanh(Hero):
    name='sanh'
    def __init__(s):
        s.init([(D+'universal-male-young-maxmuscle-averageweight',.6),(D+'universal-male-young-averagemuscle-averageweight',.4),(D+'asian-male-young',1),('torso/torso-vshape-incr',.6),('armslegs/l-upperarm-muscle-incr',.4),('armslegs/r-upperarm-muscle-incr',.4)],1.07)
        s.setm([('skin',dict(ramp=['#482020','#7c3c2c','#b06438','#d89454','#f4c47c','#ffecb8'],rim='#ffd088')),('khaki',dict(ramp=['#2c1c14','#5c3c20','#907038','#c4a058','#ecd48c'],rim='#ffe0a0')),('white',dict(ramp=['#5c5870','#a09cac','#dcd8d4','#ffffff'],rim='#ffe0b0')),('hair',dict(ramp=['#0c0a14','#1c1820','#3c302c','#685038'],rim='#d09050')),('gold',dict(ramp=GOLD,spec=.6,w=1.5)),*EYE,('wood',dict(ramp=['#2c1410','#5c2c18','#985428','#d09048'],w=1.3)),('steel',dict(ramp=['#1c2434','#48586c','#8ca0b0','#d4e4ec','#ffffff'],spec=.6,w=1.5)),('blue',dict(ramp=['#0c2048','#18407c','#2c70b0','#60b0dc'],rim='#ffd8a0')),('bead',dict(ramp=['#6c1818','#c03828','#ff8850'],w=1.6))])
        s.skin();s.pants('khaki',s.kn-.10,.035);s.shins('white',.010,-.16);s.belt('blue',.032,.045,.125);s.cap('hair',.060,.018,.013);s.face(tilt=.024)
        for k in range(-3,4): a=k*.33;y=np.sin(a)*.112;zt=s.H['neck'][2]-.075*np.cos(a);xf=s.V[(np.abs(s.V[:,1]-y)<.018)&(np.abs(s.V[:,2]-zt)<.018)&(np.abs(s.V[:,1])<.2),0].max();A,T=ico(1);s.rigid('chest',A*(.017 if k else .026)+[xf+.012,y,zt],T,'bead' if k else 'gold')
        s.region('body',lambda c:(c[:,2]>s.ez+.032)&(c[:,2]<s.ez+.060),.016,'blue');c=np.array([s.hb[0]-.055,0,s.top-.005]);A,T=ico(2);s.rigid('head',A*[.052,.05,.05]+c+[0,0,.025],T,'hair');A,T=lathe([(0,.036),(.012,.042),(.024,.036)],[-.45,0,1],c-[0,0,.012],10);s.rigid('head',A,T,'blue')
        for i in range(2): s.strand('head',[s.hb[0]-.09,(i-.5)*.04,s.ez+.045],[-1,(i-.5)*.3,-.4],8,.042,[.012,.018,.016,.006],'blue',flat=.3,stiff=.05,damp=.88,grav=-.0011,wind=.0016)
        # golden bow and quiver on the back, strap across the chest
        z0=s.hip+.33;q=np.linspace(-1,1,15);bw=np.array([[-.165-.05*(1-t*t)+.0,.10-.26*t,z0+.36*t+.05] for t in q]);A,T=tube(bw,.010+.012*(1-np.abs(q)),7);s.rigid('chest',A,T,'gold');A,T=tube([bw[0],bw[-1]],.004,4);s.rigid('chest',A,T,'white')
        A,T=tube([[-.17,-.02,z0-.16],[-.19,-.10,z0+.20]],[.034,.042],9);s.rigid('chest',A,T,'wood')
        for i in range(4): A,T=tube([[-.19,-.10+.012*(i-1.5),z0+.19],[-.20-.008*i,-.12+.02*(i-1.5),z0+.32]],[.006,.017],5,flat=.4);s.rigid('chest',A,T,'bead' if i%2 else 'white')
        s.bracer('khaki',.11,.047);n0=len(s.rg);w,ax,u,v=s.frame('R');u,ax=nz(u+ax*.95),nz(ax-u*.95);o=w+(ax+u)*.053;A,T=tube([o-u*.22,o,o+u*.40],[.017,.015,.016],8);s.rigid('hand.R',A,T,'wood');A,T=blade(o+u*.36,u,ax,np.array(AXE)*1.12,.026);s.rigid('hand.R',A,T,'steel');A,T=tube([o+u*.29,o+u*.31],[.026,.026],8);s.rigid('hand.R',A,T,'gold');s.tipR=o+u*.38+ax*.16;s.props=set(range(n0,len(s.rg)))
        s.flap('pelvis',s.fx+.025,s.hip+.03,[.1,0,-1],7,.064,4,.034,'white','blue',1.3,stiff=.10,damp=.87,grav=-.0022);s.flap('pelvis',-.135,s.hip+.05,[-.25,0,-1],7,.066,4,.04,'white','blue',1.4,stiff=.08,damp=.88,grav=-.0020,wind=.0003);s.done()
    def extra(s,m,G,J,p):
        if p.get('bow'):
            a,b=J['palm.L'],J['palm.R'];d=nz(a-b);u=nz(np.array([-d[2],0,d[0]]));q=np.linspace(-1,1,17);P=np.array([a+u*t*.44-d*(.20*t*t) for t in q]);A,T=tube(P,.012+.015*(1-np.abs(q)),7);m.add(A,T,s.mi['gold'])
            r=b if p['bow']<2 else (P[0]+P[-1])/2;A,T=tube([P[0],r,P[-1]],.005,4);m.add(A,T,s.mi['white'])
            if p['bow']<2: A,T=tube([b,a+d*.10,a+d*.17],[.008,.008,.020],6);m.add(A,T,s.mi['bead'])
        if p.get('dan'):
            a,b=J['palm.L'],J['palm.R'];d=nz(a-b);c=b+d*.02+np.array([.03,-.05,0]);A,T=lathe([(-.045,.10),(-.03,.135),(.03,.135),(.045,.12),(.047,0)],[0,-1,0],c,20);m.add(A,T,s.mi['wood']);A,T=lathe([(.05,.05),(.052,0)],[0,-1,0],c,12);m.add(A,T,s.mi['gold']);e=c+nz(a-c)*.62;A,T=tube([c,e,e+np.array([-.05,0,.03])],[.022,.018,.026],7);m.add(A,T,s.mi['khaki']);A,T=tube([c-[0,.055,0],e-[0,.02,0]],.005,4);m.add(A,T,s.mi['white'])
class HoTinh(Hero):
    name='ho'
    def __init__(s):
        s.init([(D+'universal-female-young-averagemuscle-averageweight',.6),(D+'universal-female-young-maxmuscle-minweight',.4),(D+'asian-female-young',1),('head/head-invertedtriangular',.5)],1.03)
        pat=lambda R:(np.zeros(len(R)),((np.sin(R[:,2]*70)*np.sin(R[:,1]*70+R[:,0]*50)>.72),GOLD))
        s.setm([('skin',dict(ramp=['#6c3c4c','#a86c6c','#dca48c','#f8d0b0','#ffeedc'],rim='#d0e0ff')),('crim',dict(ramp=['#380820','#701030','#b01c38','#e44848','#ff9470'],rim='#ffd0c0',tex=pat)),('white',dict(ramp=['#686890','#a8a8c8','#e0dcec','#ffffff'],rim='#ffe0e0')),('fur',dict(ramp=['#7c2c14','#c05418','#f08828','#ffc058','#fff0a8'],rim='#fff0c0',w=1.2)),('furw',dict(ramp=['#8c84a8','#ccc4dc','#fff8f4','#ffffff'],w=1.4)),('hair',dict(ramp=['#0c0818','#1c1430','#3c2c58','#6c549c'],rim='#c8a0ff')),('gold',dict(ramp=GOLD,spec=.5,w=1.4)),('eye',dict(ramp=['#fffaf0']*2,w=2.6)),('pupil',dict(ramp=['#ff7800']*2,w=3)),('lip',dict(ramp=['#c01838','#ff5060'],w=3)),('gem',dict(ramp=['#20a0e8','#80e8ff','#ffffff'],w=2))])
        s.skin();s.pants('white',s.an+.03,.018,s.an+.12,.012);s.boots('crim',.010,.04);s.torso('crim',.013,.06,-.005,.20,True)
        s.region('helper-tights',lambda c:(np.abs(c[:,1])>.19)&(c[:,2]>s.H['wri.L'][2]-.02)&(c[:,2]<s.sho+.06)&(c[:,2]>s.hip+.03),lambda V:.012+.045*np.clip((np.abs(V[:,1])-.30)/.25,0,1),'white');s.belt('gold',.024,.085,.135);s.buckle('gem',.032,.11)
        for k in range(13): a=np.radians(-150+k*25);A,T=ico(1);s.rigid('chest',A*[.036,.034,.032]+[s.H['neck'][0]-.005+.085*np.cos(a),.105*np.sin(a),s.H['neck'][2]-.005-.018*np.cos(a)],T,'furw')
        s.cap('hair',.058,.022,.015);s.face(brow='hair',tilt=.026,k=1.12,thick=.7);A,T=ico(1);s.rigid('head',A*[.005,.013,.006]+[s.ey[0]+.024,0,s.ez-.068],T,'lip')
        for sg in (1,-1):
            c=np.array([s.hb[0]-.005,sg*.055,s.top-.015]);A,T=tube([c,c+[-.005,sg*.018,.06],c+[-.02,sg*.03,.125]],[.040,.030,.002],7,flat=.5);s.rigid('head',A,T,'fur');A,T=tube([c+[.014,0,.012],c+[.010,sg*.016,.05],c+[-.008,sg*.024,.09]],[.022,.015,.001],6,flat=.4);s.rigid('head',A,T,'furw')
            A,T=tube([[s.ey[0]-.018,sg*.032,s.ez+.085],[s.ey[0]+.010,sg*.052,s.ez+.045],[s.ey[0]-.004,sg*.070,s.ez-.02],[s.ey[0]-.014,sg*.072,s.ez-.12]],[.018,.016,.011,.002],6);s.rigid('head',A,T,'hair')
        A,T=tube([[s.hb[0]+.0,-.06,s.top+.0],[s.hb[0]-.03,-.10,s.top+.02],[s.hb[0]-.06,-.13,s.top-.0]],[.006,.016,.004],6);s.rigid('head',A,T,'gold')
        for k in range(9): a=np.radians(115+k*130/8);s.strand('head',[s.hb[0]+np.cos(a)*.075,np.sin(a)*.072,s.hb[2]+.11],[-.45,np.sin(a)*.25,-.9],10,.056,[.026,.028,.022,.003],'hair',stiff=.085,damp=.86,grav=-.0012,wind=.0010,hair=True)
        s.skirt([(-30,30),(40,130),(-130,-40),(140,220)],8,.078,'crim','furw',rx=.118,ry=.145,z=.09,out=.30,stiff=.065,damp=.87,grav=-.0021,wind=.0002)
        for k in range(9): a=np.radians(-14+k*15.5);y=((k*5)%9-4)*.05;s.strand('pelvis',[s.bx-.01,y*.25,s.hip+.06],[-np.cos(a),y*1.6,np.sin(a)],11,.074,[.018,.036,.058,.062,.040,.004],'fur',tip='furw',stiff=.10,damp=.90,grav=-.0004,wind=.0004)
        s.done()
class ChanTinh(Hero):
    name='chan'
    def __init__(s):
        s.init([(D+'universal-male-young-maxmuscle-maxweight',1),(D+'asian-male-young',1),('torso/torso-vshape-incr',1),('torso/torso-scale-horiz-incr',.9),('torso/torso-muscle-pectoral-incr',1),('torso/torso-muscle-dorsi-incr',1),('armslegs/l-upperarm-muscle-incr',1),('armslegs/r-upperarm-muscle-incr',1),('armslegs/l-upperarm-shoulder-muscle-incr',1),('armslegs/r-upperarm-shoulder-muscle-incr',1),('armslegs/l-lowerarm-muscle-incr',1),('armslegs/r-lowerarm-muscle-incr',1),('head/head-square',1),('chin/chin-width-incr',1),('armslegs/l-foot-scale-incr',1),('armslegs/r-foot-scale-incr',1),('armslegs/l-hand-scale-incr',1),('armslegs/r-hand-scale-incr',1)],1.26)
        def sc(R):
            a=R[:,1]*44;b=R[:,2]*44;r=np.floor(b);q=np.hypot(((a+.5*(r%2))%1)-.5,(b%1)-.9);back=(R[:,0]<.02)|(R[:,2]<s.kn);return np.where(back,(q>.52)*-1.0,0)+np.where((R[:,0]>.06)&(np.abs(R[:,1])<.16)&(R[:,2]>s.hip),.9+(np.sin(R[:,2]*70)>.85)*-1.6,0)
        s.setm([('skin',dict(ramp=['#1c1030','#38204c','#5c3c6c','#84648c','#b498a4','#ecd8c0'],rim='#a0ff70',tex=sc)),('green',dict(ramp=['#10240c','#28501c','#548430','#98bc48','#e0f088'],rim='#e0ff90')),('horn',dict(ramp=['#3c2c24','#7c6448','#c4ac78','#f8ecc0'],w=1.4)),('hair',dict(ramp=['#0c140c','#1c3418','#3c6424','#78a838'],rim='#d0ff70')),('tiger',dict(ramp=['#4c2008','#a05010','#e09028','#ffcc60'],tex=lambda R:(np.zeros(len(R)),((np.sin(R[:,2]*85+np.sin(R[:,1]*40)*2.2)>.55),['#180c10','#2c1814'])))),('iron',dict(ramp=['#14141c','#30303c','#5c5c68','#9c9ca4'],spec=.4,w=1.3)),('eye',dict(ramp=['#ffee20']*2,w=3)),('pupil',dict(ramp=['#c01000']*2,w=3)),('maw',dict(ramp=['#400814','#901020'],w=2))])
        s.skin();s.pants('tiger',s.kn+.10,.02,s.kn+.14);s.belt('iron',.034,.05,.13);s.buckle('horn',.07,.09);s.face(brow='hair',tilt=.040,k=1.35,thick=1.7);x=s.ey[0]
        for sg in (1,-1):
            c=np.array([s.hb[0]+.03,sg*.060,s.top-.03]);A,T=tube([c,c+[.02,sg*.05,.055],c+[.075,sg*.075,.135],c+[.15,sg*.05,.19]],[.036,.032,.021,.002],8);s.rigid('head',A,T,'horn')
            A,T=tube([[x+.012,sg*.032,s.ez-.128],[x+.040,sg*.040,s.ez-.105],[x+.036,sg*.044,s.ez-.055]],[.014,.012,.001],6);s.rigid('head',A,T,'horn');A,T=tube([[s.hb[0]+.01,sg*.09,s.ez+.0],[s.hb[0]-.03,sg*.14,s.ez+.03],[s.hb[0]-.08,sg*.18,s.ez+.075]],[.030,.020,.001],6,flat=.4);s.rigid('head',A,T,'skin')
        A,T=tube([[x+.012,-.035,s.ez-.100],[x+.020,0,s.ez-.104],[x+.012,.035,s.ez-.100]],[.006,.010,.006],6);s.rigid('head',A,T,'maw')
        r=rs(3)
        for k in range(16): u=k/15;b=np.array([s.hb[0]+.02-.12*u,(k%2-.5)*.05,s.top-.0-.26*u]);d=nz(np.array([-.75-.2*u,(k%2-.5)*.7,.75-1.0*u]));A,T=tube([b,b+d*.07,b+d*(.15+.03*r.rand())+[0,0,-.01]],[.034,.024,.001],6);s.rigid('head' if u<.75 else 'neck',A,T,'hair')
        for k in range(6): A,T=lathe([(0,.045-.003*k),(.05,.022),(.10-.008*k,0)],[-1,0,.45],[-.17+.02*abs(k-2),0,s.sho+.03-.11*k],6);s.rigid('chest' if k<4 else 'belly',A,T,'green')
        s.pauldron('iron','iron',1,.11)
        for S,sg in (('L',1),('R',-1)):
            A,T=lathe([(0,.036),(.05,.018),(.10,0)],[0,sg*.6,.8],s.H['sho.'+S]+[0,sg*.05,.09],7);s.rigid('uarm1.'+S,A,T,'horn');w,ax,u,v=s.frame(S)
            for q in range(4): c=w+ax*.115+u*(1.5-q)*.034;A,T=tube([c,c+ax*.05,c+ax*.105-v*sg*.02],[.017,.013,.001],6);s.rigid('hand.'+S,A,T,'horn')
        s.bracer('iron',.12,.078);s.tail=s.strand('pelvis',[s.bx-.0,0,s.hip+.02],[-1,-.12,-.55],14,.098,[.115,.105,.085,.06,.035,.004],'green',stiff=.05,damp=.90,grav=-.0022)
        s.flap('pelvis',s.fx+.03,s.hip+.02,[.1,0,-1],6,.085,5,.052,'tiger','iron',1.2,stiff=.11,damp=.87,grav=-.0026);s.done()
class ThanSet(Hero):
    name='set'
    def __init__(s):
        s.init([(D+'universal-male-young-maxmuscle-averageweight',.75),(D+'universal-male-young-maxmuscle-minweight',.25),(D+'asian-male-young',1),('torso/torso-vshape-incr',.9),('torso/torso-muscle-pectoral-incr',.5),('armslegs/l-upperarm-shoulder-muscle-incr',.6),('armslegs/r-upperarm-shoulder-muscle-incr',.6),('eyebrows/eyebrows-angle-down',1),('chin/chin-triangle',.5)],1.09)
        def bolt(R): z=R[:,2]*9;t=np.abs(((z*1.0)%1)-.5)*2;return np.zeros(len(R)),((np.abs(np.arctan2(R[:,1]-np.sign(R[:,1])*.10,R[:,0])-(t-.5)*1.1)<.16),['#c08010','#f8d030','#fffcb0'])
        s.setm([('skin',dict(ramp=['#3c0820','#741424','#b43028','#e4603c','#ff9c64','#ffdca0'],rim='#fff080')),('indigo',dict(ramp=['#0c0c2c','#1c1c54','#343488','#5c60bc','#98a4ec'],rim='#fff080',tex=bolt)),('cloud',dict(ramp=['#242c4c','#48587c','#8094b0','#c4d4e4','#ffffff'],rim='#fff4a0')),('hair',dict(ramp=['#b06008','#f0a818','#ffe040','#fff8a0','#ffffff'],w=1.3)),('gold',dict(ramp=GOLD,spec=.6,w=1.5)),('eye',dict(ramp=['#e8ffff']*2,w=2.8)),('pupil',dict(ramp=['#60e0ff']*2,w=2.5)),('stone',dict(ramp=['#1c2434','#3c4c60','#687c90','#a4b8c4','#e4f4f8'],w=1.4,rim='#fff080')),('glow',dict(ramp=['#30c8ff','#a0f4ff','#ffffff'],w=2.4)),('wood',dict(ramp=['#2c1410','#5c2c18','#985428'],w=1.3))])
        s.skin();s.pants('indigo',s.an+.05,.045,s.an+.13);s.belt('gold',.034,.05,.135);s.buckle('glow',.045,.09);s.boots('gold',.010,.03);s.face(brow='hair',tilt=.036,thick=1.3)
        r=rs(8)
        for k in range(26): a=np.radians(35+r.uniform(0,290));u=r.rand();b=np.array([s.hb[0]+.0+np.cos(a)*.07*(1-u*.5),np.sin(a)*.07*(1-u*.5),s.ez+.07+u*.05]);d=nz(np.array([np.cos(a)*.7-.25,np.sin(a)*.7,.75+u*.6]));l=r.uniform(.12,.22);A,T=tube([b,b+d*l*.5,b+d*l+[-.03,0,.02]],[.030,.022,.001],5);s.rigid('head',A,T,'hair')
        s.cap('hair',.066,.012,.012)
        for k in range(5): y=(k-2)*.020;A,T=tube([[s.ey[0]+.008-.004*abs(k-2),y,s.ez-.112],[s.ey[0]+.022,y*1.2,s.ez-.15],[s.ey[0]+.016,y*1.5,s.ez-.215+.012*abs(k-2)]],[.017,.013,.001],5);s.rigid('head',A,T,'hair')
        s.pauldron('gold','indigo',2,.092,'gold');s.region('body',lambda c:(np.abs((c[:,2]-s.sho+.02)+(c[:,1])*1.15)<.045)&(np.abs(c[:,1])<.19)&(c[:,2]>s.hip+.12),.014,'gold');s.bracer('gold',.13,.052)
        for S,sg in (('R',-1),('L',1)):
            w,ax,u,v=s.frame(S);u,ax=nz(u+ax*.95),nz(ax-u*.95);o=w+(ax+u)*.053;A,T=tube([o-u*.13,o+u*.24],[.015,.016],7);s.rigid('hand.'+S,A,T,'wood');B=np.array(AXE)*1.0;A,T=blade(o+u*.21,u,ax,B,.034);s.rigid('hand.'+S,A,T,'stone');A,T=tube([o+u*.21+ax*q[0]*1.03+u*q[1]*1.03 for q in AXE[2:6]],.011,5);s.rigid('hand.'+S,A,T,'glow')
            if S=='R': s.tipR=o+u*.22+ax*.17
        for i in range(2): s.strand('chest',[-.12,(i-.5)*.22,s.sho+.03],[-1,(i-.5)*.4,-.5],11,.060,[.022,.034,.036,.030,.012],'cloud',flat=.3,stiff=.03,damp=.91,grav=-.0011,wind=.0015)
        s.flap('pelvis',s.fx+.025,s.hip+.03,[.1,0,-1],7,.068,5,.036,'gold','indigo',1.25,stiff=.11,damp=.87,grav=-.0023);s.flap('pelvis',-.135,s.hip+.05,[-.25,0,-1],8,.070,5,.044,'indigo','gold',1.4,stiff=.08,damp=.88,grav=-.0020,wind=.0004);s.done()
NEW=dict(giong=Giong,quy=KimQuy,sanh=ThachSanh,ho=HoTinh,chan=ChanTinh,set=ThanSet)
