// Mood video: music-led channels. Works as a 9:16 reel/short, a 16:9 full-length video (whole songs), or 1:1.
// Everything comes from spec.json: look, text cards, lyrics, title card, beat grid, audio bands, CTA time.
import { W, H, PAL, font, rgba, rr, glow, clamp, lerp, seg, ss, eo, eio, hash, TAU } from './engine.js';
import * as B from './brand.js';

let SP = null, IMG = null, GRAIN = [], BANDS = null, LYR = [];
export let DUR = 20;
const V = B.FMT === 'vertical';
// layout per format (vertical numbers are the reel design; landscape/square place things for a 1080-high frame)
const L = V ? { artCy: 820, art: 560, textY: { cosmic: 1300, other: 900 }, lyrY: 1330, sunY: 1240, hills: [1330, 1420, 1520], ts: 1 }
            : { artCy: H * 0.40, art: Math.min(460, H * 0.44), textY: { cosmic: H * 0.84, other: H * 0.5 }, lyrY: H * 0.84, sunY: H * 0.6, hills: [H * 0.68, H * 0.74, H * 0.8], ts: 0.82 };

export function setSpec(sp, img, bands, lyrics) {
  SP = sp; IMG = img; DUR = sp.dur; BANDS = bands; LYR = lyrics || [];
  for (let k = 0; k < 4; k++) {
    const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'), d = x.createImageData(256, 256);
    for (let i = 0; i < d.data.length; i += 4) { const v = hash(i * 0.37 + k * 911) * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 22; }
    x.putImageData(d, 0, 0); GRAIN.push(c);
  }
}
const A2 = () => B.CH.accent2 || PAL.accent;
/** beat envelope from bpm: 1 on the beat, decays before the next */
function beatGrid(t, k = 7) {
  if (!SP.bpm) return 0; const p = 60 / SP.bpm, x = (t - (SP.beat_offset || 0)) / p;
  if (x < 0) return 0; return Math.exp(-k * (x - Math.floor(x)) * p);
}
/** audio bands from kit/bands.py: spectrum (0..100 per bin) + rms + bass per frame */
function frameAt(t) { if (!BANDS) return null; return Math.floor(clamp(t * BANDS.fps, 0, BANDS.rms.length - 1)); }
function rms(t) { const i = frameAt(t); return i == null ? 0 : BANDS.rms[i] / 100; }
function bass(t) { const i = frameAt(t); return i == null ? 0 : BANDS.bass[i] / 100; }
function spectrum(t) { const i = frameAt(t); return i == null ? null : BANDS.spec[i]; }
/** combined pulse: audio bass hits when we have bands, else the bpm grid */
const pulse = t => BANDS ? Math.max(bass(t) ** 1.5, 0.6 * beatGrid(t)) : beatGrid(t);
const energy = t => BANDS ? rms(t) : 0.5;

export function buildEvents() { return []; }

export function renderFilm(g, t) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  const M = SP.look === 'matte';                          // matte = overlay for real footage (see kit/footage.sh)
  g.fillStyle = M ? (SP.matte_bg || '#000') : '#000'; g.fillRect(0, 0, W, H);  // clear: some looks use translucent gradients
  const ctaAt = SP.cta_at ?? DUR - 4;
  if (t >= ctaAt) {
    if (M) { g.fillStyle = '#040408'; g.fillRect(0, 0, W, H); }  // keep the footage hidden while the end card opens
    B.cta(g, t, ctaAt, { dark: SP.look !== 'light' }); return;
  }
  ({ cosmic, sunset, calm, image, matte, rainwindow, light: calm })[SP.look || 'calm'](g, t);
  if (SP.visualizer) visualizer(g, t);
  titleCard(g, t); cards(g, t); lyrics(g, t);
  if (!M) grain(g, t);                                     // footage has its own grain
  B.icon(g, seg(t, 0.2, 0.8));
  const p = seg(t, ctaAt - 0.12, ctaAt);
  if (p > 0) { g.fillStyle = `rgba(4,4,8,${ss(p)})`; g.fillRect(0, 0, W, H); }
}

