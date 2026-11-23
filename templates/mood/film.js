// Mood reel: music-only channels (SmoothSaint-Mystic, SmoothSaint, Strings of Life).
// Everything comes from spec.json: look, text cards, beat grid, CTA time. 1080x1920.
import { W, H, PAL, font, rgba, rr, glow, clamp, lerp, seg, ss, eo, eio, hash, TAU } from './engine.js';
import * as B from './brand.js';

let SP = null, IMG = null, GRAIN = [];
export let DUR = 20;
export function setSpec(sp, img) {
  SP = sp; IMG = img; DUR = sp.dur;
  // pre-baked grain tiles (cheap per frame)
  for (let k = 0; k < 4; k++) {
    const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'), d = x.createImageData(256, 256);
    for (let i = 0; i < d.data.length; i += 4) { const v = hash(i * 0.37 + k * 911) * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 22; }
    x.putImageData(d, 0, 0); GRAIN.push(c);
  }
}
const A2 = () => B.CH.accent2 || PAL.accent;
/** beat envelope: 1 on the beat, decays to 0 before the next */
function beat(t, k = 7) {
  if (!SP.bpm) return 0; const p = 60 / SP.bpm, x = (t - (SP.beat_offset || 0)) / p;
  if (x < 0) return 0; return Math.exp(-k * (x - Math.floor(x)) * p);
}
const bar = t => SP.bpm ? Math.floor((t - (SP.beat_offset || 0)) / (240 / SP.bpm)) : 0;

export function buildEvents() { return []; }

export function renderFilm(g, t) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  g.fillStyle = '#000'; g.fillRect(0, 0, W, H);           // clear: some looks use translucent gradients
  const ctaAt = SP.cta_at ?? DUR - 4;
  if (t >= ctaAt) { B.cta(g, t, ctaAt, { dark: SP.look !== 'light' }); return; }
  ({ cosmic, sunset, calm, image, light: calm })[SP.look || 'calm'](g, t);
  cards(g, t);
  grain(g, t);
  B.icon(g, seg(t, 0.2, 0.8));
  // CRT-off into the CTA
  const p = seg(t, ctaAt - 0.12, ctaAt);
  if (p > 0) { g.fillStyle = `rgba(4,4,8,${ss(p)})`; g.fillRect(0, 0, W, H); }
}

