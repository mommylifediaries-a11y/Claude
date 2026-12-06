// Somvar aur Chandra — shots, cameras, live moons, layer animation, word-by-word text.
import { Impasto, Strokes, KNIFE, DAB, F, S } from './engine/impasto.js';
import { Ref, paintRef } from './engine/plate.js';
import { PW, PH, CX, CY, buildPlate, PLATES } from './plates.js';

export const W = 1080, H = 1920;
const PI = Math.PI, TAU = PI * 2;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const seg = (t, a, b) => clamp((t - a) / (b - a));
const ss = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const eo = t => 1 - Math.pow(1 - clamp(t), 3);
const lerp = (a, b, t) => a + (b - a) * t;
const hash = n => { n = Math.sin(n * 127.1 + 311.7) * 43758.5453; return n - Math.floor(n); };
const rotM = (th, px, py) => { const c = Math.cos(th), s = Math.sin(th); return [c, s, -s, c, px - c * px + s * py, py - s * px - c * py]; };
const trM = (dx, dy, k = 1, px = 0, py = 0) => [k, 0, 0, k, px - k * px + dx, py - k * py + dy];

// ------------------------------------------------------------------ timeline (film seconds; the voice starts at VO_AT)
// text kinds: lead (small italic), main (large), big, roman (small italic under a title)
export const VO_AT = 0.4;
export const SHOTS = [
  { id: 1, t0: 0.0, plate: 'jata', cam: p => ({ x: CX + 20, y: lerp(1120, 1060, p), zoom: lerp(1.0, 1.05, p) }),
    texts: [{ at: .4, y: .72, lines: [['lead', 'chaand ko mila'], ['main', 'hamesha ke liye'], ['main', '*mitne* ka shraap.']] }, { at: 4.1, y: .72, lines: [['lead', 'par ek bhagwan ne'], ['main', 'aisa hone'], ['main', '*nahi* diya.']] }] },
  { id: 2, t0: 6.7, plate: 'shiva', cam: p => ({ x: CX, y: 1070, zoom: lerp(1.12, 1.0, eo(p)) }),
    texts: [{ at: .55, y: .03, title: 'mahadev', lines: [] }] },
  { id: 3, t0: 8.4, plate: 'sisters', cam: p => ({ x: CX, y: lerp(1250, 1056, ss(p)), zoom: lerp(1.1, 1.0, ss(p)) }),
    texts: [{ at: .2, y: .06, lines: [['lead', 'Chandra ki shaadi:'], ['main', 'Daksha ki *27* betiyon se.']] }] },
  { id: 4, t0: 12.3, plate: 'nakshatra', cam: p => ({ x: CX, y: 1060, zoom: lerp(1.0, 1.04, p) }),
    texts: [{ at: .2, y: .08, lines: [['lead', 'aur ye 27 behenein?']] }, { at: 2.35, y: .08, lines: [['lead', 'aasmaan ke'], ['main', '*27 nakshatra*.']] }, { at: 4.6, y: .08, lines: [['lead', 'chaand aaj bhi har raat'], ['main', 'ek naye *nakshatra*'], ['main', 'ke ghar.']] }] },
  { id: 5, t0: 21.1, plate: 'couple', cam: p => ({ x: CX, y: lerp(1080, 1040, p), zoom: lerp(1.0, 1.06, p) }),
    texts: [{ at: .2, y: .09, lines: [['lead', 'par Chandra ka pyaar:'], ['main', 'sirf *Rohini*.']] }] },
  { id: 6, t0: 23.85, plate: 'court', cam: p => ({ x: CX, y: lerp(1080, 1020, p), zoom: lerp(1.0, 1.07, p) }),
    texts: [{ at: .2, y: .085, lines: [['lead', 'baaki 26 behenein'], ['main', 'pita *Daksha*'], ['main', 'ke paas.']] }] },
  { id: 7, t0: 27.15, plate: 'curse', cam: p => ({ x: CX + 6 * Math.sin(p * 40) * seg(p, .35, .5) * (1 - seg(p, .5, .7)), y: 1056, zoom: lerp(1.0, 1.05, p) }),
    texts: [{ at: .3, y: .035, title: 'shraap', lines: [] }, { at: 1.7, y: .34, lines: [['main', '*ghat-ghat* kar'], ['main', 'mit jaao!']] }] },
  { id: 8, t0: 31.3, plate: 'village', cam: p => ({ x: CX, y: lerp(1000, 1060, p), zoom: 1.02 }),
    texts: [{ at: .2, y: .77, lines: [['lead', 'raat dar raat,'], ['main', 'chaand *chhota*'], ['main', 'hota gaya.']] }] },
  { id: 9, t0: 34.5, plate: 'prabhas', cam: p => ({ x: CX, y: lerp(1100, 1060, p), zoom: lerp(1.0, 1.04, p) }),
    texts: [{ at: .3, y: .08, lines: [['lead', 'Prabhas Kshetra,'], ['main', 'Gujarat']] }, { at: 3.5, y: .08, lines: [['main', '*6 mahine* tapasya,'], ['lead', 'Mahamrityunjaya mantra.']] }] },
  { id: 10, t0: 42.3, plate: 'prabhas', layers: ['shivaFull'], cam: p => ({ x: CX, y: 1060, zoom: 1.04 }),
    texts: [{ at: .2, y: .07, lines: [['lead', 'Shiv Purana:'], ['main', 'shraap mit nahi'], ['main', 'sakta tha...']] }, { at: 3.55, y: .07, lines: [['lead', 'par Mahadev ne'], ['main', 'uska *ant*'], ['main', 'badal diya.']] }] },
  { id: 11, t0: 48.3, plate: 'wheel', cam: p => ({ x: CX, y: 1060, zoom: lerp(1.0, 1.04, p) }),
    texts: [{ at: .2, y: .085, lines: [['main', '15 din *ghatega*,']] }, { at: 1.7, y: .145, lines: [['main', '15 din *badhega*.']] }, { at: 3.7, y: .80, lines: [['lead', 'chaand mitega zaroor...'], ['main', 'par hamesha'], ['main', '*lautega*.']] }] },
  { id: 12, t0: 55.6, plate: 'somnath', cam: p => ({ x: CX, y: lerp(1000, 1080, ss(p)), zoom: lerp(1.08, 1.0, ss(p)) }),
    texts: [{ at: .3, y: .70, lines: [['lead', 'jahaan Mahadev'], ['main', 'prakat hue:']] }, { at: 3.6, y: .70, title: 'somnath', lines: [['roman', 'Somnath: chaand ke naath']] }] },
  { id: 13, t0: 62.1, plate: 'jata', cam: p => ({ x: CX + 20, y: lerp(1060, 1000, p), zoom: lerp(1.0, 1.08, p) }),
    texts: [{ at: .3, y: .72, lines: [['lead', 'aur tab se Mahadev'], ['main', 'chaand ko'], ['main', 'sir par *dhaaran*'], ['main', 'karte hain.']] }] },
  { id: 14, t0: 66.0, plate: 'calendar', cam: p => ({ x: CX, y: lerp(1000, 980, p), zoom: lerp(1.0, 1.04, p) }),
    texts: [{ at: .3, y: .21, dark: true, lines: [['big', 'MONDAY']] }, { at: 1.3, y: .40, dark: true, title: 'somvar', titleCol: '#a8321a', lines: [['roman', 'Somvaar']] }] },
  { id: 15, t0: 68.7, plate: 'city', cam: p => ({ x: CX + lerp(-20, 20, p), y: 1056, zoom: lerp(1.04, 1.0, p) }),
    texts: [{ at: .7, y: .23, title: 'som', lines: [['main', 'Som = *chaand*']] }, { at: 2.55, y: .23, lines: [['lead', 'Somvaar:'], ['main', 'chaand ka *din*.']] }] },
  { id: 16, t0: 73.3, plate: 'temple', layers: ['family'], cam: p => ({ x: CX, y: lerp(1080, 1040, p), zoom: lerp(1.0, 1.05, p) }),
    texts: [{ at: .2, y: .075, dark: true, lines: [['lead', 'us bhagwan ke naam,'], ['main', 'jisne diya'], ['main', '*doosra mauka*.']] }] },
  { id: 17, t0: 77.8, plate: 'abhishek', layers: ['lotaHand'], cam: p => ({ x: CX, y: lerp(1100, 1060, p), zoom: lerp(1.0, 1.04, p) }),
    texts: [{ at: .3, y: .80, lines: [['lead', 'is *Somvar*,'], ['main', 'Shivling par *jal*.']] }, { at: 3.3, y: .80, lines: [['lead', 'un Mahadev ke naam,'], ['main', 'jinhone chaand ko'], ['main', '*mitne* nahi diya.']] }] },
  { id: 18, t0: 84.75, plate: 'rooftop', cam: p => ({ x: CX, y: lerp(1100, 1040, p), zoom: lerp(1.0, 1.05, p) }),
    texts: [{ at: .3, y: .36, lines: [['lead', 'jab andhere din aayein,'], ['main', 'yaad rakhna:']] }, { at: 3.2, y: .36, lines: [['main', 'chaand ka shraap'], ['main', 'kabhi *khatam*'], ['main', 'nahi hua.']] }, { at: 5.8, y: .36, big: true, lines: [['lead', 'chaand bas'], ['main', '*laut* aata hai.']] }] },
  { id: 19, t0: 92.75, plate: 'window', cam: p => ({ x: CX, y: lerp(1060, 1030, p), zoom: lerp(1.0, 1.05, p) }),
    texts: [{ at: .3, y: .815, lines: [['lead', 'ye reel use bhejo'], ['main', 'jise yaad dilaana hai:']] }, { at: 2.9, y: .815, lines: [['main', 'andhere din'], ['main', '*hamesha* nahi rehte.']] }] },
  { id: 20, t0: 98.1, plate: 'shiva', cam: p => ({ x: CX, y: lerp(1000, 900, p), zoom: lerp(1.1, 1.25, p) }),
    texts: [{ at: .2, y: .84, dark: true, lines: [['big', 'follow karo.']] }] },
  { id: 21, t0: 99.3, plate: 'jata', end: true, cam: p => ({ x: CX + 20, y: 1120, zoom: lerp(1.05, 1.0, p) }),
    texts: [{ at: .15, y: .72, lines: [['lead', 'kyunki agle hafte,'], ['main', 'chaand *phir*'], ['main', 'ghatega.']] }] },
];
export const DUR = 104.0;
SHOTS.forEach((s, i) => { s.t1 = i < SHOTS.length - 1 ? SHOTS[i + 1].t0 : DUR; s.i = i; });
const APP = 1.0; // paint-over sweep length (s)
const TITLES = { mahadev: 'महादेव', shraap: 'श्राप', somnath: 'सोमनाथ', somvar: 'सोमवार', som: 'सोम' };

