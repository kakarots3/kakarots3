import http.server,threading,functools
from playwright.sync_api import sync_playwright
G=open('g.html','rb').read()
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_GET(s):
        s.send_response(200);s.send_header('Content-Type','text/html; charset=utf-8')
        if 'g' in s.path[1:]: s.send_header('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'");s.end_headers();s.wfile.write(G)
        else: s.end_headers();s.wfile.write(b'<body style="margin:0"><textarea id=o rows=2></textarea><iframe sandbox="allow-scripts" src="/g" style="border:0;width:900px;height:510px;display:block"></iframe>')
sv=http.server.ThreadingHTTPServer(('',8966),H);threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    def W(f,x):
        for _ in range(150):
            if f.evaluate(x): return
            pg.wait_for_timeout(200)
        raise SystemExit('TIMEOUT '+x+' '+str(f.evaluate("document.querySelector('#load').innerText")))
    for e in ('chromium','webkit'):
        b=getattr(p,e).launch();pg=b.new_page(viewport={'width':920,'height':600});pg.goto('http://localhost:8966/');f=pg.frames[1];W(f,'!!(window.VNF&&VNF.ready)')
        f.click('[data-mode=cpu]');f.click('[data-act=start]');W(f,"VNF.ctl.M.phase==='fight'");X="VNF.ctl.M.p[0].x|0"
        a=f.evaluate(X);pg.keyboard.down('d');pg.wait_for_timeout(400);pg.keyboard.up('d');z=f.evaluate(X)
        pg.click('#o');pg.wait_for_timeout(300);aw=f.is_visible('#away');t=f.evaluate('VNF.ctl.M.tick');pg.wait_for_timeout(300);t2=f.evaluate('VNF.ctl.M.tick');pg.mouse.click(450,300);pg.wait_for_timeout(300);t3=f.evaluate('VNF.ctl.M.tick');h=f.evaluate(X);pg.keyboard.down('a');pg.wait_for_timeout(300);pg.keyboard.up('a')
        print(e,'CSP chặt: đi',a,'->',z,'| mất focus hiện nhắc',aw,'dừng',t==t2,'| bấm lại chạy',t3>t2,'phím ăn',f.evaluate(X)!=h,'âm thanh',f.evaluate('VNF.snd.state().sfx'));pg.screenshot(path='strict_'+e+'.png');b.close()