// ── looks ──
function vgrad(g, stops) { const gr = g.createLinearGradient(0, 0, 0, H); stops.forEach(([o, c]) => gr.addColorStop(o, c)); g.fillStyle = gr; g.fillRect(0, 0, W, H); }
function vignette(g, k = 0.6) { const gr = g.createRadialGradient(W / 2, H * 0.45, Math.min(W, H) * 0.35, W / 2, H * 0.5, Math.max(W, H) * 0.75); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, `rgba(0,0,0,${k})`); g.fillStyle = gr; g.fillRect(0, 0, W, H); }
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
  const b = pulse(t), s = size * (1 + 0.02 * b + 0.02 * Math.sin(t * 0.4)), a = seg(t, 0, 1.2);
  glow(g, W / 2, cy, size * 0.9, PAL.accent, (0.2 + 0.3 * b) * a);
  g.save(); g.globalAlpha = a; g.beginPath(); g.arc(W / 2, cy, s / 2, 0, TAU); g.clip();
  const ir = IMG.width / IMG.height, dw = ir > 1 ? s * ir : s, dh = ir > 1 ? s : s / ir;
  g.drawImage(IMG, W / 2 - dw / 2, cy - dh / 2, dw, dh); g.restore();
  if (ring) { g.save(); g.globalAlpha = a * (0.6 + 0.4 * b); g.strokeStyle = rgba(A2(), 0.9); g.lineWidth = 4; g.shadowColor = A2(); g.shadowBlur = 24 + 30 * b; g.beginPath(); g.arc(W / 2, cy, s / 2 + 6, 0, TAU); g.stroke(); g.restore(); }
}
function cosmic(g, t) {
  vgrad(g, [[0, '#05040E'], [0.55, '#0D0826'], [1, '#04030A']]);
  const cy = L.artCy, e = energy(t);
  glow(g, W / 2, cy, Math.max(W, H) * 0.5, PAL.accent, 0.14 + 0.1 * e); glow(g, W / 2, cy, L.art * 0.8, A2(), 0.08 + 0.08 * e);
  stars(g, t, V ? 160 : 220);
  const b = pulse(t);
  if (SP.bpm || BANDS) {
    const p = SP.bpm ? 60 / SP.bpm : 0.5;
    for (let k = 0; k < 4; k++) {
      const age = ((t - (SP.beat_offset || 0)) % p) / p + k, r = L.art * 0.46 + age * L.art * 0.38, al = Math.max(0, 0.5 - age * 0.13) * (0.5 + e);
      g.save(); g.strokeStyle = rgba(k % 2 ? A2() : PAL.accent, al); g.lineWidth = 3; g.shadowColor = PAL.accent; g.shadowBlur = 18; g.beginPath(); g.arc(W / 2, cy, r, 0, TAU); g.stroke(); g.restore();
    }
  }
  const R = L.art * 0.84;
  g.save(); g.translate(W / 2, cy); g.rotate(t * 0.05); g.strokeStyle = rgba(PAL.accent, 0.3 + 0.35 * b); g.lineWidth = 2; g.shadowColor = PAL.accent; g.shadowBlur = 16;
  for (const rot of [0, Math.PI]) { g.beginPath(); for (let i = 0; i <= 3; i++) { const a = rot + i * TAU / 3 - Math.PI / 2; const x = Math.cos(a) * R, y = Math.sin(a) * R; i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); }
  g.beginPath(); g.arc(0, 0, R, 0, TAU); g.stroke(); g.restore();
  for (let i = 0; i < (V ? 70 : 90); i++) {
    const x = hash(i * 5.3) * W + Math.sin(t + i) * 12, y = H - ((t * (40 + hash(i) * 80) * (0.7 + e) + hash(i * 2.2) * H) % H), r = 1.5 + hash(i * 4) * 3;
    g.globalAlpha = 0.5 * (y / H); g.fillStyle = i % 3 ? PAL.accent : A2(); g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
  }
  g.globalAlpha = 1;
  centreArt(g, t, cy, L.art);
  vignette(g, 0.55);
}
function sunset(g, t) {
  const acc = PAL.accent;
  vgrad(g, [[0, '#120A14'], [0.42, '#3A1C24'], [0.62, rgba(acc, 0.85)], [0.72, '#F6D29A'], [1, '#1A0F0A']]);
  const sy = L.sunY + Math.sin(t * 0.2) * 6, sr = V ? 130 : 110; glow(g, W / 2, sy, sr * 4, '#FFD9A0', 0.3 + 0.15 * energy(t)); g.fillStyle = 'rgba(255,226,180,.92)'; g.beginPath(); g.arc(W / 2, sy, sr, 0, TAU); g.fill();
  [['#2A1418', L.hills[0], 40, 0.15], ['#1C0E10', L.hills[1], 60, 0.3], ['#0E0708', L.hills[2], 80, 0.5]].forEach(([c, y0, amp, sp], k) => {
    g.fillStyle = c; g.beginPath(); g.moveTo(0, H);
    for (let x = 0; x <= W; x += 20) g.lineTo(x, y0 + Math.sin(x * 0.006 + k * 2 + t * sp * 0.2) * amp + Math.sin(x * 0.017 + k) * amp * 0.3);
    g.lineTo(W, H); g.fill();
  });
  const lx = (t * 60) % (W + 800) - 400, gr = g.createRadialGradient(lx, H * 0.26, 0, lx, H * 0.26, 500); gr.addColorStop(0, 'rgba(255,180,120,.18)'); gr.addColorStop(1, 'rgba(255,180,120,0)'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  if (IMG) image(g, t, true);
  vignette(g, 0.5);
}
function calm(g, t) {
  const light = SP.look === 'light';
  if (light) vgrad(g, [[0, '#FBF7FD'], [1, '#EFE6F6']]); else vgrad(g, [[0, B.CH.bg || '#0B0710'], [0.5, '#140A1E'], [1, '#07040B']]);
  glow(g, W * 0.3, H * 0.36, 700, PAL.accent, light ? 0.10 : 0.16); glow(g, W * 0.75, H * 0.68, 600, A2(), light ? 0.08 : 0.12);
  for (let i = 0; i < 26; i++) {
    const r = 30 + hash(i * 2.7) * 90, x = (hash(i * 6.1) * W + t * (6 + hash(i) * 14)) % (W + 2 * r) - r, y = hash(i * 8.3) * H + Math.sin(t * 0.3 + i) * 30;
    g.globalAlpha = (light ? 0.10 : 0.08) + 0.06 * pulse(t); g.fillStyle = i % 2 ? PAL.accent : A2(); g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
  }
  g.globalAlpha = 1;
  if (IMG) image(g, t, true);
  if (!light) vignette(g, 0.5);
}
// ── look 'rainwindow': a rainy night seen through a gothic arched window, candle on the sill ──
// spec.warm_at: second where the sky turns warm gold (put it on the chorus) · spec.flashes: [seconds] lightning on the build
const ARCH = { l: 100, r: 980, spring: 860, sill: 1560, R: 704 };      // pointed-arch opening (vertical layout)
let RW = null;                                                           // cached static layers: city + stone wall
function archPath(g, a = ARCH) {                                         // the window opening as a path
  const cl = a.l + a.R, cr = a.r - a.R, apx = (a.l + a.r) / 2, apy = a.spring - Math.sqrt(a.R ** 2 - (cl - apx) ** 2);
  g.moveTo(a.l, a.sill); g.lineTo(a.l, a.spring);
  g.arc(cl, a.spring, a.R, Math.PI, Math.atan2(apy - a.spring, apx - cl) + TAU);          // left side up to the apex
  g.arc(cr, a.spring, a.R, Math.atan2(apy - a.spring, apx - cr) + TAU, TAU);             // right side down
  g.lineTo(a.r, a.sill); g.closePath();
}
function rwLayers() {
  const mk = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; };
  const city = mk(), x = city.getContext('2d');                          // distant gothic town, softly blurred
  x.filter = 'blur(3px)'; x.fillStyle = '#07060C';
  for (let i = 0, cx = 60; cx < 1040; i++) {                             // towers and spires along the bottom of the glass
    const w = 50 + hash(i * 3.1) * 90, h = 120 + hash(i * 5.7) * 260, top = 1560 - h;
    x.fillRect(cx, top, w, h);
    if (hash(i * 9.2) > 0.45) { x.beginPath(); x.moveTo(cx - 4, top); x.lineTo(cx + w / 2, top - 70 - hash(i) * 120); x.lineTo(cx + w + 4, top); x.fill(); }  // spire
    cx += w * (0.7 + hash(i * 1.3) * 0.5);
  }
  x.filter = 'none';
  for (let i = 0; i < 46; i++) {                                         // a few warm lit windows in the town
    const wx = 100 + hash(i * 4.4) * 880, wy = 1330 + hash(i * 7.7) * 220;
    x.fillStyle = `rgba(255,${170 + hash(i) * 50 | 0},90,${0.35 + hash(i * 2.2) * 0.4})`; x.fillRect(wx, wy, 6, 9);
  }
  const wall = mk(), y = wall.getContext('2d');                          // dark stone wall with the opening cut out
  const sg = y.createLinearGradient(0, 0, 0, H); sg.addColorStop(0, '#0C0908'); sg.addColorStop(0.7, '#1A1210'); sg.addColorStop(1, '#0A0706'); y.fillStyle = sg;
  y.beginPath(); y.rect(0, 0, W, H); archPath(y); y.fill('evenodd');
  y.save(); y.beginPath(); y.rect(0, 0, W, H); archPath(y); y.clip('evenodd');   // ashlar courses, only on the stone
  y.strokeStyle = 'rgba(255,220,180,0.035)'; y.lineWidth = 2;
  for (let r = 0, yy = 40; yy < H; r++, yy += 96) { y.beginPath(); y.moveTo(0, yy); y.lineTo(W, yy); y.stroke();
    for (let xx = (r % 2) * 90; xx < W; xx += 180) { y.beginPath(); y.moveTo(xx, yy); y.lineTo(xx, yy + 96); y.stroke(); } }
  y.restore();
  y.strokeStyle = '#120D0B'; y.lineWidth = 34; y.beginPath(); archPath(y); y.stroke();          // moulding around the opening
  y.strokeStyle = 'rgba(255,200,150,0.10)'; y.lineWidth = 3; y.beginPath(); archPath(y, { ...ARCH, l: ARCH.l + 17, r: ARCH.r - 17, R: ARCH.R - 17 }); y.stroke();
  y.fillStyle = '#100B09'; y.fillRect(529, 1000, 22, 570);                                       // centre mullion
  y.lineWidth = 20; y.strokeStyle = '#100B09'; y.beginPath(); y.arc(540, 420, 118, 0, TAU); y.stroke();   // rose window ring
  for (let k = 0; k < 6; k++) { const a = k * TAU / 6; y.beginPath(); y.arc(540 + Math.cos(a) * 62, 420 + Math.sin(a) * 62, 46, 0, TAU); y.lineWidth = 9; y.stroke(); }  // six foils
  y.fillStyle = '#1C1411'; y.fillRect(60, 1556, 960, 34);                                       // stone sill
  RW = { city, wall };
}
function rainwindow(g, t) {
  if (!V) { calm(g, t); return; }                                      // drawn for 9:16 only
  if (!RW) rwLayers();
  const wa = SP.warm_at ?? 1e9, w = ss(seg(t, wa, wa + 4));              // 0 = night, 1 = warm gold
  const fl = (SP.flashes || []).reduce((m, f) => t < f ? m : Math.max(m, Math.exp(-(t - f) * 9) + 0.6 * (t > f + 0.13 ? Math.exp(-(t - f - 0.13) * 11) : 0)), 0);
  vgrad(g, [[0, '#070A16'], [0.45, '#141A2E'], [0.8, '#272238'], [1, '#120E18']]);      // night sky
  g.globalAlpha = w; vgrad(g, [[0, '#2A1630'], [0.45, '#7A3E3A'], [0.78, '#F2B26C'], [1, '#3A1E18']]); g.globalAlpha = 1;   // warm sky
  if (w > 0) glow(g, 540, 1420, 700, '#FFC27A', 0.45 * w);              // gold light rising behind the town
  if (fl > 0) { g.fillStyle = `rgba(200,215,255,${Math.min(0.75, fl * 0.7)})`; g.fillRect(0, 0, W, H); }
  g.drawImage(RW.city, 0, 0);
  g.save(); g.strokeStyle = `rgba(185,195,225,${0.28 * (1 - 0.7 * w)})`; g.lineWidth = 2;            // rain outside, softer once warm
  for (let i = 0; i < 220; i++) {
    const sp = 1400 + hash(i * 1.9) * 900, len = 40 + hash(i * 3.3) * 60, x0 = hash(i * 7.1) * (W + 200) - 100;
    const yy = (hash(i * 2.3) * H + t * sp) % (H + 200) - 100, xx = x0 + yy * 0.1;
    g.beginPath(); g.moveTo(xx, yy); g.lineTo(xx + len * 0.1, yy + len); g.stroke();
  }
  g.restore();
  g.save(); g.beginPath(); archPath(g); g.clip();                        // water on the glass
  for (let i = 0; i < 150; i++) {                                        // resting drops
    const x = 100 + hash(i * 5.3) * 880, y = 200 + hash(i * 8.9) * 1360, r = 2 + hash(i * 3.7) * 5;
    g.fillStyle = 'rgba(10,12,20,0.35)'; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
    g.fillStyle = `rgba(230,235,255,${0.35 + 0.3 * w})`; g.beginPath(); g.arc(x - r * 0.3, y - r * 0.35, r * 0.35, 0, TAU); g.fill();
  }
  for (let i = 0; i < 16; i++) {                                         // drops sliding down, leaving a trail
    const x = 120 + hash(i * 6.6) * 840, sp = 60 + hash(i * 4.1) * 140, y = 200 + ((t * sp + hash(i * 9.9) * 1400) % 1400);
    const tr = g.createLinearGradient(0, y - 160, 0, y); tr.addColorStop(0, 'rgba(200,210,240,0)'); tr.addColorStop(1, 'rgba(200,210,240,0.35)');
    g.strokeStyle = tr; g.lineWidth = 3; g.beginPath(); g.moveTo(x, y - 160); g.lineTo(x + Math.sin(i) * 6, y); g.stroke();
    g.fillStyle = 'rgba(235,240,255,0.7)'; g.beginPath(); g.arc(x + Math.sin(i) * 6, y, 5, 0, TAU); g.fill();
  }
  const sh = g.createLinearGradient(160, 200, 920, 1500); sh.addColorStop(0.3, 'rgba(255,255,255,0)'); sh.addColorStop(0.5, 'rgba(255,255,255,0.04)'); sh.addColorStop(0.7, 'rgba(255,255,255,0)');
  g.fillStyle = sh; g.fillRect(0, 0, W, H);                              // faint sheen on the glass
  g.restore();
  g.drawImage(RW.wall, 0, 0);
  if (fl > 0) { g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = `rgba(120,140,200,${fl * 0.12})`; g.fillRect(0, 0, W, H); g.restore(); }   // lightning catches the stone
  const fk = 0.85 + 0.15 * Math.sin(t * 17) * Math.sin(t * 7.3 + 1), cx = 250, cy = 1395;   // candle flicker
  g.save(); g.globalCompositeOperation = 'lighter'; glow(g, cx, cy - 20, 620, '#FF9A40', (0.16 + 0.12 * w) * fk); g.restore();
  const cg = g.createLinearGradient(cx - 30, 0, cx + 30, 0); cg.addColorStop(0, '#B89A78'); cg.addColorStop(0.5, '#EAD8BC'); cg.addColorStop(1, '#8C7258');
  g.fillStyle = cg; g.fillRect(cx - 30, 1410, 60, 148);                  // candle body
  g.fillStyle = '#2A1A10'; g.fillRect(cx - 2, 1392, 4, 20);              // wick
  g.save(); g.translate(cx + Math.sin(t * 9) * 2, 1392); g.scale(1, fk);  // flame
  const fg = g.createRadialGradient(0, -10, 2, 0, -14, 34); fg.addColorStop(0, '#FFFBE8'); fg.addColorStop(0.4, '#FFD27A'); fg.addColorStop(1, 'rgba(255,140,40,0)');
  g.fillStyle = fg; g.beginPath(); g.moveTo(0, -62); g.quadraticCurveTo(18, -16, 0, 6); g.quadraticCurveTo(-18, -16, 0, -62); g.fill(); g.restore();
  vignette(g, 0.55);
}
// spec.image_focus: {x, y} 0..1 = which part of the photo stays in frame when cropping (0.5 = centre)
// spec.dim: darkening 0..1 (default 0.38) · spec.scrim: true or a y in px = soft dark band behind the text
function image(g, t, overlay = false) {
  if (!IMG) { calm(g, t); return; }
  const z = SP.zoom ?? 0.06, k = 1.02 + z * (t / DUR) + 0.01 * pulse(t), ir = IMG.width / IMG.height;
  let dw = W * k, dh = dw / ir; if (dh < H * k) { dh = H * k; dw = dh * ir; }
  const f = SP.image_focus || {}, fx = f.x ?? 0.5, fy = f.y ?? 0.5;
  const x = clamp(W / 2 - fx * dw, W - dw, 0), y = clamp(H / 2 - fy * dh, H - dh, 0) + Math.sin(t * 0.15) * 6;
  g.save(); g.globalAlpha = overlay ? 0.55 : 1; g.drawImage(IMG, x, y, dw, dh); g.restore();
  g.fillStyle = `rgba(0,0,0,${SP.dim ?? 0.38})`; g.fillRect(0, 0, W, H);
  scrim(g);
  if (!overlay) vignette(g, 0.45);
}
function scrim(g) {                                       // soft dark band behind the text
  if (!SP.scrim) return;
  const sy = typeof SP.scrim === 'number' ? SP.scrim : (V ? 760 : H * 0.5), gr = g.createLinearGradient(0, sy - 420, 0, sy + 360);
  const c0 = SP.text_dark ? '255,255,255' : '0,0,0', k = SP.text_dark ? 0.55 : 0.5;   // light band for dark text on bright photos
  gr.addColorStop(0, `rgba(${c0},0)`); gr.addColorStop(0.45, `rgba(${c0},${k})`); gr.addColorStop(0.62, `rgba(${c0},${k})`); gr.addColorStop(1, `rgba(${c0},0)`);
  g.fillStyle = gr; g.fillRect(0, sy - 420, W, 780);
}
// look 'matte': no background of its own; only darkening layers, composited over real footage later
function matte(g, t) {
  g.fillStyle = `rgba(0,0,0,${SP.dim ?? 0.12})`; g.fillRect(0, 0, W, H);  // light dim keeps the text readable
  scrim(g); vignette(g, 0.4);
}

