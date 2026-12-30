# Frame-exact capture of the real game canvas (60 fps) + the exact sound cues the game fired. CPU (Khó) vs CPU (Khó).
import os,base64,subprocess,json,wave,sys
import numpy as np
from playwright.sync_api import sync_playwright
seed=int(sys.argv[1]);out=sys.argv[2];PAIRS=[('giong','chan','lang'),('quy','set','troi'),('ho','sanh','ho'),('son','thuy','tan'),('sanh','chan','hang')];AU=os.environ.get('AUD','../audio')+'/'
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','60','-c:v','mjpeg','-i','-','-c:v','libx264','-b:v','5200k','-maxrate','8000k','-bufsize','12000k','-preset','medium','-pix_fmt','yuv420p','/tmp/v.mp4'],stdin=subprocess.PIPE)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1280,'height':720});pg.goto('file://'+os.path.abspath('dist/index.html'));pg.wait_for_function('window.VNF&&VNF.ready')
    pg.evaluate("()=>{const V=VNF;V.manual=1;V.noBlur=1;V.fixS=1;V.R.size(2);V.rec=[];V.fr=0;V.snd.play=(k,v,r)=>V.rec.push([V.fr,k,v===undefined?1:v,r||1])}")
    n=0
    for q,(a,c,st) in enumerate(PAIRS):
        pg.evaluate("async([a,c,st,s])=>{const V=VNF;V.seed=s;await V.ctl.start('2p',a,c,'hard',st);V.ctl.cpu(0,'demo',s+1);V.ctl.cpu(1,'demo',s+2);const M=V.ctl.M;M.seed=s;M.p[0].meter=70;M.p[1].meter=55;document.querySelector('#hint2').hidden=true}",[a,c,st,seed+q*7])
        k=0
        while k<900:
            r=pg.evaluate("""()=>{const V=VNF,o=[];for(let i=0;i<20;i++){V.ctl.adv();V.fr++;o.push(document.querySelector('#game').toDataURL('image/jpeg',.92))}return [o,V.ctl.M.phase]}""")
            for u in r[0]: ff.stdin.write(base64.b64decode(u.split(',')[1]))
            n+=20;k+=20
    rec=pg.evaluate('VNF.rec');b.close()
ff.stdin.close();ff.wait();SR=44100
rd=lambda f:(lambda w:np.frombuffer(w.readframes(10**9),'<i2').reshape(-1,w.getnchannels())/32768.)(wave.open(f))
sfx=rd(AU+'sfx.wav')[:,0];mus=rd(AU+'music.wav');sm=json.load(open(AU+'sfx.json'));mm=json.load(open(AU+'music.json'));N=int(n/60*SR);o=np.zeros((N+SR*4,2))
s0=int(.25*SR);loop=mus[s0:s0+int(mm['len']*SR)];o[:N]+=np.tile(loop,(N//len(loop)+1,1))[:N]*.5
last={}
for f,k,v,r in rec:
    if f-last.get(k,-9)<2: continue
    last[k]=f;a,d=sm[k];x=sfx[int(a*SR):int((a+d)*SR)];x=np.interp(np.arange(0,len(x),r),np.arange(len(x)),x);i=int(f/60*SR);o[i:i+len(x)]+=x[:len(o)-i,None]*v*.85
o=np.tanh(o[:N]*1.0);o[-SR:]*=np.linspace(1,0,SR)[:,None]
w=wave.open('/tmp/a.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*31000).astype('<i2').tobytes());w.close()
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/v.mp4','-i','/tmp/a.wav','-c:v','copy','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',out],check=True);print(n/60,'s',os.path.getsize(out)//1024,'KB')
