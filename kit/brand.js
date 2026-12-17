// Channel branding for every reel: corner icon, progress bar, voice-synced subtitles, CTA end card.
// Usage in a film's main.js:
//   import * as B from './brand.js';
//   await B.loadBrand('learnaiwidaragorn');          // reads channels.json + icon/logo
//   B.icon(g); B.progress(g, step, 5); B.subtitles(g, t, timing.lines); B.cta(g, t, t0);
import { W, H, PAL, font, rgba, rr, toast, glow, clamp, lerp, seg, eo, back, TAU } from './engine.js';

export let CH = null, ICON = null, LOGO = null;
/** layout family: 'vertical' (9:16 reel/short), 'landscape' (16:9 full video), 'square' */
export const FMT = H > W * 1.2 ? 'vertical' : (W > H * 1.2 ? 'landscape' : 'square');
const V = FMT === 'vertical';
const img = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });

export async function loadBrand(id, root = './kit') {
  const all = await (await fetch(`${root}/channels.json`)).json();
  CH = all[id]; if (!CH) throw new Error('unknown channel ' + id);
  PAL.accent = CH.accent;
  ICON = await img(`${root}/${CH.icon}`); LOGO = await img(`${root}/${CH.logo}`);
  await Promise.all(['500 40px Inter', '600 40px Inter', '700 40px Inter', '500 40px JBMono', '500 40px NotoDeva', '700 40px NotoDeva', '400 40px TiroDeva', '500 40px Cormorant', '600 40px Cormorant', 'italic 500 40px Cormorant', 'italic 600 40px Cormorant', '400 40px Inter', '600 40px InterTight', '400 40px JBMono',
    '500 40px Caveat', '700 40px Caveat', '500 40px Quicksand', '700 40px Quicksand', '500 40px Playfair', '700 40px Playfair', 'italic 500 40px Playfair', '400 40px InstrumentSerif', 'italic 400 40px InstrumentSerif',
    '400 40px Bebas', '500 40px DancingScript', '700 40px DancingScript', '400 40px Amatic', '700 40px Amatic'].map(f => document.fonts.load(f)));
  return CH;
}

const isDeva = s => /[ऀ-ॿ]/.test(s);
/** pick a font family that can draw the text (Devanagari falls back to NotoDeva) */
export const fam = (s, latin = 'ui') => isDeva(s) ? 'deva' : latin;

export function text(g, s, x, y, px, wt = 500, color = PAL.text, align = 'left', f = 'ui', alpha = 1, glowA = 0) {
  if (alpha <= 0) return;
  g.save(); g.globalAlpha *= clamp(alpha); g.font = font(px, wt, fam(s, f)); g.fillStyle = color; g.textAlign = align; g.textBaseline = 'alphabetic';
  if (glowA) { g.shadowColor = rgba(PAL.accent, glowA); g.shadowBlur = 22; }
  g.fillText(s, x, y); g.restore();
}

/** round channel icon, top-right (clear of Instagram's top bar) */
export function icon(g, a = 1, x, y, s) {
  s ??= V ? 128 : 104; x ??= W - (V ? 84 : 56) - s; y ??= V ? 140 : 48;     // reels: clear of IG's top bar; landscape: top-right like a TV bug
  if (!ICON || a <= 0) return;
  g.save(); g.globalAlpha = a; g.shadowColor = rgba(PAL.accent, 0.5); g.shadowBlur = 24;
  g.beginPath(); g.arc(x + s / 2, y + s / 2, s / 2, 0, TAU); g.fillStyle = '#000'; g.fill(); g.shadowColor = 'transparent';
  g.clip(); g.drawImage(ICON, x, y, s, s); g.restore();
  g.save(); g.globalAlpha = a; g.strokeStyle = rgba(PAL.accent, 0.9); g.lineWidth = 3; g.beginPath(); g.arc(x + s / 2, y + s / 2, s / 2 - 1, 0, TAU); g.stroke(); g.restore();
}

/** segmented progress bar under the icon: step = segments done (1..n) */
export function progress(g, step, n = 5, a = 1) {
  if (a <= 0 || step <= 0) return;
  const w = Math.min(40, (220 - (n - 1) * 5) / n);
  for (let i = 0; i < n; i++) {
    const x = W - (V ? 84 : 56) - (n - i) * (w + 5) + 5, on = i < step, cur = i === step - 1;
    g.save(); g.globalAlpha = a; g.fillStyle = on ? PAL.accent : PAL.surf3;
    if (cur) { g.shadowColor = rgba(PAL.accent, 0.9); g.shadowBlur = 14; }
    rr(g, x, V ? 300 : 172, w, 6, 3); g.fill(); g.restore();
  }
}

