// Inside a Transformer, deep version (~1:49). Dark Tech Keynote, 1080x1920, timed to the voiceover.
import {
  W, H, PAL, font, rgba, rr, bg, grid, vignette, panel, glow, caret, toast, trail,
  scramble, clamp, lerp, seg, ss, eo, eio, back, hash, TAU,
} from './engine.js';

let TL = null, LOGO = null;
export let DUR = 109;
export function setTiming(tm) { TL = tm.lines; DUR = tm.dur; }
export function setLogo(img) { LOGO = img; }
const S = id => TL[id].s, E = id => TL[id].e;
/** time a phrase is spoken inside a line (by character position) */
const at = (id, sub, off = 0) => { const l = TL[id], i = Math.max(0, l.text.indexOf(sub)); return l.s + l.d * i / l.text.length + off; };

const MX = 84, ROW_Y = 600, CH = 78;
const WORDS = ['We', 'sat', 'by', 'the', 'river', 'bank'];
const IDS = ['1135', '3332', '416', '262', '7850', '3331'];
const BANK = 5, RIVER = 4;
const RAW = [0.4, 1.1, 0.7, 0.5, 3.1, 1.6];
const EXP = RAW.map(v => Math.exp(v));                       // 1.5 3.0 2.0 1.6 22.2 5.0
const TOT = EXP.reduce((a, b) => a + b, 0);                  // 35.3
const PCT = [4, 9, 6, 5, 62, 14];                            // EXP/TOT, rounded to sum to 100
const SENT = 'We sat by the river bank';

// section windows
const SEC = () => ({
  hook: [0, S('t1') - 0.3], tok: [S('t1') - 0.45, S('q1') - 0.4], qkv: [S('q1') - 0.4, S('b2') - 0.35],
  sc: [S('b2') - 0.35, S('m1') - 0.4], sm: [S('m1') - 0.4, S('o1') - 0.4], out: [S('o1') - 0.4, S('b5') - 0.35],
  nx: [S('b5') - 0.35, S('c1') - 0.55], cta: [S('c1') - 0.55, DUR],
});

// ── layout ──
let chips = null;
function layout(g) {
  if (chips) return chips;
  g.save(); g.font = font(44, 600);
  const ws = WORDS.map(w => g.measureText(w).width + 44), gap = 14;
  const total = ws.reduce((a, b) => a + b, 0) + gap * (ws.length - 1);
  let x = (W - total) / 2;
  chips = ws.map((w, i) => { const c = { x, w, cx: x + w / 2, word: WORDS[i] }; x += w + gap; return c; });
  g.font = font(52, 500);
  const sw = g.measureText(SENT).width; let tx = (W - sw) / 2;
  WORDS.forEach((w, i) => { chips[i].tx = tx; chips[i].tw = g.measureText(w).width; tx += g.measureText(w + ' ').width; });
  g.restore(); return chips;
}

// ── helpers ──
const env = (t, a, b, fi = 0.25, fo = 0.25) => Math.min(seg(t, a, a + fi), 1 - seg(t, b - fo, b));
function text(g, s, x, y, px, wt = 500, color = PAL.text, align = 'left', fam = 'ui', alpha = 1) {
  if (alpha <= 0) return;
  g.save(); g.globalAlpha *= clamp(alpha); g.font = font(px, wt, fam); g.fillStyle = color; g.textAlign = align; g.textBaseline = 'alphabetic'; g.fillText(s, x, y); g.restore();
}
function glowText(g, s, x, y, px, wt, color, align, fam, alpha) { g.save(); g.shadowColor = rgba(PAL.accent, 0.8); g.shadowBlur = 20; text(g, s, x, y, px, wt, color, align, fam, alpha); g.restore(); }
function header(g, t, a, b, label, title) {
  const k = env(t, a, b, 0.3, 0.25); if (k <= 0) return;
  const dy = (1 - eo(seg(t, a, a + 0.35))) * 16;
  text(g, label, MX, 318 + dy, 24, 500, PAL.dim, 'left', 'mono', k);
  text(g, title, MX, 392 + dy, 60, 600, PAL.text, 'left', 'ui', k);
}
function chip(g, cx, y, w, word, o = {}) {
  const { alpha = 1, hot = 0, dim = 0, px = 44 } = o; if (alpha <= 0) return;
  g.save(); g.globalAlpha *= alpha * (1 - 0.72 * dim);
  panel(g, cx - w / 2, y, w, CH, { r: 18, fill: hot ? '#262B3A' : PAL.surf2, stroke: hot ? 'rgba(255,255,255,.6)' : PAL.line, shadow: 0.8 });
  text(g, word, cx, y + CH * 0.66, px, 600, PAL.text, 'center');
  g.restore();
}
function vecCol(g, cx, y, n, seed, p, o = {}) {
  const { cw = 58, chh = 24, gap = 6, accent = false, alpha = 1 } = o;
  for (let i = 0; i < n; i++) {
    const k = clamp(p * n - i); if (k <= 0) continue;
    const v = hash(seed * 31.7 + i * 7.3) * 2 - 1, yy = y + i * (chh + gap) - (1 - eo(k)) * 18;
    g.save(); g.globalAlpha *= alpha * eo(k);
    g.fillStyle = PAL.surf3; rr(g, cx - cw / 2, yy, cw, chh, 6); g.fill();
    g.fillStyle = accent ? PAL.accent : (v > 0 ? '#C9CEDB' : '#6B7285');
    const bw = Math.abs(v) * (cw / 2 - 4); rr(g, v > 0 ? cx : cx - bw, yy + 5, Math.max(2, bw), chh - 10, 3); g.fill();
    g.restore();
  }
}
function pill(g, s, cx, y, a, o = {}) {
  if (a <= 0) return; const { px = 30, fam = 'mono', color = PAL.text, fill = PAL.surf2, accent = false } = o;
  g.save(); g.font = font(px, 500, fam); const w = g.measureText(s).width + px * 2; g.restore();
  g.save(); g.globalAlpha *= clamp(a);
  if (accent) { g.shadowColor = rgba(PAL.accent, 0.7); g.shadowBlur = 24; g.fillStyle = rgba(PAL.accent, 0.22); rr(g, cx - w / 2, y, w, px * 2.1, px * 1.05); g.fill(); g.shadowColor = 'transparent'; }
  panel(g, cx - w / 2, y, w, px * 2.1, { r: px * 1.05, fill, stroke: accent ? rgba(PAL.accent, 0.8) : PAL.line, shadow: 0.6 });
  g.restore();
  text(g, s, cx, y + px * 1.42, px, 500, color, 'center', fam, a);
}

