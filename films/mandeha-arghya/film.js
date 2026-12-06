// Mandeha aur Surya Arghya — shots, cameras, layer animation, word-by-word text.
import { Impasto, Strokes, KNIFE, DAB, LINE, F, S, hex } from './engine/impasto.js';
import { Ref, paintRef, seedRng, rnd } from './engine/plate.js';
import { PW, PH, CX, CY, buildPlate, PLATES, reflection } from './plates.js';

export const W = 1080, H = 1920;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const seg = (t, a, b) => clamp((t - a) / (b - a));
const ss = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const eo = t => 1 - Math.pow(1 - clamp(t), 3);
const lerp = (a, b, t) => a + (b - a) * t;
const hash = n => { n = Math.sin(n * 127.1 + 311.7) * 43758.5453; return n - Math.floor(n); };
const rotM = (th, px, py) => { const c = Math.cos(th), s = Math.sin(th); return [c, s, -s, c, px - c * px + s * py, py - s * px - c * py]; };
const trM = (dx, dy, k = 1, px = 0, py = 0) => [k, 0, 0, k, px - k * px + dx, py - k * py + dy];

// ------------------------------------------------------------------ timeline (seconds; re-timed to the voice later)
// text kinds: lead (small italic), main (large), deva (Devanagari title), roman (small caps line under a title)
export const VO_AT = 0.4;   // the voiceover starts here; shot cuts follow its word timings
export const SHOTS = [
  { id: 1, t0: 0.0, plate: 'dawn', layers: ['climber'], cam: p => ({ x: CX, y: 1180 - 40 * p, zoom: 1 + .06 * p }),
    texts: [{ at: .4, y: .075, lines: [['lead', 'Har subah,'], ['main', 'rakshas *Suraj* ko'], ['main', 'nigalne aate hain.']] }] },
  { id: 2, t0: 6.7, plate: 'kitchen', layers: ['lotaK'], grey: true, cam: p => ({ x: CX - 30 + 60 * p, y: 1120, zoom: 1.02 + .05 * p }),
    texts: [{ at: .3, y: .07, lines: [['lead', 'unhe rokne ka hathiyaar'], ['main', 'aapke *kitchen*'], ['main', 'mein hai.']] }] },
  { id: 3, t0: 11.0, plate: 'night', layers: ['horde'], cam: p => ({ x: CX, y: lerp(980, 1100, ss(p)), zoom: 1.04 }),
    texts: [{ at: .3, y: .24, title: 'mandeha', lines: [['roman', 'the Mandeha']] }] },
  { id: 4, t0: 13.8, plate: 'curse', layers: ['dayDemon', 'nightDemon'], cam: p => ({ x: CX, y: CY, zoom: 1.0 + .02 * p }),
    texts: [{ at: 1.6, y: .465, lines: [['lead', 'Brahma ji ka *shraap*']], dark: true }, { at: 4.2, y: .30, dark: true, lines: [['main', 'din mein *marte*,']] }, { at: 5.6, y: .70, lines: [['main', 'raat ko *zinda*.']] }] },
  { id: 5, t0: 22.0, plate: 'clawSky', layers: ['bigClaw'], cam: p => ({ x: CX, y: lerp(1100, 1000, eo(p)), zoom: lerp(1.0, 1.1, eo(p)) }),
    texts: [{ at: .3, y: .855, lines: [['lead', 'isiliye har subah,'], ['main', 'ek *yudh*.']] }] },
  { id: 6, t0: 26.8, plate: 'ghat', cam: p => ({ x: CX + 20, y: lerp(1320, 1180, ss(p)), zoom: lerp(1.12, 1.0, ss(p)) }),
    texts: [{ at: .3, y: .09, lines: [['lead', 'lekin Surya dev ki'], ['main', 'raksha kaun'], ['main', 'karta hai?']] }, { at: 4.1, y: .09, lines: [['main', '*Aap aur hum.*']], big: true }] },
  { id: 7, t0: 32.5, plate: 'arghya', layers: ['lotaA'], cam: p => ({ x: CX, y: lerp(1300, 1100, ss(p)), zoom: lerp(1.0, 1.05, p) }),
    texts: [{ at: .3, y: .075, lines: [['lead', 'purab ki taraf mukh,'], ['main', 'taambe ke *lote*'], ['main', 'se jal']] }, { at: 7.2, y: .075, title: 'arghya', lines: [['roman', 'Surya Arghya']] }] },
  { id: 8, t0: 41.7, plate: 'vajra', layers: ['swarm'], cam: p => ({ x: CX, y: lerp(1100, 1000, p), zoom: lerp(1.0, 1.08, p) }),
    texts: [{ at: .3, y: .07, lines: [['lead', 'Vishnu Purana kehta hai,'], ['main', 'jal bane *vajra*.']] }] },
  { id: 9, t0: 48.1, plate: 'neglect', layers: ['lotaN', 'shadow'], grey: true, cam: p => ({ x: CX - 20 * p, y: lerp(1180, 1120, p), zoom: lerp(1.06, 1.0, p) }),
    texts: [{ at: .3, y: .47, lines: [['lead', 'jo ye nahi karta,'], ['main', 'woh apna *kartavya*'], ['main', 'nahi nibhata.']] }] },
  { id: 10, t0: 54.4, plate: 'balcony', relay: true, cam: p => ({ x: CX + 20, y: lerp(1120, 1060, p), zoom: lerp(1.0, 1.06, p) }),
    texts: [{ at: .3, y: .08, dark: true, lines: [['lead', 'aur ek *scientific* angle:']] }, { at: 2.6, y: .08, dark: true, lines: [['lead', 'subah ki dhoop:'], ['main', 'body clock,'], ['main', '*behtar neend*']] }] },
  { id: 11, t0: 64.2, plate: 'sill', layers: ['lotaS'], cam: p => ({ x: CX, y: 1150, zoom: 1.04 }),
    texts: [{ at: .3, y: .775, lines: [['main', '5 minute *dhoop*,'], ['lead', 'phone uthane se pehle.']] }, { at: 5.1, y: .775, lines: [['main', 'aur Surya ko'], ['main', '*jal* arpan.']] }] },
  { id: 12, t0: 72.35, plate: 'sleep', layers: ['peek'], cam: p => ({ x: CX, y: lerp(1080, 1000, p), zoom: lerp(1.0, 1.08, p) }),
    texts: [{ at: .2, y: .5, dark: true, lines: [['lead', 'us dost ko bhejo'], ['main', 'jo *dopahar* tak'], ['main', 'sota hai.']] }] },
  { id: 13, t0: 76.2, plate: 'eyes', layers: ['hands'], cam: p => ({ x: CX, y: lerp(1200, 1080, p), zoom: lerp(1.08, 1.0, p) }),
    texts: [{ at: .2, y: .31, lines: [['lead', 'kyunki Mandeha kal subah'], ['main', '*phir* lautenge.']] }] },
  { id: 14, t0: 79.3, plate: 'dawn', layers: ['climber'], end: true, cam: p => ({ x: CX, y: 1140, zoom: 1.08 }),
    texts: [{ at: .3, y: .07, lines: [['lead', 'follow karo:'], ['main', 'har *Sunday*,'], ['main', 'ek parampara'], ['lead', 'decoded.']] }] },
];
export const DUR = 87.2;
SHOTS.forEach((s, i) => { s.t1 = i < SHOTS.length - 1 ? SHOTS[i + 1].t0 : DUR; s.i = i; });
const APP = 1.0; // paint-over sweep length (s)

