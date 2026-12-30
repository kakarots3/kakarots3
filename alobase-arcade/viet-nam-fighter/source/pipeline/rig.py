import numpy as np, body
from numpy import cos,sin,radians as rad
def nz(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-12)
def Rx(a): c,s=cos(rad(a)),sin(rad(a)); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a): c,s=cos(rad(a)),sin(rad(a)); return np.array([[c,0,s],[0,1,0],[-s,0,c]])   # +a : pitch forward (z->x)
def Rz(a): c,s=cos(rad(a)),sin(rad(a)); return np.array([[c,-s,0],[s,c,0],[0,0,1]])   # +a : yaw left (away from camera)
def frame(d,n):
    d=nz(d); n=nz(n-d*np.dot(n,d)); return np.stack([d,n,np.cross(d,n)],1)
def swing(a,b):
    a=nz(a);b=nz(b);v=np.cross(a,b);c=np.dot(a,b)
    if c<-0.9999: return -np.eye(3)+2*np.outer(nz(np.cross(a,[0.3,0.5,0.8])),nz(np.cross(a,[0.3,0.5,0.8])))
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def rpow(R,t):
    a=np.arccos(np.clip((np.trace(R)-1)/2,-1,1))
    if a<1e-5: return np.eye(3)
    if a>3.1: a=3.1
    k=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]); k=nz(k); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]])
    return np.eye(3)+sin(a*t)*K+(1-cos(a*t))*K@K