// ── audio-reactive spectrum: a ring around the art (cosmic) or bars along the bottom (other looks) ──
function visualizer(g, t) {
  const sp = spectrum(t); if (!sp) return;
  const n = sp.length, a = seg(t, 0.5, 1.5);
  g.save(); g.globalAlpha = a; g.shadowColor = PAL.accent; g.shadowBlur = 14;
  if (SP.look === 'cosmic') {
    const r0 = L.art / 2 + 22;
    for (let i = 0; i < n * 2; i++) {                       // mirrored ring
      const v = sp[i < n ? i : 2 * n - 1 - i] / 100, ang = i / (n * 2) * TAU - Math.PI / 2, len = 6 + v * L.art * 0.32;
      g.strokeStyle = rgba(i % 2 ? A2() : PAL.accent, 0.55 + 0.45 * v); g.lineWidth = V ? 6 : 5;
      g.beginPath(); g.moveTo(W / 2 + Math.cos(ang) * r0, L.artCy + Math.sin(ang) * r0); g.lineTo(W / 2 + Math.cos(ang) * (r0 + len), L.artCy + Math.sin(ang) * (r0 + len)); g.stroke();
    }
  } else {
    const bw = (W - 160) / n, y0 = V ? 1660 : H - 40;
    for (let i = 0; i < n; i++) { const v = sp[i] / 100, h = 4 + v * (V ? 160 : 120); g.fillStyle = rgba(i % 2 ? A2() : PAL.accent, 0.5 + 0.5 * v); rr(g, 80 + i * bw + 2, y0 - h, bw - 4, h, 3); g.fill(); }
  }
  g.restore();
}

