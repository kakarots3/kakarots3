/* Vượt Ải: seven fights, one treasure after each win, a cursed rival at the end. Data and pure helpers only (no DOM). */
(function (G) {
'use strict';
const V = G.VNF;
const RELIC = [
  { n: 'Niêu Cơm Thần', d: 'Máu tự hồi dần trong trận', s: 'Niêu cơm Thạch Sanh, ăn mãi không hết', m: { regen: .075 } },
  { n: 'Móng Rùa Vàng', d: 'Chiêu L mạnh thêm 35%', s: 'Móng Thần Kim Quy làm lẫy nỏ', m: { claw: 1.35 } },
  { n: 'Vó Ngựa Sắt', d: 'Di chuyển nhanh hơn 25%, mọi đòn đau thêm 8%', s: 'Ngựa sắt của Thánh Gióng', m: { spd: 1.25, atk: 1.08 } },
  { n: 'Tre Đằng Ngà', d: 'Đòn mạnh đau thêm 25%', s: 'Bụi tre cháy vàng ở làng Gióng', m: { heavy: 1.25 } },
  { n: 'Đàn Thần', d: 'Vào hiệp có sẵn nửa thanh khí, đầy nhanh hơn', s: 'Cây đàn cất tiếng kêu oan', m: { mt: 1.45 } },
  { n: 'Giáp Sắt', d: 'Giảm 14% sát thương phải chịu', s: 'Áo giáp vua rèn cho Gióng', m: { def: .86 } },
  { n: 'Lưỡi Tầm Sét', d: 'Đòn nhẹ đau thêm 35%', s: 'Búa đá của Thần Sét', m: { light: 1.35 } },
  { n: 'Đuôi Cáo Chín', d: 'Né liên tục, né đúng lúc hồi 70 máu, mọi đòn đau thêm 8%', s: 'Đuôi Hồ Tinh hồ Tây', m: { fox: 1, atk: 1.08 } },
  { n: 'Ngọc Thủy Cung', d: 'Đánh trúng hút 10% thành máu', s: 'Báu vật dưới đáy nước', m: { leech: .1 } },
  { n: 'Sách Ước', d: 'Gục một lần thì sống lại với 30% máu', s: 'Quyển sách ước gì được nấy', m: { rev: 1 } },
  { n: 'Trống Đồng', d: 'Phản đòn đau thêm 60%', s: 'Tiếng trống thúc quân', m: { cnt: 1.6 } },
  { n: 'Bánh Chưng', d: 'Máu tối đa thêm 14%', s: 'Bánh Lang Liêu dâng vua cha', m: { hp: 1.14 } }];
const RIVAL = { son: 'thuy', thuy: 'son', giong: 'chan', chan: 'sanh', sanh: 'chan', ho: 'quy', quy: 'ho', set: 'giong' };
const HOME = { son: 'tan', thuy: 'tan', giong: 'lang', sanh: 'lang', quy: 'ho', ho: 'ho', chan: 'hang', set: 'troi' };
const SEQ = { easy: ['easy', 'easy', 'easy', 'easy', 'normal', 'normal', 'normal'], normal: ['easy', 'easy', 'normal', 'normal', 'normal', 'boss', 'boss'], hard: ['normal', 'normal', 'boss', 'boss', 'hard', 'hard', 'hard'] };
const HP = [.8, .85, .9, .95, 1, 1.05, 1.2];
const rng = s => () => (s = (s * 1664525 + 1013904223) >>> 0) / 4294967296;
const shuffle = (a, r) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = r() * (i + 1) | 0; [a[i], a[j]] = [a[j], a[i]]; } return a; };
V.ARC = { RELIC, RIVAL, HOME, SEQ, LAST: 6,
  create(id, lv, seed) { const r = rng(seed); return { v: 1, id, lv, seed, n: 0, inc: 3, items: [], offer: null, time: 0, foes: shuffle(Object.keys(V.CH).filter(k => k !== id && k !== RIVAL[id]), r).concat(RIVAL[id]) }; },
  offer(run) { const r = rng(run.seed + run.n * 7919); r(); return shuffle(RELIC.map((_, i) => i).filter(i => !run.items.includes(i)), r).slice(0, 3); },
  fight(run) { const n = run.n, foe = run.foes[n], me = {}; let atk = 1; for (const i of run.items) { const m = RELIC[i].m; Object.assign(me, m); atk *= m.atk || 1; } me.atk = atk; return { foe, stage: HOME[foe], need: n === 6 ? 2 : 1, cpu: SEQ[run.lv][n], mods: [me, { hp: HP[n], amt: n === 6 ? .05 : 0 }] }; } };
})(typeof window !== 'undefined' ? window : globalThis);
