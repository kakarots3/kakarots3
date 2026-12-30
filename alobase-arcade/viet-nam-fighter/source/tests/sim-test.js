const fs=require('fs'),vm=require('vm'),p=require('path');const A=process.env.ART||p.join(__dirname,'../assets/art');
vm.runInThisContext(fs.readFileSync(p.join(__dirname,'../src/sim.js'),'utf8'));const V=globalThis.VNF,IDS=Object.keys(V.CH);
const anims={};for(const k of IDS)anims[k]=JSON.parse(fs.readFileSync(A+'/A_'+k+'.json'));
let ok=0,bad=0;const T=(n,c,x)=>{c?ok++:bad++;if(!c||process.env.VV)console.log((c?'PASS ':'FAIL ')+n+(x!==undefined?'  ['+x+']':''))};
const mk=(a,b,o)=>{const m=new V.Match(Object.assign({p1:a,p2:b,anims},o));while(m.phase!=='fight')m.step([{},{}]);m.ev=[];return m};
const run=(m,i,s)=>{for(const [k,n] of s)for(let q=0;q<n;q++){const z=[{},{}];z[i]=k;m.step(z)}};
for(const c of IDS){const o=c==='son'?'thuy':'son';let row=[c];
 let m=mk(c,o);let x=m.p[0].x;run(m,0,[[{r:1},30]]);T(c+' đi tới',m.p[0].x>x+50,(m.p[0].x-x).toFixed());
 m=mk(c,o);x=m.p[0].x;run(m,0,[[{l:1},2],[{},2],[{l:1},1],[{},20]]);T(c+' lướt lùi',m.p[0].x<x-50);
 m=mk(c,o);run(m,0,[[{u:1},8]]);let mx=0;for(let i=0;i<50;i++){m.step([{},{}]);mx=Math.max(mx,m.p[0].y)}T(c+' nhảy & đáp',mx>85&&m.p[0].y===0,mx.toFixed());
 m=mk(c,o);m.p[0].x=-350;m.p[1].x=200;run(m,0,[[{A:1},3],[{},30]]);T(c+' đánh hụt',m.p[1].hp===m.p[1].c.hp);
 for(const [nm,k] of [['l1',{A:1}],['h',{B:1}],['fh',{r:1,B:1}],['cl',{d:1,A:1}],['ch',{d:1,B:1}],['s1',{C:1}],['s2',{r:1,C:1}],['s3',{d:1,C:1}],['super',{S:1}],['throw',{A:1,B:1}]]){m=mk(c,o);m.p[0].meter=100;m.p[0].x=-48;m.p[1].x=48;run(m,0,[[k,3],[{},140]]);const l=Math.round(m.p[1].c.hp-m.p[1].hp);T(c+' '+nm+' trúng',l>0,l);row.push(nm+' '+l);T(c+' '+nm+' hồi về đứng',m.p[0].st==='idle'||m.p[0].st==='walk',m.p[0].st)}
 row.push('| tầm');for(const nm of ['l1','h','ch','s1','s2']){let r=0;for(let d=40;d<560;d+=8){m=mk(c,o);m.p[0].x=-280;m.p[1].x=-280+d;run(m,0,[[{l1:{A:1},h:{B:1},ch:{d:1,B:1},s1:{C:1},s2:{r:1,C:1}}[nm],3],[{},100]]);if(m.p[1].hp<m.p[1].c.hp)r=d}row.push(nm+' '+r)}console.log(row.join(' '));
 let best=0;m=mk(c,o);m.p[0].x=-48;m.p[1].x=48;for(const [k,n] of [[{A:1},2],[{},8],[{A:1},2],[{},10],[{A:1},2],[{},14],[{r:1,C:1},2],[{r:1},3],[{r:1,C:1},2],[{r:1},3],[{r:1,C:1},2],[{r:1},3],[{r:1,C:1},2],[{},60]])for(let q=0;q<n;q++){m.step([k,{}]);best=Math.max(best,m.p[0].combo)}T(c+' combo J J J →L',best>=4,best+' hit '+Math.round(m.p[1].c.hp-m.p[1].hp));
 best=0;m=mk(c,o);m.p[0].x=-48;m.p[1].x=48;for(const [k,n] of [[{r:1,B:1},3],[{},10],[{u:1,r:1},22],[{},3],[{A:1},3],[{},9],[{B:1},3],[{},50]])for(let q=0;q<n;q++){m.step([k,{}]);best=Math.max(best,m.p[0].combo)}T(c+' combo trên không',best>=2,best);
 m=mk(c,o);m.p[0].x=-48;m.p[1].x=48;for(let i=0;i<40;i++)m.step([i<3?{B:1}:{},{G:1}]);T(c+' đỡ đòn',m.p[1].hp===m.p[1].c.hp&&m.p[1].guard<100);
 m=mk(c,o);m.p[0].x=-48;m.p[1].x=48;for(let i=0;i<60;i++)m.step([i<3?{d:1,B:1}:{d:1},{G:1}]);T(c+' quét thấp xuyên đỡ đứng',m.p[1].hp<m.p[1].c.hp);
}
const play=(a,b,la,lb,s)=>{const m=new V.Match({p1:a,p2:b,anims,seed:s+1}),x=new V.CPU(0,la,s*7+3),y=new V.CPU(1,lb,s*13+5);let n=0,mc=0;while(m.phase!=='done'&&n++<60000){m.step([x.think(m),y.think(m)]);m.ev.length=0;mc=Math.max(mc,m.p[0].combo,m.p[1].combo);for(const f of m.p)if(!isFinite(f.x+f.y+f.hp)||Math.abs(f.x)>V.WALL+1)throw Error('OOB '+a+b)}if(m.phase!=='done')throw Error('TREO '+a+' '+b+' '+s);return [m.p[0].wins-m.p[1].wins,n,m.round,mc]};
const K=+process.env.K||24;const W={};let tk=0,rn=0,mc=0;for(const k of IDS)W[k]=[0,0];const tb=[];
for(const a of IDS){const r=[];for(const b of IDS){if(a===b){play(a,b,'hard','hard',1);r.push(' --');continue}let w=0;for(let s=0;s<K;s++){const q=play(a,b,'hard','hard',s);w+=q[0]>0?1:q[0]===0?.5:0;tk+=q[1];rn+=q[2];mc=Math.max(mc,q[3])}W[a][0]+=w;W[a][1]+=K;W[b][0]+=K-w;W[b][1]+=K;r.push(String(Math.round(w/K*100)).padStart(3))}tb.push(a.padEnd(6)+r.join(' '))}
console.log('Tỉ lệ thắng % (hàng = P1), CPU Khó\n       '+IDS.map(x=>x.slice(0,3)).join(' ')+'\n'+tb.join('\n'));console.log('Tổng:',IDS.map(k=>k+' '+Math.round(W[k][0]/W[k][1]*100)+'%').join('  '),'| giây/hiệp',(tk/rn/60-5).toFixed(1),'| combo max',mc);
for(const k of IDS){const r=W[k][0]/W[k][1];T('cân bằng '+k,r>.36&&r<.64,(r*100).toFixed())}
const d1=play('giong','set','hard','hard',9).join(),d2=play('giong','set','hard','hard',9).join();T('tất định',d1===d2);
console.log(ok+' PASS / '+bad+' FAIL');process.exitCode=bad?1:0;
