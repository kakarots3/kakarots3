import subprocess,time
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','-I','-m','http.server','8955','-d','.'],stdout=-3,stderr=-3);time.sleep(1);U='http://localhost:8955/g.html'
S="({st:VNF.ctl.state,x:VNF.ctl.M.p[0].x|0,y:VNF.ctl.M.p[0].y|0,s:VNF.ctl.M.p[0].st,mv:VNF.ctl.M.p[0].mv,ex:VNF.ctl.M.p[1].hp,ph:VNF.ctl.M.phase,me:VNF.ctl.M.p[0].hp,g:VNF.ctl.M.p[1].guard|0,sw:(VNF.log||[]).filter(e=>e.k=='swing'&&e.i==0).length})"
FI="(q=>{const e=document.querySelector(q),r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})"
with sync_playwright() as p:
    for n,dv in (('ipP','iPhone 13'),('ipL','iPhone 13 landscape'),('pxP','Pixel 7')):
        b=(p.webkit if n[0]=='i' else p.chromium).launch();c=b.new_context(**p.devices[dv]);pg=c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)));pg.goto(U);pg.wait_for_function('window.VNF&&VNF.ready');pg.wait_for_timeout(1200);pg.screenshot(path=n+'0.png')
        pg.locator('[data-mode=cpu]').tap();pg.wait_for_timeout(300);pg.screenshot(path=n+'1.png');pg.locator('[data-act=start]').tap();pg.wait_for_function("VNF.ctl.M.phase==='fight'",timeout=20000);pg.evaluate("VNF.noBlur=1;VNF.log=[]")
        def hold(sel,dx,dy,ms):
            pg.evaluate("([q,dx,dy,t])=>{const e=document.querySelector(q),r=e.getBoundingClientRect(),o=T=>new PointerEvent(T,{pointerId:5,pointerType:'touch',bubbles:true,cancelable:true,clientX:r.x+r.width/2+dx*r.width/2,clientY:r.y+r.height/2+dy*r.height/2});e.dispatchEvent(o('pointerdown'));setTimeout(()=>e.dispatchEvent(o('pointerup')),t)}",[sel,dx,dy,ms])
        a=pg.evaluate(S);hold('#pad',.8,0,500);pg.wait_for_timeout(600);z=pg.evaluate(S);print(n,'đi phải',a['x'],'->',z['x'],end=' | ')
        hold('#pad',0,-.8,120);pg.wait_for_timeout(260);z=pg.evaluate(S);print('nhảy',z['s'],end=' | ');pg.wait_for_timeout(900)
        pg.evaluate("VNF.ctl.M.p[0].x=-48;VNF.ctl.M.p[1].x=48");h=pg.evaluate(S)
        for _ in range(3): pg.locator('.ab [data-t=A]').tap();pg.wait_for_timeout(200)
        pg.wait_for_timeout(300);pg.screenshot(path=n+'2.png');z=pg.evaluate(S);print('đánh',h['ex'],'->',z['ex'],'thế đỡ',z['g'],'số đòn ra',z['sw'],'lỗi',er);b.close()
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1440,'height':900});pg.goto(U);pg.wait_for_function('window.VNF&&VNF.ready')
    pg.click('[data-mode=cpu]');pg.click('[data-act=start]');pg.wait_for_function("VNF.ctl.M.phase==='fight'");x0=pg.evaluate(S);pg.keyboard.down('d');pg.wait_for_timeout(500);pg.keyboard.up('d');z=pg.evaluate(S);print('mac: D',x0['x'],'->',z['x'],'máu',z['me']);pg.wait_for_timeout(900);pg.screenshot(path='mac.png');b.close()
s.kill()
from PIL import Image
im=Image.new('RGB',(1900,1330),(60,60,60));x=0
for f in ('ipP0','ipP1','ipP2','pxP2'): a=Image.open(f+'.png').convert('RGB');a.thumbnail((330,700));im.paste(a,(x,0));x+=340
x=0
for f in ('ipL1','ipL2','mac'): a=Image.open(f+'.png').convert('RGB');a.thumbnail((640,600));im.paste(a,(x,720));x+=632
im.save('m.png')
