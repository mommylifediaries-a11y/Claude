// Somvar aur Chandra — painted scenes (scenes/*.jpg), slow camera, live moons and light, word-by-word text.
import { Impasto } from './engine/impasto.js';
import { Ref, paintRef } from './engine/plate.js';

export const W = 1080, H = 1920;
export const PW = 1188, PH = 2112, CX = PW / 2;
const K = PW / 1152;                       // scene picture pixels -> plate units
const PI = Math.PI, TAU = PI * 2;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const seg = (t, a, b) => clamp((t - a) / (b - a));
const ss = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const eo = t => 1 - Math.pow(1 - clamp(t), 3);
const lerp = (a, b, t) => a + (b - a) * t;
const hash = n => { n = Math.sin(n * 127.1 + 311.7) * 43758.5453; return n - Math.floor(n); };
const P = (x, y) => [x * K, y * K];        // a point given in picture pixels

// ------------------------------------------------------------------ timeline (film seconds; the voice starts at VO_AT)
// text kinds: lead (small italic), main (large), big, roman (small italic under a title)
export const VO_AT = 0.4;
const JATA_MOON = P(560, 760), JATA_R = 300 * K;
export const SHOTS = [
  { id: 1, t0: 0.0, scene: 'jata', cam: p => ({ x: lerp(560, 640, ss(p)), y: lerp(980, 1120, ss(p)), zoom: lerp(1.1, 1.06, p) }),
    texts: [{ at: .4, y: .60, lines: [['lead', 'chaand ko mila'], ['main', 'hamesha ke liye'], ['main', '*mitne* ka shraap.']] }, { at: 4.1, y: .60, lines: [['lead', 'par ek bhagwan ne'], ['main', 'aisa hone'], ['main', '*nahi* diya.']] }] },
  { id: 2, t0: 6.7, scene: 'shiva', dy: 130, cam: p => ({ x: CX, y: lerp(1000, 1040, p), zoom: lerp(1.04, 1.0, p) }),
    texts: [{ at: .55, y: .18, title: 'mahadev', lines: [] }] },
  { id: 3, t0: 8.4, scene: 'sisters', dy: 230, cam: p => ({ x: CX, y: lerp(980, 1000, ss(p)), zoom: 1.0 }),
    texts: [{ at: .2, y: .17, lines: [['lead', 'Chandra ki shaadi:'], ['main', 'Daksha ki *27* betiyon se.']] }] },
  { id: 4, t0: 12.3, scene: 'starsky', cam: p => ({ x: CX, y: 1056, zoom: lerp(1.0, 1.04, p) }),
    texts: [{ at: .2, y: .18, lines: [['lead', 'aur ye 27 behenein?']] }, { at: 2.35, y: .18, lines: [['lead', 'aasmaan ke'], ['main', '*27 nakshatra*.']] }, { at: 4.6, y: .18, lines: [['lead', 'chaand aaj bhi har raat'], ['main', 'ek naye *nakshatra*'], ['main', 'ke ghar.']] }] },
  { id: 5, t0: 21.1, scene: 'couple', cam: p => ({ x: CX, y: lerp(1000, 1080, p), zoom: lerp(1.0, 1.06, p) }),
    texts: [{ at: .2, y: .18, lines: [['lead', 'par Chandra ka pyaar:'], ['main', 'sirf *Rohini*.']] }] },
  { id: 6, t0: 23.85, scene: 'court', dy: 280, cam: p => ({ x: CX, y: lerp(980, 1000, p), zoom: lerp(1.0, 1.03, p) }),
    texts: [{ at: .2, y: .175, lines: [['lead', 'baaki 26 behenein'], ['main', 'pita *Daksha* ke paas.']] }] },
  { id: 7, t0: 27.15, scene: 'curse', cam: p => ({ x: CX + 7 * Math.sin(p * 46) * seg(p, .35, .5) * (1 - seg(p, .5, .7)), y: lerp(1020, 1000, p), zoom: lerp(1.0, 1.05, p) }),
    texts: [{ at: .3, y: .165, title: 'shraap', lines: [] }, { at: 1.7, y: .31, lines: [['main', '*ghat-ghat* kar'], ['main', 'mit jaao!']] }] },
  { id: 8, t0: 31.3, scene: 'village', cam: p => ({ x: CX, y: lerp(1000, 1080, p), zoom: 1.02 }),
    texts: [{ at: .2, y: .30, lines: [['lead', 'raat dar raat,'], ['main', 'chaand *chhota*'], ['main', 'hota gaya.']] }] },
  { id: 9, t0: 34.5, scene: 'prabhas', dy: 150, cam: p => ({ x: lerp(560, 600, p), y: lerp(1100, 1040, p), zoom: lerp(1.0, 1.05, p) }),
    texts: [{ at: .3, y: .18, lines: [['lead', 'Prabhas Kshetra,'], ['main', 'Gujarat']] }, { at: 3.5, y: .18, lines: [['main', '*6 mahine* tapasya,'], ['lead', 'Mahamrityunjaya mantra.']] }] },
  { id: 10, t0: 42.3, scene: 'prabhas', dy: 150, reveal: 'prabhasShiva', cam: p => ({ x: 600, y: 1040, zoom: lerp(1.05, 1.0, ss(p)) }),
    texts: [{ at: .2, y: .18, x: .27, scale: .84, lines: [['lead', 'Shiv Purana:'], ['main', 'shraap mit nahi'], ['main', 'sakta tha...']] }, { at: 3.55, y: .18, x: .27, scale: .84, lines: [['lead', 'par Mahadev ne'], ['main', 'uska *ant*'], ['main', 'badal diya.']] }] },
  { id: 11, t0: 48.3, scene: 'starsky', cam: p => ({ x: CX, y: 1060, zoom: lerp(1.0, 1.04, p) }),
    texts: [{ at: .2, y: .18, lines: [['main', '15 din *ghatega*,']] }, { at: 1.7, y: .235, lines: [['main', '15 din *badhega*.']] }, { at: 3.7, y: .655, lines: [['lead', 'chaand mitega zaroor...'], ['main', 'par hamesha'], ['main', '*lautega*.']] }] },
  { id: 12, t0: 55.6, scene: 'somnath', cam: p => ({ x: CX, y: lerp(980, 1100, ss(p)), zoom: lerp(1.08, 1.0, ss(p)) }),
    texts: [{ at: .3, y: .64, lines: [['lead', 'jahaan Mahadev'], ['main', 'prakat hue:']] }, { at: 3.6, y: .64, title: 'somnath', lines: [['roman', 'Somnath: chaand ke naath']] }] },
  { id: 13, t0: 62.1, scene: 'jata', cam: p => ({ x: lerp(600, 560, p), y: lerp(1060, 980, p), zoom: lerp(1.04, 1.1, p) }),
    texts: [{ at: .3, y: .58, lines: [['lead', 'aur tab se Mahadev'], ['main', 'chaand ko'], ['main', 'sir par *dhaaran*'], ['main', 'karte hain.']] }] },
  { id: 14, t0: 66.0, scene: 'calendar', cam: p => ({ x: 577, y: lerp(990, 975, p), zoom: lerp(1.0, 1.04, p) }),
    texts: [{ at: .3, y: .225, dark: true, lines: [['big', 'MONDAY']] }, { at: 1.3, y: .40, dark: true, title: 'somvar', titleCol: '#a8321a', lines: [['roman', 'Somvaar']] }] },
  { id: 15, t0: 68.7, scene: 'city', cam: p => ({ x: CX + lerp(-20, 20, p), y: lerp(1000, 1060, p), zoom: lerp(1.04, 1.0, p) }),
    texts: [{ at: .7, y: .25, title: 'som', lines: [['main', 'Som = *chaand*']] }, { at: 2.55, y: .25, lines: [['lead', 'Somvaar:'], ['main', 'chaand ka *din*.']] }] },
  { id: 16, t0: 73.3, scene: 'temple', clip: 'temple', dy: 230, cam: p => ({ x: CX, y: lerp(980, 990, p), zoom: lerp(1.0, 1.02, p) }),
    texts: [{ at: .2, y: .16, lines: [['lead', 'us bhagwan ke naam,'], ['main', 'jisne diya *doosra mauka*.']] }] },
  { id: 17, t0: 77.8, scene: 'abhishek', clip: 'abhishek', dy: 260, cam: p => ({ x: CX, y: lerp(1000, 1030, p), zoom: lerp(1.0, 1.03, p) }),
    texts: [{ at: .3, y: .165, lines: [['lead', 'is *Somvar*,'], ['main', 'Shivling par *jal*.']] }, { at: 3.3, y: .165, x: .40, scale: .9, lines: [['lead', 'un Mahadev ke naam,'], ['main', 'jinhone chaand ko'], ['main', '*mitne* nahi diya.']] }] },
  { id: 18, t0: 84.75, scene: 'rooftop', cam: p => ({ x: CX, y: lerp(1060, 1010, p), zoom: lerp(1.0, 1.05, p) }),
    texts: [{ at: .3, y: .30, lines: [['lead', 'jab andhere din aayein,'], ['main', 'yaad rakhna:']] }, { at: 3.2, y: .30, lines: [['main', 'chaand ka shraap'], ['main', 'kabhi *khatam*'], ['main', 'nahi hua.']] }, { at: 5.8, y: .30, big: true, lines: [['lead', 'chaand bas'], ['main', '*laut* aata hai.']] }] },
  { id: 19, t0: 92.75, scene: 'window', cam: p => ({ x: CX, y: lerp(1130, 1150, p), zoom: lerp(1.0, 1.02, p) }),
    texts: [{ at: .3, y: .70, lines: [['lead', 'ye reel use bhejo'], ['main', 'jise yaad dilaana hai:']] }, { at: 2.9, y: .70, lines: [['main', 'andhere din'], ['main', '*hamesha* nahi rehte.']] }] },
  { id: 20, t0: 98.1, scene: 'shiva', dy: 130, cam: p => ({ x: CX, y: lerp(1040, 1000, p), zoom: 1.0 }),
    texts: [{ at: .2, y: .185, lines: [['big', '*follow* karo.']] }] },
  { id: 21, t0: 99.3, scene: 'jata', end: true, cam: p => ({ x: lerp(600, 580, p), y: lerp(1020, 960, p), zoom: lerp(1.04, 1.1, p) }),
    texts: [{ at: .15, y: .60, lines: [['lead', 'kyunki agle hafte,'], ['main', 'chaand *phir*'], ['main', 'ghatega.']] }] },
];
export const DUR = 104.0;
SHOTS.forEach((s, i) => { s.t1 = i < SHOTS.length - 1 ? SHOTS[i + 1].t0 : DUR; s.i = i; });
const XF = .55; // cross-dissolve between shots (s)
const TITLES = { mahadev: 'महादेव', shraap: 'श्राप', somnath: 'सोमनाथ', somvar: 'सोमवार', som: 'सोम' };
const CLIPS = { temple: 121, abhishek: 193 };   // frames at 24 fps
const SCENES = ['jata', 'shiva', 'sisters', 'starsky', 'couple', 'court', 'curse', 'village', 'prabhas', 'prabhasShiva', 'somnath', 'calendar', 'city', 'temple', 'abhishek', 'rooftop', 'window'];

