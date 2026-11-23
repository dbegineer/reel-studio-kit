import * as F from './film.js';
import * as B from './brand.js';
const g = document.getElementById('c').getContext('2d');
const sp = await (await fetch('spec.json')).json();
await B.loadBrand(sp.channel);
let img = null;
if (sp.image) { try { img = new Image(); img.src = sp.image; await img.decode(); } catch (e) { console.warn('image failed, continuing without it', sp.image); img = null; } }
F.setSpec(sp, img);
window.DUR = F.DUR;
window.EV = F.buildEvents();
window.render = t => F.renderFilm(g, t);
window.READY = true;
