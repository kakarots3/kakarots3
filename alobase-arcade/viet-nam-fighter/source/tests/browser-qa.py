# Real-browser QA: real key events through Chromium, real-time loop (not stepped).
import os,json,sys
from playwright.sync_api import sync_playwright
O=os.environ.get('SHOTS','shots/');U=sys.argv[1] if len(sys.argv)>1 else 'file://'+os.path.abspath('dist/index.html');res=[]
def T(n,c,x=''): res.append((n,bool(c),str(x)));print('PASS' if c else 'FAIL',n,x)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);pg=b.new_page(viewport={'width':1280,'height':720});er=[];pg.on('pageerror',lambda e:er.append(str(e)));pg.on('console',lambda m:er.append(m.text) if m.type=='error' else 0)
    pg.goto(U);pg.wait_for_function('window.VNF&&VNF.ready');J=pg.evaluate;k=pg.keyboard;w=pg.wait_for_timeout;pg.evaluate('VNF.noBlur=1')
    st=lambda:J("(()=>{const M=VNF.ctl.M;return {ph:M.phase,t:M.time,tick:M.tick,p:M.p.map(f=>({x:f.x,y:f.y,hp:f.hp,st:f.st,mv:f.mv,m:f.meter,g:f.guard,w:f.wins}))}})()")
    fight=lambda:pg.wait_for_function("VNF.ctl.M.phase==='fight'",timeout=20000)
    # keyboard-only menu
    k.press('ArrowDown');k.press('ArrowDown');k.press('Enter');w(300);T('Menu bằng bàn phím → Hai người',J("VNF.ctl.state")=='select'and pg.is_visible('#keys2'))
    pg.click('[data-act=start]');fight();a=st();k.down('d');k.down('ArrowLeft');w(350);k.up('d');k.up('ArrowLeft');c=st();T('2P: hai người đi cùng lúc',c['p'][0]['x']>a['p'][0]['x']+20 and c['p'][1]['x']<a['p'][1]['x']-20,[round(c['p'][i]['x']-a['p'][i]['x']) for i in (0,1)])
    k.down('w');w(60);k.up('w');k.down('ArrowUp');w(60);k.up('ArrowUp');w(180);c=st();T('2P: hai người cùng nhảy',c['p'][0]['y']>5 and c['p'][1]['y']>5);w(900)
    J("VNF.ctl.M.p[0].x=-48;VNF.ctl.M.p[1].x=48");h=st();k.press('f',delay=40);w(400);c=st();T('2P: P1 (F) đánh trúng P2',c['p'][1]['hp']<h['p'][1]['hp'] and c['p'][0]['hp']==h['p'][0]['hp'])
    w(500);J("VNF.ctl.M.p[0].x=-48;VNF.ctl.M.p[1].x=48");h=st();k.press('k',delay=40);w(600);c=st();T('2P: P2 (K) đánh trúng P1',c['p'][0]['hp']<h['p'][0]['hp'])
    w(700);J("VNF.ctl.M.p[0].x=-48;VNF.ctl.M.p[1].x=48");h=st();k.down('i');w(60);k.press('g',delay=40);w(600);c=st();k.up('i');T('2P: P2 giữ I đỡ đòn mạnh',c['p'][1]['hp']==h['p'][1]['hp'] and c['p'][1]['g']<100,'thế đỡ %d'%c['p'][1]['g'])
    w(500);J("VNF.ctl.M.p[0].x=-48;VNF.ctl.M.p[1].x=48");h=st();k.down('f');k.down('g');w(60);k.up('f');k.up('g');w(900);c=st();T('2P: F+G cùng lúc = vật ném',h['p'][1]['hp']-c['p'][1]['hp']>100,h['p'][1]['hp']-c['p'][1]['hp'])
    k.press('Escape');w(150);a=st();pg.screenshot(path=O+'qa_pause.png');w(600);c=st();T('Tạm dừng: đồng hồ & vị trí đứng yên',a['tick']==c['tick']);k.press('Escape');w(300);T('Tiếp tục chạy',st()['tick']>c['tick'])
    # full match vs CPU played to the end with keys
    k.press('Escape');w(100);J("document.querySelector('#pause [data-go=title]').click()");w(200);T('Về màn hình chính, bảng tạm dừng đã tắt',J("VNF.ctl.state")=='title' and not pg.is_visible('#pause'))
    J("VNF.log=[];VNF.seed=12;VNF.ctl.start('cpu','son','thuy','easy')");seen=set();n=0;t0=0
    while J("VNF.ctl.state")=='fight' and n<900:
        s=st();me,op=s['p'];d=op['x']-me['x'];f,bk=('d','a') if d>0 else ('a','d');n+=1
        if s['ph']!='fight': w(250);continue
        if me['m']>=100 and abs(d)<260: k.press('o',delay=40);w(500)
        elif abs(d)>150: k.press(f,delay=30);w(30);k.down(f);w(260);k.up(f)
        elif n%7==3: k.down('i');w(280);k.up('i')
        elif n%7==5: k.down(f);k.press('l',delay=40);k.up(f);w(300)
        elif n%11==4: k.press('u',delay=40);w(300)
        else:
            for _ in range(3): k.press('j',delay=35);w(130)
    L=J("VNF.log.map(e=>e.k)");s=st();T('Đánh trọn trận bằng phím tới màn kết quả',J("VNF.ctl.state")=='result','hiệp thắng %s-%s'%(s['p'][0]['w'],s['p'][1]['w']));w(500);pg.screenshot(path=O+'qa_result.png')
    print('   sự kiện:',{e:L.count(e) for e in sorted(set(L))})
    w(400);k.press('Enter');w(600);s=st();T('Đấu lại: máu, tỉ số về ban đầu',J("VNF.ctl.state")=='fight' and s['p'][0]['w']==0 and s['p'][0]['hp']>=1000)
    # chọn võ sĩ, chọn sân bằng chuột rồi vào trận thật
    J("VNF.ctl.show('select')");w(200);pg.click('#grid [data-pick=quy]');pg.click('#grid [data-pick=set]');pg.click('#stages [data-st=troi]');w(150);pg.screenshot(path=O+'qa_sel.png');pg.click('[data-act=start]');pg.wait_for_function("VNF.ctl.state==='fight'");T('Bấm chọn 2 võ sĩ + sân',J("VNF.ctl.M.p.map(f=>f.id).join()+VNF.R.st")=='quy,settroi')
    al=0
    for a in ['son','thuy','giong','quy','sanh','ho','chan','set']:
        J(f"VNF.ctl.start('cpu','{a}','{'son' if a!='son' else 'ho'}','easy')");fight();J("VNF.log=[];VNF.ctl.M.p[0].meter=100;VNF.ctl.M.p[0].x=-60;VNF.ctl.M.p[1].x=60")
        k.press('l',delay=40);w(1100);k.down('s');k.press('l',delay=40);k.up('s');w(1100);k.press('o',delay=40);w(1200);q=J("VNF.log.filter(e=>(e.k==='special'||e.k==='super')&&e.i===0).length");al+=q>=2;print('  ',a,'chiêu ra bằng phím:',q)
    T('8 võ sĩ đều ra chiêu bằng phím thật',al==8,al)
    # frame timing, real time
    fight();J("VNF.perf.ft.length=0;VNF.perf.work.length=0;VNF.ctl.cpu(0,'demo',4)");w(12000);q=J("(()=>{const s=a=>[...a].sort((x,y)=>x-y),f=s(VNF.perf.ft),w=s(VNF.perf.work);return {fps:1000/(f.reduce((a,b)=>a+b,0)/f.length),p50:f[f.length>>1],p95:f[f.length*.95|0],p99:f[f.length*.99|0],work50:w[w.length>>1],work95:w[w.length*.95|0]}})()");T('FPS máy ảo 2 nhân, không GPU',q['fps']>50,json.dumps({a:round(b,1) for a,b in q.items()}))
    # training
    J("VNF.ctl.start('train','son','thuy')");fight();J("VNF.ctl.M.p[0].x=-48;VNF.ctl.M.p[1].x=48");
    for _ in range(3): k.press('j',delay=35);w(230)
    w(700);k.press('o',delay=40);w(500);pg.screenshot(path=O+'qa_train.png');T('Luyện võ: nhận bài tập',J("document.querySelectorAll('#goals .ok').length")>=2,J("document.querySelectorAll('#goals .ok').length"));w(2500);k.press('b');w(200);pg.screenshot(path=O+'qa_box.png')
    T('Mirror match đổi màu',J("(async()=>{await VNF.ctl.start('cpu','thuy','thuy','easy');return VNF.ctl.M.p[1].skin})()")=='thuy2');w(4200);pg.screenshot(path=O+'qa_mirror.png')
    T('Âm thanh giải mã và phát',J("VNF.snd.state().playing&&VNF.snd.state().sfx"),J("JSON.stringify(VNF.snd.state())"));T('Không lỗi console',not er,er[:3])
    b.close()
json.dump(res,open('qa-browser.json','w'),ensure_ascii=False,indent=1);print(sum(r[1] for r in res),'/',len(res))