// ── subtitles from the voice timeline (timing.json "lines") ──
let SUBS = null;
const speakToRead = s => s.replace(/A\.I\./g, 'AI').replace(/I\.D\./g, 'ID');
export function buildSubs(lines, extra = s => s) {
  SUBS = [];
  for (const l of Object.values(lines)) {
    const parts = extra(speakToRead(l.text)).split(/(?<=[.?!:])\s+|(?<=,)\s+(?=\S{4,})/).filter(Boolean);
    const ch = [];
    for (const p of parts) { const last = ch[ch.length - 1]; if (last && (last.length < 18 || p.length < 10) && (last + ' ' + p).length < 58) ch[ch.length - 1] += ' ' + p; else ch.push(p); }
    const n = ch.reduce((a, b) => a + b.length, 0); let t = l.s;
    ch.forEach(c => { const d = l.d * c.length / n; SUBS.push([t, t + d, c]); t += d; });
  }
  return SUBS;
}
export function subtitles(g, t, px = 38) {
  if (!SUBS) return;
  for (const [a, b, s] of SUBS) {
    if (t < a - 0.05 || t > b + 0.08) continue;
    const k = Math.min(seg(t, a - 0.05, a + 0.03), 1 - seg(t, b, b + 0.08));
    g.save(); g.font = font(px, 500, fam(s)); const fits = g.measureText(s).width < W - 280; g.restore();
    const yb = V ? 1508 : H - 70, ya = V ? 1420 : H - 150;           // reels: above IG caption area; landscape: lower third
    if (fits) { toast(g, s, k, { y: yb, px }); continue; }
    const w = s.split(' '); let best = 1, bd = 1e9;
    for (let i = 1; i < w.length; i++) { const d = Math.abs(w.slice(0, i).join(' ').length - w.slice(i).join(' ').length); if (d < bd) { bd = d; best = i; } }
    toast(g, w.slice(0, best).join(' '), k, { y: ya, px }); toast(g, w.slice(best).join(' '), k, { y: yb, px });
  }
}

/** CTA end card from channels.json → cta. t0 = card start. Draws on whatever background is behind it. */
export function cta(g, t, t0, o = {}) {
  const c = CH.cta, e = eo(seg(t, t0 + 0.05, t0 + 0.45)), dark = o.dark !== false;
  const TXT = dark ? '#FFFFFF' : '#1A1420', SUB = dark ? '#B8BCC8' : '#4A4452';
  g.save(); g.beginPath(); const hh = lerp(8, H, e); g.rect(0, H / 2 - hh / 2, W, hh); g.clip();
  if (o.bg !== false) { g.fillStyle = dark ? CH.bg : '#FBF8FD'; g.fillRect(0, 0, W, H); }
  glow(g, W / 2, V ? 880 : H * 0.48, V ? 620 : 520, PAL.accent, dark ? 0.16 : 0.10);
  // the card is laid out in a 1080-wide reel design space; landscape/square scale it to fit and centre it
  const k = V ? 1 : Math.min(0.84, H / 1290), top = V ? 0 : (H - 1150 * k) / 2 - 300 * k;
  g.save(); g.translate(W / 2 - 540 * k, top); g.scale(k, k);
  { const W = 1080;      // block scope: shadows the canvas width only inside the card
  // logo (round) with accent ring
  const ls = 280, la = seg(t, t0 + 0.2, t0 + 0.6), ly = 360 + (1 - e) * 30;
  if (la > 0) {
    g.save(); g.globalAlpha = la; g.shadowColor = rgba(PAL.accent, 0.55); g.shadowBlur = 40;
    g.beginPath(); g.arc(W / 2, ly + ls / 2, ls / 2, 0, TAU); g.fillStyle = '#000'; g.fill(); g.shadowColor = 'transparent'; g.clip();
    g.drawImage(ICON, W / 2 - ls / 2, ly, ls, ls); g.restore();
    g.save(); g.globalAlpha = la; g.strokeStyle = rgba(PAL.accent, 0.9); g.lineWidth = 4; g.beginPath(); g.arc(W / 2, ly + ls / 2, ls / 2 - 2, 0, TAU); g.stroke(); g.restore();
  }
  const A = i => seg(t, t0 + 0.35 + i * 0.2, t0 + 0.7 + i * 0.2), rise = i => (1 - eo(A(i))) * 20;
  // title: shrink to fit
  g.save(); let tp = 92; g.font = font(tp, 700, fam(c.title)); while (g.measureText(c.title).width > W - 140 && tp > 48) { tp -= 4; g.font = font(tp, 700, fam(c.title)); } g.restore();
  let y = 800; text(g, c.title, W / 2, y + rise(0), tp, 700, TXT, 'center', 'ui', A(0));
  y += 30;
  (c.lines || []).forEach((l, i) => { y += 68; text(g, l, W / 2, y + rise(1), 50, 600, i === c.accent_line ? PAL.accent : SUB, 'center', 'ui', A(1), i === c.accent_line ? 0.6 : 0); });
  y += 40;
  (c.sub || []).forEach((l, i) => { y += 52; text(g, l, W / 2, y, 36, 500, SUB, 'center', 'ui', A(2)); });
  // button
  const a4 = A(3); y += 70;
  if (a4 > 0 && c.button) {
    const parts = c.button.split(/(?=@)/);             // "Follow @handle" → handle in mono (clear I vs l)
    g.save(); g.font = font(46, 700); const w0 = g.measureText(parts[0]).width; g.font = font(44, 500, 'mono'); const w1 = parts[1] ? g.measureText(parts[1]).width : 0; g.restore();
    const w = w0 + w1 + 90, s2 = back(a4, 1.4), x = W / 2 - w / 2 * s2;
    g.save(); g.globalAlpha = clamp(a4 * 2); g.shadowColor = rgba(PAL.accent, 0.7); g.shadowBlur = 30; g.fillStyle = PAL.accent; rr(g, x, y, w * s2, 100, 50); g.fill(); g.restore();
    g.save(); g.globalAlpha = clamp(a4 * 2); g.fillStyle = '#fff'; const lx = W / 2 - (w0 + w1) / 2;
    g.font = font(46, 700); g.fillText(parts[0], lx, y + 66); if (parts[1]) { g.font = font(44, 500, 'mono'); g.fillText(parts[1], lx + w0, y + 65); } g.restore();
  }
  }
  g.restore();          // design-space transform
  g.restore();          // reveal clip
}
