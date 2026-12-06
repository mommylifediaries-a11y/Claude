import { setup, DUR } from './film.js';
await Promise.all(['italic 500 50px "Cormorant Garamond"', '600 82px "Cormorant Garamond"', '170px "Tiro Devanagari Hindi"'].map(f => document.fonts.load(f, f.includes('Tiro') ? 'देवताओं को जानिए यम यमी पहली रात कल दिन और रात्रि देवी' : 'Aa')));
const draw = await setup(document.getElementById('c'), document.getElementById('t'));
window.DUR = DUR;
window.render = t => draw(t);
window.TEXTS = t => { draw(t); return draw.boxes().map(b => ({ id: b.id, text: b.text, x0: b.x0, y0: b.y0, x1: b.x1, y1: b.y1 })); };
await render(0); window.READY = true;
