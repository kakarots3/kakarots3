import base64,hashlib,json,os,subprocess,re
A=os.environ.get('ART','assets/art')+'/';U=os.environ.get('AUD','assets/audio')+'/';FT=os.environ.get('FONTS','assets/fonts')+'/'
b=lambda p,m:f'data:{m};base64,'+base64.b64encode(open(p,'rb').read()).decode()
src=lambda n:open('src/'+n,encoding='utf8').read()
L10=open('../../src/en/viet-nam-fighter.js',encoding='utf8').read()+open('../../src/i18n.js',encoding='utf8').read()
text=src('index.html')+src('main.js')+src('render.js')+src('sim.js')+src('arcade.js'); chars=''.join(sorted(set(text+'ẠẢÃÀÁÂĂẬẤẦẨẪẮẰẲẴẶẸẺẼÈÉÊỀẾỂỄỆỈĨỊÌÍỌỎÕÒÓÔỒỐỔỖỘƠỜỚỞỠỢỤỦŨÙÚƯỪỨỬỮỰỲỴỶỸÝĐ'+'ẠẢÃÀÁÂĂẬẤẦẨẪẮẰẲẴẶẸẺẼÈÉÊỀẾỂỄỆỈĨỊÌÍỌỎÕÒÓÔỒỐỔỖỘƠỜỚỞỠỢỤỦŨÙÚƯỪỨỬỮỰỲỴỶỸÝĐ'.lower()+''.join(map(chr,range(32,127))))))
open('/tmp/ch.txt','w').write(chars); ff=''
for f,n,w in (('Bungee-Regular','Bungee',400),('BeVietnamPro-Medium','Be Vietnam Pro',500),('BeVietnamPro-Bold','Be Vietnam Pro',700)):
    subprocess.run(['pyftsubset',FT+f+'.ttf','--text-file=/tmp/ch.txt','--flavor=woff2','--output-file=/tmp/'+f+'.woff2','--layout-features=kern,mark,mkmk,ccmp,liga'],check=True); ff+=f"@font-face{{font-family:'{n}';font-weight:{w};src:url({b('/tmp/'+f+'.woff2','font/woff2')}) format('woff2')}}\n"
j=lambda p:open(p).read()
IDS=['son','thuy','giong','quy','sanh','ho','chan','set'];SP=len(__import__('sys').argv)>1
from PIL import Image
import io,shutil
def th(k):
    f=Image.open(A+f'L_{k}_far.webp').convert('RGBA');n=Image.open(A+f'L_{k}_near.webp').convert('RGBA').crop((0,150,1020,510));t=Image.new('RGBA',(1020,360));t.paste(f,(80,-20));t.alpha_composite(n);o=io.BytesIO();t.convert('RGB').crop((190,0,830,360)).resize((192,108),Image.LANCZOS).save(o,'webp',quality=82);return 'data:image/webp;base64,'+base64.b64encode(o.getvalue()).decode()
def u(p,m):
    if not SP: return b(p,m)
    os.makedirs('../a',exist_ok=True);n=os.path.basename(p);shutil.copy(p,'../a/'+n);return 'a/'+n
W='image/webp';ST=['tan','lang','ho','hang','troi']
D='{anims:{'+','.join(k+':'+j(A+f'A_{k}.json') for k in IDS)+'},fxm:%s,img:%s,st:%s,th:%s,sfx:"%s",music:"%s",sfxm:%s,musm:%s}'%(j(A+'A_fx.json'),json.dumps({**{k:u(A+f'A_{k}.webp',W) for k in IDS},'fx':b(A+'A_fx.webp',W),'rel':b(A+'A_rel.webp',W)}),json.dumps({k:[u(A+f'L_{k}_far.webp',W),u(A+f'L_{k}_near.webp',W)] for k in ST}),json.dumps({k:th(k) for k in ST}),u(U+'sfx.mp3','audio/mpeg'),u(U+'music.mp3','audio/mpeg'),j(U+'sfx.json'),j(U+'music.json'))
js=L10+'\n'+'\n'.join(src(n) for n in ('sim.js','arcade.js','render.js','audio.js','main.js'))+f'\nVNF.boot({D}).catch(e=>{{document.querySelector("#load p").textContent="Lỗi tải: "+e.message;console.error(e)}});'
h=src('index.html').replace('/*CSS*/',src('style.css').replace('/*FONT*/',ff)).replace('/*JS*/',js.replace('</script','<\\/script'))
m=re.search(r'<script>(.*)</script>',h,re.S)[1]; h=h.replace('<!--CSP-->',"<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; script-src 'sha256-%s'; style-src 'unsafe-inline'; img-src 'self' data: blob:; font-src data:; connect-src 'self' data:; base-uri 'none'; form-action 'none'\">"%base64.b64encode(hashlib.sha256(m.encode()).digest()).decode(),1)
OUT='..' if SP else 'dist'; os.makedirs(OUT,exist_ok=True); open(OUT+'/index.html','w',encoding='utf8').write(h); print(len(h)//1024,'KB')
