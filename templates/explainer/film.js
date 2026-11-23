// Explainer reel skeleton (voice-timed). Copy patterns from examples/transformer-explained/film.js:
// chips row, Q/K/V card, arcs, score rows, flows, vocab card, header(), env(), at().
// Every visual cue is timed with at(lineId, 'phrase') so it lands when the voice says it.
import { W, H, PAL, font, rgba, rr, bg, grid, vignette, panel, glow, caret, toast, trail, scramble,
         clamp, lerp, seg, ss, eo, eio, back, hash, TAU } from './engine.js';
import * as B from './brand.js';

let TL = null; export let DUR = 30;
export function setTiming(tm) { TL = tm.lines; DUR = tm.dur; }
const S = id => TL[id].s, E = id => TL[id].e;
const at = (id, sub, off = 0) => { const l = TL[id], i = Math.max(0, l.text.indexOf(sub)); return l.s + l.d * i / l.text.length + off; };
const env = (t, a, b, fi = 0.25, fo = 0.25) => Math.min(seg(t, a, a + fi), 1 - seg(t, b - fo, b));
const MX = 84;

// section windows from the voice timeline: first line of a section → first line of the next
function sections() {
  const out = {}; let prev = null;
  for (const [id, l] of Object.entries(TL)) { if (!out[l.sec]) { out[l.sec] = [l.s - 0.4, DUR]; if (prev) out[prev][1] = l.s - 0.4; prev = l.sec; } }
  return out;
}
export function buildEvents() {
  const ev = [], s = sections();
  for (const [k, [a]] of Object.entries(s)) if (k !== 'cta') ev.push({ t: a + 0.05, type: 'whoosh' });
  if (s.cta) { ev.push({ t: s.cta[0] - 0.05, type: 'crt' }); ev.push({ t: s.cta[0] + 0.35, type: 'cta' }); }
  return ev.sort((a, b) => a.t - b.t);
}
function header(g, t, a, b, label, title) {
  const k = env(t, a, b, 0.3, 0.25); if (k <= 0) return;
  const dy = (1 - eo(seg(t, a, a + 0.35))) * 16;
  B.text(g, label, MX, 318 + dy, 24, 500, PAL.dim, 'left', 'mono', k);
  B.text(g, title, MX, 392 + dy, 60, 600, PAL.text, 'left', 'ui', k);
}

export function renderFilm(g, t) {
  g.setTransform(1, 0, 0, 1, 0, 0);
  const s = sections();
  if (s.cta && t >= s.cta[0]) { B.cta(g, t, s.cta[0]); vignette(g, 0.5); return; }
  bg(g, { cy: H * 0.3 }); grid(g);
  // ── scenes: one function per section, e.g. hook(g, t, s.hook) ──
  if (s.hook) header(g, t, s.hook[0], s.hook[1], 'TOPIC · EXPLAINED', 'Your hook headline');
  // progress: which numbered step are we in?
  const order = Object.keys(s).filter(k => k !== 'hook' && k !== 'cta'), cur = order.findIndex(k => t >= s[k][0] && t < s[k][1]);
  B.progress(g, cur + 1, order.length, 1);
  B.subtitles(g, t);
  vignette(g, 0.5);
  if (s.cta) { const p = seg(t, s.cta[0] - 0.12, s.cta[0]); if (p > 0) { g.fillStyle = `rgba(6,7,10,${ss(p)})`; g.fillRect(0, 0, W, H); } }
  B.icon(g, 1);
}
