/* Renderer: 640x360 pixel buffer -> scaled output canvas + crisp HUD text */
(function (G) {
'use strict';
const V = G.VNF, W = 640, H = 360, GY = 318, WALL = V.WALL;
const R = V.R = { parts: [], rings: [], stars: [], texts: [], sprays: [], shake: 0, cam: 0, camY: 0, zoom: 1, zx: 320, zy: 200, flash: 0, t: 0, debug: false, hud: true, lowfx: false, ghosts: [], zaps: [], bolt: 0, banner: null, cut: null, S: 2, dim: 0 };
const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const EL = V.EL = {
  fire: { s: 'fire', p: ['#fff8c0', '#ffc040', '#ff7020'], r: '#ffd070', t: ['#ff8a20', '#ffe8a0'], g: '#ff9a30', h: ['#ff9a28', '#ffdc70'], c: ['#c04a14', '#ffb040'], b: '#ffc860', sp: '255,140,40' },
  water: { s: 'water', p: ['#ffffff', '#a0f0ff', '#38a8f0'], r: '#a8f0ff', t: ['#2098f0', '#d8fbff'], g: '#40d0ff', h: ['#2894f0', '#90ecff'], c: ['#123c9c', '#50d8ff'], b: '#8ce8ff', sp: '60,160,255' },
  gold: { s: 'gold', p: ['#ffffff', '#fff0a0', '#f0b030'], r: '#fff0b0', t: ['#d8a020', '#fff8c8'], g: '#ffe070', h: ['#e0a828', '#fff2a0'], c: ['#8a5a10', '#ffe070'], b: '#ffe890', sp: '255,210,90' },
  fox: { s: 'fox', p: ['#ffffff', '#b8e0ff', '#7088ff'], r: '#c8d8ff', t: ['#6a70ff', '#e0f0ff'], g: '#9a8cff', h: ['#7a68f0', '#d8ccff'], c: ['#4a1c8c', '#c0a0ff'], b: '#d0c0ff', sp: '150,120,255' },
  poison: { s: 'poison', p: ['#f8ffd0', '#b0f050', '#58a820'], r: '#c8f880', t: ['#60b020', '#e8ffa8'], g: '#90e040', h: ['#68b028', '#d0f880'], c: ['#2c5a14', '#a8f050'], b: '#c0f870', sp: '130,220,60' },
  bolt: { s: 'bolt', p: ['#ffffff', '#fff890', '#70a8ff'], r: '#fff8b0', t: ['#5088ff', '#ffffc0'], g: '#ffe840', h: ['#f0c020', '#ffffa0'], c: ['#28349c', '#ffee50'], b: '#fff070', sp: '255,240,90' } };
const PB = V.PB = { son: '#7a3a1c', thuy: '#1c3a7a', giong: '#7a5a1a', quy: '#1c5a44', sanh: '#5a3424', ho: '#4a2468', chan: '#30481c', set: '#2a3078' }, ARM = { son: 'GIÁP ĐÁ!', quy: 'MAI RÙA!', giong: 'GIÁP SẮT!', chan: 'DA QUỶ!' };
const elOf = id => EL[V.CH[id].el];
const rnd = (a, b) => a + Math.random() * (b - a), clamp = (v, a, b) => v < a ? a : v > b ? b : v;
let buf, g, out, o, A, sil = [], sg = [], floor = null, starS = {};
R.init = (canvas, assets) => {
  A = assets; out = canvas; o = out.getContext('2d', { alpha: false }); buf = cv(W, H); g = buf.getContext('2d', { alpha: false }); g.imageSmoothingEnabled = false;
  for (let i = 0; i < 2; i++) { sil[i] = cv(600, 480); sg[i] = sil[i].getContext('2d'); sg[i].imageSmoothingEnabled = false; }
  R.leaves = Array.from({ length: 20 }, () => ({ x: rnd(-40, 700), y: rnd(-20, 330), s: rnd(.35, 1), p: rnd(0, 6), k: Math.random() < .7 ? 0 : 1 })); R.birds = Array.from({ length: 5 }, (_, i) => ({ x: 80 + i * 13 + rnd(-4, 4), y: 62 + (i % 3) * 7, p: i }));
  R.fly = Array.from({ length: 16 }, () => ({ x: rnd(0, 640), y: rnd(190, 330), p: rnd(0, 6) }));
  for (const [k, n, c1, c2, c3] of [['fire', 9, '#fff', '#ffe060', '#ff7a18'], ['water', 9, '#fff', '#a8f4ff', '#1c8ce0'], ['block', 6, '#fff', '#c8e4ff', '#5878d0'], ['gold', 12, '#fff', '#fff4a0', '#f0a020'], ['fox', 9, '#fff', '#c8d8ff', '#7058ff'], ['poison', 9, '#fff', '#d8ff80', '#50a820'], ['bolt', 13, '#fff', '#fff890', '#5a8cff']]) starS[k] = Array.from({ length: 6 }, (_, f) => star(n, f, c1, c2, c3));
  R.size(2);
};
R.size = s => { R.S = s; out.width = W * s; out.height = H * s; o.imageSmoothingEnabled = false; };
function star(n, f, c1, c2, c3) { // hard-edged pixel impact flash, drawn per pixel
  const s = 150, c = cv(s, s), x = c.getContext('2d'), d = x.createImageData(s, s), P = [c3, c2, c1].map(h => [1, 3, 5].map(i => parseInt(h.length === 4 ? h[(i + 1) / 2] + h[(i + 1) / 2] : h.slice(i, i + 2), 16)));
  const u = f / 5, sp = Array.from({ length: n }, (_, i) => [(i + rnd(-.25, .25)) / n * 6.283, rnd(.55, 1.05)]);
  for (let j = 0; j < s; j++) for (let i = 0; i < s; i++) {
    const dx = i - s / 2, dy = j - s / 2, r = Math.hypot(dx, dy), a = Math.atan2(dy, dx); let m = 0;
    for (const [b, l] of sp) { let q = Math.abs(((a - b + 9.4248) % 6.2832) - 3.1416); const L = 70 * l * Math.min(1, .45 + u * 1.5), w = .34 * (1 - u * .85), t = r / L, ins = r > 70 * u * u * 1.1 * l; if (t < 1 && ins && q < w * (1 - t)) m = Math.max(m, 1 - t * .7 - q / w * .5); }
    if (r < 15 * (1 - u * 1.2)) m = 1; const k = m > .62 ? 2 : m > .34 ? 1 : m > 0 ? 0 : -1; if (k >= 0) { const e = (j * s + i) * 4; d.data[e] = P[k][0]; d.data[e + 1] = P[k][1]; d.data[e + 2] = P[k][2]; d.data[e + 3] = 255; }
  } x.putImageData(d, 0, 0); return c;
}
const sx = x => Math.round(x - R.cam + W / 2), sy = y => Math.round(GY - y + R.camY);
const add = p => { if (R.parts.length < 420) R.parts.push(p); };
R.dust = (x, n, sp, dir) => { for (let i = 0; i < n; i++) add({ k: 'dust', x: x + rnd(-10, 10), y: rnd(0, 5), vx: rnd(-sp, sp) + (dir || 0) * sp, vy: rnd(.2, 1.3), r: rnd(3, 8), l: rnd(16, 32), t: 0 }); };
const spark = (x, y, d, n, c, sp) => { for (let i = 0; i < n; i++) { const a = rnd(-1.15, 1.15), v = rnd(2, sp); add({ k: 'spark', x, y, vx: Math.cos(a) * v * d, vy: Math.sin(a) * v + 1, c: c[i % c.length], l: rnd(8, 20), t: 0 }); } };
/* soft pixel puff that shrinks: flames, fox fire, venom, embers */
const FL = { shade: ['#ff7a60', '#c02858', '#501860', '#180828'], fire: ['#fff6b0', '#ffb030', '#f04818', '#802018'], fox: ['#ffffff', '#a0e4ff', '#4878ff', '#30208c'], poison: ['#f4ffb0', '#a0e838', '#409018', '#204810'], gold: ['#ffffff', '#fff0a0', '#e8a828', '#805010'], bolt: ['#ffffff', '#fffca0', '#70a0ff', '#3040a0'], water: ['#ffffff', '#a8f4ff', '#38a8f0', '#184890'] };
const puff = (x, y, n, el, sp, dx, dy, r, l) => { for (let i = 0; i < n; i++) add({ k: 'puff', x: x + rnd(-6, 6), y: y + rnd(-6, 6), vx: (dx || 0) + rnd(-sp, sp), vy: (dy || 0) + rnd(-sp, sp), r: rnd(.6, 1.2) * (r || 6), c: FL[el] || FL.gold, l: rnd(.7, 1.2) * (l || 22) | 0, t: 0 }); };
const drops = (x, y, n, sp, d) => { for (let i = 0; i < n; i++) add({ k: 'drop', x: x + rnd(-12, 12), y: y + rnd(-8, 8), vx: rnd(-sp, sp) + (d || 0) * sp * .7, vy: rnd(1, sp * 1.7), s: rnd(1, 4) | 0 || 1, l: rnd(20, 44), t: 0 }); };
const rocks = (x, y, n, sp) => { for (let i = 0; i < n; i++) add({ k: 'rock', x: x + rnd(-14, 14), y, vx: rnd(-sp, sp), vy: rnd(2, sp * 1.8), s: Math.min(4, (Math.random() ** 1.8 * 5) | 0), a: rnd(0, 6), w: rnd(-.25, .25), l: rnd(36, 64), t: 0 }); };
R.event = (e, M) => {
  const el = e.el || 'fire', C = EL[el], sh = v => { R.shake = Math.max(R.shake, R.lowfx ? v * .4 : v); };
  switch (e.k) {
    case 'hit': {
      const big = e.h || e.sup; R.stars.push({ x: e.x, y: e.y, t: 0, k: e.counter ? 'gold' : C.s, s: e.sup ? (e.dm > 150 ? 1.8 : 1) : big ? 1.25 : .72, a: rnd(0, 6) }); spark(e.x, e.y, e.d, big ? 20 : 9, C.p, big ? 10 : 6.5);
      if (el === 'water') drops(e.x, e.y, big ? 16 : 6, big ? 4 : 2.6, e.d); else if (el === 'fire') { if (big) rocks(e.x, e.y, 5, 4); } else puff(e.x, e.y, big ? 12 : 4, el, big ? 3 : 1.8, e.d * 1.2, .8, big ? 7 : 5); if (big) R.rings.push({ x: e.x, y: e.y, t: 0, c: C.r, r: e.dm > 150 ? 150 : 80, l: 14 });
      sh(e.sup ? 11 : e.dead ? 10 : big ? 6 : 2.2); R.texts.push({ x: e.x + rnd(-8, 8), y: e.y + 26, s: '' + e.dm, t: 0, big, c: e.counter ? '#ffe14a' : '#fff' }); if (e.counter) R.texts.push({ x: e.x, y: e.y + 58, s: 'PHẢN ĐÒN!', t: 0, big: 1, c: '#ff5a3c' }); if (e.dead) R.flash = R.lowfx ? 0 : 5; break;
    }
    case 'block': R.stars.push({ x: e.x, y: e.y, t: 0, k: 'block', s: e.h ? .8 : .5, a: rnd(0, 6) }); spark(e.x, e.y, -e.d, 7, ['#fff', '#b8d8ff', '#6890e8'], 5); sh(e.h ? 2.5 : 1); break;
    case 'armor': R.rings.push({ x: e.x, y: e.y, t: 0, c: '#ffb040', r: 60, l: 12 }); if (M.p[e.i].id === 'son') rocks(e.x, e.y, 6, 4); R.texts.push({ x: e.x, y: e.y + 40, s: ARM[M.p[e.i].id] || 'LÌ ĐÒN!', t: 0, big: 1, c: '#ffc050' }); sh(3); break;
    case 'gbreak': R.stars.push({ x: e.x, y: e.y, t: 0, k: 'block', s: 1.7, a: 0 }); R.texts.push({ x: e.x, y: 190, s: 'VỠ THẾ ĐỠ!', t: 0, big: 1, c: '#7cc8ff' }); sh(7); break;
    case 'pdodge': R.rings.push({ x: e.x, y: 90, t: 0, c: '#fff3a0', r: 90, l: 18 }); R.texts.push({ x: e.x, y: 190, s: 'NÉ TUYỆT HẢO!', t: 0, big: 1, c: '#fff08a' }); break;
    case 'dash': case 'jump': case 'dodge': { const f = M.p[e.i]; R.dust(f.x, 6, 1.6, -f.f * .6); break; }
    case 'step': if (!e.soft) R.dust(e.x, 3, 1.1); break; case 'land': R.dust(e.x, 7, 2); break; case 'fall': R.dust(e.x, 16, 3); sh(5); break; case 'wall': R.dust(e.x, 6, 2); R.rings.push({ x: e.x, y: e.y, t: 0, c: '#ffe0a0', r: 80, l: 14 }); sh(7); break;
    case 'quake': sh(e.p); R.dust(e.x, 6, 3); rocks(e.x, 4, 3, 2.6); break; case 'pillar': rocks(e.x, 6, 12, 4.4); R.dust(e.x, 14, 3.4); sh(7); break; case 'lift': rocks(M.p[e.i].x, 8, 18, 5); R.dust(M.p[e.i].x, 18, 4); sh(8); break;
    case 'mount': rocks(e.x, 24, 46, 9); rocks(e.x, 90, 20, 7); R.dust(e.x, 34, 7); R.rings.push({ x: e.x, y: 20, t: 0, c: '#ffd890', r: 300, l: 24 }); sh(14); R.flash = R.lowfx ? 0 : 4; break;
    case 'water': drops(e.x, 20, e.big ? 40 : 18, e.big ? 6 : 3.6); if (e.big) sh(5); break; case 'splash': drops(e.x, 34, 30, 5); break; case 'foam': drops(e.x, rnd(10, 180), 5, 5); sh(4); break; case 'tsu': sh(9); break;
    case 'shoot': spark(e.x, e.up ? 190 : 104, 1, 5, ['#fff', '#ffe890'], 4); if (e.up) { add({ k: 'arw', x: e.x, y: 200, vx: 0, vy: 15, l: 26, t: 0 }); sh(2); } break;
    case 'ignite': puff(e.x, e.y, 14, 'fox', 2.4); break; case 'spit': puff(e.x, e.y, 10, 'poison', 2, 1); break; case 'acid': puff(e.x, 6, 22, 'poison', 2.8, 0, 1.6, 8, 30); break;
    case 'pop': puff(e.x, e.y, 14, e.el, 3); R.rings.push({ x: e.x, y: Math.max(41, e.y), t: 0, c: C.r, r: 44, l: 10 }); break;
    case 'thunder': R.zaps.push({ x: e.x, t: 0, s: Math.random() * 1e4 | 0, w: e.sup ? 1.5 : 1 }); puff(e.x, 6, 12, 'bolt', 3.4, 0, 2, 6); rocks(e.x, 4, 4, 4); R.dust(e.x, 8, 3); R.rings.push({ x: e.x, y: 6, t: 0, c: '#fff8b0', r: 90, l: 12 }); sh(6); if (!R.lowfx) R.flash = Math.max(R.flash, 3); break;
    case 'neigh': puff(e.x, 60, 16, 'fire', 3); sh(e.big ? 8 : 3); break; case 'flame': sh(3); break; case 'hoof': R.dust(e.x, 10, 4); rocks(e.x, 4, 4, 5); puff(e.x, 10, 6, 'fire', 3, 0, 2); sh(6); break;
    case 'heal': R.texts.push({ x: M.p[e.i].x, y: 160, s: '+' + e.v, t: 0, big: 1, c: '#8ff09a' }); puff(M.p[e.i].x, 60, 10, 'gold', 2, 0, 1); break;
    case 'revive': R.rings.push({ x: e.x, y: e.y, t: 0, c: '#fff0a0', r: 200, l: 26 }); puff(e.x, 80, 40, 'gold', 5, 0, 2, 8, 34); R.texts.push({ x: e.x, y: 200, s: 'SÁCH ƯỚC HỒI SINH!', t: 0, big: 1, c: '#fff08a' }); sh(9); R.flash = R.lowfx ? 0 : 5; break;
    case 'arrows': for (let i = 0; i < 6; i++) add({ k: 'arw', x: e.x + rnd(-100, 100), y: 330 + rnd(0, 60), vx: 0, vy: -17, l: 60, t: 0 }); sh(2.5); break;
    case 'foxgo': puff(e.x, e.y, 8, 'fox', 2.2); break; case 'roar': R.rings.push({ x: e.x, y: 130, t: 0, c: '#c8f880', r: 200, l: 20 }); sh(7); break;
    case 'pythonup': rocks(e.x, 10, 30, 8); R.dust(e.x, 26, 6); puff(e.x, 20, 20, 'poison', 5, 0, 3, 8, 30); R.rings.push({ x: e.x, y: 10, t: 0, c: '#c8f880', r: 240, l: 22 }); sh(13); R.flash = R.lowfx ? 0 : 3; break;
    case 'note': sh(1.5); break;
    case 'special': R.banner = { s: e.nm, i: e.i, t: 0 }; if (e.mv === 's3' && M.p[e.i].id === 'thuy') drops(M.p[e.i].x, 10, 14, 5); break;
    case 'super': R.cut = { i: e.i, id: M.p[e.i].id, s: e.nm, t: 0 }; R.zoomT = { z: 1.22, x: M.p[e.i].x, y: 110, n: 38 }; break;
    case 'ko': R.zoomT = { z: 1.28, x: (M.p[0].x + M.p[1].x) / 2, y: 90, n: 78 }; break; case 'grab': sh(2); break;
  }
};
R.reset = () => { R.zaps.length = 0; R.parts.length = R.rings.length = R.stars.length = R.texts.length = R.ghosts.length = 0; R.banner = R.cut = R.zoomT = null; R.shake = 0; R.cam = 0; R.zoom = 1; };
R.tick = M => { // cosmetic step, once per 60 Hz tick
  R.t++; const c = clamp((M.p[0].x + M.p[1].x) / 2 - (R.bias || 0), -(WALL + 36 - W / 2), WALL + 36 - W / 2); R.cam += (c - R.cam) * .16; const top = Math.max(M.p[0].y, M.p[1].y); R.camY += (Math.min(58, Math.max(0, top - 66) * .5) - R.camY) * .14;
  if (R.shake > .1) R.shake *= .86; else R.shake = 0; if (R.flash > 0) R.flash--;
  const z = R.zoomT; if (z && --z.n > 0) { R.zoom += (z.z - R.zoom) * .16; R.zx = sx(z.x); R.zy = sy(z.y); } else { R.zoom += (1 - R.zoom) * .12; if (R.zoom < 1.004) R.zoom = 1; if (z && z.n <= 0) R.zoomT = null; }
  for (const p of R.parts) { p.t++; p.x += p.vx; p.y += p.vy; if (p.k === 'dust') { p.vx *= .9; p.vy *= .92; } else if (p.k === 'puff') { p.vx *= .93; p.vy = p.vy * .93 + .07; } else if (p.k === 'arw') { if (p.vy < 0 && p.y < 4) { p.y = 4; p.vy = 0; p.t = Math.max(p.t, p.l - 22); } } else { p.vy -= p.k === 'puff' || p.k === 'arw' || p.k === 'nt' ? 0 : p.k === 'spark' ? .18 : .38; if (p.k === 'spark') { p.vx *= .92; } if (p.k === 'rock') { p.a += p.w; if (p.y < 2 && p.vy < 0) { p.y = 2; p.vy *= -.35; p.vx *= .6; p.w *= .4; } } else if (p.y < 0) p.t = p.l; } }
  R.parts = R.parts.filter(p => p.t < p.l); for (const a of [R.rings, R.stars, R.texts]) for (const p of a) p.t++; R.rings = R.rings.filter(p => p.t < p.l); R.stars = R.stars.filter(p => p.t < 11); R.texts = R.texts.filter(p => p.t < 46);
  if (R.banner && ++R.banner.t > 62) R.banner = null; if (R.cut && ++R.cut.t > 40) R.cut = null;
  for (const f of M.p) if ((f.st === 'dodge' || f.st === 'run' && f.t > 3 || f.st === 'attack' && f.m && (f.m.run && f.t >= f.m.run[0] && f.t <= f.m.run[1] || f.mv === 's3' && f.t < 20)) && R.t % 3 === 0 && f.stop <= 0) R.ghosts.push({ fr: f.frame(), x: f.x, y: f.y, f: f.f, id: f.skin, t: 0, c: EL[f.c.el].g });
  for (const z of R.zaps) z.t++; R.zaps = R.zaps.filter(z => z.t < 11); for (const h of R.ghosts) h.t++; R.ghosts = R.ghosts.filter(h => h.t < 13);
  for (const l of R.leaves) { l.p += .04; l.x -= .35 + l.s * .5 + Math.sin(l.p) * .4; l.y += .25 + l.s * .35; if (l.y > 340 || l.x < -20) { l.x = rnd(200, 760); l.y = -10; } } for (const b of R.birds) { b.x += .16; if (b.x > 760) b.x = -60; }
};
/* ------- stage ------- */
function stage(M) {
  const c = R.cam, cy = R.camY, t = R.t, fx = Math.round(-110 - c * .30), fy = Math.round(-20 + cy * .30); g.drawImage(A.far, fx, fy);
  (AMB[R.st] || AMB.tan)(c, cy, t, fx, fy);
  const nx = -190 - c * .86, top = 150, wall = 262, ny = Math.round(cy * .9); g.drawImage(A.near, 0, 0, 1020, top + wall, Math.round(nx), ny - top, 1020, top + wall);
  for (let y = wall; y < H + 4; y += 2) { const k = (y - wall) / (H - wall), s = 1 + k * .16, w = 1020 * s; g.drawImage(A.near, 0, top + y, 1020, 2, Math.round(W / 2 - c * (.86 + k * .26) - w / 2), y + Math.round(cy * (.9 + k * .15)), w, 2); }
  if (cy > 1) { g.fillStyle = '#2c2a24'; }
  const L = LIGHT[R.st] || LIGHT.tan, lg = g.createLinearGradient(0, 262 + cy, 0, H); lg.addColorStop(0, L[0]); lg.addColorStop(.5, L[1]); lg.addColorStop(1, L[2]); g.fillStyle = lg; g.fillRect(0, 262 + cy, W, H);
  if (R.st === 'tan' || R.st === 'lang') for (const l of R.leaves) if (l.s < .6) leaf(l);
}
/* light on the ground, and living details behind the courtyard, per stage */
const LIGHT = { tan: ['rgba(255,170,80,.20)', 'rgba(255,150,70,.05)', 'rgba(20,10,40,.38)'], lang: ['rgba(255,190,90,.14)', 'rgba(255,160,60,.03)', 'rgba(50,20,10,.34)'], ho: ['rgba(140,170,255,.20)', 'rgba(80,90,220,.05)', 'rgba(8,6,40,.40)'], hang: ['rgba(90,255,190,.12)', 'rgba(40,120,90,.03)', 'rgba(4,14,16,.45)'], troi: ['rgba(255,220,140,.20)', 'rgba(160,140,255,.05)', 'rgba(16,10,50,.36)'] };
const motes = (n, col, sp, s) => { for (let i = 0; i < n; i++) { const p = i * 1.7, x = ((i * 97 + Math.sin(R.t * .011 * sp + p) * 40 - R.cam * (.3 + i % 3 * .2)) % 700 + 700) % 700 - 30, y = 70 + (i * 53) % 230 + Math.sin(R.t * .017 * sp + p * 2) * 16, a = .35 + .65 * Math.sin(R.t * .05 + p * 3); if (a <= .1) continue; g.globalAlpha = a; g.fillStyle = col[i % col.length]; g.fillRect(x | 0, y | 0, s, s); g.globalAlpha = a * .25; g.fillRect((x | 0) - s, (y | 0) - s, s * 3, s * 3); } g.globalAlpha = 1; };
const AMB = {
  tan(c, cy, t, fx, fy) {
  g.fillStyle = '#ffffffcc'; for (const [x, y, h] of [[312, 199, 40], [368, 201, 44]]) for (let i = 0; i < 9; i++) { const q = (i * 11 + t * 1.5 + x) % h; g.fillRect(fx + x + (i * 7) % 6, (fy + y + q) | 0, 1, 4); }
  for (let i = 0; i < 12; i++) if ((t + i * 23) % 60 < 26) { g.fillStyle = i % 3 ? '#ffe9a8' : '#fff'; g.fillRect(fx + 548 + (i * 17) % 44 - ((i * 7) % 20), fy + 248 + (i * 13) % 36, 4 + i % 4, 1); }
  g.fillStyle = '#2a2040'; for (const b of R.birds) { const w = Math.sin(t * .16 + b.p) * 2; g.fillRect((fx * .4 + b.x) | 0, (b.y + fy) | 0, 2, 1); g.fillRect((fx * .4 + b.x - 2) | 0, (b.y + fy - w) | 0, 2, 1); g.fillRect((fx * .4 + b.x + 2) | 0, (b.y + fy - w) | 0, 2, 1); }
  for (let i = 0; i < 4; i++) { const x = ((i * 260 + t * (.10 + i * .03)) % 1000) - 220 - c * .4, y = 178 + i * 15 + cy * .4; const q = g.createRadialGradient(x + 110, y, 4, x + 110, y, 110); q.addColorStop(0, 'rgba(255,222,190,.20)'); q.addColorStop(1, 'rgba(255,222,190,0)'); g.save(); g.translate(0, y); g.scale(1, .16); g.translate(0, -y); g.fillStyle = q; g.fillRect(x, y - 110, 220, 220); g.restore(); }
  },
  lang(c, cy, t, fx, fy) {
    g.fillStyle = '#4a3a50'; for (const b of R.birds) { const w = Math.sin(t * .16 + b.p) * 2, x = (fx * .4 + b.x) | 0, y = (b.y + 34 + fy) | 0; g.fillRect(x, y, 2, 1); g.fillRect(x - 2, (y - w) | 0, 2, 1); g.fillRect(x + 2, (y - w) | 0, 2, 1); }
    for (let i = 0; i < 16; i++) { const x = fx + 300 + (i * 41) % 400, y = fy + 222 + (i * 7) % 14; if ((t + i * 19) % 70 < 30) { g.fillStyle = '#fff2a0'; g.fillRect(x, y, 5, 1); } }
  },
  ho(c, cy, t, fx, fy) {
    for (let i = 0; i < 34; i++) { const y = 226 + (i * 5) % 32, w = 60 - Math.abs((i * 23) % 120 - 60), x = fx + 455 + (i * 31) % 150 - 75; if ((t * .8 + i * 17) % 60 < 34) { g.fillStyle = i % 3 ? 'rgba(200,215,255,.7)' : '#fff'; g.fillRect(x, fy + y, 4 + w * .16, 1); } }
    motes(20, ['#ffe890', '#d8ff90', '#fff'], 1, 2);
  },
  hang(c, cy, t, fx, fy) {
    g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = .10 + .06 * Math.sin(t * .03); const q = g.createLinearGradient(fx + 330, 0, fx + 500, 260); q.addColorStop(0, '#50ffc0'); q.addColorStop(1, '#50ffc000'); g.fillStyle = q; g.beginPath(); g.moveTo(fx + 270, 0); g.lineTo(fx + 370, 0); g.lineTo(fx + 640, 280); g.lineTo(fx + 430, 280); g.fill(); g.restore();
    for (let i = 0; i < 7; i++) { const u = (t * 2.6 + i * 71) % 260; g.fillStyle = '#b0fff0'; if (u < 200) g.fillRect(fx + 200 + (i * 97) % 520, (fy + 60 + u) | 0, 1, 5); }
    motes(22, ['#80ff90', '#60ffd8', '#c8ff70'], .7, 2);
  },
  troi(c, cy, t, fx, fy) {
    if (R.bolt > 0) { if (!R.lowfx) { g.fillStyle = `rgba(210,215,255,${R.bolt * .035})`; g.fillRect(0, 0, W, 270); } if (R.bolt > 4) zap(R.bx, 40, 250, R.bs, .5, 1); R.bolt--; } else if (Math.random() < .006) { R.bolt = 9; R.bx = rnd(60, 580); R.bs = Math.random() * 1e4 | 0; }
    for (let i = 0; i < 5; i++) { const x = ((i * 220 + t * (.35 + i * .08)) % 1000) - 220 - c * .4, y = 196 + i * 13 + cy * .4, q = g.createRadialGradient(x + 110, y, 4, x + 110, y, 110); q.addColorStop(0, 'rgba(200,180,255,.30)'); q.addColorStop(1, 'rgba(200,180,255,0)'); g.save(); g.translate(0, y); g.scale(1, .18); g.translate(0, -y); g.fillStyle = q; g.fillRect(x, y - 110, 220, 220); g.restore(); }
    motes(14, ['#ffe890', '#fff8d0'], 1.2, 2);
  } };
function zap(x, y0, y1, seed, w, a) { let r = seed || 1; const n = () => (r = (r * 16807) % 2147483647) / 2147483647, P = [[x + (n() - .5) * 60, y0]]; const N = 11; for (let i = 1; i <= N; i++) P.push([i === N ? x : x + (n() - .5) * 46 * (1 - i / N * .5), y0 + (y1 - y0) * i / N]); g.save(); g.globalCompositeOperation = 'lighter'; g.lineJoin = 'miter';
  for (const [c, l, al] of [['#3858ff', 16, .30], ['#ffe860', 7, .75], ['#ffffff', 3, 1]]) { g.strokeStyle = c; g.lineWidth = l * w; g.globalAlpha = al * a; g.beginPath(); g.moveTo(P[0][0], P[0][1]); for (const p of P) g.lineTo(p[0], p[1]); g.stroke(); if (l < 10) for (const k of [3, 5, 8]) { g.lineWidth = Math.max(1, l * w * .45); g.beginPath(); g.moveTo(P[k][0], P[k][1]); const s = k % 2 ? 1 : -1; g.lineTo(P[k][0] + s * 20, P[k][1] + 16); g.lineTo(P[k][0] + s * 30, P[k][1] + 40); g.stroke(); } } g.restore(); }
function arrow(x, y, dx, dy, len, glow) { g.save(); g.translate(Math.round(x), Math.round(y)); g.rotate(Math.atan2(dy, dx)); if (glow) { g.globalCompositeOperation = 'lighter'; g.fillStyle = 'rgba(255,200,60,.30)'; g.fillRect(-len * 2.2, -4, len * 2.4, 8); g.fillStyle = 'rgba(255,240,160,.55)'; g.fillRect(-len * 1.6, -2, len * 1.7, 4); g.globalCompositeOperation = 'source-over'; } g.fillStyle = '#3a1c10'; g.fillRect(-len, -2, len, 4); g.fillStyle = '#ffd860'; g.fillRect(-len, -1, len, 2); g.fillStyle = '#3a1c10'; g.beginPath(); g.moveTo(12, 0); g.lineTo(-3, -6); g.lineTo(-3, 6); g.fill(); g.fillStyle = '#fff4c0'; g.beginPath(); g.moveTo(9, 0); g.lineTo(-1, -4); g.lineTo(-1, 4); g.fill(); g.fillStyle = '#e84828'; g.fillRect(-len, -4, 7, 2); g.fillRect(-len, 2, 7, 2); g.restore(); }
function orb(x, y, r, el, d) { const C = FL[el], t = R.t; for (const [k, i] of [[1.25, 3], [1, 2], [.7, 1], [.38, 0]]) { g.fillStyle = C[i]; const q = r * k; for (let a = -q; a < q; a += 2) { const h = Math.sqrt(q * q - a * a) | 0; g.fillRect((x + a) | 0, (y - h) | 0, 2, h * 2); } if (i) for (let j = 0; j < 5; j++) { const u = (t * .09 + j / 5) % 1, s = (1 - u) * q * .7; g.fillRect((x - d * (q * .5 + u * r * 2.1) - s / 2) | 0, (y - (j - 2) * q * .32 - u * 8 + Math.sin(t * .3 + j * 2) * 3 - s / 2) | 0, s | 0, s | 0); } } }
const leaf = l => { g.fillStyle = l.k ? '#ff9a50' : '#8cc850'; const w = Math.abs(Math.sin(l.p * 2)) * 3 + 1; g.fillRect((l.x - R.cam * l.s * .6) | 0, l.y | 0, w | 0, 2); };
function flood(M) { const a = Math.min(1, M.water / 60, (211 - M.water) / 30); if (a <= 0) return; const h = 34 * a, y0 = GY + 26 - h + R.camY; g.fillStyle = 'rgba(28,120,200,.42)'; g.fillRect(0, y0, W, H); for (let i = 0; i < 26; i++) { const x = ((i * 67 + R.t * (1.5 + i % 3)) % 720) - 40; g.fillStyle = i % 3 ? 'rgba(150,230,255,.55)' : 'rgba(255,255,255,.8)'; g.fillRect(x | 0, (y0 + (i * 13) % 46 + Math.sin(R.t * .1 + i) * 1.5) | 0, 14 + i % 5 * 6, 1); } g.fillStyle = 'rgba(220,250,255,.9)'; for (let x = 0; x < W; x += 4) g.fillRect(x, (y0 + Math.sin(x * .05 + R.t * .15) * 2) | 0, 4, 2); }
/* ------- fighters ------- */
function sprite(cx, fr, x, y, f, id) { const im = A[id]; cx.save(); cx.translate(Math.round(x), Math.round(y)); if (f < 0) cx.scale(-1, 1); cx.drawImage(im, fr[0], fr[1], fr[2], fr[3], -fr[4], -fr[5], fr[2], fr[3]); cx.restore(); }
function silh(i, fr, id, col) { const s = sg[i]; s.globalCompositeOperation = 'source-over'; s.clearRect(0, 0, 600, 480); s.drawImage(A[id], fr[0], fr[1], fr[2], fr[3], 0, 0, fr[2], fr[3]); s.globalCompositeOperation = 'source-in'; s.fillStyle = col; s.fillRect(0, 0, 600, 480); return sil[i]; }
function shadow(f) { const fr = f.frame(), s = silh(f.i, fr, f.skin, '#140a20'), k = 1 - Math.min(.6, f.y / 260); g.save(); g.globalAlpha = .42 * k; g.translate(sx(f.x), sy(0) + 1); if (f.f < 0) g.scale(-1, 1); g.transform(1, 0, -.35 * f.f, 1, 0, 0); g.scale(1, -.24); g.drawImage(s, 0, 0, fr[2], fr[3], -fr[4], -fr[5] - f.y * .9, fr[2], fr[3]); g.restore(); g.fillStyle = 'rgba(16,8,28,.35)'; g.beginPath(); g.ellipse(sx(f.x), sy(0) + 2, 36 * k, 6 * k, 0, 0, 7); g.fill(); }
function fighter(f, M) {
  const fr = f.frame(), sh = f.stop > 0 && (f.st === 'hurt' || f.st === 'launch') ? (f.stop % 4 < 2 ? 2.4 : -2.4) : f.stop > 0 && f.st === 'gstun' ? (f.stop % 2 ? 1 : -1) : 0, x = sx(f.x) + sh, y = sy(f.y);
  sprite(g, fr, x, y, f.f, f.skin);
  let col = null, a = 0; if (f.flash > 0 && f.st !== 'attack') { col = '#fff'; a = f.flash > 2 ? .8 : .35; } else if (f.armor) { col = '#ff9a20'; a = .22 + .14 * Math.sin(R.t * .8); } else if (f.st === 'dodge' && f.t < 19) { col = EL[f.c.el].h[1]; a = .25; } else if (R.cut && R.cut.i === f.i) { col = EL[f.c.el].g; a = .30 + .2 * Math.sin(R.t * .6); }
  if (f.skin === f.id + 'dark' && R.t % 3 === 0 && f.st !== 'ko') puff(f.x + rnd(-34, 34), f.y + rnd(10, 130), 1, 'shade', .4, 0, 1.2, 7, 26);
  if (col) { const s = silh(f.i, fr, f.skin, col); g.save(); g.globalAlpha = R.lowfx ? a * .5 : a; g.translate(x, y); if (f.f < 0) g.scale(-1, 1); g.drawImage(s, 0, 0, fr[2], fr[3], -fr[4], -fr[5], fr[2], fr[3]); g.restore(); }
  if (f.st === 'dizzy') for (let i = 0; i < 4; i++) { const q = R.t * .09 + i * 1.57, hd = f.pt('head'); g.fillStyle = i % 2 ? '#ffe060' : '#fff'; g.fillRect((sx(hd[0]) + Math.cos(q) * 22) | 0, (sy(hd[1]) - 26 + Math.sin(q) * 6) | 0, 3, 3); }
}
function trail(f) {
  const m = f.m; if (f.st !== 'attack' || !m || !m.pt || m.pt === 'sho.L' || m.pt === 'kne.L' || m.pt === 'head' || f.t < m.a[0] - 2 || f.t > m.a[1] + 4) return; const an = f.an[f.mv], P = [], n = 7, w = m.pt === 'tip';
  for (let i = 0; i <= n * 2; i++) { const t = f.t - i * .5; if (t < m.a[0] - 3) break; const u = t / an.s, a = Math.max(0, Math.floor(u)), b = Math.min(an.f.length - 1, a + 1), k = u - a, q = z => { const p = an.f[Math.min(a, b)][6][z], r = an.f[b][6][z]; return [p[0] + (r[0] - p[0]) * k, p[1] + (r[1] - p[1]) * k]; }; const p = q(m.pt), c = q('cc'), d = Math.hypot(p[0] - c[0], p[1] - c[1]) || 1, th = w ? Math.min(.42, 46 / d) : Math.min(.30, 24 / d); P.push([p[0] + (p[0] - c[0]) / d * 6, p[1] + (p[1] - c[1]) / d * 6, p[0] - (p[0] - c[0]) * th, p[1] - (p[1] - c[1]) * th]); }
  if (P.length < 3) return; const fade = f.t > m.a[1] ? 1 - (f.t - m.a[1]) / 5 : 1, cs = EL[f.c.el].t; g.save(); g.globalCompositeOperation = 'lighter';
  for (let i = 0; i < P.length - 1; i++) { const k = 1 - i / (P.length - 1), p = P[i], q = P[i + 1], X = v => sx(f.x + f.f * v), Y = v => sy(f.y + v), z = (a, b, u) => a + (b - a) * u; for (const [c, al, s] of [[cs[0], .55, 1], [cs[1], .7, .38]]) { g.globalAlpha = al * k * fade; g.fillStyle = c; const w1 = s * k, w2 = s * (1 - (i + 1) / (P.length - 1)); g.beginPath(); g.moveTo(X(p[0]), Y(p[1])); g.lineTo(X(q[0]), Y(q[1])); g.lineTo(X(z(q[0], q[2], w2)), Y(z(q[1], q[3], w2))); g.lineTo(X(z(p[0], p[2], w1)), Y(z(p[1], p[3], w1))); g.fill(); } }
  g.restore();
}
function fxs(k, i, x, y, d, s, clip) { const f = A.fxm[k][i % A.fxm[k].length]; g.save(); g.translate(Math.round(x), Math.round(y)); g.scale((d || 1) * (s || 1), s || 1); if (clip !== undefined) { const h = f[3] * clip; g.drawImage(A.fx, f[0], f[1], f[2], h, -f[4], -h + (f[3] - f[5]), f[2], h); } else g.drawImage(A.fx, f[0], f[1], f[2], f[3], -f[4], -f[5], f[2], f[3]); g.restore(); }
function projs(M, front) {
  for (const p of M.proj) {
    const x = sx(p.x), t = p.t; if (p.k === 'pillar') { if (!front) continue; const c = t < 5 ? t / 5 : t > 28 ? Math.max(0, 1 - (t - 28) / 12) : 1; fxs('pillar', p.v, x, sy(-3), p.d, 1, c); }
    else if (p.k === 'wave' && front) { const s = Math.min(1, .5 + t / 14); fxs('wave', t >> 2, x, sy(-4), p.d, s); if (t % 2 === 0) drops(p.x - p.d * 30, 6, 1, 2); }
    else if (p.k === 'tsu') { if (front) continue; g.globalAlpha = .95; fxs('tsu', t >> 2, x, sy(-22), p.d, 1); fxs('tsu', (t >> 2) + 3, x - p.d * 190, sy(-24), p.d, .86); fxs('tsu', (t >> 2) + 5, x - p.d * 340, sy(-24), p.d, .7); g.globalAlpha = 1; }
    else if (p.k === 'arrow' && front) arrow(x, sy(p.y), p.d, 0, 40, 1);
    else if (p.k === 'bolt3' && front) arrow(x, sy(p.y), p.d, -p.vy / 10.5, 26, 1);
    else if (p.k === 'foxfire' && front) { orb(x, sy(p.y), 15 + Math.sin(t * .4) * 1.5, 'fox', p.d); if (t % 4 === 0) puff(p.x - p.d * 14, p.y, 1, 'fox', .8, 0, .5, 5); }
    else if (p.k === 'poison' && front) { orb(x, sy(p.y), 13, 'poison', p.d); if (t % 3 === 0) puff(p.x, p.y, 1, 'poison', .8, 0, 0, 5); }
    else if (p.k === 'bolt' && front) { if (t < 11) { g.save(); g.globalCompositeOperation = 'lighter'; g.strokeStyle = t % 4 < 2 ? '#fff890' : '#6090ff'; g.lineWidth = 2; g.beginPath(); g.ellipse(x, sy(0), 40 - t * 1.6, 9 - t * .3, 0, 0, 7); g.stroke(); g.fillStyle = 'rgba(255,248,150,.18)'; g.fillRect(x - 2, 0, 4, sy(0)); g.restore(); } }
    else if (p.k === 'horse1') { const u = t < 8 ? t / 8 : t > 36 ? Math.max(0, 1 - (t - 36) / 9) : 1; if (!front) { g.globalAlpha = u; fxs('horse', 0, x - p.d * (1 - Math.min(1, t / 8)) * 70, sy(2 - (t > 9 && t < 32 ? Math.sin(t) : 0)), p.d); g.globalAlpha = 1; } else if (t >= 9 && t <= 32) { for (let i = 0; i < 3; i++) { const v = rnd(4.5, 8.5); add({ k: 'puff', x: p.x + p.d * 100, y: 122 + rnd(-3, 3), vx: p.d * v, vy: rnd(-2.4, .5), r: rnd(9, 15), c: FL.fire, l: rnd(18, 28) | 0, t: 0 }); } } }
    else if (p.k === 'horse2') { if (!front) continue; const b = Math.abs(Math.sin(t * .28)) * 16; fxs('horse', 0, x, sy(b), p.d, 1.12); for (let i = 0; i < 2; i++) puff(p.x - p.d * rnd(60, 190), rnd(6, 120), 1, 'fire', 1.4, -p.d * 1.5, .8, 11, 26); }
    else if (p.k === 'rain' && front) { if (t < 14) { g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = 'rgba(255,220,110,.16)'; g.fillRect(x - 96, 0, 192, sy(0)); g.restore(); } }
    else if (p.k === 'fox' && front) { fxs('foxs', 0, x, sy(p.y + Math.sin(t * .35 + p.i) * 5), p.d, p.i === 8 ? 1.25 : .82); if (t % 2 === 0) puff(p.x - p.d * 60, p.y, 1, 'fox', .7, 0, .3, 6, 16); }
    else if (p.k === 'python' && front) { const c = t < 7 ? t / 7 : t > 36 ? Math.max(.02, 1 - (t - 36) / 11) : 1; fxs('snake', 0, x + (t < 14 ? 0 : Math.sin(t * .4) * 1.5), sy(-10), p.d, 1, c); }
    else if (p.k === 'sound' && front) { g.save(); g.globalCompositeOperation = 'lighter'; for (let i = 0; i < 5; i++) { const r = p.r - i * 46; if (r < 12) continue; const a = (1 - r / 380) * (t > 56 ? (67 - t) / 11 : 1); if (a <= 0) continue; g.globalAlpha = a * .8; g.strokeStyle = i % 2 ? '#fff4b0' : '#ffc040'; g.lineWidth = 5 - i * .6; g.beginPath(); const a0 = p.d > 0 ? -1.15 : Math.PI - .75; g.ellipse(x, sy(96), r, r * .52, 0, a0, a0 + 1.9); g.stroke(); } g.restore(); if (t % 3 === 0) add({ k: 'nt', x: p.x + p.d * rnd(20, Math.max(40, p.r)), y: rnd(50, 170), vx: p.d * 1.6, vy: rnd(.2, 1), c: t % 2 ? '#fff4b0' : '#ffb040', l: 34, t: 0 }); }
    else if (p.k === 'mount' && front) fxs('mount', 0, x, sy(p.y) + 0, p.d);
  }
  if (front) for (const f of M.p) { if (f.st !== 'attack') continue; const t = f.t;
    if (f.id === 'thuy' && f.mv === 's2' && t >= 10 && t <= 27) { const p = f.pt('tip'); g.globalAlpha = t > 24 ? .5 : .92; fxs('drill', t >> 1, sx(p[0] - f.f * 40), sy(p[1]), f.f, 1.1); g.globalAlpha = 1; if (f.stop <= 0) drops(p[0] - f.f * 50, p[1], 2, 3, -f.f); }
    if (f.id === 'thuy' && f.mv === 's3' && t >= 7 && t <= 32) { g.save(); g.globalAlpha = t > 28 ? .4 : .74; g.translate(sx(f.x), 0); g.scale(1.75, 1); fxs('spout', t >> 1, 0, sy(-6), f.f, 1.12, t < 11 ? (t - 6) / 5 : undefined); g.restore(); g.globalAlpha = 1; if (f.stop <= 0) drops(f.x, 12, 2, 5); }
    if (f.id === 'son' && f.mv === 'super' && t >= 26 && t < 58) { const a = f.pt('palm.L'), b = f.pt('palm.R'), u = clamp((t - 26) / 10, 0, 1); fxs('mount', 0, sx((a[0] + b[0]) / 2), sy((a[1] + b[1]) / 2 + 26) + (1 - u) * 60, f.f, .55 + .45 * u, u < 1 ? .3 + .7 * u : undefined); if (t % 4 === 0) rocks(f.x + rnd(-60, 60), 200, 1, 1); }
    const E = f.c.el, sc = f.mv === 'super' && f.id !== 'son' && f.id !== 'thuy', px = f.x, live = f.stop <= 0; if (sc && t < 60 && R.t % 2 === 0) { const a = rnd(0, 6.28); puff(px + Math.cos(a) * 60, rnd(0, 20), 1, E, .4, -Math.cos(a) * .6, 2.4, 6, 30); }
    if (f.id === 'quy' && f.mv === 's3' && t >= 8 && t <= 28) { const u = Math.min(1, (t - 8) / 6), r = 104 * u; g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = t > 22 ? (29 - t) / 7 : .85; for (const [c, w, k] of [['#60ffb0', 7, 1], ['#fff6b0', 2, 1], ['#ffd860', 2, .72]]) { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); for (let i = 0; i <= 6; i++) { const a = i * Math.PI / 3 + .52; g[i ? 'lineTo' : 'moveTo'](sx(px) + Math.cos(a) * r * k, sy(86) + Math.sin(a) * r * k * .95); } g.stroke(); } g.fillStyle = 'rgba(90,230,150,.16)'; g.fill(); g.restore(); }
    if (f.id === 'quy' && f.mv === 's2' && t >= 9 && t <= 32 && live && R.t % 2 === 0) { R.dust(px - f.f * 26, 2, 1.8, -f.f); puff(px, 40, 1, 'gold', 2, -f.f * 2); }
    if (f.id === 'ho' && f.mv === 's3' && t >= 6 && t <= 28 && live) for (let i = 0; i < 2; i++) { const a = t * .55 + i * 3.14; puff(px + Math.cos(a) * 74, f.y + 70 + Math.sin(t * .3 + i) * 40, 1, 'fox', .5, 0, .8, 9, 16); }
    if (f.id === 'ho' && f.mv === 's2' && t >= 9 && t <= 27 && live) puff(px - f.f * 30, rnd(20, 110), 1, 'fox', .6, -f.f, 0, 8, 16);
    if (f.id === 'set' && (f.mv === 's2' && t >= 10 && t <= 22 || f.mv === 's3' && t >= 6 && t <= 26 || f.mv === 'super' && t > 14 && t < 80 || f.mv === 's1' && t > 6 && t < 20)) { const p = f.pt('tip'); if (f.mv === 's2') { g.save(); g.translate(sx(px - f.f * 90), sy(80)); g.rotate(-f.f * Math.PI / 2); zap(0, -10, 120, R.t * 7 + 1, .5, .8); g.restore(); } else zap(sx(p[0]), Math.max(0, sy(p[1]) - 90), sy(p[1]), (R.t >> 1) * 7 + 1, .5, .9); }
    if (f.id === 'sanh' && f.mv === 's3' && t >= 7 && t <= 28 && live && R.t % 2 === 0) R.dust(px, 2, 3); if (f.id === 'chan' && f.mv === 's3' && t >= 9 && t <= 28 && live && R.t % 2 === 0) { R.dust(px + rnd(-130, 130), 3, 2.4); puff(px + rnd(-130, 130), 8, 1, 'poison', 1, 0, 1); }
    if (f.id === 'chan' && f.mv === 's2' && live && t > 10 && t < 30 && R.t % 2 === 0) R.dust(px - f.f * 30, 3, 2, -f.f);
    if (f.id === 'son' && f.mv === 's2' && f.armor && f.stop <= 0 && R.t % 2 === 0) R.dust(f.x - f.f * 20, 2, 1.6, -f.f); if (f.id === 'thuy' && f.mv === 'super' && t < 56 && R.t % 2 === 0) drops(f.x + rnd(-70, 70), rnd(0, 20), 2, 4);
  }
}
function particles() {
  for (const p of R.parts) {
    const u = p.t / p.l, x = sx(p.x), y = sy(p.y);
    if (p.k === 'dust') { const r = p.r * (.6 + u * 1.2); g.globalAlpha = .5 * (1 - u); g.fillStyle = '#d8b890'; g.fillRect(x - r | 0, y - r * .7 | 0, r * 2 | 0, r * 1.4 | 0); g.fillRect(x - r * .6 | 0, y - r | 0, r * 1.2 | 0, r * 2 | 0); g.globalAlpha = 1; }
    else if (p.k === 'puff') { const r = p.r * (u < .2 ? .6 + u * 2 : 1.1 - u * .8), i = u < .25 ? 0 : u < .5 ? 1 : u < .78 ? 2 : 3, q = r * .62; g.fillStyle = p.c[Math.min(3, i + 1)]; g.fillRect(x - r | 0, y - q | 0, r * 2 | 0, q * 2 | 0); g.fillRect(x - q | 0, y - r | 0, q * 2 | 0, r * 2 | 0); if (i < 3) { g.fillStyle = p.c[i]; const z = q * .8; g.fillRect(x - z | 0, y - z | 0, z * 2 | 0, z * 2 | 0); } }
    else if (p.k === 'arw') { if (p.vy === 0 && u > .8 && p.t % 2) continue; arrow(x, y, 0, p.vy > 0 ? -1 : 1, 26, p.vy !== 0); }
    else if (p.k === 'nt') { g.globalAlpha = 1 - u; g.fillStyle = p.c; g.fillRect(x, y, 5, 4); g.fillRect(x + 4, y - 11, 2, 12); g.fillRect(x + 6, y - 11, 4, 3); g.globalAlpha = 1; }
    else if (p.k === 'spark') { g.strokeStyle = p.c; g.lineWidth = u < .5 ? 2 : 1; g.beginPath(); g.moveTo(x, y); g.lineTo(x - p.vx * 2.4, y + p.vy * 2.4); g.stroke(); }
    else if (p.k === 'drop') { g.fillStyle = p.s > 2 ? '#30a4e0' : p.s > 1 ? '#8ce4f8' : '#fff'; g.fillRect(x, y, p.s, p.s + (Math.abs(p.vy) > 3 ? 2 : 0)); if (p.s > 2) { g.fillStyle = '#d8faff'; g.fillRect(x, y, 1, 1); } }
    else if (p.k === 'rock') { if (u > .8 && p.t % 2) continue; const f = A.fxm.chunk[p.s]; g.save(); g.translate(x, y); g.rotate(Math.round(p.a * 2) * .785); g.drawImage(A.fx, f[0], f[1], f[2], f[3], -f[4], -f[5], f[2], f[3]); g.restore(); }
  }
  for (const z of R.zaps) zap(sx(z.x), 0, sy(0), z.s + (z.t >> 1) * 31, z.w * (1 - z.t / 14), 1 - z.t / 12);
  for (const r of R.rings) { const u = r.t / r.l, q = r.r * (1 - (1 - u) ** 3); g.globalAlpha = 1 - u; g.strokeStyle = r.c; g.lineWidth = Math.max(1, 7 * (1 - u)); g.beginPath(); g.ellipse(sx(r.x), sy(r.y), q, r.y < 40 ? q * .22 : q * .8, 0, 0, 7); g.stroke(); g.globalAlpha = 1; }
  for (const s of R.stars) { const f = Math.min(5, (s.t + 1) >> 1), im = starS[s.k][f], w = 150 * s.s; g.save(); g.translate(sx(s.x), sy(s.y)); g.drawImage(im, -w / 2, -w / 2, w, w); g.restore(); }
}
function boxes(M) { for (const f of M.p) { const b = f.hurtbox(), h = f.hitbox(), d = (q, c, l) => { g.fillStyle = c; g.fillRect(sx(q[0]), sy(q[3]), q[2] - q[0], q[3] - q[1]); g.strokeStyle = l; g.lineWidth = 1; g.strokeRect(sx(q[0]) + .5, sy(q[3]) + .5, q[2] - q[0], q[3] - q[1]); }; d(b, f.inv > 0 ? 'rgba(255,255,120,.25)' : 'rgba(60,140,255,.28)', '#6cf'); if (h) d(h, 'rgba(255,40,40,.38)', '#f44'); } }
/* ------- frame ------- */
R.draw = (M, ui) => {
  g.globalAlpha = 1; stage(M); if (R.cut) { g.fillStyle = `rgba(8,6,30,${Math.min(.72, R.cut.t / 8 * .72)})`; g.fillRect(0, 0, W, H); speed(R.cut); }
  const a = M.p[0], b = M.p[1]; shadow(a); shadow(b); for (const h of R.ghosts) { g.globalAlpha = .42 * (1 - h.t / 13); const s = silh(0, h.fr, h.id, h.c); g.save(); g.translate(sx(h.x), sy(h.y)); if (h.f < 0) g.scale(-1, 1); g.drawImage(s, 0, 0, h.fr[2], h.fr[3], -h.fr[4], -h.fr[5], h.fr[2], h.fr[3]); g.restore(); g.globalAlpha = 1; }
  projs(M, false); const top = b.st === 'attack' && a.st !== 'attack' || a.st === 'hurt' || a.st === 'thrown' ? b : a, bot = top === a ? b : a; fighter(bot, M); fighter(top, M); trail(bot); trail(top); projs(M, true); if (M.water) flood(M); particles(); if (R.st === 'tan' || R.st === 'lang') for (const l of R.leaves) if (l.s >= .6) leaf(l);
  if (R.debug) boxes(M); if (R.flash > 0) { g.fillStyle = `rgba(255,255,255,${R.flash * .16})`; g.fillRect(0, 0, W, H); }
  const S = R.S, z = R.zoom, qx = (Math.random() - .5) * R.shake * 2, qy = (Math.random() - .5) * R.shake * 2; let w = W / z, h = H / z, x = clamp(R.zx - w / 2, 0, W - w), y = clamp(R.zy - h / 2, 0, H - h);
  if (R.shake > .3) { const p = Math.ceil(R.shake); x = clamp(x + Math.round(qx), -p, W - w + p); y = clamp(y + Math.round(qy), -p, H - h + p); o.fillStyle = '#120a1c'; o.fillRect(0, 0, W * S, H * S); }
  o.setTransform(1, 0, 0, 1, 0, 0); o.imageSmoothingEnabled = false; o.drawImage(buf, x, y, w, h, 0, 0, W * S, H * S); R.vx = x; R.vy = y; R.vz = z;
  o.setTransform(S / 2, 0, 0, S / 2, 0, 0); if (R.hud && !ui.demo) hud(M, ui); worldText(); if (R.cut) cutin(R.cut, M);
};
function speed(c) { g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = `rgba(${elOf(c.id).sp},.29)`; for (let i = 0; i < 26; i++) { const y = (i * 53) % 300 + 30, x = ((i * 131 + R.t * 34 * (1 + i % 3)) % 900) - 160; g.fillRect(c.i ? W - x : x, y, 120 + i % 5 * 30, 1 + i % 3); } g.restore(); }
const F = (s, w) => `${w || 400} ${s}px Bungee, "Arial Black", sans-serif`;
function txt(s, x, y, sz, fill, al, st, lw) { o.font = F(sz); o.textAlign = al || 'center'; o.textBaseline = 'middle'; o.lineJoin = 'round'; if (st !== null) { o.strokeStyle = st || '#1a0c20'; o.lineWidth = lw || Math.max(4, sz * .22); o.strokeText(s, x, y); } o.fillStyle = fill; o.fillText(s, x, y); }
R.txt = txt;
function worldText() { for (const t of R.texts) { const u = t.t / 46, x = (sx(t.x) - R.vx) * R.vz * 2, y = (sy(t.y) - u * 26 - R.vy) * R.vz * 2, z = t.t < 5 ? 1.5 - t.t * .1 : 1; o.globalAlpha = u > .7 ? (1 - u) / .3 : 1; txt(t.s, clamp(x, 120, 1160), Math.max(150, y), (t.big ? 30 : 22) * z, t.c); } o.globalAlpha = 1; }
function bar(x, y, w, h, u, u2, flip, c1, c2, low) {
  const sk = 14, P = (a, b, y0, hh) => { o.beginPath(); const L = flip ? x + a * w : x + w - b * w, Rr = flip ? x + b * w : x + w - a * w, s0 = flip ? -sk : sk; o.moveTo(L + s0, y0); o.lineTo(Rr + s0, y0); o.lineTo(Rr, y0 + hh); o.lineTo(L, y0 + hh); o.closePath(); };
  P(-.012, 1.012, y - 4, h + 8); o.fillStyle = '#1a0c1e'; o.fill(); o.strokeStyle = '#e8b858'; o.lineWidth = 2.5; o.stroke(); P(0, 1, y, h); o.fillStyle = '#3c1828'; o.fill(); if (u2 > u) { P(0, u2, y, h); o.fillStyle = '#e83a30'; o.fill(); }
  if (u > 0) { const q = o.createLinearGradient(0, y, 0, y + h); q.addColorStop(0, low ? '#ffe0a0' : c1); q.addColorStop(.5, low ? '#ff8030' : c2); q.addColorStop(1, low ? '#c03010' : c1); P(0, u, y, h); o.fillStyle = q; o.fill(); P(0, u, y + 2, h * .22); o.fillStyle = 'rgba(255,255,255,.55)'; o.fill(); }
}
function hud(M, ui) {
  const pop = R.t; for (let i = 0; i < 2; i++) {
    const f = M.p[i], fl = i === 1, x = fl ? 716 : 104, w = 460, u = f.hp / f.c.hp; bar(x, 36, w, 26, u, f.red / f.c.hp, fl, '#fff0a0', '#ffc020', u < .28 && pop % 16 < 9);
    // portrait
    const px = fl ? 1186 : 14, p = A.fxm['p_' + f.id][0]; o.save(); o.beginPath(); o.rect(px, 16, 80, 80); o.fillStyle = PB[f.id]; o.fill(); o.clip(); o.translate(px + 40, 16); if (fl) o.scale(-1, 1); const im = f.skin !== f.id ? A.palt[i] : A.fx; f.skin !== f.id ? o.drawImage(im, 0, 0, 240, 240, -84, -58, 164, 164) : o.drawImage(im, p[0], p[1], p[2], p[3], -84, -58, 164, 164); o.restore(); o.strokeStyle = '#e8b858'; o.lineWidth = 3; o.strokeRect(px, 16, 80, 80);
    txt(f.c.name, fl ? x + w - 6 : x + 6, 88, 21, '#fff', fl ? 'right' : 'left'); txt(ui.tag[i], fl ? x + w - 6 : x + 6, 18, 14, i ? '#8fd4ff' : '#ffb060', fl ? 'right' : 'left', '#1a0c20', 4);
    for (let k = 0; k < M.need; k++) { const cx = fl ? 732 + k * 28 : 548 - k * 28; o.beginPath(); for (let q = 0; q < 16; q++) { const r = q % 2 ? 6 : 12, an = q * Math.PI / 8; o.lineTo(cx + Math.cos(an) * r, 88 + Math.sin(an) * r); } o.closePath(); o.fillStyle = f.wins > k ? '#ffd34a' : '#3a2438'; o.fill(); o.strokeStyle = f.wins > k ? '#fff6c0' : '#e8b85888'; o.lineWidth = 2; o.stroke(); }
    if (ui.items && ui.items[i]) ui.items[i].forEach((k, n) => { const s = 30, q = 104 + n * 34, ix = fl ? 1280 - q - s : q; o.fillStyle = '#1a0c1ecc'; o.fillRect(ix, 104, s, s); o.drawImage(A.rel, (k % 4) * 96, (k / 4 | 0) * 96, 96, 96, ix + 1, 105, s - 2, s - 2); });
    // guard gauge
    if (f.guard < 99) { const gx = fl ? x : x + w - 180; o.fillStyle = '#1a0c1e'; o.fillRect(gx - 2, 67, 184, 8); o.fillStyle = f.guard < 30 ? '#ff5040' : '#6cc0ff'; const q = 180 * f.guard / 100; o.fillRect(fl ? gx : gx + 180 - q, 69, q, 4); }
    // power gauge
    const mw = 300, mx = fl ? 1280 - 24 - mw : 24, full = f.meter >= 100, c = EL[f.c.el].h; o.fillStyle = '#1a0c1e'; o.fillRect(mx - 4, 676, mw + 8, 22); o.strokeStyle = full ? '#fff' : '#e8b858'; o.lineWidth = 2; o.strokeRect(mx - 4, 676, mw + 8, 22); const q = mw * f.meter / 100, gr = o.createLinearGradient(0, 678, 0, 696); gr.addColorStop(0, c[1]); gr.addColorStop(1, c[0]); o.fillStyle = full && pop % 12 < 6 ? '#fff' : gr; o.fillRect(fl ? mx + mw - q : mx, 680, q, 14);
    if (full) txt('TUYỆT KỸ!  ' + ui.superKey[i], fl ? mx + mw : mx, 660, 18, pop % 20 < 12 ? '#fff' : c[1], fl ? 'right' : 'left');
    // combo of player i (hits dealt)
    const n = f.combo > 1 ? f.combo : 0; f._c = f._c || { n: 0, t: 0, d: 0 }; const K = f._c; if (n) { if (n !== K.n) K.t = 0; K.n = n; K.d = f.cdmg; K.h = 50; } else if (K.h > 0) K.h--; K.t++; if (K.h > 0 && K.n > 1) { const z = K.t < 8 ? 1.5 - K.t * .0625 : 1, cx = fl ? 1246 : 34; o.globalAlpha = Math.min(1, K.h / 12); txt(K.n + ' ĐÒN', cx, 196, 46 * z, n ? '#ffe14a' : '#fff', fl ? 'right' : 'left'); txt(K.d + ' sát thương', cx, 234, 18, '#fff', fl ? 'right' : 'left'); if (!n && K.n >= 5) txt(K.n >= 8 ? 'THẦN SẦU!' : 'XUẤT SẮC!', cx, 266, 24, '#ff8a3c', fl ? 'right' : 'left'); o.globalAlpha = 1; } else if (K.h <= 0) K.n = 0;
  }
  // timer in a bronze drum
  o.save(); o.translate(640, 52); o.beginPath(); o.arc(0, 0, 46, 0, 7); o.fillStyle = '#5a3414'; o.fill(); o.strokeStyle = '#f0c060'; o.lineWidth = 4; o.stroke(); o.strokeStyle = '#c08838'; o.lineWidth = 2; o.beginPath(); o.arc(0, 0, 37, 0, 7); o.stroke(); o.rotate(R.t * .002); o.fillStyle = '#a06c28'; for (let i = 0; i < 14; i++) { o.rotate(Math.PI / 7); o.beginPath(); o.moveTo(-4, -30); o.lineTo(4, -30); o.lineTo(0, -40); o.fill(); } o.restore();
  const s = Math.ceil(M.time / 60); txt(M.training ? '∞' : '' + s, 640, 54, 38, s <= 10 && !M.training && pop % 30 < 15 ? '#ff5a40' : '#fff'); 
  if (R.banner && !R.cut) { const q = R.banner, fl = q.i === 1, u = q.t < 8 ? 1 - (1 - q.t / 8) ** 3 : q.t > 50 ? (62 - q.t) / 12 : 1; o.globalAlpha = clamp(u, 0, 1); txt(q.s, fl ? 1256 + (1 - u) * 200 : 24 - (1 - u) * 200, 630, 26, EL[M.p[q.i].c.el].b, fl ? 'right' : 'left'); o.globalAlpha = 1; }
  const big = (a, y, t, sz, c1, c2) => { const z = t < 9 ? 2.6 - t * .178 : 1, q = o.createLinearGradient(0, y - sz / 2, 0, y + sz / 2); q.addColorStop(0, c1); q.addColorStop(1, c2); o.save(); o.translate(640, y); o.scale(z, z); o.globalAlpha = Math.min(1, t / 5); txt(a, 0, 0, sz, '#0000', 'center', '#1a0c20', sz * .26); o.strokeStyle = '#fff'; o.lineWidth = sz * .09; o.strokeText(a, 0, 0); o.translate(0, -y); o.fillStyle = q; o.fillText(a, 0, y); o.restore(); o.globalAlpha = 1; };
  if (M.phase === 'intro') { const L = M.first ? 118 : 74, t = M.pt - (L - 74); if (t > 0) big(M.training ? 'LUYỆN VÕ' : ui.round && M.round === 1 ? ui.round : M.p[0].wins === M.need - 1 && M.p[1].wins === M.need - 1 && M.need > 1 ? 'HIỆP CUỐI' : 'HIỆP ' + M.round, 300, t, 110, '#fff4b0', '#ff9a20'); }
  else if (M.phase === 'fight' && M.pt < 42 && M.round) big('ĐÁNH!', 300, M.pt, 140, '#ffe060', '#ff3a20');
  else if (M.phase === 'over' && M.pt < 105) { if (M.pt > 16) big(M.time <= 0 ? 'HẾT GIỜ' : 'HẠ GỤC!', 230, M.pt - 16, 130, '#fff', '#ff4a28'); } else if (M.phase === 'over') { const w = M.winner; big(w < 0 ? 'HÒA!' : M.p[w].c.name + ' THẮNG', 250, M.pt - 105, 72, '#fff4b0', '#ffa820'); if (M.perfect) txt('TOÀN THẮNG · không mất máu', 640, 330, 28, '#8ff0ff'); }
}
function cutin(c, M) { const t = c.t, u = t < 9 ? 1 - (1 - t / 9) ** 3 : t > 32 ? 1 - (t - 32) / 8 : 1, d = c.i ? -1 : 1, p = A.fxm['p_' + c.id][0], x = c.i ? 1280 - 330 * u + 330 * 0 : 330 * u - 0, col = elOf(c.id).c;
  o.save(); o.globalAlpha = clamp(u, 0, 1); const yb = 360; o.beginPath(); o.moveTo(0, yb - 130); o.lineTo(1280, yb - 190); o.lineTo(1280, yb + 130); o.lineTo(0, yb + 190); o.closePath(); const q = o.createLinearGradient(c.i ? 1280 : 0, 0, c.i ? 0 : 1280, 0); q.addColorStop(0, col[0]); q.addColorStop(.75, col[0] + '66'); q.addColorStop(1, col[0] + '00'); o.fillStyle = q; o.fill(); o.save(); o.clip(); o.imageSmoothingEnabled = false; o.translate(c.i ? 1280 - 420 * u : 420 * u, yb + 10); o.scale(d, 1); const im = M.p[c.i].skin !== c.id ? A.palt[c.i] : A.fx; im === A.fx ? o.drawImage(im, p[0], p[1], p[2], p[3], -400, -260, 560, 560) : o.drawImage(im, 0, 0, 240, 240, -400, -260, 560, 560); o.restore(); o.strokeStyle = col[1]; o.lineWidth = 5; o.beginPath(); o.moveTo(0, yb - 130); o.lineTo(1280, yb - 190); o.moveTo(1280, yb + 130); o.lineTo(0, yb + 190); o.stroke(); o.restore();
  o.globalAlpha = clamp(u, 0, 1); txt(c.s, c.i ? 60 - (1 - u) * 200 : 1220 + (1 - u) * 200, 420, 50, '#fff', c.i ? 'left' : 'right', '#1a0c20', 14); o.globalAlpha = 1; }
/* duotone skins: the cursed final boss, and the golden outfit you unlock by beating it */
R.tone = (im, P, keep) => { const c = cv(im.width, im.height), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0); const n = 512, L = []; for (let i = 0; i < 256; i++) { const u = i / 255 * (P.length - 1), a = Math.min(P.length - 2, u | 0), k = u - a; L.push(P[a].map((v, j) => v + (P[a + 1][j] - v) * k)); } for (let y = 0; y < c.height; y += n) { const h = Math.min(n, c.height - y), d = x.getImageData(0, y, c.width, h), q = d.data; for (let i = 0; i < q.length; i += 4) if (q[i + 3]) { const l = L[(q[i] * .3 + q[i + 1] * .59 + q[i + 2] * .11) | 0]; for (let j = 0; j < 3; j++) q[i + j] = l[j] + (q[i + j] - l[j]) * keep; } x.putImageData(d, 0, y); } return c; };
R.TONES = { dark: [[[10, 4, 20], [48, 16, 74], [120, 34, 96], [236, 70, 60], [255, 214, 150]], .12], gold: [[[40, 14, 6], [128, 64, 10], [220, 150, 30], [255, 224, 110], [255, 255, 236]], .22] };
R.recolor = (im, deg) => { const c = cv(im.width, im.height), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0); const n = 512; const a = deg * Math.PI / 180, co = Math.cos(a), si = Math.sin(a), m = [.213 + co * .787 - si * .213, .715 - co * .715 - si * .715, .072 - co * .072 + si * .928, .213 - co * .213 + si * .143, .715 + co * .285 + si * .14, .072 - co * .072 - si * .283, .213 - co * .213 - si * .787, .715 - co * .715 + si * .715, .072 + co * .928 + si * .072]; for (let y = 0; y < c.height; y += n) { const h = Math.min(n, c.height - y), d = x.getImageData(0, y, c.width, h), q = d.data; for (let i = 0; i < q.length; i += 4) if (q[i + 3]) { const r = q[i], g1 = q[i + 1], b = q[i + 2]; q[i] = m[0] * r + m[1] * g1 + m[2] * b; q[i + 1] = m[3] * r + m[4] * g1 + m[5] * b; q[i + 2] = m[6] * r + m[7] * g1 + m[8] * b; } x.putImageData(d, 0, y); } return c; };
})(window);