// ── looks ──
function vgrad(g, stops) { const gr = g.createLinearGradient(0, 0, 0, H); stops.forEach(([o, c]) => gr.addColorStop(o, c)); g.fillStyle = gr; g.fillRect(0, 0, W, H); }
function vignette(g, k = 0.6) { const gr = g.createRadialGradient(W / 2, H * 0.45, H * 0.25, W / 2, H * 0.5, H * 0.8); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, `rgba(0,0,0,${k})`); g.fillStyle = gr; g.fillRect(0, 0, W, H); }
function grain(g, t) { const f = Math.floor(t * 24) % 4; g.save(); g.globalCompositeOperation = 'overlay'; g.fillStyle = g.createPattern(GRAIN[f], 'repeat'); g.fillRect(0, 0, W, H); g.restore(); }
function stars(g, t, n = 160, drift = 6) {
  for (let i = 0; i < n; i++) {
    const x = hash(i * 3.1) * W, y = (hash(i * 7.7) * H - t * drift * (0.3 + hash(i) * 0.7) + H * 4) % H, r = 0.6 + hash(i * 1.3) * 1.8;
    g.globalAlpha = 0.25 + 0.6 * Math.abs(Math.sin(t * (0.5 + hash(i * 9)) + i)); g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
  }
  g.globalAlpha = 1;
}
function centreArt(g, t, cy, size, ring = true) {
  if (!IMG) return;
  const b = beat(t), s = size * (1 + 0.015 * b + 0.02 * Math.sin(t * 0.4)), a = seg(t, 0, 1.2);
  glow(g, W / 2, cy, size * 0.9, PAL.accent, (0.22 + 0.25 * b) * a);
  g.save(); g.globalAlpha = a; g.beginPath(); g.arc(W / 2, cy, s / 2, 0, TAU); g.clip();
  const ir = IMG.width / IMG.height, dw = ir > 1 ? s * ir : s, dh = ir > 1 ? s : s / ir;
  g.drawImage(IMG, W / 2 - dw / 2, cy - dh / 2, dw, dh); g.restore();
  if (ring) { g.save(); g.globalAlpha = a * (0.6 + 0.4 * b); g.strokeStyle = rgba(A2(), 0.9); g.lineWidth = 4; g.shadowColor = A2(); g.shadowBlur = 24 + 30 * b; g.beginPath(); g.arc(W / 2, cy, s / 2 + 6, 0, TAU); g.stroke(); g.restore(); }
}
function cosmic(g, t) {
  vgrad(g, [[0, '#05040E'], [0.55, '#0D0826'], [1, '#04030A']]);
  glow(g, W / 2, 820, 900, PAL.accent, 0.18); glow(g, W / 2, 820, 420, A2(), 0.10);
  stars(g, t);
  const b = beat(t), cy = 820;
  // rings expanding on every beat
  if (SP.bpm) {
    const p = 60 / SP.bpm;
    for (let k = 0; k < 4; k++) {
      const age = ((t - (SP.beat_offset || 0)) % p) / p + k; const r = 260 + age * 210, al = Math.max(0, 0.5 - age * 0.13);
      g.save(); g.strokeStyle = rgba(k % 2 ? A2() : PAL.accent, al); g.lineWidth = 3; g.shadowColor = PAL.accent; g.shadowBlur = 18; g.beginPath(); g.arc(W / 2, cy, r, 0, TAU); g.stroke(); g.restore();
    }
  }
  // sacred geometry: slow triangle + hexagram
  g.save(); g.translate(W / 2, cy); g.rotate(t * 0.05); g.strokeStyle = rgba(PAL.accent, 0.35 + 0.3 * b); g.lineWidth = 2; g.shadowColor = PAL.accent; g.shadowBlur = 16;
  for (const rot of [0, Math.PI]) { g.beginPath(); for (let i = 0; i <= 3; i++) { const a = rot + i * TAU / 3 - Math.PI / 2; const x = Math.cos(a) * 470, y = Math.sin(a) * 470; i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); }
  g.beginPath(); g.arc(0, 0, 470, 0, TAU); g.stroke(); g.restore();
  // rising particles
  for (let i = 0; i < 70; i++) {
    const x = hash(i * 5.3) * W + Math.sin(t + i) * 12, y = H - ((t * (40 + hash(i) * 80) + hash(i * 2.2) * H) % H), r = 1.5 + hash(i * 4) * 3;
    g.globalAlpha = 0.5 * (y / H); g.fillStyle = i % 3 ? PAL.accent : A2(); g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
  }
  g.globalAlpha = 1;
  centreArt(g, t, cy, 560);
  vignette(g, 0.55);
}
function sunset(g, t) {
  const acc = PAL.accent;
  vgrad(g, [[0, '#120A14'], [0.42, '#3A1C24'], [0.62, rgba(acc, 0.85)], [0.72, '#F6D29A'], [1, '#1A0F0A']]);
  const sy = 1240 + Math.sin(t * 0.2) * 6; glow(g, W / 2, sy, 520, '#FFD9A0', 0.35); g.fillStyle = 'rgba(255,226,180,.92)'; g.beginPath(); g.arc(W / 2, sy, 130, 0, TAU); g.fill();
  // layered hills (parallax)
  [['#2A1418', 1330, 40, 0.15], ['#1C0E10', 1420, 60, 0.3], ['#0E0708', 1520, 80, 0.5]].forEach(([c, y0, amp, sp], k) => {
    g.fillStyle = c; g.beginPath(); g.moveTo(0, H);
    for (let x = 0; x <= W; x += 20) g.lineTo(x, y0 + Math.sin(x * 0.006 + k * 2 + t * sp * 0.2) * amp + Math.sin(x * 0.017 + k) * amp * 0.3);
    g.lineTo(W, H); g.fill();
  });
  // light leak sweep
  const lx = (t * 60) % (W + 800) - 400; const gr = g.createRadialGradient(lx, 500, 0, lx, 500, 500); gr.addColorStop(0, 'rgba(255,180,120,.18)'); gr.addColorStop(1, 'rgba(255,180,120,0)'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  if (IMG) image(g, t, true);
  vignette(g, 0.5);
}
function calm(g, t) {
  const light = SP.look === 'light';
  if (light) vgrad(g, [[0, '#FBF7FD'], [1, '#EFE6F6']]); else vgrad(g, [[0, B.CH.bg || '#0B0710'], [0.5, '#140A1E'], [1, '#07040B']]);
  glow(g, W * 0.3, 700, 700, PAL.accent, light ? 0.10 : 0.16); glow(g, W * 0.75, 1300, 600, A2(), light ? 0.08 : 0.12);
  // drifting bokeh
  for (let i = 0; i < 26; i++) {
    const r = 30 + hash(i * 2.7) * 90, x = (hash(i * 6.1) * W + t * (6 + hash(i) * 14)) % (W + 2 * r) - r, y = hash(i * 8.3) * H + Math.sin(t * 0.3 + i) * 30;
    g.globalAlpha = (light ? 0.10 : 0.08) + 0.06 * beat(t); g.fillStyle = i % 2 ? PAL.accent : A2(); g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
  }
  g.globalAlpha = 1;
  if (IMG) image(g, t, true);
  if (!light) vignette(g, 0.5);
}
function image(g, t, overlay = false) {
  if (!IMG) { calm(g, t); return; }
  const k = 1.08 + 0.06 * (t / DUR) + 0.008 * beat(t), ir = IMG.width / IMG.height;
  let dw = W * k, dh = dw / ir; if (dh < H * k) { dh = H * k; dw = dh * ir; }
  g.save(); g.globalAlpha = overlay ? 0.55 : 1; g.drawImage(IMG, W / 2 - dw / 2, H / 2 - dh / 2 + Math.sin(t * 0.15) * 10, dw, dh); g.restore();
  g.fillStyle = 'rgba(0,0,0,0.38)'; g.fillRect(0, 0, W, H);
  if (!overlay) vignette(g, 0.6);
}

// ── text cards ──
// spec.texts: [{t0, t1, text, size?, y?, font?: 'serif'|'ui'|'deva'|'devaSerif', accent?: 'word', words?: true}]
function cards(g, t) {
  const light = SP.look === 'light';
  for (const c of SP.texts || []) {
    if (t < c.t0 - 0.05 || t > c.t1 + 0.4) continue;
    const out = 1 - seg(t, c.t1, c.t1 + 0.4), px = c.size || 64, y0 = c.y ?? (SP.look === 'cosmic' ? 1300 : 900);
    const fam = c.font || (/[ऀ-ॿ]/.test(c.text) ? 'deva' : 'serif');
    const wt = fam === 'serif' ? 600 : fam === 'devaSerif' ? 400 : 700;
    // wrap into lines that fit
    g.save(); g.font = font(px, wt, fam);
    const lines = []; let cur = '';
    for (const w of c.text.split(' ')) { const nx = cur ? cur + ' ' + w : w; if (g.measureText(nx).width > W - 160 && cur) { lines.push(cur); cur = w; } else cur = nx; }
    lines.push(cur); g.restore();
    const lh = px * 1.32; let wi = 0;
    lines.forEach((ln, li) => {
      const y = y0 + (li - (lines.length - 1) / 2) * lh;
      g.save(); g.font = font(px, wt, fam); const lw = g.measureText(ln).width; g.restore();
      let x = W / 2 - lw / 2;
      for (const w of ln.split(' ')) {
        const tw0 = c.words === false ? c.t0 : c.t0 + wi * (c.stagger ?? 0.12);
        // on a beat grid, words land on beats
        const a = seg(t, tw0, tw0 + 0.35) * out, rise = (1 - eo(seg(t, tw0, tw0 + 0.45))) * 18;
        const isAcc = c.accent && w.replace(/[^\p{L}\p{N}]/gu, '').toLowerCase() === c.accent.toLowerCase();
        g.save(); g.font = font(px, wt, fam); const ww = g.measureText(w + ' ').width;
        g.globalAlpha = a; g.textBaseline = 'alphabetic';
        g.shadowColor = light ? 'rgba(255,255,255,.6)' : 'rgba(0,0,0,.65)'; g.shadowBlur = 18;
        g.fillStyle = isAcc ? PAL.accent : (light ? '#1A1420' : '#FFFFFF');
        if (isAcc) { g.shadowColor = rgba(PAL.accent, 0.8); g.shadowBlur = 26; }
        g.fillText(w, x, y + rise); g.restore();
        x += ww; wi++;
      }
    });
  }
}