// ── text ──
// greedy wrap at width mw; "\n" in the text forces a break
function wrapAt(g, text, mw) {
  const out = [];
  for (const para of text.split('\n')) { let cur = ''; for (const w of para.split(' ')) { const nx = cur ? cur + ' ' + w : w; if (g.measureText(nx).width > mw && cur) { out.push(cur); cur = w; } else cur = nx; } out.push(cur); }
  return out;
}
// balanced wrap: the narrowest width that keeps the same line count, so no single word sits alone on the last line
function wrapLines(g, text, px, wt, fam, maxW) {
  g.save(); g.font = font(px, wt, fam);
  const n = wrapAt(g, text, maxW).length; let lo = maxW * 0.4, hi = maxW;
  if (n > 1) for (let i = 0; i < 14; i++) { const mid = (lo + hi) / 2; if (wrapAt(g, text, mid).length > n) lo = mid; else hi = mid; }
  const out = wrapAt(g, text, n > 1 ? hi : maxW); g.restore(); return out;
}
function drawWords(g, t, c, y0, px, wt, fam, light) {
  const lines = wrapLines(g, c.text, px, wt, fam, W - (V ? 160 : 360)), lh = px * 1.32, out = 1 - seg(t, c.t1, c.t1 + 0.4); let wi = 0;
  lines.forEach((ln, li) => {
    const y = y0 + (li - (lines.length - 1) / 2) * lh;
    g.save(); g.font = font(px, wt, fam); const lw = g.measureText(ln).width; g.restore();
    let x = W / 2 - lw / 2;
    for (const w of ln.split(' ')) {
      const tw0 = c.words === false ? c.t0 : c.t0 + wi * (c.stagger ?? 0.12);
      const a = seg(t, tw0, tw0 + 0.35) * out * (c.alpha ?? 1), rise = (1 - eo(seg(t, tw0, tw0 + 0.45))) * 18;
      const isAcc = c.accent && w.replace(/[^\p{L}\p{N}]/gu, '').toLowerCase() === c.accent.toLowerCase();
      g.save(); g.font = font(px, wt, fam); const ww = g.measureText(w + ' ').width;
      g.globalAlpha = a; g.textBaseline = 'alphabetic';
      g.shadowColor = light ? 'rgba(255,255,255,.6)' : 'rgba(0,0,0,.65)'; g.shadowBlur = 18;
      const accCol = SP.accent_color === 'accent2' ? A2() : PAL.accent;      // a lighter accent reads better on photos
      g.fillStyle = isAcc ? accCol : (c.color || (light ? '#1A1420' : '#FFFFFF'));
      if (isAcc) { g.shadowColor = rgba(accCol, 0.9); g.shadowBlur = 28; }
      g.fillText(w, x, y + rise); g.restore();
      x += ww; wi++;
    }
  });
}
const famFor = (c, def = 'serif') => c.font || (/[ऀ-ॿ]/.test(c.text) ? 'deva' : def);
const wtFor = (f, c) => (c && c.wt) || ({ serif: 600, devaSerif: 400, bold: 400, sketch: 700, editorial: 400 }[f] ?? 700);   // c.wt overrides
// spec.texts: [{t0, t1, text, size?, y?, font?, accent?, words?, stagger?}]
function cards(g, t) {
  const light = SP.look === 'light' || !!SP.text_dark;   // spec.text_dark: ink text for bright, airy photos
  for (const c of SP.texts || []) {
    if (t < c.t0 - 0.05 || t > c.t1 + 0.4) continue;
    const f = famFor(c); drawWords(g, t, c, c.y ?? L.textY[SP.look === 'cosmic' ? 'cosmic' : 'other'], (c.size || 64) * L.ts, wtFor(f, c), f, light);
  }
}
// spec.title_card: {title, subtitle?, t0?, t1?}: song title at the start of a full video
function titleCard(g, t) {
  const c = SP.title_card; if (!c) return;
  const t0 = c.t0 ?? 0.6, t1 = c.t1 ?? 6, a = Math.min(seg(t, t0, t0 + 0.8), 1 - seg(t, t1 - 0.8, t1)); if (a <= 0) return;
  const y = SP.look === 'cosmic' ? L.textY.cosmic - (V ? 40 : 30) : H * 0.46, light = SP.look === 'light';
  B.text(g, c.title, W / 2, y + (1 - eo(seg(t, t0, t0 + 1))) * 20, (V ? 84 : 76), 600, light ? '#1A1420' : '#FFFFFF', 'center', 'serif', a, 0.35);
  if (c.subtitle) B.text(g, c.subtitle, W / 2, y + (V ? 70 : 60), V ? 34 : 30, 500, PAL.accent, 'center', 'mono', a * seg(t, t0 + 0.5, t0 + 1.2), 0.6);
}
// lyrics (the creator's own songs only): current line + next line dimmed
function lyrics(g, t) {
  if (!LYR.length) return;
  let i = -1; for (let k = 0; k < LYR.length; k++) if (LYR[k].t <= t) i = k;
  if (i < 0) return;
  const cur = LYR[i], nxt = LYR[i + 1], end = Math.min(nxt ? nxt.t : cur.t + 6, cur.t + 8);
  if (!cur.text) return;
  const light = SP.look === 'light', px = (V ? 60 : 52), f = famFor(cur, 'serif');
  drawWords(g, t, { t0: cur.t, t1: end - 0.25, text: cur.text, stagger: Math.min(0.18, (end - cur.t) * 0.5 / Math.max(1, cur.text.split(' ').length)) }, L.lyrY, px, wtFor(f), f, light);
  if (nxt && nxt.text && nxt.t - t < 3) B.text(g, nxt.text, W / 2, L.lyrY + px * (V ? 1.7 : 1.5), px * 0.6, 500, light ? 'rgba(26,20,32,.45)' : 'rgba(255,255,255,.38)', 'center', 'serif', seg(t, cur.t + 0.3, cur.t + 0.8));
}