// nakshatra ring + phase wheel geometry (plate units)
const NR = { x: CX, y: 1120, r: 440 }, WH = { x: CX, y: 970, r: 300 };

const loadImg = src => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => rej(new Error('missing ' + src)); i.src = src; });

// ------------------------------------------------------------------ setup
export async function setup(canvas, textCanvas) {
  const E = new Impasto(canvas, { W, H, ss: 2 });
  const gl = E.gl;
  const TX = textCanvas.getContext('2d'); textCanvas.width = W; textCanvas.height = H;
  const imgs = {};
  await Promise.all([...SCENES, 'moon'].map(async n => { imgs[n] = await loadImg(`scenes/${n}.${n === 'moon' ? 'png' : 'jpg'}`); }));
  const tex = {}; for (const n of SCENES) tex[n] = E.texture(imgs[n], 0);
  const cache = {};
  const title = (key, str, font, col) => cache['T' + key] || (cache['T' + key] = (() => {
    const R = new Ref(PW, 400, 1); R.text(str, PW / 2, 270, font, col, { maxR: 4, dir: 'edge', run: 0, hgt: 1.4, detail: .5 });
    const st = paintRef(R, { R: [8, 4, 2.2], T: 10, seed: 5, app: (x, y, lv) => x / PW * .8 + lv * .05 });
    return E.batch(st.data());
  })());
  const DEVA = '210px "Tiro Devanagari Hindi"';

  // -------- textures drawn on 2D canvases and re-uploaded each frame (moons, glows)
  const pool = []; let poolI = 0;
  function upload(c) {
    let t = pool[poolI++];
    if (!t) { t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); pool.push(t); poolI = pool.length; }
    gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c);
    return t;
  }
  const mk = n => { const c = document.createElement('canvas'); c.width = c.height = n; return c; };
  const MC = { 256: [mk(256), mk(256), mk(256)], 512: [mk(512), mk(512), mk(512)], 1024: [mk(1024), mk(1024), mk(1024)] };
  const DISC = .34;
  const DIM = mk(512); { const d = DIM.getContext('2d'); d.drawImage(imgs.moon, 0, 0, 512, 512); const id = d.getImageData(0, 0, 512, 512), q = id.data; for (let i = 0; i < q.length; i += 4) { const l = (q[i] + q[i + 1] + q[i + 2]) / 3 * .5; q[i] = l * .8; q[i + 1] = l * .85; q[i + 2] = l; } d.putImageData(id, 0, 0); }
  const tDim = E.texture(DIM, 0);          // disc radius as a fraction of the moon canvas
  // lit part of the disc: waning = lit on the left (phi 0 full .. PI new), waxing = mirrored
  function litPath(c, cx, cy, r, phi, waxing) {
    const k = Math.cos(phi);
    c.save(); c.translate(cx, cy); if (waxing) c.scale(-1, 1);
    c.beginPath(); c.arc(0, 0, r, -PI / 2, PI / 2, true);
    c.ellipse(0, 0, Math.max(.5, Math.abs(k) * r), r, 0, PI / 2, -PI / 2, k > 0);
    c.closePath(); c.restore();
  }
  // a moon at plate (x, y), radius r. o: waxing, alpha, grey (0..1), dark (earthshine 0..1), glow, flat (css colour: a printed crescent)
  function moon(x, y, r, phi, o = {}) {
    const a = o.alpha ?? 1; if (a <= 0.003) return;
    const N = r > 140 ? 1024 : r > 55 ? 512 : 256, [C, T, Mk] = MC[N], c = C.getContext('2d'), tc = T.getContext('2d'), mc = Mk.getContext('2d');
    const h = N / 2, R = N * DISC;
    const w = r / DISC, M = [1, 0, 0, 1, x - w / 2, y - w / 2], A = a * cur.A, lit = (1 + Math.cos(phi)) / 2;
    const put = (cv, al) => E.under(upload(cv), w, w, { ...cur.base, M, grey: 0, alpha: al });
    if (o.flat) { c.clearRect(0, 0, N, N); c.fillStyle = o.flat; litPath(c, h, h, R, phi, o.waxing); c.fill(); put(C, A); return; }
    const g = o.glow ?? 1, grey = o.grey || 0, dk = o.dark ?? .1;
    // the unlit face, very faint (earthshine)
    if (dk > 0) { const wd = 2 * r; E.under(tDim, wd, wd, { ...cur.base, M: [1, 0, 0, 1, x - r, y - r], grey: 0, alpha: A * dk }); }
    // the lit part: the painted moon cut to the phase, terminator slightly soft
    tc.clearRect(0, 0, N, N);
    tc.filter = grey ? `grayscale(${grey}) brightness(${1.12 - .5 * grey})` : 'brightness(1.12) contrast(1.06)';
    tc.drawImage(imgs.moon, h - R, h - R, 2 * R, 2 * R); tc.filter = 'none';
    mc.clearRect(0, 0, N, N); mc.filter = `blur(${Math.max(.6, R / 120)}px)`; mc.fillStyle = '#fff'; litPath(mc, h, h, R, phi, o.waxing); mc.fill(); mc.filter = 'none';
    tc.globalCompositeOperation = 'destination-in'; tc.drawImage(Mk, 0, 0); tc.globalCompositeOperation = 'source-over';
    // glow: the lit shape, blurred, laid under it
    if (g > 0) { c.clearRect(0, 0, N, N); c.filter = `blur(${R * .16}px)`; c.drawImage(Mk, 0, 0); c.drawImage(Mk, 0, 0); c.filter = 'none';
      c.globalCompositeOperation = 'source-in'; c.fillStyle = '#fff3dc'; c.fillRect(0, 0, N, N); c.globalCompositeOperation = 'source-over';
      put(C, A * g * (.5 + .25 * lit) * (1 - grey * .75)); }
    put(T, A);
  }
  // a soft glow sprite / a four-point star
  const GLOW = mk(256), STAR = mk(128);
  { const c = GLOW.getContext('2d'), g = c.createRadialGradient(128, 128, 0, 128, 128, 128); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.25, 'rgba(255,255,255,.45)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 256, 256); }
  { const c = STAR.getContext('2d'), g = c.createRadialGradient(64, 64, 0, 64, 64, 22); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128);
    c.fillStyle = 'rgba(255,255,255,.9)'; for (const [dx, dy] of [[1, 0], [0, 1]]) { c.beginPath(); c.moveTo(64 - dx * 62, 64 - dy * 62); c.lineTo(64 + dy * 3, 64 + dx * 3); c.lineTo(64 + dx * 62, 64 + dy * 62); c.lineTo(64 - dy * 3, 64 - dx * 3); c.closePath(); c.fill(); } }
  const tGlow = E.texture(GLOW, 0), tStar = E.texture(STAR, 0);
  function glow(x, y, r, col, a) { if (a <= .003) return; const w = r * 2; E.under(tGlow, w, w, { ...cur.base, M: [1, 0, 0, 1, x - r, y - r], grey: 1, reveal: 1e6, tint: col, alpha: a * cur.A }); }
  function star(x, y, s, a, col = [1.25, 1.1, .8]) { if (a <= .003) return; const w = 70 * s; E.under(tStar, w, w, { ...cur.base, M: [1, 0, 0, 1, x - w / 2, y - w / 2], grey: 1, reveal: 1e6, tint: col, alpha: a * cur.A }); }
  // grey=1 + tint: the underpainting shader turns the sprite to (luma * tint); tint values above 1 brighten

  // ------------------------------------------------------------ live animation per shot (drawn over the scene)
  const cur = { base: null, A: 1 };
  function live(sh, lt, t) {
    const id = sh.id;
    if (sh.scene === 'jata') {
      // the full moon wanes into Shiva's crescent (shot 1), stays a crescent (13), begins to wane again (21)
      const phi = id === 1 ? lerp(0, 2.3, ss(seg(lt, .6, 5.2))) : id === 13 ? 2.3 : lerp(2.3 * 0, 1.0, ss(seg(lt, 1.4, 4.6)));
      moon(JATA_MOON[0], JATA_MOON[1], JATA_R, phi, { dark: .07, glow: 1.1 });
      for (let i = 0; i < 9; i++) { const [x, y] = P(80 + hash(i) * 1000, 120 + hash(i + 9) * 1500); star(x, y, .35 + .25 * hash(i + 3), .55 * (.5 + .5 * Math.sin(lt * 2.2 + i * 1.7))); }
    }
    if (id === 3 || id === 5) for (let i = 0; i < 8; i++) { const [x, y] = P(60 + hash(i * 3) * 1030, 30 + hash(i + 5) * 260); star(x, y, .3 + .2 * hash(i), .6 * (.5 + .5 * Math.sin(lt * 2 + i * 2.1))); }
    if (id === 5) { const [x, y] = P(752, 800); glow(x, y, 230, [1.3, .62, .3], .35 + .15 * Math.sin(lt * 2.4)); }
    if (id === 4) {
      // the 27 nakshatras light up round the sky, then the moon walks from one to the next
      const k = lt < 4.6 ? -1 : Math.floor((lt - 4.6) / .32), fk = ((lt - 4.6) / .32) % 1;
      for (let i = 0; i < 27; i++) { const a = -PI / 2 + i * TAU / 27, x = NR.x + Math.cos(a) * NR.r, y = NR.y + Math.sin(a) * NR.r;
        const on = eo(seg(lt, .25 + i * .07, .55 + i * .07)), hot = i === ((k % 27) + 27) % 27 ? 1.5 : 1;
        glow(x, y, 46 * hot, [1.5, 1.15, .6], .55 * on); star(x, y, (1.0 + .12 * Math.sin(lt * 3 + i)) * hot, on, [1.6, 1.3, .75]); }
      const mk2 = k < 0 ? 0 : k + ss(clamp(fk * 2.2 - 1.2)), ma = -PI / 2 + mk2 * TAU / 27;
      moon(NR.x + Math.cos(ma) * NR.r, NR.y + Math.sin(ma) * NR.r, 58, .35, { alpha: eo(seg(lt, 2.4, 3.0)) });
    }
    if (id === 6) for (const [px, py] of [[273, 243], [879, 243]]) { const [x, y0] = P(px, py), y = y0 + sh.dy; glow(x, y, 70, [1.3, .9, .45], .3 + .08 * Math.sin(lt * 7 + px)); }
    if (id === 7) { const [x, y] = P(900, 450); moon(x, y, 95, lerp(0, .85, ss(seg(lt, 1.8, 4.0))), { grey: ss(seg(lt, 1.7, 3.2)), dark: .12 }); }
    if (id === 8) { const [x, y] = P(820, 360); moon(x, y, 90, lerp(.9, 2.6, seg(lt, 0, 3.2)), { dark: .1 }); }
    if (id === 9 || id === 10) {
      const x = 230 * K, y = 60 * K + 150, q = seg(lt, 3.5, 7.8) * 3;
      if (id === 9) moon(x, y, 52, 2.4 + .5 * Math.sin(q * TAU), { waxing: Math.cos(q * TAU) < 0, dark: .1 });
      else moon(x, y, 52, 2.6, { dark: .1, alpha: 1 - ss(seg(lt, .4, 1.6)) * .5 });
      const lx = 270 * K, ly = 627 * K + 150; glow(lx, ly, 46, [1.4, .95, .5], .45 + .12 * Math.sin(lt * 9) + .06 * Math.sin(lt * 23));
    }
    if (id === 11) {
      const rot = lt * .12;
      for (let i = 0; i < 12; i++) { const a = -PI / 2 + i * TAU / 12 + rot, x = WH.x + Math.cos(a) * WH.r, y = WH.y + Math.sin(a) * WH.r;
        const ph = i * TAU / 12, phi = ph <= PI ? ph : TAU - ph, waxing = ph > PI;   // full at the top, new at the bottom
        const on = eo(seg(lt, .15 + i * .09, .45 + i * .09)); moon(x, y, 62, phi, { waxing, alpha: on, dark: .1 }); }
    }
    if (id === 12) for (let i = 0; i < 16; i++) { const f = hash(i * 7), [x, y] = P(600 + (hash(i * 3) - .5) * (60 + f * 200), 1150 + f * 520); star(x, y, .25 + .2 * f, Math.max(0, Math.sin(lt * 3 + i * 2.3)) * .8, [1.2, 1.15, 1.05]); }
    if (id === 14) moon(577, 690, 44, 2.25, { flat: '#a8321a', alpha: eo(seg(lt, .5, 1.0)) });
    if (id === 15) { const [x, y] = P(850, 360 - 40 * seg(lt, 0, 4.6)); moon(x, y, 82, 0, { dark: 0 }); }
    if (id === 18) { const [x, y] = P(820, 340); moon(x, y, 88, lerp(2.4, 0, ss(seg(lt, 1.0, 6.6))), { waxing: true, dark: .1 }); }
    if (id === 19) { const [x, y] = P(880, 400); moon(x, y, 58, 2.2, { dark: .1 });
      for (let i = 0; i < 5; i++) { const f = ((i / 5) + lt * .3) % 1; const [sx, sy] = P(530 + Math.sin(f * 6 + i) * 12, 610 - f * 170); glow(sx, sy, 22 + f * 30, [1.1, 1.1, 1.1], .22 * Math.sin(f * PI)); } }
  }

  function scene(name, dy, A, tx = tex[name]) {
    if (dy) E.under(tx, PW, PH, { ...cur.base, M: [1, 0, 0, -1, 0, dy], grey: 0, alpha: A });   // mirrored sky fills the band above
    E.under(tx, PW, PH, { ...cur.base, M: [1, 0, 0, 1, 0, dy || 0], grey: 0, alpha: A });
  }
  // video clips (frames extracted to out/clips/<name>/f0001.jpg ..), one texture each, loaded as the frame is needed
  const clipTex = {}, clipAt = {};
  async function clipFrame(sh, lt) {
    const n = CLIPS[sh.clip], i = clamp(1 + Math.floor(Math.max(0, lt) * 24), 1, n);
    if (clipAt[sh.clip] === i) return;
    const img = await loadImg(`out/clips/${sh.clip}/f${String(i).padStart(4, '0')}.jpg`);
    let t = clipTex[sh.clip];
    if (!t) { t = clipTex[sh.clip] = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); }
    gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
    clipAt[sh.clip] = i;
  }
  function drawShot(sh, lt, t, A) {
    const p = clamp(lt / (sh.t1 - sh.t0)), c = sh.cam(p), z = c.zoom;
    const cam = { x: clamp(c.x, 540 / z, PW - 540 / z), y: clamp(c.y, 960 / z, PH - 960 / z), zoom: z };
    cur.base = { cam, t }; cur.A = A;
    scene(sh.scene, sh.dy, A, sh.clip && clipTex[sh.clip] ? clipTex[sh.clip] : tex[sh.scene]);
    if (sh.reveal) {
      // golden light rises from the sea, then Mahadev is there
      const k = ss(seg(lt, .9, 2.6)), fl = Math.sin(seg(lt, .2, 2.9) * PI);
      const gx = 840 * K, gy = 640 * K + (sh.dy || 0);
      glow(gx, gy + 300 * (1 - seg(lt, .2, 1.6)), 260 + 260 * fl, [1.4, 1.05, .55], .75 * fl);
      if (k > 0) E.under(tex[sh.reveal], PW, PH, { ...cur.base, M: [1, 0, 0, 1, 0, sh.dy || 0], grey: 0, alpha: A * k });
      glow(gx, gy - 60, 420, [1.3, 1.0, .5], .18 * k * (1 + .2 * Math.sin(lt * 2)));
    }
    live(sh, lt, t);
  }

  // ------------------------------------------------------------ text
  const GOLD = '#f4c35e', CREAM = '#fbf3e4';
  const FS = { lead: 72, main: 104, big: 146, roman: 66 }, FF = { lead: 'italic 500', main: '600', big: '600', roman: 'italic 500' };
  const LH = { lead: 86, main: 112, big: 156, roman: 78 };
  function drawText(block, tt, alphaAll, out) {
    let y = block.y * H, wi = 0;
    if (block.title) { out.titles.push({ b: title(block.title, TITLES[block.title], DEVA, block.titleCol || GOLD), y: y + 40, t0: block.t0 }); y += 200; }
    for (const [kind0, str] of block.lines) {
      const kind = block.big && kind0 === 'main' ? 'big' : kind0;
      TX.textAlign = 'left'; TX.textBaseline = 'alphabetic';
      let fs = FS[kind] * (block.scale || 1); TX.font = `${FF[kind]} ${fs}px "Cormorant Garamond"`;
      { const w0 = TX.measureText(str.replace(/\*/g, '')).width; if (w0 > 860) { fs *= 860 / w0; TX.font = `${FF[kind]} ${fs}px "Cormorant Garamond"`; } }
      const words = str.split(' '), plain = words.map(w => w.replace(/\*/g, ''));
      const sp = TX.measureText(' ').width, ws = plain.map(w => TX.measureText(w).width), tw = ws.reduce((a, b) => a + b, 0) + sp * (words.length - 1);
      const cxT = (block.x ?? .5) * W; let x = cxT - tw / 2, gold = false;
      words.forEach((w, i) => {
        if (w.startsWith('*')) gold = true;
        const a = eo(seg(tt, wi * .13, wi * .13 + .4)) * alphaAll;
        if (a > 0) {
          TX.save(); TX.globalAlpha = a; TX.fillStyle = block.dark ? (gold ? '#a8321a' : '#2a160e') : (gold ? GOLD : CREAM);
          TX.shadowColor = block.dark ? 'rgba(255,244,222,.95)' : 'rgba(4,4,14,.92)'; TX.shadowBlur = 26; TX.shadowOffsetY = block.dark ? 0 : 3;
          TX.fillText(plain[i], x, y + 14 * (1 - a)); TX.fillText(plain[i], x, y + 14 * (1 - a)); TX.restore();
        }
        if (/\*[.,:!?]*$/.test(w)) gold = false;
        x += ws[i] + sp; wi++;
      });
      out.boxes.push({ id: block.id + ':' + str, text: plain.join(' '), x0: cxT - tw / 2, y0: y - LH[kind] * .8, x1: cxT + tw / 2, y1: y + LH[kind] * .25 });
      y += LH[kind] * (block.scale || 1);
    }
  }
  function textsAt(sh, lt) {
    const act = [];
    sh.texts.forEach((b, i) => { if (lt < b.at) return; const later = sh.texts.find((c, j) => j > i && c.y === b.y && lt >= c.at); if (!later) act.push({ ...b, id: sh.id + '.' + i, t0: sh.t0 + b.at }); });
    return act;
  }

  // ------------------------------------------------------------ frame
  let lastBoxes = [];
  async function frame(t) {
    const k = SHOTS.findIndex(s => t >= s.t0 && t < s.t1), sh = SHOTS[k < 0 ? SHOTS.length - 1 : k], lt = t - sh.t0;
    if (sh.clip) await clipFrame(sh, lt);
    if (k > 0 && lt < XF && SHOTS[k - 1].clip) await clipFrame(SHOTS[k - 1], t - SHOTS[k - 1].t0);
    poolI = 0;
    E.begin([.04, .05, .1]);
    if (k > 0 && lt < XF) { const pv = SHOTS[k - 1]; drawShot(pv, t - pv.t0, t, 1); drawShot(sh, lt, t, ss(lt / XF)); }
    else drawShot(sh, lt, t, k === 0 ? ss(lt / .6) : 1);
    TX.clearRect(0, 0, W, H);
    const out = { titles: [], boxes: [] };
    const fadeOut = 1 - seg(lt, sh.t1 - sh.t0 - .18, sh.t1 - sh.t0);
    for (const b of textsAt(sh, lt)) drawText(b, t - b.t0, fadeOut, out);
    for (const ti of out.titles) E.draw(ti.b, { cam: { x: PW / 2, y: 200 - (ti.y - H / 2) / (W / PW), zoom: W / PW }, t, grey: 0, appear: ti.t0, appDur: .12, run: 0, alpha: fadeOut });
    lastBoxes = out.boxes;
    const post = { sat: 1.0, weave: .05 };
    if (sh.id === 7) post.expo = 1 - .14 * ss(seg(lt, 1.7, 3.2));
    if (sh.id === 10) post.expo = 1 + .18 * Math.max(0, Math.sin(seg(lt, .2, 2.6) * PI));
    if (sh.end) post.expo = 1 - .9 * ss(seg(lt, 3.9, 4.7));
    E.finish({ vig: .28, ...post });
  }
  frame.boxes = () => lastBoxes;
  return frame;
}