// ------------------------------------------------------------------ layer animation: returns draw options per layer
function layerOpts(name, sh, lt, t) {
  const p = lt / (sh.t1 - sh.t0);
  if (name === 'climber') {
    // rises out of the pile toward the sun (shot 1, 13); fully up and lunging (5); still (9, 14)
    let dy = 0;
    if (sh.id === 1 || sh.id === 13) dy = 300 * (1 - eo(seg(lt, .2, 3.6)));
    if (sh.id === 5) dy = -30 * Math.sin(seg(lt, .4, 2.4) * Math.PI);
    if (sh.id === 9) dy = 60;
    if (sh.id === 14) dy = 10 * Math.sin(lt * 1.3);
    return { M: trM(0, dy) };
  }
  if (name === 'lotaA') return { M: rotM(1.2 * ss(seg(lt, 4.4, 5.6)), 600, 880) };
  if (name === 'bigClaw') { const k = eo(seg(lt, 0, 2.6)); return { M: trM(-160 * (1 - k) + 14 * Math.sin(lt * 2.2), 300 * (1 - k) + 10 * Math.sin(lt * 3.1), 1 + .05 * k, 470, 1250) }; }
  if (name === 'lotaN') return { M: rotM(-1.62, 520, 1530) };
  if (name === 'shadow') { const k = ss(seg(lt, .5, 5.5)); return { M: trM(-110 * k, 10 * Math.sin(lt * 2)) }; }
  if (name === 'hands') return { M: trM(0, 520 * (1 - eo(seg(lt, .2, 1.8))) + 8 * Math.sin(lt * 3)) };
  if (name === 'peek') return { M: trM(0, 30 - 30 * eo(seg(lt, .3, 1.0)) + 6 * Math.sin(lt * 9)) };
  return {};
}

