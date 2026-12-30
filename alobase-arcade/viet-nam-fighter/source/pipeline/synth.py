# Original SFX + original arcade battle theme (pentatonic, dan tranh / dan bau / trong), synthesised from scratch.
import numpy as np, json, subprocess, wave
from scipy.signal import butter,lfilter,fftconvolve
SR=44100; rs=np.random.RandomState(3)
def T(d): return np.arange(int(d*SR))/SR
def noise(d): return rs.uniform(-1,1,int(d*SR))
def flt(x,lo=None,hi=None,o=2):
    if lo and hi: b,a=butter(o,[lo/(SR/2),hi/(SR/2)],'band')
    elif lo: b,a=butter(o,lo/(SR/2),'high')
    else: b,a=butter(o,hi/(SR/2),'low')
    return lfilter(b,a,x)
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-t/d)
def sweep(f0,f1,d,k=6): t=T(d); f=f1+(f0-f1)*np.exp(-t*k/d); return np.sin(2*np.pi*np.cumsum(f)/SR)
def mix(*xs): n=max(len(x) for x in xs); o=np.zeros(n)
def add(o,x,at=0,g=1.): i=int(at*SR); n=min(len(x),len(o)-i); o[i:i+n]+=x[:n]*g
def lay(d,*L):
    o=np.zeros(int(d*SR))
    for x,at,g in L: add(o,x,at,g)
    return o
def sat(x,k=2.): return np.tanh(x*k)/np.tanh(k)
def E(x,a,d): return x*env(len(x),a,d)
def thump(f0,f1,d,g=1.): return E(sweep(f0,f1,d),.001,d*.35)*g
def crack(lo,hi,d): return E(flt(noise(d),lo,hi),.0005,d*.3)
def wh(f0,f1,d,q=.5):
    n=noise(d);o=np.zeros_like(n);N=8
    for i in range(N):
        f=f0+(f1-f0)*i/(N-1); w=np.exp(-((np.arange(len(n))/len(n)-(i+.5)/N)*N*.8)**2); o+=flt(n,f*(1-q/2),f*(1+q/2))*w
    return o*np.sin(np.pi*np.arange(len(n))/len(n))**1.2
S={}
S['hitL']=sat(lay(.22,(thump(240,70,.18),0,1),(crack(900,5200,.09),0,1.2),(crack(2500,9000,.03),0,.8)),2.4)
S['hitL2']=sat(lay(.22,(thump(290,85,.16),0,1),(crack(1200,6500,.08),0,1.3),(crack(3000,9000,.03),.004,.7)),2.4)
S['hitH']=sat(lay(.5,(thump(190,42,.42),0,1.3),(crack(500,3600,.16),0,1.4),(crack(2000,8000,.05),0,1),(crack(200,900,.25),.02,.8)),3)
S['hitX']=sat(lay(1.1,(thump(150,30,.95),0,1.5),(crack(300,3000,.3),0,1.4),(crack(80,400,.7),.03,1.4),(crack(2000,9000,.08),0,1)),3.2)
S['block']=sat(lay(.24,(E(np.sin(2*np.pi*820*T(.2))+.6*np.sin(2*np.pi*1310*T(.2)),.001,.03),0,.5),(crack(1500,6000,.06),0,.9),(thump(170,90,.12),0,.7)),1.6)
S['whL']=wh(900,2600,.16)*.9; S['whH']=wh(420,1700,.26,.7)*1.2; S['whM']=wh(1800,5200,.20,.4)+E(np.sin(2*np.pi*3100*T(.2)),.03,.05)*.05
S['dash']=wh(500,1500,.2,.8); S['jump']=wh(400,1100,.15,.8)*.7; S['land']=sat(lay(.2,(thump(120,50,.14),0,.9),(crack(200,1400,.09),0,.6)),1.4); S['step']=lay(.09,(thump(130,70,.06),0,.5),(crack(400,2400,.04),0,.4))
S['fall']=sat(lay(.4,(thump(110,36,.34),0,1.2),(crack(150,1500,.2),0,.9)),2)
S['quake']=sat(lay(.9,(thump(90,28,.8),0,1.1),(E(flt(noise(.9),40,260),.01,.3),0,2.4),(crack(400,2600,.3),0,.5)),2)
def rocks(d,n): 
    o=np.zeros(int(d*SR))
    for i in range(n): a=rs.uniform(0,d*.7); add(o,sat(lay(.12,(thump(rs.uniform(160,420),60,.08),0,.8),(crack(500,3800,.06),0,.9)),2),a,rs.uniform(.2,.8)*(1-a/d))
    return o