// ── subtitles: each voice line split into short chunks, timed by characters ──
let SUBS = null;
function subsList() {
  if (SUBS) return SUBS; SUBS = [];
  for (const [id, l] of Object.entries(TL)) {
    const parts = l.text.replace(/A\.I\./g, 'AI').replace(/I\.D\./g, 'ID').replace(/three point one/, '3.1').replace(/one hundred percent/, '100%').replace(/sixty-two percent/, '62%')
      .split(/(?<=[.?!:])\s+|(?<=,)\s+(?=\S{4,})/).filter(Boolean);
    // merge very short parts with neighbours
    const ch = []; for (const p of parts) { if (ch.length && (ch[ch.length - 1].length < 18 || p.length < 10) && (ch[ch.length - 1] + ' ' + p).length < 58) ch[ch.length - 1] += ' ' + p; else ch.push(p); }
    const n = ch.reduce((a, b) => a + b.length, 0); let t = l.s;
    ch.forEach(c => { const d = l.d * c.length / n; SUBS.push([t, t + d, c]); t += d; });
  }
  return SUBS;
}
function subtitle(g, t) {
  for (const [a, b, s] of subsList()) {
    if (t < a - 0.05 || t > b + 0.08) continue;
    const k = env(t, a - 0.05, b + 0.08, 0.08, 0.08);
    g.save(); g.font = font(38, 500); const fits = g.measureText(s).width < W - 2 * MX - 110; g.restore();
    if (fits) { toast(g, s, k, { y: 1508, px: 38 }); continue; }
    const w = s.split(' '); let best = 1, bd = 1e9;
    for (let i = 1; i < w.length; i++) { const d = Math.abs(w.slice(0, i).join(' ').length - w.slice(i).join(' ').length); if (d < bd) { bd = d; best = i; } }
    toast(g, w.slice(0, best).join(' '), k, { y: 1420, px: 38 }); toast(g, w.slice(best).join(' '), k, { y: 1508, px: 38 });
  }
}
function progress(g, t, step, a) {
  if (a <= 0) return;
  for (let i = 0; i < 5; i++) {
    const x = 776 + i * 45, on = i < step, cur = i === step - 1;
    g.save(); g.globalAlpha = a; g.fillStyle = on ? PAL.accent : PAL.surf3;
    if (cur) { g.shadowColor = rgba(PAL.accent, 0.9); g.shadowBlur = 14; }
    rr(g, x, 300, 40, 6, 3); g.fill(); g.restore();
  }
}
function logo(g, x, y, s, a) {
  if (!LOGO || a <= 0) return;
  g.save(); g.globalAlpha = a; g.shadowColor = rgba(PAL.accent, 0.5); g.shadowBlur = 24;
  g.beginPath(); g.arc(x + s / 2, y + s / 2, s / 2, 0, TAU); g.fillStyle = '#000'; g.fill(); g.shadowColor = 'transparent';
  g.clip(); g.drawImage(LOGO, x, y, s, s); g.restore();
  g.save(); g.globalAlpha = a; g.strokeStyle = rgba(PAL.accent, 0.9); g.lineWidth = 3; g.beginPath(); g.arc(x + s / 2, y + s / 2, s / 2 - 1, 0, TAU); g.stroke(); g.restore();
}

// ── events for sound ──
export function buildEvents() {
  const ev = [], P = (t, type, o = {}) => ev.push({ t, type, ...o });
  for (let i = 0; i < SENT.length; i++) if (SENT[i] !== ' ') P(0.3 + i * 0.05, 'key');
  WORDS.forEach((_, i) => P(at('h0', 'It only') + i * 0.08, 'score', { i }));
  for (let i = 0; i < 5; i++) P(at('h1', 'Five') + i * 0.3, 'cell', { i });
  P(at('h1', 'Stay'), 'land', { i: 4 });
  const s = SEC();
  for (const k of ['tok', 'qkv', 'sc', 'sm', 'out', 'nx']) P(s[k][0] + 0.05, 'whoosh');
  WORDS.forEach((_, i) => P(at('t1', 'Your text') + 0.4 + i * 0.07, 'snap', { i }));
  P(at('t1', 'like token'), 'row', { i: 0 });
  WORDS.forEach((_, i) => P(at('t3', 'becomes') + i * 0.14, 'cell', { i }));
  P(at('b1', 'river bank'), 'row', { i: 1 }); P(at('b1', 'money bank'), 'row', { i: 2 });
  P(at('q1', 'a query'), 'row', { i: 0 }); P(at('q1', 'a key'), 'row', { i: 1 }); P(at('q1', 'a value'), 'row', { i: 2 });
  WORDS.forEach((_, i) => P(at('s1', 'compared') + i * 0.18, 'flow', { i, w: 20 }));
  WORDS.forEach((_, i) => P(at('s1', 'Higher') + i * 0.15 + 0.25, 'score', { i }));
  WORDS.forEach((_, i) => P(at('m1', 'raises') + i * 0.12 + 0.25, 'score', { i }));
  P(at('m1', 'divides'), 'soft');
  P(at('m1', 'adds up'), 'land', { i: 4 });
  P(S('m3'), 'pred');
  WORDS.forEach((_, i) => P(at('o1', 'weighted') + i * 0.12, 'flow', { i, w: PCT[i] }));
  P(at('o1', 'So now'), 'land', { i: 9 });
  for (let i = 0; i < 6; i++) P(at('n1', 'After many') + i * 0.16, 'slab', { i });
  P(at('n1', 'scored'), 'soft');
  P(at('n3', 'probabilities'), 'row', { i: 3 });
  P(at('n3', 'picks one'), 'pred');
  P(s.cta[0] - 0.05, 'crt'); P(s.cta[0] + 0.35, 'cta');
  return ev.sort((a, b) => a.t - b.t);
}
export function sections() { const s = SEC(); return Object.fromEntries(Object.entries(s).map(([k, v]) => [k, v])); }