// nakshatra ring + phase wheel geometry
const NR = { x: CX, y: 1150, r: 470 }, WH = { x: CX, y: 1080, r: 380 };

// ------------------------------------------------------------------ layer animation
function layerOpts(name, sh, lt) {
  if (name === 'family') { const k = ss(seg(lt, 0, 4.5)); return { M: trM(0, -90 * k, 1 - .06 * k, CX, 1900) }; }
  if (name === 'lotaHand') return { M: rotM(-1.0 * ss(seg(lt, .2, 1.3)), 840, 700) };
  return {};
}

// ------------------------------------------------------------------ setup
export async function setup(canvas, textCanvas) {
  const E = new Impasto(canvas, { W, H, ss: 2 });
  const TX = textCanvas.getContext('2d'); textCanvas.width = W; textCanvas.height = H;
  const cache = {};
  const plate = name => cache[name] || (cache[name] = (() => { const b = buildPlate(name); return { b: E.batch(b.strokes.data()), data: b.strokes.data().slice(), tex: b.layer ? null : E.texture(b.ref.ctx.canvas), layer: b.layer }; })());
  const title = (key, str, font, col) => cache['T' + key] || (cache['T' + key] = (() => {
    const R = new Ref(PW, 400, 1); R.text(str, PW / 2, 270, font, col, { maxR: 4, dir: 'edge', run: 0, hgt: 1.4, detail: .5 });
    const st = paintRef(R, { R: [8, 4, 2.2], T: 10, seed: 5, app: (x, y, lv) => x / PW * .8 + lv * .05 });
    return E.batch(st.data());
  })());
  const DEVA = '210px "Tiro Devanagari Hindi"';

  const dyn = new Strokes(8192);
  // a live moon: phase phi 0 = full .. PI = new; waning = lit on the left, waxing = lit on the right
  function moon(x, y, r, phi, o = {}) {
    const step = Math.max(4, r / 13), waxing = !!o.waxing, a = o.alpha ?? 1, grey = o.grey || 0;
    const cphi = Math.cos(phi);
    // the dark face, faintly
    if (o.dark !== false) for (let yy = -r; yy <= r; yy += step * 1.4) for (let xx = -r; xx <= r; xx += step * 1.4) { if (xx * xx + yy * yy > r * r * .95) continue; dyn.push({ x: x + xx, y: y + yy, ang: .3, len: step * 2.2, wid: step * 1.6, c: [.1, .13, .26], type: KNIFE, seed: xx * 3 + yy, alpha: a * .55, hgt: .5 }); }
    for (let yy = -r; yy <= r; yy += step) for (let xx = -r; xx <= r; xx += step) {
      const jx = xx + (hash(xx * .7 + yy) - .5) * step * .5, jy = yy + (hash(yy * .9 - xx) - .5) * step * .5, d2 = jx * jx + jy * jy; if (d2 > r * r) continue;
      const u = jx / r, v = jy / r, t = cphi * Math.sqrt(Math.max(0, 1 - v * v));
      const lit = waxing ? u >= -t : u <= t; if (!lit) continue;
      const m = hash(Math.floor((jx + r) / (r * .32)) * 7 + Math.floor((jy + r) / (r * .3)) * 13) > .62 ? .82 : 1;
      const edge = Math.sqrt(d2) / r, b = (1.02 - .12 * edge) * m;
      let c = [1 * b, .97 * b, .86 * b]; if (o.col) c = o.col.map(q => q * b);
      if (grey) c = c.map(q => lerp(q, .52 * b, grey));
      dyn.push({ x: x + jx, y: y + jy, ang: (hash(xx + yy * 3) - .5) * 1.2, len: step * 1.7, wid: step * 1.15, c, c2: c.map(q => q * .92), type: KNIFE, seed: xx * 5 + yy * 2, alpha: a, hgt: 1.1 });
    }
  }
  function sparkle(x, y, s, a, col = [1, .9, .6]) { for (let k = 0; k < 2; k++) dyn.push({ x, y, ang: k * PI / 2 + PI / 4 * 0, len: 26 * s, wid: 5 * s, c: col, type: KNIFE, seed: x + k, alpha: a, hgt: .9 }); dyn.push({ x, y, len: 9 * s, wid: 9 * s, c: [1, 1, .9], type: DAB, seed: y, alpha: a }); }
  // pouring water: knife strokes flowing from (x0, y0) down to toY
  function stream(lt, x0, y0, toY, a = 1, drift = -30) {
    const L = toY - y0;
    for (let i = 0; i < 26; i++) { const f = ((i / 26) + lt * 1.1) % 1, y = y0 + f * L, x = x0 + drift * Math.sqrt(f);
      dyn.push({ x, y, ang: PI / 2 + .3 * (1 - f) * Math.sign(drift), len: 44, wid: 15 - f * 5, c: [.85, .93, 1], c2: [.6, .75, .9], type: KNIFE, seed: i * 7.3, alpha: a * (.75 + .25 * hash(i)), hgt: 1.3 }); }
  }
  // a layer that gathers from scattered paint (k = 0 scattered .. 1 whole)
  function gather(pl, k, seed) {
    const d = pl.data, n = d.length / F, out = new Float32Array(d.length); out.set(d); const m0 = 1 - k;
    for (let i = 0; i < n; i++) { const o = i * F, h = hash(i * .37 + seed), m = clamp(m0 * (1.3 - h * .6)); if (m <= 0) continue;
      out[o + S.x] += (hash(i + 3) - .5) * 700 * m; out[o + S.y] += (300 + h * 500) * m; out[o + S.ang] += m * (h - .5) * 3; out[o + S.len] *= 1 - m * .5; out[o + S.alpha] *= 1 - ss(m * 1.1 - .1); }
    return out;
  }

  // ------------------------------------------------------------ live paint per shot
  function live(sh, lt, t) {
    const id = sh.id;
    if (sh.plate === 'jata') {
      const phi = id === 1 ? lerp(0, 2.35, ss(seg(lt, .5, 4.6))) : id === 13 ? 2.35 : lerp(0, .7, ss(seg(lt, 1.6, 4.6)));
      moon(640, 860, 260, phi);
    }
    if (id === 4) {
      // stars of the ring appear one by one, the moon walks from house to house
      const k = lt < 4.6 ? -1 : Math.floor((lt - 4.6) / .32), fk = ((lt - 4.6) / .32) % 1;
      for (let i = 0; i < 27; i++) { const a = -PI / 2 + i * TAU / 27, x = NR.x + Math.cos(a) * NR.r, y = NR.y + Math.sin(a) * NR.r;
        const on = eo(seg(lt, .25 + i * .07, .55 + i * .07)), vis = i === ((k % 27) + 27) % 27 ? 1.6 : 1; if (on > 0) sparkle(x, y, (1 + .15 * Math.sin(lt * 3 + i)) * vis, on); }
      const mk = k < 0 ? 0 : k + ss(clamp(fk * 2.2 - 1.2)), ma = -PI / 2 + mk * TAU / 27;
      moon(NR.x + Math.cos(ma) * NR.r, NR.y + Math.sin(ma) * NR.r - 2, 62, .4, { alpha: eo(seg(lt, 2.4, 3.0)) });
    }
    if (id === 5) for (let i = 0; i < 18; i++) { const a = i / 18 * TAU + lt * .3, r = 150 + 20 * Math.sin(lt * 2 + i); dyn.push({ x: 790 + Math.cos(a) * r, y: 1016 + Math.sin(a) * r, len: 26, wid: 14, ang: a + PI / 2, c: [1, .6, .3], type: KNIFE, seed: i, alpha: .45 * ss(seg(lt, .8, 1.8)), hgt: .6 }); }
    if (id === 7) moon(880, 400, 120, lerp(0, .9, ss(seg(lt, 1.8, 4.0))), { grey: ss(seg(lt, 1.7, 3.2)) });
    if (id === 8) moon(600, 430, 96, lerp(1.0, 2.6, seg(lt, 0, 3.2)));
    if (id === 9) moon(240, 330, 66, 2.5 + .55 * Math.sin(seg(lt, 3.5, 7.8) * TAU * 3), { waxing: Math.cos(seg(lt, 3.5, 7.8) * TAU * 3) < 0 });
    if (id === 10) {
      moon(240, 330, 66, 2.6);
      const g = ss(seg(lt, .2, 1.4)), fade = 1 - ss(seg(lt, 2.4, 3.4));
      for (let i = 0; i < 30; i++) { const f = i / 30, y = 1320 - f * 900 * g; dyn.push({ x: 800 + (hash(i) - .5) * 60 * (1 - f), y, ang: PI / 2, len: 90, wid: lerp(60, 14, f) * g, c: [1, .95, .75], c2: [1, .8, .45], type: KNIFE, seed: i, alpha: g * fade * (1 - f * .5), hgt: .8 }); }
      for (let i = 0; i < 14; i++) { const a = i / 14 * TAU, r = 60 + 50 * g; dyn.push({ x: 800 + Math.cos(a) * r, y: 1320 + Math.sin(a) * r * .3, len: 40, wid: 10, ang: a, c: [1, .9, .6], type: KNIFE, seed: i + 40, alpha: g * fade * .8 }); }
    }
    if (id === 11) {
      const rot = lt * .12;
      for (let i = 0; i < 12; i++) { const a = -PI / 2 + i * TAU / 12 + rot, x = WH.x + Math.cos(a) * WH.r, y = WH.y + Math.sin(a) * WH.r;
        const ph = i * TAU / 12, phi = ph <= PI ? ph : TAU - ph, waxing = ph > PI;   // full at the top, new at the bottom
        const on = eo(seg(lt, .15 + i * .09, .45 + i * .09)); if (on > 0) moon(x, y, 64, phi, { waxing, alpha: on }); }
    }
    if (id === 14) moon(CX, 680, 46, 2.3, { col: [.66, .5, .26], dark: false, alpha: eo(seg(lt, .5, 1.0)) });
    if (id === 17) { const a = seg(lt, 1.15, 1.45); if (a > 0) { stream(lt, 732, 731, 960, a, -60);
      for (let i = 0; i < 22; i++) { const f = ((i / 22) + lt * .7) % 1, sd = i % 2 ? 1 : -1; dyn.push({ x: CX + sd * (60 + 150 * f) + (hash(i) - .5) * 40, y: 980 + f * 700, ang: PI / 2 - sd * .3 * (1 - f), len: 50, wid: 9, c: [.8, .88, .98], type: KNIFE, seed: i + 90, alpha: a * .7 * (1 - f * .6), hgt: 1.2 }); } } }
    if (id === 18) moon(900, 400, 86, lerp(2.3, 0, ss(seg(lt, 1.0, 6.4))), { waxing: true });
    if (id === 19) { moon(900, 480, 56, 2.2); for (let i = 0; i < 6; i++) { const f = ((i / 6) + lt * .35) % 1; dyn.push({ x: 655 + Math.sin(f * 7 + i) * 14, y: 800 - f * 140, len: 26, wid: 10, ang: PI / 2, c: [.95, .95, .98], type: KNIFE, seed: i, alpha: .35 * (1 - f), hgt: .4 }); } }
  }

  function drawShot(sh, lt, t, o = {}) {
    const p = clamp(lt / (sh.t1 - sh.t0));
    const c = sh.cam(p), cam = { x: c.x, y: c.y, zoom: c.zoom * (W / (PW / 1.1)) };
    const pl = plate(sh.plate);
    const inSweep = o.sweep && lt < APP;
    const base = { cam, t, grey: 1, reveal: -1e6 };
    E.under(pl.tex, PW, PH, { ...base, alpha: inSweep ? ss(lt / APP) : 1 });
    E.draw(pl.b, { ...base, appear: inSweep ? sh.t0 : -1e6, appDur: .14 });
    for (const ln of sh.layers || []) {
      const L = plate(ln), lo = layerOpts(ln, sh, lt);
      if (ln === 'shivaFull') { const k = ss(seg(lt, .9, 2.9)); if (k > 0) E.drawNow(gather(L, k, 3), { ...base, run: .4 }); continue; }
      E.draw(L.b, { ...base, ...lo, appear: inSweep ? sh.t0 : -1e6, appDur: .14, run: .4 });
    }
    dyn.clear(); live(sh, lt, t);
    if (WATER[sh.plate]) { const [x, y0, y1, w0, w1] = WATER[sh.plate]; shimmer(x, y0, y1, w0, w1, Math.floor(t * 8) + sh.id * 31); }
    if (dyn.n) E.drawNow(dyn.data(), { ...base, run: 0 });
  }
  // moonlight on water, re-laid a few times a second
  const WATER = { somnath: [900, 1540, 1760, 40, 140], prabhas: [240, 1260, 1600, 20, 90] };
  function shimmer(x, y0, y1, w0, w1, seed) { const n = Math.round((y1 - y0) / 12); for (let i = 0; i < n; i++) { const f = i / n, y = y0 + f * (y1 - y0), w = w0 + (w1 - w0) * f; if (hash(seed + i) < f * .4) continue; const xx = x + (hash(seed * 3 + i) - .5) * w, L = (16 + hash(i + seed) * 40) * (1 - f * .4); dyn.push({ x: xx, y, ang: 0, len: L, wid: 5 + hash(i) * 4, c: [.92, .94, 1], type: KNIFE, seed: i, alpha: .8 - f * .4, hgt: 1 }); } }

  // ------------------------------------------------------------ text
  const GOLD = '#f4c35e', CREAM = '#fbf3e4';
  const FS = { lead: 72, main: 104, big: 146, roman: 66 }, FF = { lead: 'italic 500', main: '600', big: '600', roman: 'italic 500' };
  const LH = { lead: 86, main: 112, big: 156, roman: 78 };
  function drawText(block, tt, alphaAll, out) {
    let y = block.y * H, wi = 0;
    if (block.title) {
      out.titles.push({ b: title(block.title, TITLES[block.title], DEVA, block.titleCol || GOLD), y: y + 40, t0: block.t0 });
      y += 200;
    }
    for (const [kind0, str] of block.lines) {
      const kind = block.big && kind0 === 'main' ? 'big' : kind0;
      TX.textAlign = 'left'; TX.textBaseline = 'alphabetic';
      let fs = FS[kind]; TX.font = `${FF[kind]} ${fs}px "Cormorant Garamond"`;
      { const w0 = TX.measureText(str.replace(/\*/g, '')).width; if (w0 > 1000) { fs *= 1000 / w0; TX.font = `${FF[kind]} ${fs}px "Cormorant Garamond"`; } }
      const words = str.split(' '), plain = words.map(w => w.replace(/\*/g, ''));
      const sp = TX.measureText(' ').width, ws = plain.map(w => TX.measureText(w).width), tw = ws.reduce((a, b) => a + b, 0) + sp * (words.length - 1);
      let x = (W - tw) / 2, gold = false;
      words.forEach((w, i) => {
        if (w.startsWith('*')) gold = true;
        const a = eo(seg(tt, wi * .13, wi * .13 + .4)) * alphaAll;
        if (a > 0) {
          TX.save(); TX.globalAlpha = a; TX.fillStyle = block.dark ? (gold ? '#a8321a' : '#2a160e') : (gold ? GOLD : CREAM);
          TX.shadowColor = block.dark ? 'rgba(255,240,215,.75)' : 'rgba(6,6,16,.8)'; TX.shadowBlur = 24; TX.shadowOffsetY = block.dark ? 0 : 3;
          TX.fillText(plain[i], x, y + 14 * (1 - a)); TX.restore();
        }
        if (/\*[.,:!?]*$/.test(w)) gold = false;
        x += ws[i] + sp; wi++;
      });
      out.boxes.push({ id: block.id + ':' + str, text: plain.join(' '), x0: (W - tw) / 2, y0: y - LH[kind] * .8, x1: (W + tw) / 2, y1: y + LH[kind] * .25 });
      y += LH[kind];
    }
  }
  function textsAt(sh, lt) {
    const act = [];
    sh.texts.forEach((b, i) => { if (lt < b.at) return; const later = sh.texts.find((c, j) => j > i && c.y === b.y && lt >= c.at); if (!later) act.push({ ...b, id: sh.id + '.' + i, t0: sh.t0 + b.at }); });
    return act;
  }

  // ------------------------------------------------------------ frame
  let lastBoxes = [];
  function frame(t) {
    const k = SHOTS.findIndex(s => t >= s.t0 && t < s.t1), sh = SHOTS[k < 0 ? SHOTS.length - 1 : k], lt = t - sh.t0;
    E.begin([.04, .05, .1]);
    if (k > 0 && lt < APP) { const pv = SHOTS[k - 1]; drawShot(pv, pv.t1 - pv.t0 - .001, t); }
    drawShot(sh, lt, t, { sweep: k > 0 });
    TX.clearRect(0, 0, W, H);
    const out = { titles: [], boxes: [] };
    const fadeOut = 1 - seg(lt, sh.t1 - sh.t0 - .18, sh.t1 - sh.t0);
    for (const b of textsAt(sh, lt)) drawText(b, t - b.t0, fadeOut, out);
    for (const ti of out.titles) E.draw(ti.b, { cam: { x: PW / 2, y: 200 - (ti.y - H / 2) / (W / PW), zoom: W / PW }, t, grey: 0, appear: ti.t0, appDur: .12, run: 0, alpha: fadeOut });
    lastBoxes = out.boxes;
    const post = { sat: 1.05 };
    if (sh.id === 7) post.expo = 1 - .12 * ss(seg(lt, 1.7, 3.2));
    if (sh.id === 10) post.expo = 1 + .2 * Math.max(0, Math.sin(seg(lt, .2, 2.6) * PI));
    E.finish({ vig: .3, ...post });
  }
  frame.boxes = () => lastBoxes;
  return frame;
}
