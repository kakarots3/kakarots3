/* Vietnamese is the source language. English is looked up here and swapped in at three places: DOM text, canvas text, and speech.
   window.EN = { w: {vi: en}, p: [[RegExp, (match, T) => string]] } must be defined first. */
(function () {
'use strict';
const KEY = 'alobase-lang', VI = /[ăâđêôơưà-ỹ]/i, D = window.EN || { w: {}, p: [] }, up = new Map(), memo = new Map();
for (const k in D.w) up.set(k.toUpperCase(), D.w[k]);
const own = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
let lang = 'en';
try { const q = new URLSearchParams(location.search).get('lang'), s = localStorage.getItem(KEY); lang = q === 'vi' || q === 'en' ? q : s === 'vi' || s === 'en' ? s : /^vi/i.test(navigator.language || '') ? 'vi' : 'en'; } catch (e) { }
const look = t => {
  if (own(D.w, t)) return D.w[t];
  if (t === t.toUpperCase() && up.has(t)) return up.get(t).toUpperCase();
  for (const [r, f] of D.p) { const m = r.exec(t); if (m) return f(m, T); }
  return null; };
function T(s) {
  if (lang === 'vi') return s; s = String(s); if (memo.has(s)) return memo.get(s);
  const t = s.trim().replace(/\s+/g, ' '); let r = s; if (t && !/^[\d\s.,:+\-=?%/x★☆]+$/.test(t)) { const e = look(t); if (e !== null) r = s.match(/^\s*/)[0] + e + s.match(/\s*$/)[0]; else if (VI.test(t) && T.miss) T.miss(t); }
  if (memo.size > 3000) memo.clear(); memo.set(s, r); return r; }
const ATT = ['aria-label', 'placeholder', 'title', 'alt'], src = new WeakMap(), out = new WeakMap();
const skip = n => { const p = n.parentElement; return !p || p.tagName === 'SCRIPT' || p.tagName === 'STYLE' || p.closest('[data-raw]'); };
function text(n) { if (skip(n)) return; if (n.data !== out.get(n)) src.set(n, n.data); const v = T(src.get(n)); if (v !== n.data) { out.set(n, v); n.data = v; } else out.set(n, v); }
const aSrc = new WeakMap();
function attrs(e) { let m = aSrc.get(e); for (const a of ATT) { const c = e.getAttribute(a); if (c === null) continue; if (!m) aSrc.set(e, m = {}); if (!m[a] || c !== m[a][1]) m[a] = [c, c]; const v = T(m[a][0]); if (v !== c) { m[a][1] = v; e.setAttribute(a, v); } } }
function walk(n) { if (n.nodeType === 3) return text(n); if (n.nodeType !== 1) return; attrs(n); const w = document.createTreeWalker(n, 5); let c; while ((c = w.nextNode())) c.nodeType === 3 ? text(c) : attrs(c); }
const buttons = () => document.querySelectorAll('[data-lang-toggle]').forEach(b => { b.textContent = lang === 'vi' ? 'English' : 'Tiếng Việt'; b.setAttribute('lang', lang === 'vi' ? 'en' : 'vi'); });
let title0 = null;
function apply() { memo.clear(); document.documentElement.lang = lang; if (title0 === null) title0 = document.title; document.title = T(title0); walk(document.body); buttons(); }
function set(l) { lang = l === 'vi' ? 'vi' : 'en'; try { localStorage.setItem(KEY, lang); } catch (e) { } apply(); window.dispatchEvent(new Event('langchange')); }
for (const f of ['fillText', 'strokeText']) { const o = CanvasRenderingContext2D.prototype[f]; CanvasRenderingContext2D.prototype[f] = function (s, ...a) { return o.call(this, T(s), ...a); }; }
{ const o = CanvasRenderingContext2D.prototype.measureText; CanvasRenderingContext2D.prototype.measureText = function (s) { return o.call(this, T(s)); }; }
new MutationObserver(L => { let b = 0; for (const m of L) { if (m.type === 'characterData') text(m.target); else if (m.type === 'attributes') attrs(m.target); else for (const n of m.addedNodes) { walk(n); if (n.nodeType === 1 && (n.matches('[data-lang-toggle]') || n.querySelector('[data-lang-toggle]'))) b = 1; } } if (b) buttons(); }).observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATT });
document.addEventListener('click', e => { if (e.target.closest && e.target.closest('[data-lang-toggle]')) set(lang === 'vi' ? 'en' : 'vi'); });
window.L10N = { T, set, get lang() { return lang; } }; apply();
})();