// ── the film ──
export function renderFilm(g, t) {
  layout(g); g.setTransform(1, 0, 0, 1, 0, 0);
  bg(g, { cy: H * 0.3 }); grid(g);
  const s = SEC();
  if (t < s.cta[0]) {
    hook(g, t, s); row(g, t, s); tok(g, t, s); qkv(g, t, s); sc(g, t, s); sm(g, t, s); out(g, t, s); nx(g, t, s);
    const step = t < s.tok[0] ? 0 : t < s.qkv[0] ? 1 : t < s.sc[0] ? 2 : t < s.sm[0] ? 3 : t < s.nx[0] ? 4 : 5;
    progress(g, t, step, step ? 1 - seg(t, s.cta[0] - 0.4, s.cta[0]) : 0);
    subtitle(g, t);
    vignette(g, 0.5); crtOff(g, t, s.cta[0]);
    logo(g, 868, 140, 128, 1);
  } else { cta(g, t, s.cta[0]); vignette(g, 0.5); }
}

// HOOK: words turn into numbers, then the roadmap
function hook(g, t, s) {
  const [a, b] = s.hook; if (t > b + 0.4) return;
  header(g, t, 0.5, S('h1') - 0.1, 'TRANSFORMERS · EXPLAINED', 'Your AI never reads words.');
  header(g, t, S('h1'), b, 'TRANSFORMERS · EXPLAINED', 'How does it guess next?');
  const C = chips, num = at('h0', 'It only'), wy = 700;
  const winA = 1 - seg(t, S('h1') + 0.1, S('h1') + 0.5);
  if (winA > 0) {
    g.save(); g.globalAlpha = winA * seg(t, 0.15, 0.4);
    panel(g, MX, wy, W - 2 * MX, 230, { r: 22, fill: PAL.surf });
    text(g, 'PROMPT', MX + 48, wy + 56, 22, 500, PAL.mute, 'left', 'mono');
    g.restore();
    const n = Math.floor(clamp((t - 0.3) / 0.05, 0, SENT.length));
    if (t < num) {
      text(g, SENT.slice(0, n), C[0].tx, wy + 150, 52, 500, PAL.text, 'left', 'ui', winA);
      g.save(); g.font = font(52, 500); const cw = g.measureText(SENT.slice(0, n)).width; g.restore();
      caret(g, C[0].tx + cw + 10, wy + 133, 60, { on: Math.floor(t * 2.4) % 2 ? 0.2 : 1, alpha: winA });
    } else {
      C.forEach((c, i) => {
        const lk = num + i * 0.08 + 0.35;
        g.save(); g.globalAlpha = winA;
        scramble(g, IDS[i], W / 2 + (i - 2.5) * 142, wy + 150, t, [...IDS[i]].map((_, k) => lk + k * 0.05), { px: 44, fam: 'mono', wt: 500, align: 'center', color: PAL.accent, start: num + i * 0.08 });
        g.restore();
      });
      text(g, 'what the model actually sees', W / 2, wy + 205, 24, 500, PAL.mute, 'center', 'mono', winA * seg(t, num + 0.8, num + 1.1));
    }
  }
  // roadmap
  const rm = seg(t, at('h1', 'Five') - 0.2, at('h1', 'Five') + 0.1) * (1 - seg(t, b - 0.3, b));
  if (rm > 0) {
    const items = ['Tokenization', 'Query · Key · Value', 'Attention scores', 'Softmax', 'Next token'];
    items.forEach((it, i) => {
      const p = seg(t, at('h1', 'Five') + i * 0.3, at('h1', 'Five') + i * 0.3 + 0.3); if (p <= 0) return;
      const y = 560 + i * 132, dx = (1 - back(p, 1.3)) * 50, star = i === 3 && t > at('h1', 'Stay');
      g.save(); g.globalAlpha = rm * clamp(p * 3);
      panel(g, MX + dx, y, W - 2 * MX, 104, { r: 20, fill: star ? '#211E38' : PAL.surf, stroke: star ? rgba(PAL.accent, 0.8) : PAL.line });
      g.restore();
      text(g, '0' + (i + 1), MX + 40 + dx, y + 66, 34, 500, star ? PAL.accent : PAL.mute, 'left', 'mono', rm * p);
      text(g, it, MX + 130 + dx, y + 66, 44, 600, PAL.text, 'left', 'ui', rm * p);
      if (star) glowText(g, '★ clever bit', W - MX - 36, y + 64, 28, 600, PAL.accent, 'right', 'mono', rm * seg(t, at('h1', 'Stay'), at('h1', 'Stay') + 0.3));
    });
  }
}

