import os
from playwright.sync_api import sync_playwright
O='shots/'
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1280,'height':720});er=[];pg.on('pageerror',lambda e:er.append(str(e)));pg.on('console',lambda m:er.append(m.text) if m.type=='error' else 0)
    J=pg.evaluate;S=lambda n:pg.screenshot(path=O+n+'.png')
    pg.goto('file://'+os.path.abspath('dist/index.html'));pg.wait_for_function('window.VNF&&VNF.ready');pg.wait_for_timeout(1500);S('1title');J('VNF.noBlur=1;VNF.seed=77')
    pg.click('#title [data-mode=arc]');pg.wait_for_timeout(300);pg.click('#grid [data-pick=giong]');S('2sel');pg.click('[data-act=start]');pg.wait_for_timeout(300);S('3road')
    pg.click('#gob');pg.wait_for_function("VNF.ctl.state==='fight'&&VNF.ctl.M.phase==='fight'");pg.wait_for_timeout(700)
    # hạ đối thủ thật bằng phím, máu địch để 1
    def win():
        J("(()=>{const M=VNF.ctl.M;M.p[1].hp=1;M.p[0].x=-48;M.p[1].x=48;M.p[1].set('idle')})()");n=0
        while J("VNF.ctl.M.phase")=='fight' and n<60: J("VNF.ctl.M.p[1].hp=1;VNF.ctl.M.p[0].hp=Math.max(500,VNF.ctl.M.p[0].hp)");pg.keyboard.press('j',delay=40);pg.wait_for_timeout(120);d=J("VNF.ctl.M.p[1].x-VNF.ctl.M.p[0].x");n+=1;(abs(d)>130) and J("VNF.ctl.M.p[0].x=VNF.ctl.M.p[1].x-(VNF.ctl.M.p[1].x>VNF.ctl.M.p[0].x?100:-100)")
    for k in range(6):
        win();pg.wait_for_function("VNF.ctl.state==='relic'",timeout=20000);pg.wait_for_timeout(750)
        if k==0: pg.wait_for_timeout(300);S('4relic')
        if k==2: # tải lại trang giữa chừng: phải nhớ
            r0=J("JSON.stringify(VNF.ctl.run)");pg.reload();pg.wait_for_function('window.VNF&&VNF.ready');J('VNF.noBlur=1;VNF.seed=78');pg.click('#title [data-mode=arc]');print('nhớ chuyến đi sau khi tải lại',J("JSON.stringify(VNF.ctl.run)")==r0);pg.click('#gob');pg.wait_for_timeout(200)
        pg.click('#cards3 button:nth-child(2)');pg.wait_for_timeout(300)
        if k in(2,5): S('5road%d'%k)
        pg.click('#gob');pg.wait_for_function("VNF.ctl.state==='fight'&&VNF.ctl.M.phase==='fight'");pg.wait_for_timeout(900 if k in(3,5) else 100)
        if k in(3,5): S('6fight%d'%k)
    print('ải cuối',J("({need:VNF.ctl.M.need,hp:VNF.ctl.M.p[1].c.hp,skin:VNF.ctl.M.p[1].skin,st:VNF.R.st})"))
    win();pg.wait_for_function("VNF.ctl.M.round===2&&VNF.ctl.M.phase==='fight'",timeout=20000);win();pg.wait_for_function("VNF.ctl.state==='arcend'",timeout=20000);pg.wait_for_timeout(800);S('7end')
    pg.click('#arcend [data-mode=arc]');pg.wait_for_timeout(200);pg.click('#grid [data-pick=giong]');pg.click('#gild');pg.wait_for_timeout(200);S('8gold');pg.click('[data-act=start]');pg.wait_for_timeout(200)
    for k in range(3):
        pg.click('#gob');pg.wait_for_function("VNF.ctl.state==='fight'&&VNF.ctl.M.phase==='fight'");pg.wait_for_timeout(400)
        if k==0: S('9goldfight')
        J("(()=>{const M=VNF.ctl.M;M.p[0].hp=0;M.p[0].mod={}})()");pg.wait_for_function("VNF.ctl.state!=='fight'",timeout=20000);pg.wait_for_timeout(750);print('thua',k+1,J("VNF.ctl.state"),J("VNF.ctl.run&&VNF.ctl.run.inc"))
    S('10over');pg.click('#arcend [data-go=title]');print(er[:4]);b.close()
