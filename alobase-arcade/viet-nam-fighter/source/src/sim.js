/* VIỆT NAM FIGHTER 2027 — combat simulation. DOM-free, deterministic, fixed 60 ticks/s. */
(function (G) {
'use strict';
const WALL = 440, GRAV = 0.58, BUF = 9;
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
/* Move table. pt: joint whose baked position drives the hitbox, so what you see is what hits.
   a:[first,last] active ticks · x0: inner edge · px/py: padding round the joint · kb push · up launch · can: cancel level */
const SON = {
  id: 'son', name: 'SƠN TINH', hp: 1040, w: 46, h: 164, ch: 112, walk: 2.16, back: 1.59, run: 5.58, wr: 1.25, rr: 1.15, jump: 11.2, jx: 4.2, dodge: 5.4,
  moves: {
    l1: { a: [6, 9], pt: 'palm.L', px: 14, py: 16, dmg: 42, hs: 17, bs: 11, stop: 6, kb: 3.2, lv: 1, hurt: 'h', next: 'l2', step: 1.6 },
    l2: { a: [6, 9], pt: 'palm.R', px: 14, py: 16, dmg: 50, hs: 20, bs: 13, stop: 7, kb: 3.6, lv: 2, hurt: 'h', next: 'h', step: 2.4 },
    h: { a: [12, 16], pt: 'palm.R', px: 18, py: 24, dmg: 98, hs: 25, bs: 17, stop: 12, kb: 8.5, lv: 3, hurt: 'l', heavy: 1, step: 3.2, wall: 1 },
    fh: { a: [12, 16], pt: 'palm.R', px: 24, py: 34, col: 1, dmg: 80, hs: 30, bs: 16, stop: 12, kb: 1.6, up: 10.2, lv: 3, heavy: 1, jc: 1, step: 1.6 },
    cl: { a: [6, 9], pt: 'toe.R', px: 12, py: 16, dmg: 36, hs: 16, bs: 11, stop: 6, kb: 3, lv: 1, low: 1, crouch: 1, hurt: 'l', next: 'ch' },
    ch: { a: [10, 15], pt: 'toe.R', px: 14, py: 18, dmg: 76, hs: 30, bs: 15, stop: 10, kb: 3, up: 5, lv: 3, low: 1, crouch: 1, heavy: 1, kd: 1 },
    al: { a: [5, 15], pt: 'kne.L', px: 18, py: 26, dmg: 46, hs: 19, bs: 12, stop: 6, kb: 2.8, up: 0, aup: 5.4, lv: 1, air: 1, next: 'ah', hurt: 'h' },
    ah: { a: [11, 18], pt: 'palm.R', px: 22, py: 34, dmg: 84, hs: 24, bs: 16, stop: 11, kb: 4, aup: -7, lv: 3, air: 1, over: 1, heavy: 1, hurt: 'l' },
    s1: { nm: 'DỰNG NÚI', a: [99, 99], lv: 4, dmg: 0 },
    s2: { nm: 'SƠN NGƯU HÚC', a: [10, 24], pt: 'sho.L', px: 34, py: 44, dmg: 104, hs: 28, bs: 20, stop: 13, kb: 9.5, up: 5.2, lv: 4, heavy: 1, armor: [3, 24], run: [9, 24, 8.4], wall: 1, stopOnHit: 1 },
    s3: { nm: 'PHÁ THẠCH QUYỀN', a: [6, 15], pt: 'palm.R', px: 26, py: 40, col: 1, dmg: 116, hs: 32, bs: 18, stop: 12, kb: 2.4, up: 12, lv: 4, heavy: 1, inv: [1, 10], hop: [6, 7.4, 2.2] },
    super: { nm: 'NÂNG NÚI TẢN VIÊN', a: [99, 99], lv: 5, dmg: 0, freeze: 36 },
    throw: { nm: '', a: [6, 8], grab: 112, dmg: 135, lv: 0 }
  }
};
const THUY = {
  id: 'thuy', name: 'THỦY TINH', hp: 1000, w: 40, h: 168, ch: 114, walk: 2.58, back: 2.16, run: 6.68, wr: 1.25, rr: 1.15, jump: 11.8, jx: 4.9, dodge: 6.4,
  moves: {
    l1: { a: [6, 9], pt: 'tip', px: 0, py: 12, dmg: 36, hs: 16, bs: 11, stop: 5, kb: 3.4, lv: 1, hurt: 'h', next: 'l2', step: .8 },
    l2: { a: [6, 10], pt: 'tip', px: 0, py: 24, dmg: 44, hs: 20, bs: 12, stop: 6, kb: 3.8, lv: 2, hurt: 'l', next: 'h', step: 2.2 },
    h: { a: [13, 17], pt: 'tip', px: 2, py: 34, dmg: 86, hs: 24, bs: 15, stop: 11, kb: 7.4, lv: 3, hurt: 'l', heavy: 1, step: 2.6 },
    fh: { a: [12, 17], pt: 'tip', px: 14, py: 40, col: 1, dmg: 70, hs: 30, bs: 15, stop: 11, kb: 1.4, up: 10.6, lv: 3, heavy: 1, jc: 1, step: 1.8 },
    cl: { a: [6, 9], pt: 'tip', px: 0, py: 12, dmg: 30, hs: 15, bs: 10, stop: 5, kb: 3.2, lv: 1, low: 1, crouch: 1, hurt: 'l', next: 'ch' },
    ch: { a: [10, 16], pt: 'tip', px: 0, py: 18, dmg: 66, hs: 30, bs: 14, stop: 9, kb: 3, up: 5, lv: 3, low: 1, crouch: 1, heavy: 1, kd: 1 },
    al: { a: [5, 15], pt: 'toe.L', px: 12, py: 18, dmg: 40, hs: 18, bs: 11, stop: 6, kb: 2.8, aup: 5.6, lv: 1, air: 1, next: 'ah', hurt: 'h' },
    ah: { a: [11, 18], pt: 'tip', px: 6, py: 30, dmg: 74, hs: 23, bs: 15, stop: 10, kb: 4, aup: -7, lv: 3, air: 1, over: 1, heavy: 1, hurt: 'l' },
    s1: { nm: 'SÓNG DỮ', a: [99, 99], lv: 4, dmg: 0 },
    s2: { nm: 'THUỒNG LUỒNG KÍCH', a: [10, 25], pt: 'tip', px: 4, py: 26, dmg: 32, hs: 20, bs: 12, stop: 5, kb: 6.6, lv: 4, multi: 5, hits: 3, run: [10, 25, 8.6], lastUp: 6, hurt: 'h' },
    s3: { nm: 'VÒI RỒNG', a: [9, 28], area: [-92, 100, 0, 215], dmg: 32, hs: 20, bs: 11, stop: 4, kb: .7, up: 6.6, lv: 4, multi: 5, hits: 4, inv: [1, 9], lastUp: 9.5 },
    super: { nm: 'DÂNG NƯỚC NGÀN TRÙNG', a: [99, 99], lv: 5, dmg: 0, freeze: 36 },
    throw: { nm: '', a: [6, 8], grab: 116, dmg: 120, lv: 0 }
  }
};
Object.assign(SON, { el: 'fire', g: 'hi', reach: 124, pw: .95 }); Object.assign(THUY, { el: 'water', g: 'lo', reach: 184, zone: 1, pw: .85 });
SON.moves.s1.sp = [[16, 'pillar']]; THUY.moves.s1.sp = [[16, 'wave']]; SON.moves.super.sp = [[58, 'mount']]; THUY.moves.super.sp = [[52, 'tsu']];
/* Each new fighter inherits timing defaults from one of the two body styles; the numbers that define it are overridden.
   sp: [tick, projectile kind, index] */
const mk = (base, o) => {
  const mv = {}; for (const k in base.moves) mv[k] = Object.assign({}, base.moves[k], o.mv[k]);
  for (const k of ['s1', 's2', 's3', 'super']) mv[k] = Object.assign({ lv: k === 'super' ? 5 : 4, dmg: 0, a: [99, 99] }, o.mv[k]);
  const c = Object.assign({ g: base.g, pw: 1 }, o, { moves: mv }); delete c.mv; const k = o.k; c.walk = base.walk * k; c.back = base.back * k; c.run = base.run * k; return c; };
const GIONG = mk(THUY, { id: 'giong', name: 'THÁNH GIÓNG', k: 1.035, hp: 1010, w: 46, h: 172, ch: 116, wr: 1.08, rr: 1.02, jump: 11.4, jx: 4.4, dodge: 5.8, el: 'gold', reach: 178, zone: 1, pw: .85, mv: {
  l1: { a: [6, 10], px: 0, py: 20, dmg: 42, hs: 17, stop: 6 }, l2: { a: [6, 10], area: [12, 156, 20, 170], dmg: 50, hurt: 'h', stop: 7 }, h: { a: [14, 18], px: 0, py: 44, dmg: 100, hs: 26, bs: 17, stop: 13, kb: 7.8, step: 2.8 }, fh: { dmg: 78 }, ch: { dmg: 72 }, ah: { dmg: 80 },
  s1: { nm: 'NGỰA SẮT PHUN LỬA', sp: [[15, 'horse1']] },
  s2: { nm: 'ROI TRE QUÉT GIẶC', a: [9, 30], area: [-80, 142, 10, 160], dmg: 36, hs: 20, bs: 12, stop: 5, kb: 6, multi: 6, hits: 3, run: [9, 28, 6.6], lastUp: 6.5, armor: [4, 20] },
  s3: { nm: 'NHỔ TRE ĐẰNG NGÀ', a: [6, 16], pt: 'tip', px: 14, py: 44, col: 1, dmg: 112, hs: 32, bs: 18, stop: 12, kb: 2.6, up: 11.8, heavy: 1, inv: [1, 9], hop: [6, 7, 2] },
  super: { nm: 'NGỰA SẮT XUNG TRẬN', freeze: 36, sp: [[56, 'horse2']] }, throw: { dmg: 130, grab: 118 } } });
const SANH = mk(SON, { id: 'sanh', name: 'THẠCH SANH', k: 1.01, pw: 1.2, hp: 1070, w: 40, h: 160, ch: 108, wr: 1.38, rr: 1.2, jump: 11.8, jx: 4.8, dodge: 6, el: 'gold', reach: 130, mv: {
  l1: { a: [6, 9], pt: 'tip', px: 6, py: 18, dmg: 38 }, l2: { a: [6, 9], pt: 'tip', px: 6, py: 18, dmg: 46 }, h: { a: [13, 17], pt: 'tip', px: 10, py: 40, dmg: 94, step: 3 }, fh: { pt: 'tip', px: 14 }, ah: { pt: 'tip', px: 8, py: 32, dmg: 80 },
  s1: { nm: 'CUNG VÀNG', sp: [[16, 'arrow']] },
  s2: { nm: 'BÚA CHÉM CHẰN TINH', a: [23, 27], pt: 'tip', px: 16, py: 60, dmg: 112, hs: 28, bs: 19, stop: 13, kb: 6, up: 6, heavy: 1, over: 1, run: [9, 23, 7.4], inv: [9, 16], armor: [4, 24] },
  s3: { nm: 'LỐC BÚA', a: [7, 28], area: [-88, 96, 10, 176], dmg: 34, hs: 20, bs: 11, stop: 4, kb: .8, up: 6.4, multi: 5, hits: 4, lastUp: 9.5, inv: [1, 7], hop: [7, 5.6, 1.4] },
  super: { nm: 'TIẾNG ĐÀN THẦN', freeze: 36, sp: [[24, 'sound']] } } });
const QUY = mk(SON, { id: 'quy', name: 'THẦN KIM QUY', k: .945, hp: 1130, w: 52, h: 146, ch: 104, wr: 1.25, rr: 1.12, jump: 10.6, jx: 3.8, dodge: 4.8, el: 'gold', reach: 138, zone: 1, pw: 1.02, mv: {
  l1: { a: [6, 9], pt: 'tip', px: -8, py: 16, dmg: 38 }, l2: { a: [6, 10], pt: 'head', px: 26, py: 24, dmg: 52, kb: 4.4 }, h: { a: [13, 18], area: [0, 112, 20, 150], pt: null, dmg: 92, kb: 9, step: 3.4 }, ah: { dmg: 78 },
  s1: { nm: 'NỎ THẦN LIÊN CHÂU', sp: [[14, 'bolt3', 0], [17, 'bolt3', 1], [20, 'bolt3', 2]] },
  s2: { nm: 'MAI RÙA LĂN', a: [9, 31], area: [-46, 94, 0, 110], dmg: 36, hs: 20, bs: 12, stop: 5, kb: 6.4, multi: 6, hits: 3, run: [9, 31, 7.2], lastUp: 6.4, armor: [6, 31] },
  s3: { nm: 'QUY GIÁP HỘ THÂN', a: [11, 24], area: [-104, 104, 0, 190], dmg: 104, hs: 30, bs: 18, stop: 12, kb: 7.5, up: 6.5, heavy: 1, armor: [1, 24], inv: [4, 11] },
  super: { nm: 'VẠN TIỄN TỀ PHÁT', freeze: 36, sp: [[30, 'rain']] } } });
const HO = mk(SON, { id: 'ho', name: 'HỒ TINH', k: .955, hp: 1030, pw: 1.36, w: 36, h: 152, ch: 104, wr: 1.62, rr: 1.42, jump: 12.4, jx: 5.6, dodge: 7, el: 'fox', reach: 106, mv: {
  l1: { a: [5, 8], pt: 'palm.L', px: 14, py: 20, dmg: 30, stop: 5 }, l2: { a: [5, 9], pt: 'palm.R', px: 14, py: 26, dmg: 38, stop: 6 }, h: { a: [12, 17], pt: 'toe.R', px: 12, py: 26, dmg: 80, hs: 24, stop: 11, kb: 7, step: 2.6 }, fh: { dmg: 68 }, ch: { dmg: 64 }, al: { dmg: 40 }, ah: { dmg: 70 },
  s1: { nm: 'LỬA HỒ LY', sp: [[15, 'foxfire']] },
  s2: { nm: 'BÓNG CÁO VỒ MỒI', a: [10, 26], pt: 'palm.R', px: 26, py: 30, dmg: 28, hs: 20, bs: 11, stop: 4, kb: 6, multi: 4, hits: 4, run: [10, 26, 9.6], lastUp: 6 },
  s3: { nm: 'CỬU VĨ VŨ', a: [7, 26], area: [-86, 92, 0, 180], dmg: 27, hs: 20, bs: 11, stop: 4, kb: .8, up: 6.4, multi: 4, hits: 5, lastUp: 9.5, inv: [1, 8], hop: [7, 5.2, 1.2] },
  super: { nm: 'CHÍN HỒN HỒ LY', freeze: 36, sp: [0, 1, 2, 3, 4, 5, 6, 7, 8].map(i => [46 + i * 5, 'fox', i]) }, throw: { dmg: 115, grab: 106 } } });
const CHAN = mk(SON, { id: 'chan', name: 'CHẰN TINH', k: 1.19, hp: 1090, w: 66, h: 194, ch: 140, wr: .98, rr: .92, jump: 10.8, jx: 3.7, dodge: 4.8, el: 'poison', reach: 160, pw: .93, mv: {
  l1: { a: [7, 11], pt: 'palm.L', px: 22, py: 22, dmg: 48, hs: 18, stop: 7 }, l2: { a: [8, 12], pt: 'palm.R', px: 22, py: 26, dmg: 58, stop: 8 }, h: { a: [16, 20], pt: 'palm.R', px: 26, py: 60, dmg: 112, hs: 27, bs: 19, stop: 14, kb: 7, step: 1.8, over: 1 }, fh: { a: [12, 17], pt: 'head', px: 62, py: 40, dmg: 84 }, cl: { dmg: 42 }, ch: { dmg: 84 }, al: { dmg: 52 }, ah: { dmg: 92 },
  s1: { nm: 'PHUN NỌC ĐỘC', sp: [[16, 'poison']] },
  s2: { nm: 'SỪNG YÊU HÚC', a: [12, 30], pt: 'head', px: 34, py: 60, dmg: 114, hs: 28, bs: 20, stop: 13, kb: 8.5, up: 8, heavy: 1, armor: [6, 22], run: [11, 28, 7.4], wall: 1, stopOnHit: 1 },
  s3: { nm: 'ĐUÔI RẮN QUẬT', a: [10, 28], area: [-150, 150, 0, 78], dmg: 98, hs: 30, bs: 17, stop: 12, kb: 5, up: 7, heavy: 1, low: 1 },
  super: { nm: 'TRĂN TINH HIỆN HÌNH', freeze: 36, sp: [[59, 'python']] }, throw: { dmg: 155, grab: 128 } } });
const SET = mk(SON, { id: 'set', name: 'THẦN SÉT', k: 1.03, hp: 970, w: 42, h: 166, ch: 112, wr: 1.42, rr: 1.28, jump: 12, jx: 5, dodge: 6.6, el: 'bolt', reach: 142, pw: 1.1, mv: {
  l1: { a: [5, 8], pt: 'palm.L', px: 38, py: 20, dmg: 34, stop: 5 }, l2: { a: [5, 9], pt: 'tip', px: 6, py: 22, dmg: 42, stop: 6 }, h: { a: [13, 18], pt: 'tip', px: 10, py: 40, dmg: 90, kb: 7.4 }, fh: { pt: 'tip', px: 12, dmg: 74 }, ah: { pt: 'tip', px: 6, py: 30, dmg: 74 },
  s1: { nm: 'SÉT ĐÁNH NGANG TAI', sp: [[17, 'bolt']] },
  s2: { nm: 'TIA CHỚP XÉ MÂY', a: [11, 24], pt: 'tip', px: 20, py: 40, dmg: 96, hs: 26, bs: 16, stop: 11, kb: 6, up: 5.6, heavy: 1, run: [10, 21, 13.5], inv: [9, 15] },
  s3: { nm: 'LƯỠI TẦM SÉT', a: [7, 24], area: [-60, 74, 20, 236], dmg: 33, hs: 20, bs: 11, stop: 4, kb: .9, up: 6.8, multi: 5, hits: 4, lastUp: 10, inv: [1, 9], hop: [7, 6.6, 1.6] },
  super: { nm: 'THIÊN LÔI NỔI GIẬN', freeze: 36, sp: [[26, 'storm']] } } });
const CH = { son: SON, thuy: THUY, giong: GIONG, quy: QUY, sanh: SANH, ho: HO, chan: CHAN, set: SET };
const LIGHT = { wave: 1, arrow: 1, bolt3: 1, foxfire: 1, poison: 1 };
const NOIN = () => ({ l: 0, r: 0, u: 0, d: 0, A: 0, B: 0, C: 0, G: 0, D: 0, S: 0 });
const BT = ['A', 'B', 'C', 'G', 'D', 'S', 'u', 'l', 'r'];

class Fighter {
  constructor(id, i, anims, mod) { this.id = id; this.i = i; this.c = CH[id]; const q = this.mod = mod || {}; if (mod) this.c = Object.assign({}, this.c, { hp: Math.round(this.c.hp * (q.hp || 1)), walk: this.c.walk * (q.spd || 1), back: this.c.back * (q.spd || 1), run: this.c.run * (q.spd || 1) }); this.an = anims[id]; this.wins = 0; this.meter = 0; this.reset(); }
  reset() {
    const s = this.i ? 1 : -1; this.x = 105 * s; this.y = 0; this.vx = 0; this.vy = 0; this.f = -s; this.hp = this.c.hp; this.red = this.hp; this.guard = 100;
    this.st = 'idle'; this.t = 0; this.at = 0; this.mv = null; this.stop = 0; this.stun = 0; this.hitId = 0; this.hitN = 0; this.contact = 0; this.inv = 0; this.armor = 0;
    this.combo = 0; this.cdmg = 0; this.jug = 0; this.in = NOIN(); this.pv = NOIN(); this.pr = {}; for (const b of BT) this.pr[b] = -99; this.tap = { d: 0, t: -99, up: 1 }; this.flash = 0; this.cool = 0; this.airAct = 0; this.proj = 0; this.shake = 0; this.dir = 1; this.redT = 0; this.crossed = 0; this.gb = 0;
  }
  get air() { return this.y > 0; }
  set(st, keep) { this.st = st; this.t = 0; if (!keep) this.at = 0; this.mv = null; this.armor = 0; this.hold = 0; }
  get m() { return this.mv && this.c.moves[this.mv]; }
  get free() { return this.st === 'idle' || this.st === 'walk' || this.st === 'back' || this.st === 'run' || this.st === 'crouch' || this.st === 'guard' || this.st === 'land' && this.t > 2; }
  get hurtable() { return !(this.inv > 0 || this.st === 'down' || this.st === 'getup' || this.st === 'ko' || this.st === 'thrown' || this.st === 'win' || this.st === 'intro'); }
  /* animation name + tick for renderer and hitboxes */
  anim() {
    const a = this.an, t = this.t;
    switch (this.st) {
      case 'idle': return ['idle', this.at % a.idle.n]; case 'walk': return ['walk', this.at % a.walk.n]; case 'back': return ['back', this.at % a.back.n]; case 'run': return ['run', this.at % a.run.n];
      case 'dashb': return ['dashb', t]; case 'crouch': return t < 9 ? ['crouch', t] : ['cidle', (t - 9) % a.cidle.n]; case 'prejump': return ['jump', t];
      case 'air': return ['jump', clamp(6 + (this.v0 - this.vy) / (2 * this.v0) * 37, 5, 43)]; case 'land': return ['land', t]; case 'dodge': return ['dodge', this.dir < 0 ? 25 - t : t];
      case 'guard': return [this.low ? 'cguard' : 'guard', Math.min(t, 7)]; case 'gstun': return [this.low ? 'cghit' : 'ghit', clamp(t * 13 / Math.max(8, this.stun0), 0, 13)];
      case 'attack': return [this.mv, t]; case 'hurt': return [this.hk, clamp(t < 5 ? t : 5 + (t - 5) * 18 / Math.max(6, this.stun0 - 5), 0, 23)];
      case 'dizzy': return ['hurtl', 8 + 3 * Math.sin(t * .12)]; case 'launch': return ['launch', clamp(18 - this.vy * 1.9, 0, 35)]; case 'down': case 'ko': return ['down', Math.min(t, 17)];
      case 'getup': return ['getup', t]; case 'thrown': return ['launch', 14]; case 'win': return ['win', Math.min(t, 83)]; case 'intro': return ['intro', Math.min(t, 65)];
    }
    return ['idle', 0];
  }
  frame() { const [n, t] = this.anim(), a = this.an[n]; return a.f[clamp(Math.floor(t / a.s), 0, a.f.length - 1)]; }
  pt(name) { const p = this.frame()[6][name]; return [this.x + this.f * p[0], this.y + p[1]]; }
  hurtbox() {
    const c = this.c; let w = c.w, h = c.h, y = this.y, x = this.x;
    if (this.st === 'launch' || this.st === 'thrown') return [x - 62, y + 48, x + 62, y + 118];
    if (this.st === 'crouch' || this.low && (this.st === 'guard' || this.st === 'gstun') || this.m && this.m.crouch) h = c.ch;
    if (this.st === 'dodge' && this.t > 18) h = 100; if (this.air) { y += 22; h -= 22; }
    if (this.st === 'attack' || this.st === 'hurt') { const p = this.frame()[6].pel; x += this.f * p[0] * .75; w += 6; }
    return [x - w / 2, y, x + w / 2, y + h];
  }
  hitbox() {
    const m = this.m; if (this.st !== 'attack' || !m || m.grab || this.t < m.a[0] || this.t > m.a[1]) return null;
    const F = this.f, mk = (a, b, c, d) => F > 0 ? [this.x + a, this.y + c, this.x + b, this.y + d] : [this.x - b, this.y + c, this.x - a, this.y + d];
    if (m.area) return mk(...m.area);
    const p = this.frame()[6][m.pt], far = Math.max(p[0] + m.px, 30);
    if (m.col) return mk(8, Math.max(far, 74), 40, Math.max(150, p[1] + m.py));
    return mk(12, far, Math.max(0, p[1] - m.py), p[1] + m.py);
  }
}
const hit = (a, b) => a && b && a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];

class Match {
  constructor(o) { this.o = o; this.p = [new Fighter(o.p1, 0, o.anims, o.mods && o.mods[0]), new Fighter(o.p2, 1, o.anims, o.mods && o.mods[1])]; this.need = o.need || 2; this.training = !!o.training; this.scale = o.scale || [1, 1]; this.round = 1; this.tick = 0; this.seed = o.seed || 7; this.pid = 0; this.ev = []; this.startRound(true); }
  rnd() { this.seed = (this.seed * 1664525 + 1013904223) >>> 0; return this.seed / 4294967296; }
  emit(k, d) { this.ev.push(Object.assign({ k }, d)); }
  startRound(first) {
    this.phase = 'intro'; this.pt = 0; this.time = 60 * 60; this.proj = []; this.freeze = 0; this.freezeBy = -1; this.slow = 0; this.water = 0; this.winner = -1; this.first = first; this.perfect = false;
    for (const f of this.p) { f.reset(); if (this.training) f.meter = 100; if (f.mod.mt) f.meter = Math.max(f.meter, 55); f.set(first ? 'intro' : 'idle'); }
    this.emit('round', { n: this.round });
  }
  /* one tick. inputs: [in1,in2] */
  step(ins) {
    this.tick++; this.pt++; const [a, b] = this.p;
    if (this.phase === 'intro') { const L = this.first ? 118 : 74; if (this.pt === L - 34) this.emit('ready'); if (this.pt >= L) { this.phase = 'fight'; this.pt = 0; this.emit('fight'); for (const f of this.p) if (f.st === 'intro') f.set('idle'); } }
    const live = this.phase === 'fight';
    for (let i = 0; i < 2; i++) this.read(this.p[i], live ? ins[i] : NOIN());
    if (this.freeze > 0) { this.freeze--; const f = this.p[this.freezeBy]; f.t++; this.moveTick(f, this.p[1 - this.freezeBy]); return; }
    if (live && !this.training && --this.time <= 0) { this.time = 0; this.endRound(a.hp / a.c.hp === b.hp / b.c.hp ? -1 : a.hp / a.c.hp > b.hp / b.c.hp ? 0 : 1, 'time'); }
    for (let i = 0; i < 2; i++) this.update(this.p[i], this.p[1 - i]);
    this.push(a, b); this.collide(a, b); this.projectiles();
    if (this.water > 0) this.water--;
    if (this.phase === 'fight') for (const f of this.p) { const q = f.mod; if (q.regen && f.hp > 0 && f.hp < f.c.hp && f.st !== 'hurt' && f.st !== 'launch') { f.hp = Math.min(f.c.hp, f.hp + q.regen); f.red = Math.max(f.red, f.hp); } if (q.fox) f.cool = 0; if (q.amt) f.meter = Math.min(100, f.meter + q.amt); }
    for (const f of this.p) { if (f.redT > 0) f.redT--; else if (f.red > f.hp) f.red = Math.max(f.hp, f.red - 7); if (f.st !== 'gstun' && f.st !== 'guard' && f.guard < 100) f.guard = Math.min(100, f.guard + .28); }
    if (this.phase === 'fight') { if (a.hp <= 0 || b.hp <= 0) { if (this.training) this.trainReset(); else this.endRound(a.hp <= 0 && b.hp <= 0 ? -1 : a.hp <= 0 ? 1 : 0, 'ko'); } if (this.training) this.trainTick(); }
    else if (this.phase === 'over') {
      if (this.pt === 110) { const w = this.p[this.winner]; if (w && !w.air && w.hp > 0) w.set('win'); this.emit('winpose', { i: this.winner }); }
      if (this.pt === 225) { const nd = this.need; if (this.p.some(f => f.wins >= nd)) { this.phase = 'done'; this.emit('match', { i: this.p[0].wins >= nd && this.p[1].wins >= nd ? -1 : this.p[0].wins >= nd ? 0 : 1 }); } else { this.round++; this.startRound(false); } }
    }
  }
  endRound(w, why) {
    if (this.phase !== 'fight') return; this.phase = 'over'; this.pt = 0; this.winner = w; if (w < 0) { this.p[0].wins++; this.p[1].wins++; } else { this.p[w].wins++; this.perfect = this.p[w].hp >= this.p[w].c.hp; }
    if (why === 'ko') this.slow = 80; this.emit(why, { i: w, perfect: this.perfect });
  }
  trainReset() { for (const f of this.p) if (f.hp <= 0) f.hp = 1; }
  trainTick() { for (let i = 0; i < 2; i++) { const f = this.p[i], o = this.p[1 - i]; f.meter = 100; if (o.combo === 0 && f.free && f.t > 24 && f.hp < f.c.hp) { f.hp = Math.min(f.c.hp, f.hp + 14); f.red = f.hp; } } }
  read(f, n) {
    f.pv = f.in; const i = f.in = Object.assign(NOIN(), n); if (i.l && i.r) i.l = i.r = 0;
    for (const b of BT) if (i[b] && !f.pv[b]) f.pr[b] = this.tick;
    const fw = f.f > 0 ? 'r' : 'l', bk = f.f > 0 ? 'l' : 'r';
    f.fw = i[fw]; f.bk = i[bk];
    for (const [b, s] of [[fw, 1], [bk, -1]]) if (i[b] && !f.pv[b]) { f.dash = (f.tap.d === s && this.tick - f.tap.t < 15) ? s : 0; f.dashT = this.tick; f.tap = { d: s, t: this.tick }; }
  }
  buf(f, b, n) { return this.tick - f.pr[b] <= (n || BUF); }
  eat(f, ...b) { for (const k of b) f.pr[k] = -99; }
  /* pick an attack from buffered input; lv = minimum cancel level already spent */
  want(f, o, lv, chain) {
    const M = f.c.moves, air = f.air;
    if (!air && f.meter >= 100 && lv < 5 && this.buf(f, 'S')) { this.eat(f, 'S', 'A', 'B', 'C'); return 'super'; }
    if (!air && lv < 4 && this.buf(f, 'C')) { this.eat(f, 'C'); const k = f.in.d ? 's3' : f.fw ? 's2' : 's1'; if (k === 's1' && f.proj) return null; return k; }
    if (!air && !lv && this.buf(f, 'A', 4) && this.buf(f, 'B', 4)) { this.eat(f, 'A', 'B'); return 'throw'; }
    if (lv < 3 && this.buf(f, 'B')) { if (!lv && !air && this.tick - f.pr.B < 2) return null; this.eat(f, 'B'); return air ? 'ah' : f.in.d ? 'ch' : f.fw ? 'fh' : 'h'; }
    if (this.buf(f, 'A')) {
      if (chain) { if (f.m.next) { this.eat(f, 'A'); return f.m.next; } return null; }
      if (!lv) { if (!air && this.tick - f.pr.A < 2) return null; this.eat(f, 'A'); return air ? 'al' : f.in.d ? 'cl' : 'l1'; }
    }
    return null;
  }
  attack(f, o, k) {
    if (!f.air) this.face(f, o);
    f.set('attack'); f.mv = k; f.hitId++; f.hitN = 0; f.contact = 0; f.lastHit = -99; f.low = 0; if (!f.air) f.vx *= .35; const m = f.m;
    if (k === 'super') { f.meter = this.training ? 100 : 0; this.freeze = m.freeze; this.freezeBy = f.i; f.inv = 14 + m.freeze; this.emit('super', { i: f.i, nm: m.nm }); }
    else if (m.nm) this.emit('special', { i: f.i, nm: m.nm, mv: k });
    this.emit('swing', { i: f.i, h: m.heavy || 0, mv: k });
  }
  face(f, o) { if (Math.abs(o.x - f.x) > 4) f.f = o.x > f.x ? 1 : -1; }
  threatened(f, o) { const m = o.m; if (this.proj.some(p => p.o !== f.i && Math.abs(p.x - f.x) < 190 && (f.x - p.x) * p.d > -40)) return true; return o.st === 'attack' && m && o.t <= (m.a[1] < 90 ? m.a[1] : 24) && Math.abs(o.x - f.x) < 260; }
  update(f, o) {
    if (f.flash > 0) f.flash--; if (f.stop > 0) { f.stop--; for (const b of BT) if (this.tick - f.pr[b] <= BUF) f.pr[b]++; return; }
    f.t++; f.at++; if (f.inv > 0) f.inv--; if (f.cool > 0) f.cool--; const c = f.c;
    const ground = () => { f.x += f.vx; };
    switch (f.st) {
      case 'idle': case 'walk': case 'back': case 'run': case 'crouch': case 'guard': case 'land': {
        if (f.st === 'land' && f.t <= 2) { f.vx *= .6; ground(); break; }
        if (f.st !== 'run') this.face(f, o);
        if (this.phase !== 'fight') { f.vx = 0; if (f.st !== 'idle' && f.st !== 'land') f.set('idle'); if (f.st === 'land' && f.t > 9) f.set('idle'); break; }
        const k = this.want(f, o, 0); if (k) { this.attack(f, o, k); this.moveTick(f, o); break; }
        if (this.buf(f, 'D', 6) && !f.cool) { this.eat(f, 'D'); this.face(f, o); f.dir = f.bk ? -1 : 1; f.set('dodge'); f.pdodge = 0; this.emit('dodge', { i: f.i }); break; }
        if (f.in.u && !f.in.G) { f.set('prejump'); f.jd = f.fw ? 1 : f.bk ? -1 : 0; f.jd *= f.f; f.jr = f.st0run = f.wasRun; f.vx = 0; break; }
        const back = f.bk && this.threatened(f, o);
        if (f.in.G || back) { f.low = f.in.d ? 1 : 0; if (f.st !== 'guard') f.set('guard'); f.vx = 0; break; }
        if (f.in.d) { if (f.st !== 'crouch') f.set('crouch'); f.low = 0; f.vx = 0; break; } f.low = 0;
        if (f.dash && this.tick - f.dashT < 2) { const d = f.dash; f.dash = 0; if (d > 0) { f.set('run'); this.emit('dash', { i: f.i }); } else { f.set('dashb'); f.vy = 0; this.emit('dash', { i: f.i }); break; } }
        if (f.st === 'run') { if (f.fw) { const g = Math.min(1, f.t / 5); f.vx = f.f * c.run * c.rr * g; f.at += c.rr - 1; if (f.t % 11 === 5) this.emit('step', { i: f.i, x: f.x }); ground(); f.wasRun = 1; break; } f.wasRun = 0; f.set('idle'); f.vx *= .5; }
        f.wasRun = 0;
        if (f.fw) { if (f.st !== 'walk') f.set('walk'); f.vx = f.f * c.walk * c.wr * Math.min(1, .5 + f.t / 6); f.at += c.wr - 1; if (Math.floor(f.at) % 20 === 1) this.emit('step', { i: f.i, x: f.x, soft: 1 }); }
        else if (f.bk) { if (f.st !== 'back') f.set('back'); f.vx = -f.f * c.back * c.wr * Math.min(1, .5 + f.t / 6); f.at += c.wr - 1; }
        else { f.vx *= .62; if (Math.abs(f.vx) < .1) f.vx = 0; if (f.st === 'land') { if (f.t > 9) f.set('idle'); } else if (f.st !== 'idle') f.set('idle'); }
        ground(); break;
      }
      case 'prejump': if (f.t >= 4) { f.y = .01; f.vy = f.v0 = c.jump; f.vx = f.jd * c.jx * (f.jr ? 1.4 : 1); f.jr = 0; f.airAct = 0; f.set('air'); this.emit('jump', { i: f.i }); } break;
      case 'air': { const k = !f.airAct && this.want(f, o, 0); if (k) { f.airAct = 1; this.attack(f, o, k); } this.fly(f, o); break; }
      case 'dashb': { const s = f.t < 4 ? 2 : f.t < 13 ? 6.4 : 2; f.x -= f.f * s; if (f.t < 7) f.inv = 1; if (f.t >= 19) { f.set('idle'); f.vx = 0; } break; }
      case 'dodge': { const s = f.t < 3 ? 2 : f.t < 20 ? c.dodge : 1.6; f.x += f.f * f.dir * s; if (f.t >= 2 && f.t <= 18) f.inv = 1; if (f.t >= 25) { f.set('idle'); f.vx = 0; f.cool = 9; this.face(f, o); } break; }
      case 'attack': this.moveTick(f, o); break;
      case 'gstun': f.vx *= .84; ground(); if (f.t >= f.stun) { f.set(f.in.G || f.bk ? 'guard' : 'idle'); f.t = 6; } break;
      case 'hurt': f.vx *= .86; ground(); if (f.t >= f.stun) { this.endCombo(o); f.set('idle'); } break;
      case 'dizzy': f.vx *= .8; ground(); if (f.t >= f.stun) { f.guard = 100; this.endCombo(o); f.set('idle'); } break;
      case 'launch': {
        f.x += f.vx; f.y += f.vy; f.vy -= GRAV * (.86 + f.jug * .07); f.vx *= .992;
        if (Math.abs(f.x) >= WALL - 1 && f.wallb) { f.vx *= -.45; f.vy = Math.max(f.vy, 5.5); f.wallb = 0; this.emit('wall', { x: f.x, y: f.y + 80, i: f.i }); f.stop = 7; }
        if (f.y <= 0) { f.y = 0; this.emit('fall', { x: f.x, i: f.i }); if (f.vy < -6.5 && !f.bounced && f.hp > 0) { f.bounced = 1; f.vy = 4.2; f.vx *= .5; f.y = .1; break; } f.vx *= .4; f.set(f.hp <= 0 ? 'ko' : 'down'); this.endCombo(o); }
        break;
      }
      case 'down': f.vx *= .8; ground(); if (f.t > 17 || f.t > 10 && (f.in.u || f.in.D || f.in.A)) { f.set('getup'); f.vx = 0; } break;
      case 'getup': f.inv = 6; if (f.t >= 27) { f.set('idle'); f.inv = 14; this.face(f, o); } break;
      case 'ko': f.vx *= .85; ground(); break;
      case 'thrown': if (!(o.hold && o.st === 'attack' && o.mv === 'throw')) { o.hold = 0; f.set('launch'); f.y = Math.max(1, f.y); f.vy = 3; f.vx = -f.f * 2; } break;
    }
    f.x = clamp(f.x, -WALL, WALL);
  }
  endCombo(o) { if (o.combo > 1) this.emit('comboend', { i: o.i, n: o.combo, d: o.cdmg }); o.last = { n: o.combo, d: o.cdmg }; o.combo = 0; o.cdmg = 0; const v = this.p[1 - o.i]; v.jug = 0; v.bounced = 0; }
  fly(f, o) { f.x += f.vx; f.y += f.vy; f.vy -= GRAV; if (f.y <= 0) { f.y = 0; f.vy = 0; const rec = f.st === 'attack' && !f.contact ? 1 : 0; f.set('land'); if (rec) f.t = -4; this.emit('land', { i: f.i, x: f.x }); } }
  moveTick(f, o) {
    const m = f.m, k = f.mv, t = f.t, n = f.an[k].n; f.armor = m.armor && t >= m.armor[0] && t <= m.armor[1] ? 1 : 0; if (m.inv && t >= m.inv[0] && t <= m.inv[1]) f.inv = 2;
    if (m.air) { if (f.contact && t > 8 && f.contact < 16) { const w = this.want(f, o, m.lv, 1); if (w) { this.attack(f, o, w); return; } } if (f.contact) f.contact++; this.fly(f, o); if (f.st === 'attack' && t >= n - 1) { f.set('air'); f.airAct = 1; } return; }
    if (m.run && t >= m.run[0] && t <= m.run[1] && !(m.stopOnHit && f.contact)) f.vx = f.f * m.run[2]; else if (m.step && t >= 2 && t <= m.a[1]) f.vx = f.f * m.step; else f.vx *= .78;
    if (m.hop) { if (t === m.hop[0]) { f.y = .01; f.vy = m.hop[1]; f.hopx = m.hop[2]; } if (f.y > 0) { f.y += f.vy; f.vy -= .5; f.vx = f.f * f.hopx; if (f.y <= 0) { f.y = 0; f.t = Math.max(f.t, 34); this.emit('land', { i: f.i, x: f.x }); } else if (f.t > 31) f.t = 31; } }
    f.x += f.vx; f.x = clamp(f.x, -WALL, WALL);
    if (m.grab) this.grab(f, o, m, t);
    if (m.sp) for (const q of m.sp) if (q[0] === t) this.spawn(f, o, q[1], q[2]); if (k === 'super') this.supFx(f, t);
    if (f.contact) {
      f.contact++;
      if (f.contact < 20 && this.phase === 'fight') {
        const w = this.want(f, o, m.lv, 1); if (w) { this.attack(f, o, w); this.emit('cancel', { i: f.i }); return; }
        if (m.jc && f.in.u && o.st === 'launch') { f.set('prejump'); f.jd = f.f; f.vx = 0; return; }
      }
    }
    if (f.st === 'attack' && f.t >= n - 1) { f.set(m.crouch && f.in.d ? 'crouch' : 'idle'); if (f.st === 'crouch') f.t = 9; f.vx = 0; }
  }
  grab(f, o, m, t) {
    if (t >= m.a[0] && t <= m.a[1] && !f.contact) {
      const d = (o.x - f.x) * f.f; if (d > -10 && d < m.grab && !o.air && o.hurtable && o.st !== 'hurt' && o.st !== 'gstun' && o.st !== 'prejump') { f.contact = 1; f.hold = 1; f.t = 8; o.set('thrown'); o.f = -f.f; o.stop = 0; this.emit('grab', { i: f.i }); }
    }
    if (f.hold) {
      if (o.st !== 'thrown') { f.hold = 0; return; }
      const p1 = f.pt('palm.L'), p2 = f.c.g === 'hi' ? f.pt('palm.R') : p1, rel = f.c.g === 'hi' ? 31 : 28; o.f = -f.f; o.x = clamp((p1[0] + p2[0]) / 2 + f.f * 10, -WALL, WALL); o.y = Math.max(1, (p1[1] + p2[1]) / 2 - (f.c.g === 'hi' ? 74 : 92));
      if (f.t >= rel) { f.hold = 0; o.y = f.c.g === 'hi' ? 6 : Math.max(20, o.y); this.apply(f, o, { dmg: m.dmg, hs: 30, stop: 12, kb: f.c.g === 'hi' ? 3 : 8.5, up: f.c.g === 'hi' ? 7 : 6.5, heavy: 1, wall: 1, thr: 1 }, o.x, o.y + 40, f.f); }
    }
  }
  spawn(f, o, k, i) {
    const d = f.f, dx = (o.x - f.x) * d, p = { k, o: f.i, d, t: 0, hits: 1, last: -99, y: 0, x: f.x + d * 70, i: i || 0, n: ++this.pid }, near = (a, b) => clamp(f.x + d * clamp(dx, a, b), -WALL, WALL);
    switch (k) {
      case 'pillar': this.emit('quake', { x: f.x + d * 50, p: 5 }); p.x = near(92, 236); p.v = this.tick % 3; break;
      case 'wave': this.emit('water', { x: p.x }); break;
      case 'arrow': p.x = f.x + d * 60; p.y = 100; this.emit('shoot', { x: p.x }); break;
      case 'bolt3': p.x = f.x + d * 74; p.y = [104, 92, 114][p.i]; p.vy = [0, -.5, .55][p.i]; this.emit('shoot', { x: p.x }); break;
      case 'foxfire': p.y = 88; p.x = f.x + d * 62; this.emit('ignite', { x: p.x, y: 88 }); break;
      case 'poison': p.y = 150; p.vy = 3.2; p.x = f.x + d * 62; this.emit('spit', { x: p.x, y: 150 }); break;
      case 'bolt': p.x = near(60, 330); break;
      case 'horse1': p.x = f.x - d * 20; p.hits = 3; this.emit('neigh', { x: f.x }); break;
      case 'mount': p.y = 215; p.x = f.x + d * 40; p.tx = near(120, 300); break;
      case 'tsu': p.x = f.x - d * 250; p.hits = 6; this.water = 210; this.emit('tsu', {}); break;
      case 'horse2': p.x = f.x - d * 260; p.hits = 5; this.emit('neigh', { x: f.x, big: 1 }); break;
      case 'rain': p.x = near(70, 380); p.hits = 7; break;
      case 'fox': p.x = f.x - d * (20 + (p.i * 37) % 60); p.y = [40, 92, 66, 120, 30, 104, 56, 134, 80][p.i]; this.emit('foxgo', { x: p.x, y: p.y }); break;
      case 'python': p.x = near(70, 320); this.emit('quake', { x: p.x, p: 9 }); break;
      case 'sound': p.x = f.x + d * 20; p.hits = 6; p.r = 0; break;
      case 'storm': p.hits = 6; p.bx = f.x; break;
    }
    this.proj.push(p); f.proj = 1;
  }
  supFx(f, t) {
    if (f.id === 'son') { if (t >= 10 && t < 34 && t % 5 === 0) this.emit('quake', { x: f.x + f.f * 30, p: 3 }); if (t === 34) this.emit('lift', { i: f.i }); }
    if (f.id === 'thuy' && t === 24) this.emit('water', { x: f.x, big: 1 });
    if (f.id === 'chan' && t === 20) this.emit('roar', { x: f.x });
    if (f.id === 'quy' && (t === 22 || t === 41 || t === 51)) this.emit('shoot', { x: f.x, up: 1 });
    if (f.id === 'set' && t === 20) this.emit('thunder', { x: f.x, y: 0 });
  }
  projectiles() {
    for (const p of this.proj) {
      const f = this.p[p.o], o = this.p[1 - p.o], t = ++p.t, gone = q => Math.abs(p.x) > WALL + q, ready = q => t - p.last > q; let box = null, m = null, x = p.x;
      switch (p.k) {
        case 'wave': p.x += p.d * 6.4; box = [p.x - 40, 0, p.x + 42, 66]; m = { dmg: 80, hs: 24, bs: 15, stop: 8, kb: 5.6, hurt: 'l', chip: 1 }; if (gone(70) || t > 100) p.dead = 1; break;
        case 'arrow': p.x += p.d * 12; box = [p.x - 34, p.y - 8, p.x + 34, p.y + 8]; m = { dmg: 74, hs: 21, bs: 13, stop: 8, kb: 5, chip: 1 }; if (gone(90)) p.dead = 1; break;
        case 'bolt3': p.x += p.d * 10.5; p.y += p.vy; box = [p.x - 24, p.y - 7, p.x + 24, p.y + 7]; m = { dmg: 32, hs: 18, bs: 11, stop: 4, kb: 3.2, chip: 1 }; if (gone(90)) p.dead = 1; break;
        case 'foxfire': p.x += p.d * 3.9; p.y = 88 + Math.sin(t * .13) * 16; box = [p.x - 22, p.y - 22, p.x + 22, p.y + 22]; m = { dmg: 70, hs: 26, bs: 15, stop: 8, kb: 3, chip: 1 }; if (t > 105 || gone(60)) p.dead = 1; break;
        case 'poison': p.x += p.d * 6.2; p.y += p.vy; p.vy -= .3; box = [p.x - 20, p.y - 20, p.x + 20, p.y + 20]; m = { dmg: 88, hs: 28, bs: 16, stop: 9, kb: 3.6, hurt: 'l', chip: 1 }; if (p.y < 8) { p.dead = 1; this.emit('acid', { x: p.x }); } break;
        case 'pillar': box = t >= 3 && t <= 12 ? [x - 44, 0, x + 44, 134] : null; m = { dmg: 104, hs: 30, bs: 18, stop: 11, kb: 2.2, up: 10.4, heavy: 1, chip: 1 }; if (t === 1) this.emit('pillar', { x }); if (t > 40) p.dead = 1; break;
        case 'bolt': box = t >= 11 && t <= 15 ? [x - 30, 0, x + 30, 330] : null; m = { dmg: 92, hs: 28, bs: 17, stop: 11, kb: 2.6, up: 6.4, heavy: 1, chip: 1 }; if (t === 11) this.emit('thunder', { x, y: 0 }); if (t > 28) p.dead = 1; break;
        case 'horse1': { const a = x + p.d * 90, b = x + p.d * 252; box = t >= 9 && t <= 32 && ready(6) ? [Math.min(a, b), 40, Math.max(a, b), 150] : null; m = { dmg: 38, hs: 22, bs: 13, stop: 4, kb: 3.4, chip: 1, up: p.hits === 1 ? 5 : 0 }; if (t === 9) this.emit('flame', { x: a }); if (t > 44) p.dead = 1; break; }
        case 'mount': { const u = Math.min(1, t / 7), x0 = f.x + p.d * 40; p.x = x0 + (p.tx - x0) * u; p.y = 215 * (1 - u * u); if (t === 7) this.emit('mount', { x: p.tx }); box = t >= 6 && t <= 11 ? [p.x - 140, 0, p.x + 140, 200] : null; m = { dmg: 300, hs: 40, bs: 30, stop: 22, kb: 6, up: 11, heavy: 1, chip: 2, wall: 1, sup: 1 }; if (t > 12) p.dead = 1; break; }
        case 'tsu': p.x += p.d * 9.6; box = ready(8) ? [p.x - 120, 0, p.x + 120, 220] : null; m = { dmg: 62, hs: 26, bs: 16, stop: 3, kb: 9, up: p.hits > 1 ? 5.2 : 11, heavy: 1, chip: 2, sup: 1, carry: 1 }; if (t % 3 === 0) this.emit('foam', { x: p.x }); if (gone(330)) p.dead = 1; break;
        case 'horse2': p.x += p.d * 11.5; box = ready(6) ? [p.x - 110, 0, p.x + 120, 170] : null; m = { dmg: 72, hs: 26, bs: 16, stop: 4, kb: 10, up: p.hits > 1 ? 5 : 11.5, heavy: 1, chip: 2, sup: 1, carry: 1, wall: 1 }; if (t % 9 === 0) this.emit('hoof', { x: p.x }); if (gone(260)) p.dead = 1; break;
        case 'rain': p.x += clamp(o.x - p.x, -1.6, 1.6); box = t > 8 && t < 74 && ready(8) ? [p.x - 96, 0, p.x + 96, 300] : null; m = { dmg: 52, hs: 24, bs: 14, stop: 3, kb: 1, up: p.hits > 1 ? 4.6 : 9, heavy: 1, chip: 2, sup: 1 }; if (t > 6 && t % 6 === 0 && t < 74) this.emit('arrows', { x: p.x }); if (t > 92) p.dead = 1; break;
        case 'fox': p.x += p.d * 11; box = [p.x - 44, p.y - 26, p.x + 48, p.y + 26]; m = { dmg: 44, hs: 24, bs: 13, stop: 3, kb: 3.4, up: p.i === 8 ? 9 : p.i > 3 ? 4.4 : 0, chip: 2, sup: 1 }; if (gone(130)) p.dead = 1; break;
        case 'python': box = t >= 6 && t <= 13 ? [x - 96, 0, x + 110, 230] : null; m = { dmg: 305, hs: 40, bs: 30, stop: 20, kb: 5, up: 12.5, heavy: 1, chip: 2, sup: 1 }; if (t === 5) this.emit('pythonup', { x }); if (t > 46) p.dead = 1; break;
        case 'sound': p.r = Math.min(360, p.r + 9); if (t > 6 && ready(8)) box = p.d > 0 ? [x - p.r * .45, 0, x + p.r, 230] : [x - p.r, 0, x + p.r * .45, 230]; m = { dmg: 54, hs: 28, bs: 16, stop: 4, kb: p.hits > 1 ? 1.6 : 9, up: p.hits > 1 ? 0 : 9, heavy: p.hits > 1 ? 0 : 1, chip: 2, sup: 1 }; if (t % 10 === 1 && t < 60) this.emit('note', { x, n: t / 10 | 0 }); if (t > 66) p.dead = 1; break;
        case 'storm': { const n = Math.floor((t - 4) / 9), q = (t - 4) % 9; if (n >= 0 && n < 6) { if (q === 0) { p.bx = clamp(n % 2 ? o.x : f.x + p.d * (80 + n * 62), -WALL, WALL); this.emit('thunder', { x: p.bx, y: 0, sup: 1 }); } if (q < 4 && p.last < t - q) box = [p.bx - 52, 0, p.bx + 52, 330]; } x = p.bx; m = { dmg: 66, hs: 26, bs: 15, stop: 5, kb: 1.4, up: n >= 5 ? 10.5 : 5, heavy: 1, chip: 2, sup: 1 }; if (t > 62) p.dead = 1; break; }
      }
      if (box && p.hits > 0) {
        if (o.inv > 0 && hit(box, o.hurtbox())) { this.pdodge(o, f); if (p.k !== 'tsu') continue; }
        if (o.hurtable && hit(box, o.hurtbox())) { p.hits--; p.last = t; const y = p.y > 20 ? clamp(p.y, 30, 200) : clamp(o.y + 80, 30, 150); this.contact(f, o, m, p.k === 'horse1' || p.k === 'sound' || p.k === 'storm' ? o.x : (p.x + o.x) / 2, y, p.d, 1); if (LIGHT[p.k] || p.k === 'fox') { p.dead = 1; this.emit(p.k === 'wave' ? 'splash' : 'pop', { x: p.x, y: p.y, el: f.c.el }); } }
      }
    }
    // small projectiles cancel each other, and a rock pillar stops them
    for (const p of this.proj) for (const q of this.proj) if (p.o < q.o && !p.dead && !q.dead && (LIGHT[p.k] && LIGHT[q.k] || LIGHT[p.k] && q.k === 'pillar' || p.k === 'pillar' && LIGHT[q.k]) && Math.abs(p.x - q.x) < 50 && Math.abs(p.y - q.y) < (p.k === 'pillar' || q.k === 'pillar' ? 140 : 70)) { if (LIGHT[p.k]) p.dead = 1; if (LIGHT[q.k]) q.dead = 1; this.emit(p.k === 'wave' || q.k === 'wave' ? 'splash' : 'pop', { x: (p.x + q.x) / 2, y: Math.max(p.y, q.y, 40), el: 'gold' }); }
    this.proj = this.proj.filter(p => !p.dead); for (const f of this.p) f.proj = this.proj.some(p => p.o === f.i) ? 1 : 0;
  }
  push(a, b) {
    if (a.st === 'thrown' || b.st === 'thrown' || a.st === 'dodge' || b.st === 'dodge' || a.st === 'ko' || b.st === 'ko' || a.st === 'down' || b.st === 'down') return; if (Math.abs(a.y - b.y) > 90) return;
    const min = (a.c.w + b.c.w) / 2 + (a.air || b.air ? 15 : 49), d = b.x - a.x, s = d === 0 ? (a.f > 0 ? 1 : -1) : Math.sign(d), ov = min - Math.abs(d);
    if (ov > 0) { const q = Math.min(ov, 16) / 2; a.x = clamp(a.x - s * q, -WALL, WALL); b.x = clamp(b.x + s * q, -WALL, WALL); const r = min - Math.abs(b.x - a.x); if (r > 0 && r < 12) { if (Math.abs(a.x) >= WALL) b.x += s * r; else if (Math.abs(b.x) >= WALL) a.x -= s * r; } }
    // keep both on one screen
    const w = Math.abs(a.x - b.x); if (w > 570) { const c = (a.x + b.x) / 2, q = 285; for (const f of [a, b]) f.x = clamp(f.x, c - q, c + q); }
  }
  collide(a, b) {
    const test = (f, o) => {
      const m = f.m, B = f.hitbox(); if (!B || f.stop > 0) return null; if (m.multi ? (f.hitN >= m.hits || f.t - f.lastHit < m.multi) : f.hitN > 0) return null;
      const H = o.hurtbox(); if (o.st === 'dodge') { B[0] -= 75; B[2] += 75; } if (!hit(B, H)) return null; if (o.inv > 0) { this.pdodge(o, f); return null; } if (!o.hurtable) return null;
      if (m.air && o.st === 'down') return null; const x = f.f > 0 ? Math.min(B[2], H[2] - 6) : Math.max(B[0], H[0] + 6); return [x, clamp((Math.max(B[1], H[1]) + Math.min(B[3], H[3])) / 2, 20, 260)];
    };
    const ha = test(a, b), hb = test(b, a); // both sampled before either applies: fair trades
    const ap = (f, o, h) => { if (!h) return; f.hitN++; f.lastHit = f.t; const m = f.m; let q = m; if (m.multi && f.hitN === m.hits && m.lastUp) q = Object.assign({}, m, { up: m.lastUp, dmg: m.dmg * 1.5, heavy: 1, stop: 10 }); if (!f.contact) f.contact = 1; this.contact(f, o, q, h[0], h[1], f.f, 0); };
    const ca = a.m, cb = b.m; ap(a, b, ha); if (hb && b.st !== 'attack' && cb) { b.hitN++; this.apply(b, a, cb, hb[0], hb[1], b.f); } else ap(b, a, hb);
  }
  pdodge(o, f) { if (o.st === 'dodge' && !o.pdodge && o.t < 14) { o.pdodge = 1; o.meter = Math.min(100, o.meter + 16); o.cool = 0; if (o.mod.fox) { o.hp = Math.min(o.c.hp, o.hp + 70); this.emit('heal', { i: o.i, v: 70 }); } this.slow = Math.max(this.slow, 16); this.emit('pdodge', { i: o.i, x: o.x, y: 90 }); } }
  contact(f, o, m, x, y, d, proj) {
    const can = o.st === 'guard' || o.st === 'gstun' || (o.free && (o.in.G || o.bk && this.phase === 'fight')), low = o.st === 'guard' || o.st === 'gstun' ? (o.in.d ? 1 : o.low) : o.in.d;
    if (can && !(m.low && !low) && !(m.over && low) && !o.air) {
      o.low = low; o.set('gstun'); o.stun = o.stun0 = m.bs; o.vx = d * Math.min(7, m.kb * .75 + 1); const st = Math.max(4, Math.round(m.stop * .6)); o.stop = st; if (!proj) { f.stop = st; if (Math.abs(o.x) >= WALL - 4) f.vx = -d * m.kb * .9; }
      if (m.chip && !this.training) o.hp = Math.max(1, o.hp - m.dmg * .1); o.guard -= m.sup ? 9 : m.heavy ? 17 : 8; o.meter = Math.min(100, o.meter + 3); f.meter = Math.min(100, f.meter + 2); this.face(o, f);
      this.emit('block', { x, y, d, h: m.heavy || 0, i: o.i });
      if (o.guard <= 0) { o.guard = 0; o.set('dizzy'); o.stun = o.stun0 = 78; o.stop = 14; f.stop = 14; this.emit('gbreak', { i: o.i, x: o.x, y: 110 }); } return;
    }
    if (o.armor && !m.sup && !m.thr) { o.armor = 0; const mv = o.m; o.hp = Math.max(1, o.hp - m.dmg * .5); o.red = Math.max(o.red, o.hp); o.flash = 6; const s = 7; f.stop = proj ? 0 : s; o.stop = s; this.emit('armor', { x, y, i: o.i }); return; }
    this.apply(f, o, m, x, y, d, proj);
  }
  /* treasures carried through the Vượt Ải mode */
  boost(f, o, m, proj, counter) { const a = f.mod, b = o.mod; let k = (a.atk || 1) * (b.def || 1); if (a.claw && (proj || f.mv === 's1')) k *= a.claw; if (a.heavy && m.heavy && !proj) k *= a.heavy; if (a.light && !m.heavy && !proj && !m.thr) k *= a.light; if (a.cnt && counter) k *= a.cnt; return k; }
  apply(f, o, m, x, y, d, proj) {
    const counter = o.st === 'attack' && !m.thr && f.combo === 0; if (o.st !== 'hurt' && o.st !== 'launch' && o.st !== 'dizzy' && o.st !== 'thrown') { f.combo = 0; f.cdmg = 0; }
    f.combo++; const sc = Math.max(.32, m.thr ? 1 : [1, 1, .9, .8, .7, .62, .55, .48, .42][Math.min(8, f.combo)] || .32), pw = f.c.pw; let dm = Math.round(m.dmg * sc * pw * (counter ? 1.18 : 1) * (this.scale ? this.scale[f.i] : 1) * this.boost(f, o, m, proj, counter)); if (m.sup && sc < .6) dm = Math.round(m.dmg * .6);
    if (this.phase === 'fight') { o.hp = Math.max(0, o.hp - dm); f.cdmg += dm; if (f.mod.leech && f.hp > 0) { f.hp = Math.min(f.c.hp, f.hp + dm * f.mod.leech); f.red = Math.max(f.red, f.hp); } if (o.hp <= 0 && o.mod.rev && !o.revd) { o.revd = 1; o.hp = Math.round(o.c.hp * .3); o.red = o.hp; this.emit('revive', { i: o.i, x: o.x, y: 90 }); } } o.redT = 40; const mg = m.sup ? 0 : m.heavy ? 8 : 5.5; f.meter = Math.min(100, f.meter + mg * (f.mod.mt || 1)); o.meter = Math.min(100, o.meter + mg * .75);
    let stop = m.stop + (counter ? 4 : 0); const dead = o.hp <= 0 && this.phase === 'fight'; if (dead) stop = 26; o.stop = stop; if (!proj && !m.thr) f.stop = stop; o.flash = 4;
    const wasAir = o.air || o.st === 'launch', side = d; o.f = -d; if (f.hold) f.hold = 0;
    o.kx = side; f.lh = this.tick; o.set('hurt'); o.stun = o.stun0 = m.hs + (counter ? 6 : 0); o.hk = o.in.d && !m.up && !wasAir ? 'hurtc' : m.hurt === 'l' ? 'hurtl' : 'hurth'; o.vx = side * m.kb * (m.carry ? 1 : .9);
    if (!proj && Math.abs(o.x) >= WALL - 4 && !f.air) f.vx = -side * m.kb * .7;
    if (f.combo >= 10 && !m.up && !wasAir) m = Object.assign({}, m, { up: 5 }); let up = wasAir ? (m.aup !== undefined && (o.st !== 0) ? m.aup : m.up || 5.6) : m.up || 0; if (dead && up < 6) up = 7.5; if (counter && m.wall && !up) up = 5.4;
    if (up) { o.jug++; if (o.jug > 5) { up = Math.min(up, 2.5); } o.set('launch'); o.vy = up * (1 - Math.min(.45, (o.jug - 1) * .07)); if (o.y <= 0) o.y = 1; o.wallb = m.wall ? 1 : 0; o.vx = side * m.kb * (dead ? .8 : .75); if (!proj && f.air) { f.vy = Math.max(f.vy, 3.2); } }
    this.emit('hit', { x, y, d: side, h: m.heavy || 0, sup: m.sup || 0, dm, i: o.i, n: f.combo, counter, thr: m.thr || 0, dead, el: f.c.el });
  }
}
/* ---------- CPU: plays through the same buttons as a human; sees the opponent with a delay ---------- */
const LV = {
  easy: { d: 30, block: .14, agg: .30, combo: .12, maxc: 2, aa: .08, dodge: .04, pun: .08, sup: .15, idle: 30, rest: 105, open: 170, wake: 80, dmg: .55 },
  normal: { d: 19, block: .36, agg: .45, combo: .42, maxc: 3, aa: .25, dodge: .12, pun: .28, sup: .4, idle: 18, rest: 52, open: 100, wake: 45, dmg: .8 },
  hard: { d: 11, block: .66, agg: .68, combo: .78, maxc: 6, aa: .6, dodge: .28, pun: .7, sup: .8, idle: 8, rest: 16, open: 45, wake: 14, dmg: 1 },
  boss: { d: 14, block: .5, agg: .56, combo: .6, maxc: 4, aa: .4, dodge: .18, pun: .45, sup: .6, idle: 12, rest: 34, open: 75, wake: 30, dmg: .88 },
  demo: { d: 8, block: .82, agg: .78, combo: .92, maxc: 99, aa: .8, dodge: .38, pun: .92, sup: .95, idle: 6, rest: 0, open: 0, wake: 0, dmg: 1 } };
class CPU {
  constructor(i, lv, seed) { this.i = i; this.L = LV[lv] || LV.normal; this.s = seed || 99; this.hist = []; this.q = []; this.hold = null; this.wait = 20; this.judged = -1; this.gd = 0; this.rest = 0; this.was = 0; this.rnd = 0; }
  r() { this.s = (this.s * 1664525 + 1013904223) >>> 0; return this.s / 4294967296; }
  seq(...a) { this.q = a.map(x => [Object.assign({}, x[0]), x[1]]); }
  think(M) {
    const me = M.p[this.i], op = M.p[1 - this.i], L = this.L, F = me.f > 0 ? 'r' : 'l', K = me.f > 0 ? 'l' : 'r', n = NOIN();
    this.hist.push({ st: op.st, mv: op.mv, t: op.t, y: op.y, id: op.hitId, x: op.x }); if (this.hist.length > L.d) this.hist.shift(); const s = this.hist[0], dist = Math.abs(op.x - me.x), m = s.mv && op.c.moves[s.mv];
    if (M.phase !== 'fight') { this.q = []; if (this.rnd !== M.round) { this.rnd = M.round; const lost = M.p[1 - this.i].wins < me.wins; this.ease = lost ? 1.4 : 1; if (L.dmg < 1) M.scale[this.i] = L.dmg * (lost ? .85 : 1); } this.rest = L.open; return n; }
    // after each attack string the CPU backs off so the player gets a turn
    if (me.st === 'attack') this.was = 1; else if (this.was && me.free) { this.was = 0; if (!this.q.length) this.rest = L.rest * this.ease * (.65 + this.r() * .7) | 0; } if (op.st === 'down' || op.st === 'getup') this.rest = Math.max(this.rest, L.wake); if (this.rest > 0) this.rest--;
    const son = !me.c.zone, reach = me.c.reach;
    if (me.st === 'hurt' || me.st === 'launch' || me.st === 'thrown') { this.q = []; this.gd = 0; if (me.st === 'launch') return n; if (this.r() < L.block * .2) n.G = 1; return n; }
    // confirm hits into combos
    if (me.st === 'attack' && me.contact && op.st !== 'gstun' && !this.conf && (op.st === 'hurt' || op.st === 'launch')) {
      this.conf = me.hitId; if (me.combo < L.maxc && this.r() < L.combo) {
        if (me.meter >= 100 && me.m.lv >= 2 && me.m.lv < 5 && this.r() < L.sup) this.seq([{ S: 1 }, 3], [{}, 20]);
        else if (me.mv === 'l1' || me.mv === 'al') this.seq([{}, 2], [{ A: 1 }, 3], [{}, 8]); else if (me.mv === 'l2') this.r() < .5 ? this.seq([{}, 2], [{ B: 1 }, 3], [{}, 8]) : this.seq([{ [F]: 1 }, 1], [{ [F]: 1, B: 1 }, 3], [{}, 8]);
        else if (me.mv === 'fh') this.seq([{ u: 1, [F]: 1 }, 6], [{}, 5], [{ A: 1 }, 3], [{}, 6], [{ B: 1 }, 3]); else if (me.mv === 'h') this.r() < .6 ? this.seq([{ [F]: 1, C: 1 }, 4], [{}, 14]) : this.seq([{ C: 1 }, 4], [{}, 14]); else if (me.mv === 'cl') this.seq([{ d: 1, B: 1 }, 4], [{}, 14]);
      }
    } if (this.conf && this.conf !== me.hitId) this.conf = 0;
    if (this.q.length) { const h = this.q[0]; Object.assign(n, h[0]); if (--h[1] <= 0) this.q.shift(); return n; }
    if (this.gd > 0) { this.gd--; n.G = 1; if (this.glow) n.d = 1; return n; }
    // react once per attack seen
    const danger = s.st === 'attack' && m && !m.grab && (m.a[1] > 90 ? s.t < 20 : s.t <= m.a[1]) && dist < (s.mv === 's2' ? 260 : s.mv === 's1' ? 300 : s.mv === 'super' ? 400 : op.c.reach + 24), pj = M.proj.find(p => p.o !== this.i && (Math.abs(p.x - me.x) < 60 + L.d * 6 || p.k === 'horse1' && dist < 300) && p.t > L.d * .6);
    const key = danger ? s.id : pj ? 100000 + pj.t0 | 0 : -1; if ((danger || pj) && this.judged !== (danger ? s.id : 'p' + pj.n)) {
      this.judged = danger ? s.id : 'p' + pj.n; const r = this.r();
      if (pj && r < L.dodge + .15 && me.free) { this.seq([{ [F]: 1, D: 1 }, 3], [{}, 20]); return n; } if (r < L.dodge * .6 && dist < 150 && me.free) { this.seq([{ [F]: 1, D: 1 }, 3], [{}, 18]); return n; }
      if (r < L.dodge * .6 + L.block) { this.gd = 16 + (this.r() * 10 | 0); this.glow = m && m.low && this.r() < L.block + .1 ? 1 : 0; n.G = 1; if (this.glow) n.d = 1; return n; }
    }
    if (!me.free) return n;
    if (this.rest > 0) { // spacing dance: visible, readable, not attacking
      if (--this.wait <= 0) { this.wait = 14 + (this.r() * 22 | 0); const q = this.r(); this.mvdir = dist > 250 ? 1 : dist < 130 ? (q < .7 ? -1 : 0) : q < .3 ? 1 : q < .6 ? -1 : 0; this.running = 0; }
      if (this.mvdir) n[this.mvdir > 0 ? F : K] = 1; return n; }
    // punish recovery
    if (s.st === 'attack' && m && s.t > (m.a[1] > 90 ? 22 : m.a[1] + 1) && dist < reach + 70 && this.r() < L.pun * .25) { if (dist < reach - 14) this.seq([{ A: 1 }, 3], [{}, 5]); else this.r() < .5 ? this.seq([{ [F]: 1, C: 1 }, 3], [{}, 16]) : this.seq([{ [F]: 1 }, 7], [{ A: 1 }, 3], [{}, 4]); return n; }
    // anti-air
    if (s.y > 40 && dist < 130 && op.vy < 4 && s.st !== 'launch' && this.r() < L.aa * .16) { this.seq([{ d: 1, C: 1 }, 4], [{}, 22]); return n; }
    if (--this.wait > 0) { if (this.mvdir) { n[this.mvdir > 0 ? F : K] = 1; if (this.running) n[F] = 1; } return n; }
    this.wait = 5 + (this.r() * L.idle | 0); this.mvdir = 0; this.running = 0; const r = this.r(), ag = L.agg;
    if (s.st === 'down' || s.st === 'getup') { this.mvdir = dist > reach + 20 ? 1 : dist < 100 ? -1 : 0; this.wait = 10; return n; }
    if (me.meter >= 100 && dist < 280 && this.r() < L.sup * .12) { this.seq([{ S: 1 }, 3], [{}, 40]); return n; }
    if (dist > reach + 110) { if (r < .22 + (son ? .05 : .28)) { this.seq([{ C: 1 }, 3], [{}, 24]); } else if (r < .55 + ag * .2) { this.seq([{ [F]: 1 }, 2], [{}, 2], [{ [F]: 1 }, 12 + (this.r() * 12 | 0)]); } else if (r < .8) { this.mvdir = 1; this.wait = 16; } else if (r < .9) this.seq([{ u: 1, [F]: 1 }, 5], [{}, 22], [{ B: 1 }, 3], [{}, 10]); else { this.mvdir = -1; this.wait = 10; } }
    else if (dist > reach) { if (r < ag * .35) this.seq([{ [F]: 1, C: 1 }, 3], [{}, 20]); else if (r < .35 + ag * .3) { this.mvdir = 1; this.wait = 8; } else if (r < .72) this.seq([{ u: 1, [F]: 1 }, 5], [{}, 20], [{ B: 1 }, 3], [{}, 10]); else if (r < .85) this.seq([{ C: 1 }, 3], [{}, 22]); else { this.mvdir = -1; this.wait = 12; } }
    else if (!son && dist < 128 && r < .34) { if (r < .16) this.seq([{ [K]: 1 }, 2], [{}, 2], [{ [K]: 1 }, 3], [{}, 16]); else if (r < .26) this.seq([{ d: 1, C: 1 }, 3], [{}, 20]); else this.seq([{ [K]: 1, D: 1 }, 3], [{}, 20]); }
    else { if (s.st === 'guard' && dist < 104 && r < .5) this.seq([{ A: 1, B: 1 }, 3], [{}, 20]); else if (r < ag * .55) this.seq([{ A: 1 }, 3], [{}, 6]); else if (r < ag * .75) this.seq([{ d: 1, A: 1 }, 3], [{}, 8]); else if (r < ag * .9) this.seq([{ B: 1 }, 3], [{}, 16]); else if (r < ag) this.seq([{ [F]: 1, B: 1 }, 3], [{}, 16]); else if (r < ag + .08 && dist < 104) this.seq([{ A: 1, B: 1 }, 3], [{}, 20]); else if (r < ag + .14) this.gd = 18; else if (r < ag + .22) this.seq([{ [K]: 1 }, 2], [{}, 2], [{ [K]: 1 }, 3], [{}, 14]); else { this.mvdir = -1; this.wait = 8; } }
    return n;
  }
}
G.VNF = Object.assign(G.VNF || {}, { Match, Fighter, CPU, CH, NOIN, WALL, hit });
})(typeof window !== 'undefined' ? window : globalThis);