// the token row, alive from tokenization to output
function row(g, t, s) {
  const a0 = at('t1', 'Your text') + 0.3, z = s.nx[0] + 0.4; if (t < a0 || t > z) return;
  const C = chips;
  C.forEach((c, i) => {
    const p = seg(t, a0 + i * 0.07, a0 + 0.4 + i * 0.07), q = back(p, 1.3);
    const x = lerp(c.tx + c.tw / 2, c.cx, q), y = lerp(ROW_Y + 50 - 52, ROW_Y, q);
    const dim = i !== BANK ? (env(t, s.qkv[0], s.qkv[1], 0.3, 0.3) + env(t, S('b1'), S('b1') + 4.8, 0.3, 0.3) * 0.6) : 0;
    const hot = i === BANK && t > S('b1') ? 1 : 0;
    chip(g, x, y, c.w, c.word, { alpha: clamp(p * 4) * (1 - seg(t, s.nx[0], z)), dim: clamp(dim), hot });
  });
  // pre-split: the sentence as plain text
  if (t < a0 + 0.1) text(g, SENT, C[0].tx, ROW_Y + 50, 52, 500, PAL.text, 'left', 'ui', seg(t, S('t1') - 0.2, S('t1') + 0.2));
}
function tok(g, t, s) {
  const [a, b] = s.tok; if (t < a - 0.2 || t > b + 0.3) return;
  header(g, t, a, b, 'STEP 01 / 05', 'Tokenization');
  const C = chips;
  // example: tokenization → token | ization
  const ex = seg(t, at('t1', 'Whole') - 0.1, at('t1', 'Whole') + 0.2) * (1 - seg(t, S('t3') - 0.1, S('t3') + 0.2));
  if (ex > 0) {
    const sp = eo(seg(t, at('t1', 'like token'), at('t1', 'like token') + 0.35));
    text(g, 'example', W / 2, 800, 24, 500, PAL.mute, 'center', 'mono', ex);
    g.save(); g.font = font(44, 600); const w1 = g.measureText('token').width + 44, w2 = g.measureText('ization').width + 44; g.restore();
    const gap = lerp(-14, 22, sp), tot = w1 + w2 + gap, x0 = W / 2 - tot / 2;
    if (sp <= 0) { g.save(); g.globalAlpha = ex; panel(g, W / 2 - (w1 + w2 - 14) / 2, 830, w1 + w2 - 14, CH, { r: 18, fill: PAL.surf2 }); g.restore(); text(g, 'tokenization', W / 2, 830 + CH * 0.66, 44, 600, PAL.text, 'center', 'ui', ex); }
    else { chip(g, x0 + w1 / 2, 830, w1, 'token', { alpha: ex }); chip(g, x0 + w1 + gap + w2 / 2, 830, w2, 'ization', { alpha: ex }); text(g, '2 tokens', W / 2, 960, 26, 500, PAL.accent, 'center', 'mono', ex * sp); }
  }
  // IDs and vectors
  const fade = 1 - seg(t, S('b1') - 0.1, S('b1') + 0.3);
  if (t > S('t3') && fade > 0) {
    C.forEach((c, i) => {
      const lk = S('t3') + 0.3 + i * 0.1;
      if (t > S('t3') + 0.1) { g.save(); g.globalAlpha = fade; scramble(g, IDS[i], c.cx, ROW_Y + CH + 52, t, [...IDS[i]].map((_, k) => lk + k * 0.05), { px: 28, fam: 'mono', wt: 500, align: 'center', color: PAL.dim, start: S('t3') + 0.05 }); g.restore(); }
      vecCol(g, c.cx, ROW_Y + CH + 84, 6, i + 1, seg(t, at('t3', 'becomes') + i * 0.14, at('t3', 'becomes') + 0.5 + i * 0.14), { alpha: fade });
    });
    text(g, 'ID', MX - 20, ROW_Y + CH + 52, 22, 500, PAL.mute, 'left', 'mono', 0);
    text(g, 'token IDs  →  vectors (embeddings)', W / 2, ROW_Y + CH + 84 + 6 * 30 + 50, 26, 500, PAL.mute, 'center', 'mono', fade * seg(t, at('t3', 'list'), at('t3', 'list') + 0.3));
    pill(g, '+ position', W / 2, ROW_Y + CH + 84 + 6 * 30 + 80, fade * seg(t, at('t3', 'plus its'), at('t3', 'plus its') + 0.3), { accent: true, px: 28 });
  }
  // bridge: which bank?
  const bq = env(t, S('b1') + 0.2, b + 0.1, 0.3, 0.3);
  if (bq > 0) {
    const c = C[BANK];
    glowText(g, '?', c.cx, ROW_Y - 30 + Math.sin(t * 5) * 4, 64, 700, PAL.accent, 'center', 'ui', bq);
    const o1 = seg(t, at('b1', 'river bank') - 0.1, at('b1', 'river bank') + 0.2), o2 = seg(t, at('b1', 'money bank') - 0.1, at('b1', 'money bank') + 0.2);
    const wob = t > at('b1', 'The numbers') ? Math.sin(t * 9) * 6 : 0;
    [[o1, '\u{1F30A}  river bank?', -1], [o2, '\u{1F3E6}  money bank?', 1]].forEach(([p, s2, side]) => {
      if (p <= 0) return; const cx = W / 2 + side * 215 + wob * side, y = 880 + (1 - back(p, 1.4)) * 40;
      g.save(); g.globalAlpha = bq * clamp(p * 3); panel(g, cx - 190, y, 380, 110, { r: 22, fill: PAL.surf2 }); g.restore();
      text(g, s2, cx, y + 70, 40, 600, PAL.text, 'center', 'ui', bq * p);
    });
    text(g, 'same numbers, two meanings', W / 2, 1080, 28, 500, PAL.mute, 'center', 'mono', bq * seg(t, at('b1', 'The numbers'), at('b1', 'The numbers') + 0.3));
  }
}