S['pillar']=sat(lay(1.,(S['quake'],0,.8),(rocks(.9,14),.02,.7),(wh(200,900,.25,.9),0,1)),1.5)
S['mount']=sat(lay(2.2,(thump(110,22,2.0),0,1.6),(E(flt(noise(2.2),30,220),.005,.7),0,3),(rocks(2.0,34),.05,.9),(crack(300,3500,.5),0,1.2)),2.4)
def bub(d,n,lo=300,hi=1400):
    o=np.zeros(int(d*SR))
    for i in range(n): f=rs.uniform(lo,hi); x=E(sweep(f*.7,f*1.5,.07,-1.2),.004,.02); add(o,x,rs.uniform(0,d*.8),rs.uniform(.1,.4))
    return o
S['water']=lay(.8,(E(flt(noise(.8),500,4200),.03,.22),0,1.1),(bub(.7,22),0,.9),(wh(300,1500,.4,.9),0,.8)); S['splash']=lay(.6,(E(flt(noise(.6),800,7000),.002,.12),0,1.3),(bub(.5,16),.03,1.),(thump(160,60,.15),0,.7))
t=T(3.4); S['tsu']=sat(E(flt(noise(3.4),60,2400),.6,1.6)*2.2*(.7+.3*np.sin(2*np.pi*3.1*t))+E(flt(noise(3.4),30,140),.5,1.7)*3+np.pad(bub(3.,60),(0,int(.4*SR)))[:len(t)]*.6,1.6)
S['spout']=lay(.8,(wh(500,2600,.7,.9),0,1.6),(bub(.7,18),0,.8))
def gong(f,d,b=1.): 
    t=T(d); return sum(a*np.sin(2*np.pi*f*r*t+rs.rand()*6)*np.exp(-t/(d*k)) for r,a,k in ((1,1,.5),(1.49,.6,.4),(2.03,.7,.35),(2.74,.5*b,.25),(3.7,.4*b,.18),(5.1,.3*b,.12),(6.8,.2*b,.08)))*np.minimum(1,t/.002)*.4
S['gong']=sat(gong(98,2.4)+np.pad(thump(110,50,.4),(0,int(2.0*SR)))[:int(2.4*SR)]*.6,1.4)
S['drum']=sat(lay(.6,(thump(130,58,.5),0,1.3),(crack(200,1800,.08),0,.7)),1.8)
S['drum2']=sat(lay(.9,(thump(100,44,.8),0,1.5),(crack(150,1500,.12),0,.8),(E(flt(noise(.9),40,140),.002,.25),0,1.2)),2)
S['super']=lay(1.3,(wh(200,3800,.7,.8),0,1.2),(gong(196,1.2,1.6),.0,1.),(thump(80,40,.6),.0,1.2))
S['pd']=lay(.7,(E(sweep(700,2400,.5,2),.002,.16),0,.5),(gong(880,.6,.4),0,.6),(wh(3000,700,.3,.5),0,.8)); S['gb']=sat(lay(.9,(gong(520,.8,2),0,1),(crack(1800,9000,.3),0,1.2),(thump(200,50,.4),0,1)),2)
S['ui']=lay(.12,(E(np.sin(2*np.pi*880*T(.1)),.002,.025),0,.5),(crack(2000,6000,.02),0,.2)); S['ok']=lay(.5,(gong(587,.45,.5),0,.7),(gong(880,.4,.4),.07,.6))
S['ko']=sat(lay(2.6,(thump(140,26,1.8),0,1.6),(gong(73,2.5,1.4),0,1.3),(crack(200,5000,.4),0,1.2)),2.4)
def ks(f,d,b=.5,dec=.996):
    n=int(SR/f);buf=flt(rs.uniform(-1,1,n*2),None,min(9000,SR*.45*b+2000))[:n]; o=np.empty(int(d*SR)); 
    # vectorised by period blocks
    p=buf.copy()
    for i in range(0,len(o),n): m=min(n,len(o)-i); o[i:i+m]=p[:m]; p=dec*(.5*p+.5*np.roll(p,1))
    return o*np.minimum(1,(len(o)-np.arange(len(o)))/800)
