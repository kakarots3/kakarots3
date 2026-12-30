# v4: keeps every v3 sound, adds the voices of six new fighters. Run after synth.py's definitions (music untouched).
src=open('synth.py').read(); exec(src[:src.index("names=list(S)")])
t=T(1.0)
S['shoot']=sat(lay(.32,(ks(118,.3,dec=.97),0,1.1),(crack(1500,7000,.04),0,.8),(wh(2600,900,.22,.6),.01,1.2)),1.8)
S['fire']=sat(lay(1.,(E(flt(noise(1.),90,900),.04,.42),0,2.6),(E(flt(noise(1.),900,5200),.03,.3)*(.6+.4*np.sin(2*np.pi*23*t)),0,1.1),(wh(200,1100,.4,.9),0,1)),1.8)
S['ignite']=lay(.6,(wh(300,2600,.35,.8),0,1.3),(E(flt(noise(.6),300,2400),.02,.16),0,1),(E(sweep(1200,500,.5,3)*np.sin(2*np.pi*7*T(.5)),.02,.18),0,.25))
S['spit']=sat(lay(.5,(E(sweep(420,120,.3,4),.004,.09),0,.8),(E(flt(noise(.4),300,2600),.005,.09),0,1.4),(bub(.4,10,200,700),0,1)),1.6)
S['acid']=lay(.9,(E(flt(noise(.9),3000,11000),.01,.28),0,1.1),(bub(.8,30,300,1100),0,.9),(thump(150,60,.15),0,.6))
S['thunder']=sat(lay(1.7,(crack(700,11000,.10),0,2.2),(crack(300,6000,.22),.015,1.4),(thump(120,26,1.2),.02,1.5),(E(flt(noise(1.7),30,260),.01,.55)*(.7+.3*np.sin(2*np.pi*9*T(1.7))),.03,3.4)),3)
t=T(.95); f=np.interp(t,[0,.12,.35,.95],[700,1250,1050,420])*(1+.09*np.sin(2*np.pi*13*t)); ph=2*np.pi*np.cumsum(f)/SR
S['neigh']=sat(lay(1.1,(flt(sum(np.sin(k*ph)/k**.8 for k in range(1,9)),500,4200)*np.minimum(1,t/.03)*np.exp(-t/.5),0,.8),(E(flt(noise(.95),900,5000),.03,.3),0,.6),(crack(600,4200,.12),0,.8)),2.2)
S['hoof']=sat(lay(.45,(thump(210,60,.12),0,1),(crack(700,3800,.05),0,.9),(thump(180,50,.14),.11,1),(crack(600,3400,.05),.11,.8),(crack(1800,6000,.05),0,.4)),2)
t=T(1.2); f=np.interp(t,[0,.2,1.2],[95,120,55])*(1+.05*np.sin(2*np.pi*27*t)); ph=2*np.pi*np.cumsum(f)/SR
S['roar']=sat(lay(1.3,(flt(sum(np.sin(k*ph+np.sin(ph*.5))/k**.6 for k in range(1,16)),90,1800)*np.minimum(1,t/.06)*np.exp(-t/.7),0,1),(E(flt(noise(1.2),150,1600),.05,.5)*(.6+.4*np.sin(ph)),0,1.8)),2.6)
S['foxgo']=lay(.5,(wh(700,2600,.35,.5),0,1.2),(E(sweep(1500,700,.4,3)*(1+.5*np.sin(2*np.pi*11*T(.4))),.02,.14),0,.22))
S['pop']=sat(lay(.35,(E(flt(noise(.3),500,5200),.001,.07),0,1.3),(thump(260,90,.14),0,.8)),1.8)
S['arrows']=lay(.4,(wh(4200,1300,.3,.5),0,1.2),(crack(1200,6000,.04),.2,.6),(crack(1000,5000,.04),.26,.5),(crack(1300,6500,.04),.31,.5))
S['zap']=sat(E(flt(noise(.3),1500,9000)*np.sign(np.sin(2*np.pi*63*T(.3))),.001,.09),2)
for i,ch in enumerate(((50,62,69,74),(53,65,72,77),(55,67,74,79),(57,69,76,81),(60,72,79,84),(62,74,81,86))):
    v=np.zeros(int(1.3*SR))
    for j,m in enumerate(ch): add(v,ks(note(m),1.2,dec=.997),j*.022,.8)
    S['note%d'%i]=v+flt(v,None,900)*.4
names=list(S);off={};o=[np.zeros(int(.1*SR))];pos=.1
for k in names:
    x=S[k]/np.abs(S[k]).max()*.92; x[-200:]*=np.linspace(1,0,200); off[k]=[round(pos,4),round(len(x)/SR,4)]; o+=[x,np.zeros(int(.06*SR))]; pos+=len(x)/SR+int(.06*SR)/SR
x=np.concatenate(o); w=wave.open('sfx.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32000).astype('<i2').tobytes());w.close()
json.dump(off,open('sfx.json','w')); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','sfx.wav','-b:a','88k','sfx.mp3'],check=True); print(len(names),'sounds',round(pos,1),'s',np.isfinite(x).all())