// STEP 2: weights + bias → Q, K, V
function qkv(g, t, s) {
  const [a, b] = s.qkv; if (t < a - 0.1 || t > b + 0.3) return;
  header(g, t, a, b, 'STEP 02 / 05 · WEIGHT CALCULATION', 'Query · Key · Value');
  const c = chips[BANK], k = ss(seg(t, a + 0.2, a + 0.6)) * (1 - ss(seg(t, b - 0.3, b + 0.1))); if (k <= 0) return;
  g.save(); g.globalAlpha = k; g.strokeStyle = 'rgba(255,255,255,.25)'; g.lineWidth = 2; g.setLineDash([4, 6]);
  g.beginPath(); g.moveTo(c.cx, ROW_Y + CH + 8); g.lineTo(c.cx, 760); g.stroke(); g.setLineDash([]); g.restore();
  const cx0 = MX, cy0 = 760, cw = W - 2 * MX, ch = lerp(40, 560, k);
  g.save(); g.globalAlpha = k; panel(g, cx0, cy0, cw, ch, { r: 24, fill: PAL.surf }); g.beginPath(); rr(g, cx0, cy0, cw, ch, 24); g.clip();
  const fp = seg(t, at('q1', 'Learned') - 0.1, at('q1', 'Learned') + 0.25);
  text(g, "x (bank's vector)  ×  W  +  b", cx0 + 40, cy0 + 66, 30, 500, PAL.dim, 'left', 'mono', fp);
  const rows = [['\u{1F50D}', 'Query', 'what am I looking for?', 'a query', 'q3', 'q'], ['\u{1F3F7}️', 'Key', "here's what I contain", 'a key', 'q4', 'k'], ['\u{1F4E6}', 'Value', 'what it passes on', 'a value', 'q5', 'v']];
  rows.forEach(([ic, name, desc, cue, lid, sub], i) => {
    const p = seg(t, at('q1', cue) - 0.1, at('q1', cue) + 0.25); if (p <= 0) return;
    const y = cy0 + 170 + i * 128, dx = (1 - back(p, 1.3)) * 60, cur = t > S(lid) - 0.1 && t < E(lid) + 0.2;
    const col = name === 'Query' ? PAL.accent : PAL.text;
    text(g, ic, cx0 + 40 + dx, y, 44, 500, PAL.text, 'left', 'ui', p);
    if (name === 'Query') glowText(g, name, cx0 + 110 + dx, y, 48, 700, col, 'left', 'ui', p); else text(g, name, cx0 + 110 + dx, y, 48, 700, col, 'left', 'ui', p);
    text(g, `x·W${sub} + b${sub}`, cx0 + cw - 40 + dx, y, 30, 500, PAL.mute, 'right', 'mono', p);
    const dp = seg(t, S(lid), S(lid) + 0.3);
    text(g, '“' + desc + '”', cx0 + 110 + dx, y + 46, 32, 500, cur ? PAL.text : PAL.dim, 'left', 'ui', dp);
  });
  const lp = seg(t, S('q3') - 0.3, S('q3'));
  if (lp > 0) { g.fillStyle = PAL.line; g.fillRect(cx0 + 40, cy0 + 500, cw - 80, 1); text(g, 'W = learned weights  ·  b = learned bias', cx0 + 40, cy0 + 538, 24, 500, PAL.dim, 'left', 'mono', lp); }
  g.restore();
}

// arcs from bank to every word, above the row
function arcs(g, t, p0, wgt, a) {
  const C = chips, b = C[BANK];
  C.forEach((c, i) => {
    if (i === BANK) return;
    const p = seg(t, p0 + i * 0.18, p0 + 0.4 + i * 0.18); if (p <= 0) return;
    const w = wgt(i), isR = i === RIVER && w > 0.5;
    const x0 = b.cx, x1 = c.cx, y0 = ROW_Y - 10, depth = 40 + Math.abs(x1 - x0) * 0.14;
    g.save(); g.globalAlpha = a;
    g.strokeStyle = isR ? PAL.accent : `rgba(220,225,240,${0.25 + 0.5 * w})`; g.lineWidth = 2 + 12 * w;
    if (isR) { g.shadowColor = rgba(PAL.accent, 0.8); g.shadowBlur = 20; }
    const N = 40, m = Math.floor(N * eo(p)); g.beginPath();
    for (let k = 0; k <= m; k++) { const u = k / N, x = lerp(x0, x1, u), y = y0 - Math.sin(u * Math.PI) * depth; k ? g.lineTo(x, y) : g.moveTo(x, y); }
    g.stroke(); g.restore();
  });
}
const RAWY = 830, EXPY = 960, PCTY = 1150;
function rawRow(g, t, t0, a) {
  chips.forEach((c, i) => {
    const lk = t0 + i * 0.15 + 0.3; if (t < t0 + i * 0.15 || a <= 0) return;
    g.save(); g.globalAlpha = a;
    scramble(g, RAW[i].toFixed(1), c.cx, RAWY, t, [lk, lk + 0.05, lk + 0.1], { px: 40, fam: 'mono', wt: 500, align: 'center', color: i === RIVER ? '#FFFFFF' : PAL.text, start: t0 + i * 0.15 });
    g.restore();
  });
}
// STEP 3: attention scores
function sc(g, t, s) {
  const [a, b] = s.sc; if (t < a - 0.1 || t > s.sm[1]) return;
  header(g, t, a, b, 'STEP 03 / 05', 'Attention scores');
  const c = chips[BANK];
  // bridge: bank searches
  const bs = env(t, S('b2'), S('s1') + 0.6, 0.3, 0.4);
  if (bs > 0) {
    glowText(g, '?', c.cx, ROW_Y - 30 + Math.sin(t * 5) * 4, 64, 700, PAL.accent, 'center', 'ui', bs);
    const u = (t - S('b2')) * 0.9 % 1, x = lerp(c.cx, chips[0].x - 20, eio(u));
    g.save(); g.globalAlpha = bs * 0.8; const gr = g.createLinearGradient(x - 60, 0, x + 60, 0);
    gr.addColorStop(0, rgba(PAL.accent, 0)); gr.addColorStop(0.5, rgba(PAL.accent, 0.35)); gr.addColorStop(1, rgba(PAL.accent, 0));
    g.fillStyle = gr; g.fillRect(x - 60, ROW_Y - 10, 120, CH + 20); g.restore();
  }
  // Q/K tags under the row
  const tg = seg(t, S('s1'), S('s1') + 0.3) * (1 - seg(t, s.sm[1] - 0.4, s.sm[1]));
  chips.forEach((cc, i) => {
    if (i === BANK) { text(g, 'Q', cc.cx - 16, ROW_Y + CH + 46, 26, 600, PAL.accent, 'center', 'mono', tg); text(g, 'K', cc.cx + 16, ROW_Y + CH + 46, 26, 500, PAL.dim, 'center', 'mono', tg); }
    else text(g, 'K', cc.cx, ROW_Y + CH + 46, 26, 500, PAL.dim, 'center', 'mono', tg);
  });
  // arcs (thickness becomes the softmax weight later)
  const soft = seg(t, at('m1', 'adds up'), at('m1', 'adds up') + 0.6);
  const ar = seg(t, at('s1', 'compared'), at('s1', 'compared') + 0.2) * (1 - seg(t, s.sm[1] - 0.4, s.sm[1]));
  arcs(g, t, at('s1', 'compared'), i => lerp(0.3, PCT[i] / 62, soft), ar);
  // raw scores
  const rw = 1 - seg(t, s.sm[1] - 0.4, s.sm[1]);
  if (t > at('s1', 'Higher') - 0.3) {
    text(g, 'Q · K score', W / 2, RAWY - 58, 24, 500, PAL.mute, 'center', 'mono', seg(t, at('s1', 'Higher') - 0.3, at('s1', 'Higher')) * rw);
    rawRow(g, t, at('s1', 'Higher') - 0.2, rw);
  }
  // bridge: raw scores mean nothing yet
  const q = env(t, S('b3') + 0.3, b + 0.2, 0.3, 0.3);
  pill(g, '3.1 out of what?', W / 2, RAWY + 50, q, { px: 32 });
}

