// Mô phỏng người thật (bấm chậm, hay đứng nhìn phím) đi hết chế độ Vượt Ải với 3 nén hương.
const fs=require('fs'),vm=require('vm');vm.runInThisContext(fs.readFileSync('../src/sim.js','utf8'));vm.runInThisContext(fs.readFileSync('../src/arcade.js','utf8'));
const V=VNF,ARC=V.ARC,IDS=Object.keys(V.CH),anims={};for(const k of IDS)anims[k]=JSON.parse(fs.readFileSync('../assets/art/A_'+k+'.json'));
const H=eval('('+fs.readFileSync('human-test.js','utf8').match(/class H\{[\s\S]*?\n?.*?Object\.assign\(V\.NOIN\(\),this\.k\)\}\}/)[0]+')');
const P={be:{gap:26,guard:.03},lon:{gap:15,guard:.16},kha:{gap:8,guard:.3}};
for(const lv of ['easy','normal','hard'])for(const p in P){let clear=0,reach=0,len=0,N=40,lose=Array(7).fill(0),re=0;
 for(let s=0;s<N;s++){const run=ARC.create(IDS[s%8],lv,s*31+7),h=new H(s*7+1,P[p]);while(run.n<7&&run.inc>0){const a=ARC.fight(run),m=new V.Match({p1:run.id,p2:a.foe,anims,seed:s*9+run.n+run.inc*50,mods:a.mods,need:a.need}),c=new V.CPU(1,a.cpu,s*13+run.n);let n=0;while(m.phase!=='done'&&n++<40000){m.step([h.think(m),c.think(m)]);for(const e of m.ev)if(e.k==='revive')re++;m.ev=[]}len+=n;if(m.phase!=='done')throw 'TREO';
   const w=m.p[0].wins-m.p[1].wins;if(w>0){run.n++;if(run.n<7){const o=ARC.offer(run);if(new Set(o).size!==3||o.some(x=>run.items.includes(x)))throw 'offer';run.items.push(o[s%3])}}else if(w<0){lose[run.n]++;run.inc--}}
  if(run.n===7)clear++;reach+=Math.min(7,run.n+1)}
 console.log(lv,p,'phá đảo',Math.round(clear/N*100)+'%','ải TB',(reach/N).toFixed(1),'phút/chuyến',(len/N/3600).toFixed(1),'thua theo ải',lose.join(),'hồi sinh',re)}
// bảo vật có thật sự tác dụng không: cùng một cặp, có và không có món đó
const base={},rate=(mod)=>{let w=0,K=160;for(let s=0;s<K;s++){const m=new V.Match({p1:IDS[s%8],p2:IDS[(s+1+(s/8|0)%7)%8],anims,seed:s+1,mods:[mod,{}]}),a=new V.CPU(0,'hard',s*7+3),b=new V.CPU(1,'hard',s*13+5);let n=0;while(m.phase!=='done'&&n++<40000){m.step([a.think(m),b.think(m)]);m.ev=[]}w+=m.p[0].wins>m.p[1].wins?1:0}return Math.round(w/K*100)};
console.log('không bảo vật',rate({})+'%');for(const r of ARC.RELIC)console.log(r.n.padEnd(16),rate(r.m)+'%');