note=lambda m:440*2**((m-69)/12)
# victory jingle
v=np.zeros(int(3.6*SR))
for i,m in enumerate([62,65,67,69,72,74,77,79,81]): add(v,ks(note(m),1.6),i*.085,.8)
for m,at in ((74,.85),(69,.85),(62,.85),(50,.85),(77,1.35),(74,1.35),(81,1.85),(74,1.85),(50,1.85)): add(v,ks(note(m),1.7),at,.7)
add(v,S['drum2'],.85,.6);add(v,S['drum'],1.35,.6);add(v,S['drum2'],1.85,.8);add(v,S['gong'],1.85,.4);S['win']=v
names=list(S);off={};o=[np.zeros(int(.1*SR))];pos=.1
for k in names:
    x=S[k]/np.abs(S[k]).max()*.92; x[-200:]*=np.linspace(1,0,200); off[k]=[round(pos,4),round(len(x)/SR,4)]; o+=[x,np.zeros(int(.06*SR))]; pos+=len(x)/SR+int(.06*SR)/SR
def wr(fn,x):
    x=np.clip(x,-1,1);w=wave.open(fn,'wb');w.setnchannels(1 if x.ndim==1 else 2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32000).astype('<i2').tobytes());w.close()
wr('sfx.wav',np.concatenate(o));json.dump(off,open('sfx.json','w'))
# ================= battle theme, D minor pentatonic (D F G A C), 144 bpm, 24 bars
BPM=144.;b=60/BPM;bars=24;L=bars*4*b;N=int((L+3)*SR);ml=np.zeros(N);dr=np.zeros(N);ld=np.zeros(N);pl=np.zeros(N);bs=np.zeros(N);pw=np.zeros(N)
def saw(f,d): t=T(d); return sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,14))*.6
def bau(f0,f1,d,vib=1.): # dan bau style: glide + vibrato
    t=T(d);f=f1+(f0-f1)*np.exp(-t*22); f=f*(1+.011*vib*np.sin(2*np.pi*5.8*t)*np.clip((t-.12)*5,0,1)); ph=2*np.pi*np.cumsum(f)/SR
    x=np.sin(ph)+.5*np.sin(2*ph)+.28*np.sin(3*ph)+.14*np.sin(4*ph); return x*np.minimum(1,t/.008)*np.exp(-t/(d*1.1+.2))*np.minimum(1,(d-t)/.03)