// STEP 4: softmax
function sm(g, t, s) {
  const [a, b] = s.sm; if (t < a - 0.1 || t > b + 0.3) return;
  header(g, t, a, b, 'STEP 04 / 05 · THE CLEVER BIT', 'Softmax');
  const fo = 1 - seg(t, b - 0.4, b);
  // e^score
  const e0 = at('m1', 'raises e');
  if (t > e0 - 0.2) {
    text(g, 'e ^ score', W / 2, EXPY - 58, 24, 500, PAL.mute, 'center', 'mono', seg(t, e0 - 0.2, e0) * fo);
    chips.forEach((c, i) => {
      const lk = e0 + i * 0.12 + 0.35; if (t < e0 + i * 0.12) return;
      g.save(); g.globalAlpha = fo;
      scramble(g, EXP[i].toFixed(1), c.cx, EXPY, t, [lk, lk + 0.05, lk + 0.1, lk + 0.15], { px: 40, fam: 'mono', wt: 600, align: 'center', color: i === RIVER ? '#FFFFFF' : PAL.dim, start: e0 + i * 0.12 });
      g.restore();
    });
    const big = seg(t, at('m1', 'big ones'), at('m1', 'big ones') + 0.3) * fo;
    if (big > 0) { g.save(); g.globalAlpha = big; g.strokeStyle = rgba(PAL.accent, 0.9); g.lineWidth = 3; g.shadowColor = rgba(PAL.accent, .8); g.shadowBlur = 16; rr(g, chips[RIVER].cx - 66, EXPY - 50, 132, 68, 14); g.stroke(); g.restore(); }
  }
  pill(g, `÷ total (${TOT.toFixed(1)})`, W / 2, EXPY + 36, seg(t, at('m1', 'divides'), at('m1', 'divides') + 0.3) * fo, { px: 30 });
  // percentages + bars
  const p0 = at('m1', 'adds up');
  if (t > p0 - 0.2) {
    const k = seg(t, p0 - 0.2, p0 + 0.2) * fo;
    text(g, 'attention weights', MX, PCTY - 58, 24, 500, PAL.mute, 'left', 'mono', k);
    glowText(g, 'Σ = 100%', W - MX, PCTY - 58, 26, 600, PAL.accent, 'right', 'mono', k);
    chips.forEach((c, i) => {
      const isR = i === RIVER, hl = isR ? 1 + 0.15 * env(t, S('m3'), E('m3'), 0.2, 0.4) : 1;
      text(g, PCT[i] + '%', c.cx, PCTY, 40 * hl, 600, isR ? PAL.accent : PAL.text, 'center', 'mono', k);
      const bh = 150 * PCT[i] / 62 * eo(seg(t, p0, p0 + 0.6));
      g.save(); g.globalAlpha = k; g.fillStyle = isR ? PAL.accent : '#3A4052'; if (isR) { g.shadowColor = rgba(PAL.accent, .8); g.shadowBlur = 24; }
      rr(g, c.cx - 22, PCTY + 180 - bh, 44, bh, 8); g.fill(); g.restore();
    });
  }
  // m3 / b4: river glows; others dim slightly
  if (t > S('m3')) glow(g, chips[RIVER].cx, ROW_Y + CH / 2, 140, PAL.accent, 0.25 * env(t, S('m3'), b, 0.3, 0.4));
}