def lerpR(A,B,t): return A@rpow(A.T@B,t)
class Rig:
    def __init__(s,mods,scale):
        s.V,s.F,s.M,s.BN,J=body.build(mods); s.V*=scale; J={k:(a*scale,b*scale) for k,(a,b) in J.items()}; s.J=J; s.sc=scale
        s.ix={b:i for i,b in enumerate(s.BN)}
        h=lambda k:J[k][0]
        s.rj={'pelvis':(h('upperleg01.L')+h('upperleg01.R'))/2,'waist':h('spine05'),'belly':h('spine03'),'chest':h('spine02'),'neck':h('neck01'),'head':h('head')}
        for S in 'LR':
            s.rj['clav.'+S]=h('clavicle.'+S); s.rj['sho.'+S]=h('upperarm01.'+S); s.rj['elb.'+S]=h('lowerarm01.'+S); s.rj['wri.'+S]=h('wrist.'+S)
            s.rj['hip.'+S]=h('upperleg01.'+S); s.rj['kne.'+S]=h('lowerleg01.'+S); s.rj['ank.'+S]=h('foot.'+S); s.rj['uarm2.'+S]=h('upperarm02.'+S); s.rj['farm2.'+S]=h('lowerarm02.'+S)
            s.rj['thigh2.'+S]=h('upperleg02.'+S); s.rj['toe.'+S]=(h('toe1-1.'+S)+h('toe3-1.'+S))/2; s.rj['palm.'+S]=(h('finger2-1.'+S)+h('finger4-1.'+S))/2
    def pose(s,p):
        """p: dict -> bone matrices {name:(R,t)} mapping rest->posed, plus joints"""
        rj=s.rj; G={}; Jp={}
        def put(b,R,rest,pos): G[b]=(R,pos-R@rest)
        ap=lambda b,x: G[b][0]@x+G[b][1]
        Rp=Rz(p['hy'])@Ry(p['hp'])@Rx(p['hr'])
        pc=np.array([p['px'],p.get('py',0),p['pz']])
        put('pelvis',Rp,rj['pelvis'],pc)
        prev='pelvis'; Rc=Rz(p['cy'])@Ry(p['cp'])@Rx(p['cr'])   # chest orientation absolute
        rel=Rp.T@Rc
        for b,t in (('waist',.33),('belly',.66),('chest',1.)):
            R=Rp@rpow(rel,t); pos=ap(prev,rj[b]); put(b,R,rj[b],pos); prev=b
        Rh=Rz(p['fy'])@Ry(p['fp'])@Rx(p['fr'])
        put('neck',lerpR(Rc,Rh,.45),rj['neck'],ap('chest',rj['neck'])); put('head',Rh,rj['head'],ap('neck',rj['head']))
        cc=(ap('chest',rj['sho.L'])+ap('chest',rj['sho.R']))/2; Jp['cc']=cc
        tg={}
        if p.get('w') is not None:  # weapon: grip centre rel. to chest, yaw,pitch dir; hand offsets
            wd=Rz(p['wy'])@np.array([cos(rad(p['wp'])),0,sin(rad(p['wp']))]); wc=cc+np.array(p['w']); Jp['wd']=wd; Jp['wc']=wc
            for S_,o_ in (('L',p.get('wa',.24)),('R',-p.get('wb',.24))):
                k=p.get('g'+S_,1.); tg[S_]=(wc+wd*o_)*k+(cc+np.array(p['h'+S_]))*(1-k)
        for S,sg in (('L',1),('R',-1)):
            tgt=tg.get(S); 
            if tgt is None: tgt=cc+np.array(p['h'+S])
            sh0=ap('chest',rj['sho.'+S]); d=nz(tgt-sh0); restd=Rc@np.array([0,sg*.75,-.65])
            sh=sh0+Rc@np.array([0,0,1.])*0.05*max(0,d[2]+.1)+d*0.035*max(0,np.dot(d,Rc@np.array([1.,0,0])))
            c0=ap('chest',rj['clav.'+S]); put('clav.'+S,swing(sh0-c0,sh-c0)@Rc,rj['clav.'+S],c0); sh=ap('clav.'+S,rj['sho.'+S])
            a=np.linalg.norm(rj['elb.'+S]-rj['sho.'+S]); b=np.linalg.norm(rj['wri.'+S]-rj['elb.'+S])
            pole=p.get('e'+S); pole=np.array(pole,float) if pole is not None else Rc@np.array([-.35,sg*.55,-1.])
            v=tgt-sh; L=min(np.linalg.norm(v),(a+b)*.995); L=max(L,abs(a-b)+.05); v=nz(v); wr=sh+v*L
            x=(a*a-b*b+L*L)/(2*L); y=np.sqrt(max(0,a*a-x*x)); pp=nz(pole-v*np.dot(pole,v)); el=sh+v*x+pp*y
            ru=rj['elb.'+S]-rj['sho.'+S]; rf=rj['wri.'+S]-rj['elb.'+S]; rn=np.cross(ru,rf); pn=np.cross(el-sh,wr-el)
            if np.linalg.norm(pn)<1e-4: pn=np.cross(v,pp)*-1
            Ru=frame(el-sh,pn)@frame(ru,rn).T; Rf=frame(wr-el,pn)@frame(rf,rn).T
            Rs=swing(Rc@ru,el-sh)@Rc
            put('uarm1.'+S,lerpR(Rs,Ru,.5),rj['sho.'+S],sh); put('uarm2.'+S,Ru,rj['elb.'+S],el)
            tw=p.get('tw'+S,0); ax=nz(wr-el); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]])
            q=lambda t:np.eye(3)+sin(rad(t))*K+(1-cos(rad(t)))*K@K
            put('farm1.'+S,q(tw*.25)@Rf,rj['elb.'+S],el); put('farm2.'+S,q(tw*.7)@Rf,rj['wri.'+S],wr)
            Rhn=q(tw)@Rf; put('hand.'+S,Rhn,rj['wri.'+S],wr)
            # finger curl
            w0=rj['wri.'+S]; f2=s.J[f'finger2-1.{S}'][0]; f5=s.J[f'finger5-1.{S}'][0]; pnm=nz(np.cross(f2-w0,f5-w0))*sg
            cu=p.get('c'+S,1.)
            for f in range(1,6):
                par='hand.'+S; acc=np.eye(3)
                for j in range(1,4):
                    h0,t0=s.J[f'finger{f}-{j}.{S}']; axr=nz(np.cross(t0-h0,pnm)); ang=(82 if f>1 else 38)*cu
                    KK=np.array([[0,-axr[2],axr[1]],[axr[2],0,-axr[0]],[-axr[1],axr[0],0]]); acc=(np.eye(3)+sin(rad(ang))*KK+(1-cos(rad(ang)))*KK@KK)@acc
                    nm=f'fin{f}{j}.{S}'; put(nm,Rhn@acc,h0,ap(par,h0)); par=nm
            Jp['sho.'+S],Jp['elb.'+S],Jp['wri.'+S]=sh,el,wr; Jp['palm.'+S]=ap('hand.'+S,rj['palm.'+S])
            # legs
            hip=ap('pelvis',rj['hip.'+S]); an=np.array(p['f'+S],float); a=np.linalg.norm(rj['kne.'+S]-rj['hip.'+S]); b=np.linalg.norm(rj['ank.'+S]-rj['kne.'+S])
            fy=p['y'+S]; ft=p.get('t'+S,0); Rfw=Rz(fy)
            pole=p.get('k'+S); pole=np.array(pole,float) if pole is not None else Rfw@np.array([1.,0,0.25])
            v=an-hip; L=min(np.linalg.norm(v),(a+b)*.997); L=max(L,abs(a-b)+.08); v=nz(v); an=hip+v*L
            x=(a*a-b*b+L*L)/(2*L); y=np.sqrt(max(0,a*a-x*x)); pp=nz(pole-v*np.dot(pole,v)); kn=hip+v*x+pp*y
            lat=np.cross(pp,v); rlat=np.cross([1.,0,0],[0,0,-1.])
            Rt=frame(kn-hip,lat)@frame(rj['kne.'+S]-rj['hip.'+S],rlat).T; Rsn=frame(an-kn,lat)@frame(rj['ank.'+S]-rj['kne.'+S],rlat).T
            Rs=swing(Rp@(rj['kne.'+S]-rj['hip.'+S]),kn-hip)@Rp
            put('thigh1.'+S,lerpR(Rs,Rt,.5),rj['hip.'+S],hip); put('thigh2.'+S,Rt,rj['kne.'+S],kn); put('shin.'+S,Rsn,rj['kne.'+S],kn)
            Rft=Rfw@Ry(ft); put('foot.'+S,Rft,rj['ank.'+S],an); tb=p.get('b'+S,0); put('toe.'+S,Rfw@Ry(ft-tb),rj['toe.'+S],ap('foot.'+S,rj['toe.'+S]))
            Jp['hip.'+S],Jp['kne.'+S],Jp['ank.'+S]=hip,kn,an; Jp['toe.'+S]=ap('foot.'+S,rj['toe.'+S])
        Jp['pel']=pc; Jp['head']=ap('head',rj['head']+np.array([.02,0,.12*s.sc]))
        # whole-body spin about pelvis
        if p.get('spin') or p.get('roll') or p.get('turn'):
            Q=Ry(p.get('spin',0))@Rx(p.get('roll',0))@Rz(p.get('turn',0))
            for b in G: R,t=G[b]; G[b]=(Q@R,Q@(t-pc)+pc)
            for k in Jp: Jp[k]=(Q@Jp[k]) if k=='wd' else Q@(Jp[k]-pc)+pc
        off=np.array([p.get('ox',0),0,p.get('oz',0)])
        if off.any():
            for b in G: G[b]=(G[b][0],G[b][1]+off)
            for k in Jp:
                if k!='wd': Jp[k]=Jp[k]+off
        return G,Jp
    def skin(s,G,V=None,M=None):
        V=s.V if V is None else V; M=s.M if M is None else M
        R=np.stack([G[b][0] for b in s.BN]); t=np.stack([G[b][1] for b in s.BN])
        A=np.einsum('vb,bij->vij',M,R); return np.einsum('vij,vj->vi',A,V)+M@t
def tri(F):
    o=[]
    for f in F:
        o.append([f[0],f[1],f[2]])
        if len(f)==4: o.append([f[0],f[2],f[3]])
    return np.array(o,np.int64)
STANCE=dict(px=0,pz=.80,hy=-38,hp=4,hr=0,cy=-42,cp=8,cr=0,fy=-18,fp=6,fr=0,
  hL=(.34,.02,.02),hR=(.14,-.16,-.04),fL=(.24,.10,.066),fR=(-.24,-.10,.066),yL=-12,yR=-60)