// ------------------------------------------------------------------ setup
export async function setup(canvas, textCanvas) {
  const E = new Impasto(canvas, { W, H, ss: 2 });
  const TX = textCanvas.getContext('2d'); textCanvas.width = W; textCanvas.height = H;
  const cache = {};
  const plate = name => cache[name] || (cache[name] = (() => { const b = buildPlate(name); return { b: E.batch(b.strokes.data()), data: b.strokes.data().slice(), tex: b.layer ? null : E.texture(b.ref.ctx.canvas), layer: b.layer }; })());
  // knife-laid titles
  const title = (key, str, font, col) => cache['T' + key] || (cache['T' + key] = (() => {
    const R = new Ref(PW, 400, 1); R.text(str, PW / 2, 270, font, col, { maxR: 4, dir: 'edge', run: 0, hgt: 1.4, detail: .5 });
    const st = paintRef(R, { R: [8, 4, 2.2], T: 10, seed: 5, app: (x, y, lv) => x / PW * .8 + lv * .05 });
    return E.batch(st.data());
  })());
  const DEVA = '210px "Tiro Devanagari Hindi"';

  // dynamic strokes ------------------------------------------------------
  const dyn = new Strokes(4096);
  // the arghya stream: knife strokes flowing from the lota mouth down to the river
  function stream(lt, from, toY, alpha = 1, k = 1) {
    const [x0, y0] = from, L = toY - y0;
    for (let i = 0; i < 26; i++) {
      const f = ((i / 26) + lt * .9) % 1, y = y0 + f * L, x = x0 + 34 * Math.sqrt(f) * k;
      const w = 16 - f * 6;
      dyn.push({ x, y, ang: Math.PI / 2 - .25 * (1 - f) * k, len: 46, wid: w, c: [1, .93, .7], c2: [1, .78, .45], type: KNIFE, seed: i * 7.3, alpha: alpha * (.8 + .2 * hash(i)), hgt: 1.3 });
    }
    for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (hash(i + Math.floor(lt * 8)) - .5) * 2.2, d = 20 + hash(i * 3 + Math.floor(lt * 8)) * 50; dyn.push({ x: x0 + 34 * k + Math.cos(a) * d, y: toY + Math.sin(a) * d * .5, len: 10, wid: 8, c: [1, .95, .8], type: DAB, seed: i, alpha: alpha * .8 }); }
  }
  // a lightning bolt as a chain of knife strokes (seeded jag)
  function bolt(x0, y0, x1, y1, seed, a) {
    let px = x0, py = y0; const n = 9;
    for (let i = 1; i <= n; i++) {
      const f = i / n, jx = i < n ? (hash(seed * 13 + i) - .5) * 120 : 0;
      const x = lerp(x0, x1, f) + jx, y = lerp(y0, y1, f);
      dyn.push({ x: (px + x) / 2, y: (py + y) / 2, ang: Math.atan2(y - py, x - px), len: Math.hypot(x - px, y - py) * 1.1, wid: 16, c: [1, .98, .82], c2: [1, .85, .4], type: KNIFE, seed: seed + i, alpha: a, hgt: 1.6 });
      px = x; py = y;
    }
  }
  // a layer whose strokes break apart (k>0) or gather from scatter (k<0)
  function scatter(pl, M, cutY, amt, dirx, diry, seed) {
    const d = pl.data, n = d.length / F, out = new Float32Array(d.length);
    out.set(d);
    for (let i = 0; i < n; i++) {
      const o = i * F, y = d[o + S.y];
      const m = clamp(amt * (1.4 - (y - cutY) / 400));   // the top breaks first
      if (m <= 0) continue;
      const h = hash(i * .37 + seed);
      out[o + S.x] += (dirx * (60 + h * 400) + (hash(i + 3) - .5) * 260) * m;
      out[o + S.y] += (diry * (80 + h * 360) - 120 * h) * m;
      out[o + S.ang] += m * (h - .5) * 3;
      out[o + S.len] *= 1 - m * .55; out[o + S.wid] *= 1 - m * .5;
      out[o + S.alpha] *= 1 - ss(m * 1.1 - .1);
    }
    return out;
  }

  // draw one shot at local time lt ----------------------------------------
  function drawShot(sh, lt, t, o = {}) {
    const p = clamp(lt / (sh.t1 - sh.t0));
    const c = sh.cam(p), cam = { x: c.x, y: c.y, zoom: c.zoom * (W / (PW / 1.1)) };
    const pl = plate(sh.plate);
    const inSweep = o.sweep && lt < APP;
    const base = { cam, t, grey: 1, reveal: -1e6 };
    if (sh.grey) base.reveal = 1e6;                      // the grey world
    if (sh.relay) { base.reveal = sh.t0 + .15; base.revDur = .35; }   // colour re-laid by the knife
    const ua = inSweep ? ss(lt / APP) : 1;
    E.under(pl.tex, PW, PH, { ...base, alpha: ua, revC: sh.relay ? [300, 1000, 1400] : undefined, reveal: sh.relay ? sh.t0 + .15 : base.reveal });
    E.draw(pl.b, { ...base, appear: inSweep ? sh.t0 : -1e6, appDur: .14 });
    dyn.clear();
    if (WATER[sh.plate]) { const [x, y0, y1, w0, w1, col] = WATER[sh.plate]; reflection(dyn, x, y0, y1, w0, w1, col, Math.floor(t * 8) + sh.id * 31); E.drawNow(dyn.data(), { ...base, run: 0 }); }
    for (const ln of sh.layers || []) {
      const L = plate(ln), lo = layerOpts(ln, sh, lt, t);
      let gr = { ...base };
      if (ln === 'lotaK') gr = { ...base, reveal: sh.t0 + 2.0, revDur: .5 };        // only the lota turns to colour
      if (ln === 'lotaS') gr = { ...base, reveal: -1e6 };
      let data = null;
      if (ln === 'dayDemon') data = scatter(L, null, 560 + 500 * ss(seg(lt, 4.2, 6.8)), ss(seg(lt, 4.2, 7.2)) * 1.0, 1, -1, 1);
      if (ln === 'nightDemon') data = scatter(L, null, 1560, 1 - ss(seg(lt, 5.4, 7.8)), -1, -1, 2);
      if (ln === 'swarm') data = swarm(L, lt);
      if (ln === 'horde') data = horde(L, lt);
      if (data) E.drawNow(data, { ...gr, ...lo, appear: inSweep ? sh.t0 : -1e6, appDur: .14, run: .4 });
      else E.draw(L.b, { ...gr, ...lo, appear: inSweep ? sh.t0 : -1e6, appDur: .14, run: .4 });
    }
    // per-shot dynamic paint
    dyn.clear();
    if (sh.id === 7) { const a = seg(lt, 5.5, 5.9); if (a > 0) stream(lt, [666, 852], 1584, a); }
    if (sh.id === 8) {
      for (let k = 0; k < 6; k++) { const th = 2.2 + k * .55, a = 1 - seg(lt, th + .18, th + .36); if (lt > th && a > 0) bolt(1010, 1640, SW[k][0], SW[k][1] + 40, k * 17, a); }
      stream(lt, [1010, 1660], 1680, 0, 1);
    }
    if (sh.plate === 'ghat' || sh.plate === 'balcony') birds(lt, sh.plate === 'ghat' ? [1100, 520] : [1150, 700]);
    if (sh.id === 13) for (let i = 0; i < 26; i++) { const x = 60 + hash(i) * 1060, y = 1150 + hash(i + 9) * 900, te = .2 + hash(i + 4) * 1.6, op = clamp((lt - te) / .25); if (op > 0) { const s = .7 + (y - 1150) / 900; for (const dx of [-1, 1]) dyn.push({ x: x + dx * 12 * s, y, ang: dx * .25, len: 13 * s, wid: 7 * s * op, c: [1, .45, .15], c2: [1, .8, .4], type: DAB, seed: i * 3 + dx, hgt: 1.3 }); } }
    if (dyn.n) E.drawNow(dyn.data(), { ...base, run: 0 });
    if (sh.relay === undefined && sh.grey === undefined) {}
  }
  // live water: the light on the water re-laid a few times a second
  const WATER = { dawn: [CX, 1196, 1520, 50, 200, [1, .78, .45]], ghat: [820, 1160, 1480, 40, 140, [1, .88, .6]], arghya: [CX, 1660, 1960, 160, 300, [1, .85, .55]], vajra: [CX, 1670, 1900, 70, 180, [1, .82, .5]], clawSky: [CX, 1510, 1880, 100, 260, [1, .75, .45]] };
  function birds(lt, [x0, y0]) { for (let i = 0; i < 5; i++) { const x = x0 - lt * 70 - i * 60 - hash(i) * 40, y = y0 + i * 24 + Math.sin(lt * 2 + i) * 8, fl = Math.sin(lt * 9 + i * 1.7) * .5; for (const sd of [-1, 1]) dyn.push({ x: x + sd * 9, y: y - fl * 4, ang: sd * (.45 + fl), len: 22, wid: 5, c: [.25, .18, .22], type: KNIFE, seed: i * 5 + sd, hgt: .8 }); } }
  function horde(L, lt) {
    const d = L.data, n = d.length / F, out = new Float32Array(d.length); out.set(d);
    const D = PLATES.horde._d;
    for (let i = 0; i < n; i++) { const o = i * F, x = d[o], y = d[o + 1]; let k = 0, best = 1e9; for (let j = 0; j < D.length; j++) { const q = D[j]; if (y > q.y + 8 || y < q.y - q.h * 1.6) continue; const dd = Math.abs(x - q.x) + Math.abs(y - (q.y - q.h * .5)) * .5; if (dd < best) { best = dd; k = j; } }
      const q = D[k], ph = lt * 5.5 + k * 1.3; out[o] += q.f * lt * 22 * q.s; out[o + 1] -= Math.abs(Math.sin(ph)) * 9 * q.s * clamp((q.y - y) / (q.h * .4)); }
    return out;
  }
  const SW = [[200, 520], [990, 470], [140, 1080], [1050, 1120], [380, 1380], [820, 1400]];
  function swarm(L, lt) {
    const d = L.data, n = d.length / F, out = new Float32Array(d.length); out.set(d);
    for (let i = 0; i < n; i++) {
      const o = i * F, x = d[o], y = d[o + 1];
      let k = 0, best = 1e9; SW.forEach(([sx, sy], j) => { const dd = Math.hypot(x - sx, y - sy - 40); if (dd < best) { best = dd; k = j; } });
      const th = 2.2 + k * .55 + .12, m = ss(seg(lt, th, th + .9));
      // creeping toward the sun before the hit
      const cx = SW[k][0], cy = SW[k][1], tx = CX - cx, ty = 860 - cy, tl = Math.hypot(tx, ty);
      const creep = 40 * seg(lt, 0, th);
      out[o] += tx / tl * creep; out[o + 1] += ty / tl * creep;
      if (m > 0) { const h = hash(i * .73 + k); const ax = (x - cx) + (h - .5) * 80, ay = (y - cy - 40) + (hash(i + 1) - .5) * 80, al = Math.hypot(ax, ay) + 1;
        out[o] += ax / al * (120 + h * 380) * m; out[o + 1] += ay / al * (120 + h * 380) * m + 160 * m * m;
        out[o + S.ang] += (h - .5) * 4 * m; out[o + S.len] *= 1 - .5 * m; out[o + S.alpha] *= 1 - ss(m * 1.2 - .2);
        // struck paint flashes gold
        const fl = Math.max(0, 1 - Math.abs(m - .15) * 5); for (const q of [5, 6, 7]) out[o + q] = lerp(out[o + q], [1, .8, .35][q - 5], fl);
      }
    }
    return out;
  }

  // text ------------------------------------------------------------------
  const GOLD = '#f4c35e', CREAM = '#fbf3e4';
  const FS = { lead: 72, main: 104, big: 146, roman: 66 }, FF = { lead: 'italic 500', main: '600', big: '600', roman: 'italic 500' };
  const LH = { lead: 86, main: 112, big: 156, roman: 78 };
  function drawText(block, tt, alphaAll, out) {
    let y = block.y * H, wi = 0;
    if (block.title) {
      const b = title(block.title, block.title === 'mandeha' ? 'मन्देह' : 'सूर्य अर्घ्य', DEVA, GOLD);
      // titles are laid by the knife: paint strokes into the WebGL canvas (drawn before finish())
      out.titles.push({ b, y: y + 40, t0: block.t0 });
      y += 200;
    }
    for (const [kind0, str] of block.lines) {
      const kind = block.big && kind0 === 'main' ? 'big' : kind0;
      TX.textAlign = 'left'; TX.textBaseline = 'alphabetic';
      let fs = FS[kind]; TX.font = `${FF[kind]} ${fs}px "Cormorant Garamond"`;
      { const w0 = TX.measureText(str.replace(/\*/g, '')).width; if (w0 > 1000) { fs *= 1000 / w0; TX.font = `${FF[kind]} ${fs}px "Cormorant Garamond"`; } }
      const words = str.split(' ');
      const plain = words.map(w => w.replace(/\*/g, ''));
      const sp = TX.measureText(' ').width, ws = plain.map(w => TX.measureText(w).width), tw = ws.reduce((a, b) => a + b, 0) + sp * (words.length - 1);
      let x = (W - tw) / 2, gold = false;
      words.forEach((w, i) => {
        const st = w.startsWith('*'); if (st) gold = true;
        const a = eo(seg(tt, wi * .13, wi * .13 + .4)) * alphaAll;
        if (a > 0) {
          TX.save(); TX.globalAlpha = a; TX.fillStyle = block.dark ? (gold ? '#a8321a' : '#2a160e') : (gold ? GOLD : CREAM);
          TX.shadowColor = block.dark ? 'rgba(255,240,215,.7)' : 'rgba(10,6,12,.75)'; TX.shadowBlur = 22; TX.shadowOffsetY = block.dark ? 0 : 3;
          TX.fillText(plain[i], x, y + 14 * (1 - a)); TX.restore();
        }
        if (w.endsWith('*') || w.endsWith('*.') || w.endsWith('*,') || w.endsWith('*:')) gold = false;
        x += ws[i] + sp; wi++;
      });
      out.boxes.push({ id: block.id + ':' + str, text: plain.join(' '), x0: (W - tw) / 2, y0: y - LH[kind] * .8, x1: (W + tw) / 2, y1: y + LH[kind] * .25, visibleAt: block.t0 + wi * .13 + .4 });
      y += LH[kind];
    }
  }
  function textsAt(sh, lt) {
    // the active blocks: a later block in the same slot (same y) replaces an earlier one
    const act = [];
    sh.texts.forEach((b, i) => { if (lt < b.at) return; const later = sh.texts.find((c, j) => j > i && c.y === b.y && lt >= c.at); if (!later) act.push({ ...b, id: sh.id + '.' + i, t0: sh.t0 + b.at }); });
    return act;
  }

  // frame -----------------------------------------------------------------
  let lastBoxes = [];
  function frame(t) {
    const k = SHOTS.findIndex(s => t >= s.t0 && t < s.t1), sh = SHOTS[k < 0 ? SHOTS.length - 1 : k], lt = t - sh.t0;
    E.begin([.1, .08, .1]);
    if (k > 0 && lt < APP) { const pv = SHOTS[k - 1]; drawShot(pv, pv.t1 - pv.t0 - .001, t); }
    drawShot(sh, lt, t, { sweep: k > 0 });
    // text
    TX.clearRect(0, 0, W, H);
    const out = { titles: [], boxes: [] };
    const fadeOut = 1 - seg(lt, sh.t1 - sh.t0 - .18, sh.t1 - sh.t0);
    for (const b of textsAt(sh, lt)) drawText(b, t - b.t0, fadeOut, out);
    for (const ti of out.titles) E.draw(ti.b, { cam: { x: PW / 2, y: 200 - (ti.y - H / 2) / (W / PW), zoom: W / PW }, t, grey: 0, appear: ti.t0, appDur: .12, run: 0, alpha: fadeOut });
    lastBoxes = out.boxes;
    const post = sh.grey ? { sat: .9, expo: .95 } : sh.id === 8 ? { expo: 1.05 + .15 * Math.max(0, Math.sin((lt - .25) * Math.PI * 2)), sat: 1.1 } : { sat: 1.05 };
    if (sh.id === 2) post.light = [-.8 + .5 * seg(lt, .5, 3), -.5, .6];
    E.finish({ vig: .3, ...post });
  }
  frame.boxes = () => lastBoxes;
  return frame;
}