// ATTENTION OUTPUT
function out(g, t, s) {
  const [a, b] = s.out; if (t < a - 0.1 || t > b + 0.3) return;
  header(g, t, a, b, 'ATTENTION OUTPUT', "A new 'bank'");
  const C = chips, fo = 1 - ss(seg(t, b - 0.4, b)), vy = ROW_Y + CH + 50;
  arcs(g, t, a - 10, i => PCT[i] / 62, fo * (1 - seg(t, at('o1', 'weighted'), at('o1', 'weighted') + 0.5)));
  C.forEach((c, i) => {
    text(g, 'V ' + PCT[i] + '%', c.cx, vy + 2, 24, 500, i === RIVER ? PAL.accent : PAL.dim, 'center', 'mono', seg(t, a + 0.3, a + 0.6) * fo);
    vecCol(g, c.cx, vy + 24, 4, i + 11, seg(t, a + 0.4 + i * 0.06, a + 0.8 + i * 0.06), { cw: 50, chh: 22, alpha: fo });
  });
  const rx = W / 2, ry = 1060, f0 = at('o1', 'weighted');
  C.forEach((c, i) => {
    const p = seg(t, f0 + i * 0.12, f0 + 0.7 + i * 0.12); if (p <= 0 || p >= 1) return;
    const pts = [], x0 = c.cx, y0 = vy + 140;
    for (let k = 0; k <= 14; k++) { const u = eio(p) * k / 14; pts.push([lerp(x0, rx, u) + Math.sin(u * Math.PI) * (x0 < rx ? -40 : 40), lerp(y0, ry, u)]); }
    trail(g, pts, { color: i === RIVER ? PAL.accent : '#C9CEDB', width: 3 + 22 * PCT[i] / 62, alpha: fo });
  });
  const rp = seg(t, f0 + 0.8, f0 + 1.4);
  if (rp > 0) {
    g.save(); g.globalAlpha = fo; glow(g, rx, ry + 60, 200, PAL.accent, 0.18 * rp); g.restore();
    text(g, "new 'bank'", rx, ry - 14, 28, 600, PAL.accent, 'center', 'mono', rp * fo);
    vecCol(g, rx, ry + 10, 4, 15, rp, { cw: 120, chh: 30, accent: true, alpha: fo });
  }
  const mp = seg(t, at('o1', 'So now'), at('o1', 'So now') + 0.3) * fo;
  if (mp > 0) {
    text(g, '\u{1F30A} riverside ✓', W / 2 + 30, 1300, 40, 600, PAL.text, 'left', 'ui', mp);
    g.save(); g.globalAlpha = mp * 0.6; text(g, 'money', W / 2 - 60, 1300, 40, 500, PAL.mute, 'right');
    g.font = font(40, 500); const mw = g.measureText('money').width;
    g.strokeStyle = PAL.red; g.lineWidth = 3; g.beginPath(); g.moveTo(W / 2 - 66 - mw, 1286); g.lineTo(W / 2 - 54, 1286); g.stroke(); g.restore();
  }
}

// STEP 5: next token
function nx(g, t, s) {
  const [a, b] = s.nx; if (t < a - 0.1 || t > b + 0.3) return;
  header(g, t, a, S('n1') - 0.1, 'STEP 05 / 05', 'The payoff');
  header(g, t, S('n1'), at('n3', "That's how") - 0.05, 'STEP 05 / 05', 'Next token');
  header(g, t, at('n3', "That's how"), b, 'STEP 05 / 05', "That's how chatbots write");
  const sy = 640, sa = seg(t, a + 0.3, a + 0.7);
  g.save(); g.font = font(48, 500); const sw = g.measureText(SENT + ' ').width, pw = g.measureText('watching ').width, tw2 = g.measureText('the').width; g.restore();
  const sx = (W - sw - pw - tw2) / 2;
  text(g, SENT, sx, sy, 48, 500, PAL.text, 'left', 'ui', sa);
  const pick = at('n3', 'picks one'), rep = at('n3', 'and repeats');
  if (t < pick + 0.5) { g.save(); g.globalAlpha = sa * (Math.floor(t * 2.4) % 2 ? 0.35 : 1); g.fillStyle = PAL.dim; g.fillRect(sx + sw, sy + 8, 150, 4); g.restore(); text(g, '?', sx + sw + 75, sy - 4, 44, 600, PAL.accent, 'center', 'ui', sa * (1 - seg(t, pick, pick + 0.3))); }
  // layers
  const L0 = at('n1', 'After many'), col = ss(seg(t, at('n1', 'scored') - 0.35, at('n1', 'scored') - 0.05));
  for (let i = 0; i < 6; i++) {
    const p = seg(t, L0 + i * 0.16, L0 + 0.3 + i * 0.16); if (p <= 0) continue;
    const y = 760 + i * 46 - (1 - back(p, 1.3)) * 40, w = (W - 2 * MX) * (0.8 + i * 0.04), x = W / 2 - w / 2;
    const al = clamp(p * 3) * (1 - col) * (0.5 + i * 0.1); if (al <= 0) continue;
    panel(g, x, y, w, 120, { r: 18, fill: i === 5 ? PAL.surf2 : PAL.surf, alpha: al });
    if (i === 5) text(g, 'attention + feed-forward', W / 2, y + 72, 30, 500, PAL.dim, 'center', 'mono', al);
  }
  text(g, '× many layers', W / 2, 1150, 34, 600, PAL.text, 'center', 'mono', seg(t, L0 + 0.9, L0 + 1.2) * (1 - col));
  // the vocabulary card
  const vc = seg(t, at('n1', 'scored') - 0.2, at('n1', 'scored') + 0.2);
  if (vc > 0) {
    const cx = MX, cy = 740, cw = W - 2 * MX, sm2 = seg(t, at('n3', 'probabilities') - 0.1, at('n3', 'probabilities') + 0.4);
    g.save(); g.globalAlpha = eo(vc); panel(g, cx, cy, cw, 520, { r: 24, fill: PAL.surf }); g.restore();
    text(g, sm2 < 0.5 ? 'SCORE FOR EVERY TOKEN (logits)' : 'SOFTMAX → PROBABILITIES', cx + 40, cy + 62, 24, 500, PAL.dim, 'left', 'mono', vc);
    const opts = [['watching', 3.7, 41], ['and', 3.3, 27], ['.', 2.5, 12], ['with', 2.1, 8]];
    opts.forEach(([w, lg, pr], i) => {
      const y = cy + 140 + i * 78, top = i === 0, flown = top ? seg(t, pick, pick + 0.4) : 0;
      const ip = seg(t, at('n1', 'scored') + i * 0.12, at('n1', 'scored') + 0.3 + i * 0.12);
      text(g, w, cx + 40, y + 12, 40, 600, top && sm2 > 0.5 ? PAL.accent : PAL.text, 'left', 'ui', vc * ip * (1 - flown));
      const bp = eo(seg(t, at('n3', 'probabilities') + i * 0.08, at('n3', 'probabilities') + 0.5 + i * 0.08));
      g.save(); g.globalAlpha = vc * ip; g.fillStyle = PAL.surf3; rr(g, cx + 260, y - 18, 460, 30, 15); g.fill();
      g.fillStyle = top ? PAL.accent : '#4A5164'; if (top) { g.shadowColor = rgba(PAL.accent, .8); g.shadowBlur = 16; }
      const wbar = lerp(460 * lg / 3.7 * 0.9, 460 * pr / 41, bp); rr(g, cx + 260, y - 18, wbar, 30, 15); g.fill(); g.restore();
      text(g, sm2 < 0.5 ? lg.toFixed(1) : pr + '%', cx + cw - 40, y + 12, 34, 500, top && sm2 > 0.5 ? PAL.accent : PAL.dim, 'right', 'mono', vc * ip);
    });
    text(g, '… 50,000+ more tokens', cx + 40, cy + 470, 26, 500, PAL.mute, 'left', 'mono', vc * seg(t, at('n1', 'vocabulary'), at('n1', 'vocabulary') + 0.3));
  }
  // pick → fly into the sentence; repeat → ghost next token
  const fp = seg(t, pick, pick + 0.45);
  if (fp > 0) {
    const fx = lerp(MX + 40, sx + sw, back(fp, 1.3)), fy = lerp(740 + 152, sy, back(fp, 1.3));
    glowText(g, 'watching', fx, fy, lerp(40, 48, fp), 600, PAL.accent, 'left', 'ui', 1);
    const rp = seg(t, rep, rep + 0.4);
    text(g, 'the', sx + sw + pw, sy, 48, 500, PAL.dim, 'left', 'ui', rp * 0.8);
    if (fp >= 1) caret(g, sx + sw + pw + (rp > 0 ? tw2 + 14 : -4), sy - 17, 58, { on: Math.floor(t * 2.4) % 2 ? 0.2 : 1 });
  }
}