kick=S['drum2'][:int(.5*SR)]*np.exp(-T(.5)/.16);tom=S['drum'];rim=E(np.sin(2*np.pi*1150*T(.06))+.5*np.sin(2*np.pi*1720*T(.06)),.0005,.012)+crack(1500,6000,.06)*.5;cym=E(flt(noise(1.4),4500,14000),.001,.4);hat=E(flt(noise(.06),7000,15000),.0005,.014);snr=sat(lay(.25,(thump(230,150,.1),0,.7),(crack(900,7500,.18),0,1.4)),1.6)
roots=[38,38,41,36, 38,38,43,45]*3
mA=[(0,74,1),(1,77,.5),(1.5,74,.5),(2,72,1),(3,69,1),(4,67,.5),(4.5,69,.5),(5,72,1),(6,74,2),(8,77,1),(9,79,.5),(9.5,77,.5),(10,74,1),(11,72,1),(12,69,.5),(12.5,72,.5),(13,67,1),(14,69,2)]
mA2=[(0,74,.75),(.75,77,.75),(1.5,79,.5),(2,81,1.5),(3.5,79,.5),(4,77,.5),(4.5,79,.5),(5,77,.5),(5.5,74,.5),(6,72,2),(8,79,1),(9,81,.5),(9.5,84,.5),(10,81,1),(11,79,1),(12,77,.5),(12.5,74,.5),(13,72,.5),(13.5,69,.5),(14,74,2)]
mB=[(0,81,1.5),(1.5,84,.5),(2,86,2),(4,84,.5),(4.5,81,.5),(5,79,1),(6,81,2),(8,77,1),(9,79,1),(10,81,.5),(10.5,79,.5),(11,77,.5),(11.5,74,.5),(12,72,1),(13,74,1),(14,69,2)]
arp=[0,12,7,12,15,12,7,12,0,12,7,12,17,15,12,7]
for bar in range(bars):
    t0=bar*4*b;r=roots[bar%len(roots)];sec=bar//8
    for i in range(8): # driving bass
        f=note(r-(0 if i%4!=3 else -12)); x=flt(saw(f,b*.46),None,700+500*(i%2))*env(int(b*.46*SR),.004,.16); add(bs,x,t0+i*b/2,.9)
    for f in (r+12,r+19,r+24): 
        for at,d in ((0,1.4),(1.5,.4),(2.5,1.3)): add(pw,sat(flt(saw(note(f),b*d),120,2600)*env(int(b*d*SR),.004,b*d*.6),2.2),t0+at*b,.30)
    for i in range(16): m=r+24+arp[(i+bar*3)%16]; add(pl,ks(note(m),.5,dec=.992),t0+i*b/4+(.006 if i%2 else 0),(.8 if i%4==0 else .5)*(1.1 if sec==1 else .8))
    # drums: trong tran
    for at in (0,.75,2,2.75) if bar%2==0 else (0,1.5,2,2.5): add(dr,kick,t0+at*b,1.15)
    for at in (1,3): add(dr,snr,t0+at*b,.55); add(dr,tom,t0+at*b,.5)
    for i in range(16):
        if i%2==0: add(dr,hat,t0+i*b/4,.30 if i%4 else .18)
        if (i*5+bar)%8 in (3,6): add(dr,rim,t0+i*b/4,.22)
    if bar%8==0: add(dr,cym,t0,.55);add(dr,S['gong'],t0,.35)
    if bar%4==3: 
        for i in range(8): add(dr,tom,t0+(2+i/4)*b,.35+.07*i)
def seq(ms,bar0,lift=0,g=1.,inst='bau'):
    pv=ms[0][1]
    for at,m,d in ms:
        x=bau(note(pv+lift),note(m+lift),d*b*.96+.05) if inst=='bau' else ks(note(m+lift),d*b+.6,dec=.997); add(ld,x,(bar0*4+at)*b,g); pv=m
seq(mA,0);seq(mA2,4);
seq(mA,8,0,.75);seq(mA,8,-12,.9,'ks');seq(mA2,12);seq(mA2,12,-12,.7,'ks')
seq(mB,16);seq(mB,16,-12,.5);seq(mA2,20);seq(mA2,20,12,.35,'ks')
def dl(x,t,g): o=x.copy(); d=int(t*SR); o[d:]+=x[:-d]*g; o[2*d:]+=x[:-2*d]*g*g; return o
ir=noise(1.3)*np.exp(-T(1.3)/.28); ir=flt(ir,250,5200); rev=lambda x,g:x+fftconvolve(x,ir)[:len(x)]*g*.02
nr=lambda x:x/np.sqrt((x**2).mean())
ldw=rev(dl(ld,b*.75,.28),1.); plw=rev(pl,.7)
Lc=nr(dr)*.105+nr(bs)*.075+nr(pw)*.040+nr(ldw)*.080+np.roll(nr(plw),0)*.052; Rc=nr(dr)*.105+nr(bs)*.075+np.roll(nr(pw),500)*.046+np.roll(nr(ldw),300)*.072+np.roll(nr(plw),620)*.062
st=np.stack([Lc,Rc],1); n=int(L*SR); tail=st[n:].copy(); st=st[:n]; st[:len(tail)]+=tail   # seamless wrap
st=np.tanh(st*1.7)*.86; pre=int(.25*SR); full=np.concatenate([st[-pre:],st,st[:int(.35*SR)]]); wr('music.wav',full)
json.dump(dict(start=.25+.03,len=L),open('music.json','w')); print('music',L,'peak',np.abs(st).max(),'rms',np.sqrt((st**2).mean()),'sfx',pos)
for f,br in (('sfx','96k'),('music','128k')): subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f+'.wav','-b:a',br,f+'.mp3'],check=True)
