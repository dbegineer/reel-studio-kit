import * as F from './film.js';
import * as B from './brand.js';
const g = document.getElementById('c').getContext('2d');
const sp = await (await fetch('spec.json')).json();
await B.loadBrand(sp.channel);
const load = async (u, kind) => { try { const r = await fetch(u); if (!r.ok) throw 0; return kind === 'json' ? await r.json() : await r.text(); } catch (e) { console.warn('could not load', u); return null; } };
let img = null;
if (sp.image) { try { img = new Image(); img.src = sp.image; await img.decode(); } catch (e) { console.warn('image failed, continuing without it', sp.image); img = null; } }
const bands = sp.bands ? await load(sp.bands, 'json') : null;
// lyrics: inline [{t, text}] or an .lrc file; times are song times, shifted by track_start
let lyr = [];
if (Array.isArray(sp.lyrics)) lyr = sp.lyrics;
else if (typeof sp.lyrics === 'string') {
  const txt = await load(sp.lyrics, 'text') || '';
  for (const line of txt.split(/\r?\n/)) for (const m of line.matchAll(/\[(\d+):(\d+(?:\.\d+)?)\]/g)) lyr.push({ t: +m[1] * 60 + +m[2], text: line.replace(/\[[^\]]*\]/g, '').trim() });
}
const off = sp.track_start || 0;
lyr = lyr.map(l => ({ ...l, t: l.t - off })).filter(l => l.t > -0.5 && l.t < sp.dur).sort((a, b) => a.t - b.t);
F.setSpec(sp, img, bands, lyr);
window.DUR = F.DUR;
window.EV = F.buildEvents();
window.render = t => F.renderFilm(g, t);
window.READY = true;