function crtOff(g, t, t0) {
  const p = seg(t, t0 - 0.12, t0); if (p <= 0) return;
  g.save(); g.fillStyle = `rgba(6,7,10,${ss(p)})`; g.fillRect(0, 0, W, H); g.restore();
  const k = 1 - p; g.save(); g.fillStyle = rgba(PAL.accent, 0.9); g.shadowColor = PAL.accent; g.shadowBlur = 30;
  rr(g, W / 2 - 400 * k - 6, H / 2 - 3, 800 * k + 12, 6, 3); g.fill(); g.restore();
}

function cta(g, t, t0) {
  const e = eo(seg(t, t0 + 0.05, t0 + 0.45));
  g.save(); g.beginPath(); const hh = lerp(8, H, e); g.rect(0, H / 2 - hh / 2, W, hh); g.clip();
  glow(g, W / 2, 900, 620, PAL.accent, 0.16);
  logo(g, W / 2 - 140, 420 + (1 - e) * 30, 280, seg(t, t0 + 0.2, t0 + 0.6));
  const a1 = seg(t, t0 + 0.35, t0 + 0.7), a2 = seg(t, t0 + 0.55, t0 + 0.9), a3 = seg(t, t0 + 0.8, t0 + 1.15), a4 = seg(t, t0 + 1.0, t0 + 1.35);
  text(g, 'Come learn AI', W / 2, 860 + (1 - eo(a1)) * 20, 100, 700, PAL.text, 'center', 'ui', a1);
  text(g, '& the cool stuff happening', W / 2, 950 + (1 - eo(a2)) * 20, 52, 600, '#D6D9E2', 'center', 'ui', a2);
  glowText(g, 'across the AI space', W / 2, 1018 + (1 - eo(a2)) * 20, 52, 600, PAL.accent, 'center', 'ui', a2);
  text(g, 'This channel collates all the different', W / 2, 1110, 36, 500, PAL.dim, 'center', 'ui', a3);
  text(g, 'aspects for you \u{1F60A}', W / 2, 1160, 36, 500, PAL.dim, 'center', 'ui', a3);
  if (a4 > 0) {
    g.save(); g.font = font(46, 700); const fw = g.measureText('Follow ').width; g.font = font(44, 500, 'mono'); const hw = g.measureText('@learnAIwidAragorn').width; g.restore();
    const w = fw + hw + 90, s2 = back(a4, 1.4), x = W / 2 - w / 2 * s2, y = 1250;
    g.save(); g.globalAlpha = clamp(a4 * 2); g.shadowColor = rgba(PAL.accent, 0.7); g.shadowBlur = 30; g.fillStyle = PAL.accent; rr(g, x, y, w * s2, 100, 50); g.fill(); g.restore();
    g.save(); g.globalAlpha = clamp(a4 * 2); g.fillStyle = '#fff'; const lx = W / 2 - (fw + hw) / 2;
    g.font = font(46, 700); g.fillText('Follow ', lx, y + 66); g.font = font(44, 500, 'mono'); g.fillText('@learnAIwidAragorn', lx + fw, y + 65); g.restore();
  }
  g.restore();
}
