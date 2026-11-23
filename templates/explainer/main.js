import * as F from './film.js';
import * as B from './brand.js';
const g = document.getElementById('c').getContext('2d');
const cfg = await (await fetch('film.json')).json();          // {"channel": "learnaiwidaragorn"}
await B.loadBrand(cfg.channel);
const tm = await (await fetch('timing.json')).json();
F.setTiming(tm); B.buildSubs(tm.lines);
window.DUR = F.DUR;
window.EV = F.buildEvents();
window.render = t => F.renderFilm(g, t);
window.READY = true;
