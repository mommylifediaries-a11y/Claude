// Yama aur Yami — "Devtaon ko jaaniye". Painted scenes and clips (scenes/, out/clips/), cream pages with a
// mandala drawn live, a day-and-night wheel, slow camera, word-by-word text.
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
// text kinds: lead (small italic), main (large), big, roman (small italic under a title). dark: for cream pages / pale skies
export const VO_AT = 0.4;
const still = p => ({ x: CX, y: 1056, zoom: lerp(1.0, 1.03, p) });
export const SHOTS = [
  { id: 1, t0: 0.0, page: 'yama', s: p => lerp(.66, .6, ss(p)), ring: p => .5 * ss(p), cam: still,
    texts: [{ at: .2, y: .16, dark: true, lines: [['lead', 'mrityu ke devta...']] }, { at: 2.25, y: .215, dark: true, lines: [['main', 'khud marne wale'], ['main', '*pehle insaan* the.']] }] },
  { id: 2, t0: 5.2, page: 'yama', s: p => .6, ring: p => lerp(.5, 1, ss(seg(p, 0, .8))), cam: still,
    texts: [{ at: .1, y: .14, dark: true, title: 'jaaniye', lines: [] }, { at: 1.75, y: .14, dark: true, title: 'yam', lines: [['roman', 'aaj miliye *Yam* se']] }] },
  { id: 3, t0: 8.9, scene: 'path', clip: 'path', rate: .88, cam: p => ({ x: CX, y: lerp(1080, 1030, p), zoom: lerp(1.0, 1.05, p) }),
    texts: [{ at: .3, y: .17, lines: [['lead', 'srishti mein sabse pehle'], ['main', '*mrityu* unhi ki hui.']] }, { at: 3.3, y: .17, lines: [['lead', 'jis raaste se har aatma jaati hai...'], ['main', 'woh raasta'], ['main', '*sabse pehle* unhone khola.']] }] },
  { id: 4, t0: 17.4, scene: 'yamiday', clip: 'yamiday', rate: .72, cam: p => ({ x: CX, y: lerp(1100, 1020, ss(p)), zoom: lerp(1.0, 1.06, p) }),
    texts: [{ at: .3, y: .15, dark: true, lines: [['lead', 'par Yam apne peeche'], ['main', 'kisi ko *chhod* gaye.']] }, { at: 3.2, y: .15, dark: true, title: 'yami', titleCol: '#8a2a14', lines: [['roman', 'unki judwaan behen']] },
      { at: 5.6, y: .15, dark: true, lines: [['lead', 'us samay'], ['main', '*raat* hoti hi nahi thi.']] }, { at: 7.6, y: .15, dark: true, lines: [['main', 'bas ek din tha...'], ['lead', 'jo kabhi *khatam* nahi hota tha.']] }] },
  { id: 5, t0: 28.4, scene: 'gods', clip: 'gods', rate: .82, dy: 150, cam: p => ({ x: CX, y: lerp(1060, 1090, p), zoom: lerp(1.04, 1.0, p) }),
    texts: [{ at: .1, y: .15, dark: true, lines: [['lead', 'devta use samjhaane aaye.']] }, { at: 1.6, y: .15, dark: true, lines: [['lead', 'par woh har baar yahi kehti:']] }, { at: 3.6, y: .205, dark: true, lines: [['main', '"Yam toh *aaj hi*'], ['main', 'gaya hai."']] }] },
  { id: 6, t0: 34.0, scene: 'yamiclose', clip: 'yamiclose', rate: .78, cam: p => ({ x: CX, y: lerp(1020, 1080, p), zoom: lerp(1.0, 1.06, p) }),
    texts: [{ at: .1, y: .15, dark: true, lines: [['lead', 'aur woh sach keh rahi thi.']] }, { at: 1.7, y: .15, dark: true, lines: [['main', 'raat aayi hi nahi thi...']] }, { at: 3.3, y: .15, dark: true, lines: [['main', 'toh *aaj*,'], ['main', 'ab bhi *aaj* hi tha.']] }] },
  { id: 7, t0: 39.9, scene: 'yamiday', clip: 'sunset', rate: 1, cam: p => ({ x: CX, y: 1060, zoom: lerp(1.0, 1.03, p) }),
    texts: [{ at: .1, y: .15, dark: true, lines: [['lead', 'tab devtaon ne'], ['main', '*raat* banaayi.']] }, { at: 2.4, y: .15, title: 'pehliraat', lines: [['roman', 'pehli baar *sooraj* dooba']] }] },
  { id: 8, t0: 44.3, scene: 'yaminight', clip: 'dawn', rate: .74, cam: p => ({ x: CX, y: lerp(1060, 1040, p), zoom: lerp(1.03, 1.07, p) }),
    texts: [{ at: .1, y: .15, lines: [['lead', 'aur jab phir uga...']] }, { at: 1.45, y: .15, title: 'kal', lines: [['roman', 'pehli baar, *kal* aaya']] },
      { at: 3.4, y: .15, lines: [['lead', 'tab jaakar,'], ['main', 'Yami ka dukh'], ['main', '*sehne laayak* hua.']] }] },
  { id: 9, t0: 50.7, page: 'paper', wheel: true, cam: still,
    texts: [{ at: .1, y: .14, dark: true, lines: [['lead', 'isiliye Ved kehte hain:']] }, { at: 1.8, y: .14, dark: true, title: 'dinraat', titleCol: '#8a2a14', lines: [['main', '*dukh* ko ghis dete hain.'], ['roman', 'Yajurveda · Maitrayani Samhita']] }] },
  { id: 10, t0: 55.7, scene: 'today', clip: 'today', rate: 1, dy: 150, cam: p => ({ x: CX, y: lerp(1000, 1060, p), zoom: lerp(1.0, 1.05, p) }),
    texts: [{ at: .1, y: .15, lines: [['lead', 'agar aapke mann mein bhi'], ['main', 'koi *aaj* atka hai...']] }, { at: 2.9, y: .15, lines: [['lead', 'use aaj raat hi'], ['main', 'chhodna zaroori nahi.']] },
      { at: 5.2, y: .15, lines: [['main', '*raaton* ko apna kaam'], ['main', 'karne dijiye.']] }] },
  { id: 11, t0: 63.2, scene: 'ratri', clip: 'ratri', rate: .8, dy: 200, cam: p => ({ x: CX, y: lerp(1000, 1060, p), zoom: lerp(1.0, 1.05, p) }),
    texts: [{ at: .1, y: .15, lines: [['lead', 'aur woh raat,'], ['main', 'jo ek behen ke *aansuon*'], ['main', 'ke liye bani...']] }, { at: 3.3, y: .15, lines: [['lead', 'khud ek devi hain:']] },
      { at: 4.75, y: .15, title: 'ratri', lines: [['roman', 'raat ki devi']] }] },
  { id: 12, t0: 69.1, page: 'ratriround', end: true, s: p => lerp(.56, .52, p), ring: p => ss(seg(p, 0, .35)), cy: 1080, cam: still,
    texts: [{ at: .2, y: .12, dark: true, title: 'jaaniye', lines: [] }, { at: .5, y: .27, dark: true, lines: [['lead', 'agle hafte:']] }, { at: 2.3, y: .705, dark: true, title: 'ratridevi', titleCol: '#8a2a14', lines: [] },
      { at: 3.5, y: .27, dark: true, lines: [['main', '*follow* kijiye,'], ['roman', 'taaki chhoote nahi.']] }] },
];
export const DUR = 76.6;
SHOTS.forEach((s, i) => { s.t1 = i < SHOTS.length - 1 ? SHOTS[i + 1].t0 : DUR; s.i = i; });
const XF = .55; // cross-dissolve between shots (s)
const TITLES = { jaaniye: ['देवताओं को जानिए', 132], yam: ['यम', 230], yami: ['यमी', 210], pehliraat: ['पहली रात', 190], kal: ['कल', 230], dinraat: ['दिन और रात', 170], ratri: ['रात्रि', 220], ratridevi: ['रात्रि देवी', 170] };
const CLIPS = { path: 193, yamiday: 193, gods: 121, yamiclose: 121, sunset: 121, dawn: 121, today: 193, ratri: 121 };   // frames at 24 fps
const SCENES = ['path', 'yamiday', 'gods', 'yamiclose', 'yaminight', 'today', 'ratri'];
const PAGES = { yama: { c: [576, 1043], r: 545 }, ratriround: { c: [575, 1023], r: 540 } };
const PAPER = [233 / 255, 215 / 255, 187 / 255];

const loadImg = src => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => rej(new Error('missing ' + src)); i.src = src; });

// ------------------------------------------------------------------ setup
export async function setup(canvas, textCanvas) {
  const E = new Impasto(canvas, { W, H, ss: 2 });
  const gl = E.gl;
  const TX = textCanvas.getContext('2d'); textCanvas.width = W; textCanvas.height = H;
  const imgs = {};
  await Promise.all([...SCENES, ...Object.keys(PAGES)].map(async n => { imgs[n] = await loadImg(`scenes/${n}.jpg`); }));
  const tex = {}; for (const n of SCENES) tex[n] = E.texture(imgs[n], 0);
  const mk = (w, h = w) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };

  // cream paper: flat tone, soft fibres, a little darker at the edges
  const paper = mk(594, 1056);
  { const c = paper.getContext('2d'), [r, g, b] = PAPER.map(v => v * 255);
    c.fillStyle = `rgb(${r},${g},${b})`; c.fillRect(0, 0, 594, 1056);
    const id = c.getImageData(0, 0, 594, 1056), q = id.data;
    for (let y = 0; y < 1056; y++) for (let x = 0; x < 594; x++) { const i = (y * 594 + x) * 4, n = (hash(x * 1.3 + y * 7.1) - .5) * 7 + (hash(Math.floor(x / 9) + Math.floor(y / 3) * 91) - .5) * 4;
      const dx = (x - 297) / 297, dy = (y - 528) / 528, v = 1 - .06 * (dx * dx + dy * dy); q[i] = (q[i] + n) * v; q[i + 1] = (q[i + 1] + n) * v; q[i + 2] = (q[i + 2] + n) * v; }
    c.putImageData(id, 0, 0); }
  const tPaper = E.texture(paper, 0);
  // the roundels, cut out of their page with a soft edge
  const round = {};
  for (const [n, g] of Object.entries(PAGES)) {
    const R = g.r * 1.06, S = Math.ceil(R * 2), c = mk(S), x = c.getContext('2d');
    x.drawImage(imgs[n], g.c[0] - R, g.c[1] - R, S, S, 0, 0, S, S);
    const m = x.createRadialGradient(S / 2, S / 2, g.r * .99, S / 2, S / 2, R); m.addColorStop(0, 'rgba(0,0,0,1)'); m.addColorStop(1, 'rgba(0,0,0,0)');
    x.globalCompositeOperation = 'destination-in'; x.fillStyle = m; x.fillRect(0, 0, S, S);
    round[n] = { t: E.texture(c, 0), R, r: g.r };
  }

  const cache = {};
  const title = (key, col) => cache['T' + key + col] || (cache['T' + key + col] = (() => {
    const [str, px] = TITLES[key];
    const R = new Ref(PW, 400, 1); R.text(str, PW / 2, 270, `${px}px "Tiro Devanagari Hindi"`, col, { maxR: 4, dir: 'edge', run: 0, hgt: 1.4, detail: .5 });
    const st = paintRef(R, { R: [8, 4, 2.2], T: 10, seed: 5, app: (x, y, lv) => x / PW * .8 + lv * .05 });
    return E.batch(st.data());
  })());

  // -------- textures drawn on 2D canvases and re-uploaded each frame
  const pool = []; let poolI = 0;
  function upload(c) {
    let t = pool[poolI++];
    if (!t) { t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); pool.push(t); poolI = pool.length; }
    gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c);
    return t;
  }
  const GLOW = mk(256);
  { const c = GLOW.getContext('2d'), g = c.createRadialGradient(128, 128, 0, 128, 128, 128); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.25, 'rgba(255,255,255,.45)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 256, 256); }
  const tGlow = E.texture(GLOW, 0);
  const cur = { base: null, A: 1 };
  function glow(x, y, r, col, a) { if (a <= .003) return; const w = r * 2; E.under(tGlow, w, w, { ...cur.base, M: [1, 0, 0, 1, x - r, y - r], grey: 1, reveal: 1e6, tint: col, alpha: a * cur.A }); }

  // mandala drawn round a roundel: rings, a lotus of petals, dots, an eight-point star. p 0..1 = how much is drawn
  const MD = mk(1024);
  function mandala(cx, cy, rr, p, rot, a) {
    if (p <= 0 || a <= 0) return;
    const c = MD.getContext('2d'), h = 512, u = 512 / 1.42;           // u: roundel radius in canvas px
    c.clearRect(0, 0, 1024, 1024); c.save(); c.translate(h, h); c.rotate(rot);
    c.strokeStyle = 'rgba(128,76,24,.95)'; c.fillStyle = 'rgba(128,76,24,.95)'; c.lineCap = 'round';
    const arc = (r, q, lw) => { if (q <= 0) return; c.lineWidth = lw; c.beginPath(); c.arc(0, 0, r, -PI / 2, -PI / 2 + TAU * clamp(q)); c.stroke(); };
    arc(u * 1.04, seg(p, 0, .35), 6); arc(u * 1.075, seg(p, .05, .4), 3);
    const np = 24, pq = seg(p, .3, .75);
    for (let i = 0; i < np; i++) { const q = seg(pq * np - i, 0, 1); if (q <= 0) break;
      const a0 = i / np * TAU, a1 = (i + 1) / np * TAU, am = (a0 + a1) / 2, r0 = u * 1.08, r1 = u * (1.08 + .17 * q);
      c.lineWidth = 3.4; c.beginPath(); c.moveTo(Math.cos(a0) * r0, Math.sin(a0) * r0);
      c.quadraticCurveTo(Math.cos(am - .02) * r1 * 1.08, Math.sin(am - .02) * r1 * 1.08, Math.cos(am) * r1, Math.sin(am) * r1);
      c.quadraticCurveTo(Math.cos(am + .02) * r1 * 1.08, Math.sin(am + .02) * r1 * 1.08, Math.cos(a1) * r0, Math.sin(a1) * r0); c.stroke(); }
    arc(u * 1.3, seg(p, .55, .85), 2.6);
    const nd = 48, dq = seg(p, .6, .95);
    for (let i = 0; i < nd * dq; i++) { const a2 = i / nd * TAU - PI / 2; c.beginPath(); c.arc(Math.cos(a2) * u * 1.34, Math.sin(a2) * u * 1.34, 4.6, 0, TAU); c.fill(); }
    const sq = seg(p, .7, 1);
    if (sq > 0) { c.lineWidth = 2.6; c.globalAlpha = sq; for (let k = 0; k < 2; k++) { c.beginPath(); for (let i = 0; i <= 4; i++) { const a2 = i / 4 * TAU + k * PI / 4; const x = Math.cos(a2) * u * 1.4, y = Math.sin(a2) * u * 1.4; i ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); } }
    c.restore();
    const w = rr * 1.42 * 2;
    E.under(upload(MD), w, w, { ...cur.base, M: [1, 0, 0, 1, cx - w / 2, cy - w / 2], grey: 0, alpha: a * cur.A });
  }
  // the day-and-night wheel: half gold day, half indigo night with stars, turning; the sun and the moon go round it
  const WD = mk(1024);
  function wheel(cx, cy, R, lt, a) {
    const c = WD.getContext('2d'), h = 512, r = 250, rot = lt * .9;
    c.clearRect(0, 0, 1024, 1024); c.save(); c.translate(h, h);
    c.strokeStyle = 'rgba(122,74,30,.8)'; c.lineWidth = 2; c.beginPath(); c.arc(0, 0, r + 26, 0, TAU); c.stroke();
    c.lineWidth = 1; c.beginPath(); c.arc(0, 0, r + 150, 0, TAU); c.stroke();
    for (let i = 0; i < 36; i++) { const a2 = i / 36 * TAU; c.beginPath(); c.arc(Math.cos(a2) * (r + 26), Math.sin(a2) * (r + 26), 3, 0, TAU); c.fillStyle = 'rgba(122,74,30,.8)'; c.fill(); }
    c.rotate(rot);
    c.beginPath(); c.arc(0, 0, r, -PI / 2, PI / 2); c.closePath(); c.fillStyle = '#e8b24a'; c.fill();
    c.beginPath(); c.arc(0, 0, r, PI / 2, PI * 1.5); c.closePath(); c.fillStyle = '#1d2452'; c.fill();
    for (let i = 0; i < 26; i++) { const ang = PI / 2 + hash(i) * PI, d = 30 + hash(i + 9) * (r - 45); c.beginPath(); c.arc(Math.cos(ang) * d, Math.sin(ang) * d, 2 + 2 * hash(i + 3), 0, TAU); c.fillStyle = '#f6dc8e'; c.fill(); }
    for (let i = 0; i < 16; i++) { const ang = i / 16 * PI - PI / 2; c.strokeStyle = 'rgba(255,240,200,.55)'; c.lineWidth = 3; c.beginPath(); c.moveTo(Math.cos(ang) * 40, Math.sin(ang) * 40); c.lineTo(Math.cos(ang) * (r - 30), Math.sin(ang) * (r - 30)); c.stroke(); }
    c.strokeStyle = 'rgba(122,74,30,.9)'; c.lineWidth = 3; c.beginPath(); c.arc(0, 0, r, 0, TAU); c.stroke();
    c.rotate(-rot);
    // sun and moon on the outer ring
    const o = r + 150, sa = rot - PI / 2;
    const sx = Math.cos(sa) * o, sy = Math.sin(sa) * o, mx = -sx, my = -sy;
    let g = c.createRadialGradient(sx, sy, 0, sx, sy, 90); g.addColorStop(0, 'rgba(255,214,120,.9)'); g.addColorStop(1, 'rgba(255,214,120,0)'); c.fillStyle = g; c.beginPath(); c.arc(sx, sy, 90, 0, TAU); c.fill();
    c.fillStyle = '#e39a2a'; c.beginPath(); c.arc(sx, sy, 38, 0, TAU); c.fill();
    c.fillStyle = '#1d2452'; c.beginPath(); c.arc(mx, my, 40, 0, TAU); c.fill();
    c.fillStyle = PAPER_CSS; c.beginPath(); c.arc(mx + 16, my - 8, 36, 0, TAU); c.fill();
    c.restore();
    const w = R * 2;
    E.under(upload(WD), w, w, { ...cur.base, M: [1, 0, 0, 1, cx - w / 2, cy - w / 2], grey: 0, alpha: a * cur.A });
  }
  const PAPER_CSS = `rgb(${PAPER.map(v => Math.round(v * 255)).join(',')})`;

  // ------------------------------------------------------------ live animation per shot (drawn over the scene)
  function live(sh, lt, t) {
    const id = sh.id;
    if (id === 4 || id === 6) { const [x, y] = P(568, 119); glow(x, y + (sh.dy || 0), 150 + 18 * Math.sin(lt * 2.2), [1.3, 1.25, 1.05], .35); }
  }

  function scene(name, dy, A, tx = tex[name]) {
    if (dy) E.under(tx, PW, PH, { ...cur.base, M: [1, 0, 0, -1, 0, dy], grey: 0, alpha: A });   // mirrored sky fills the band above
    E.under(tx, PW, PH, { ...cur.base, M: [1, 0, 0, 1, 0, dy || 0], grey: 0, alpha: A });
  }
  function page(sh, lt, A) {
    const p = clamp(lt / (sh.t1 - sh.t0));
    E.under(tPaper, PW, PH, { ...cur.base, M: [1, 0, 0, 1, 0, 0], grey: 0, alpha: A });
    if (sh.wheel) { wheel(CX, 1190, 440, lt, eo(seg(lt, 0, .8))); return; }
    const R = round[sh.page], s = sh.s(p), cy = sh.cy || 1120, w = R.R * 2 * K * s;
    const rr = R.r * K * s;
    mandala(CX, cy, rr, sh.ring(p), lt * .03 + (sh.id === 12 ? 1 : 0), 1);
    glow(CX, cy, rr * 1.15, [1.25, 1.05, .7], .16 + .05 * Math.sin(lt * 1.6));
    E.under(R.t, w, w, { ...cur.base, M: [1, 0, 0, 1, CX - w / 2, cy - w / 2], grey: 0, alpha: A });
  }
  // video clips (frames extracted to out/clips/<name>/f0001.jpg ..), one texture each, loaded as the frame is needed
  const clipTex = {}, clipAt = {};
  async function clipFrame(sh, lt) {
    const n = CLIPS[sh.clip], i = clamp(1 + Math.floor(Math.max(0, lt) * (sh.rate || 1) * 24), 1, n);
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
    if (sh.page) page(sh, lt, A);
    else scene(sh.scene, sh.dy, A, sh.clip && clipTex[sh.clip] ? clipTex[sh.clip] : tex[sh.scene]);
    live(sh, lt, t);
  }

  // ------------------------------------------------------------ text
  const GOLD = '#f4c35e', CREAM = '#fbf3e4';
  const FS = { lead: 72, main: 104, big: 146, roman: 66 }, FF = { lead: 'italic 500', main: '600', big: '600', roman: 'italic 500' };
  const LH = { lead: 86, main: 112, big: 156, roman: 78 };
  function drawText(block, tt, alphaAll, out) {
    let y = block.y * H, wi = 0;
    if (block.title) { out.titles.push({ b: title(block.title, block.titleCol || (block.dark ? '#7a2316' : GOLD)), y: y + 40, t0: block.t0 }); y += 200 * Math.min(1, TITLES[block.title][1] / 200) + 10; }
    for (const [kind0, str] of block.lines) {
      const kind = block.big && kind0 === 'main' ? 'big' : kind0;
      TX.textAlign = 'left'; TX.textBaseline = 'alphabetic';
      let fs = FS[kind] * (block.scale || 1); TX.font = `${FF[kind]} ${fs}px "Cormorant Garamond"`;
      { const w0 = TX.measureText(str.replace(/\*/g, '')).width; if (w0 > 860) { fs *= 860 / w0; TX.font = `${FF[kind]} ${fs}px "Cormorant Garamond"`; } }
      const words = str.split(' '), plain = words.map(w => w.replace(/\*/g, ''));
      const sp = TX.measureText(' ').width, ws = plain.map(w => TX.measureText(w).width), tw = ws.reduce((a, b) => a + b, 0) + sp * (words.length - 1);
      const cxT = (block.x ?? .5) * W; let x = cxT - tw / 2, gold = false;
      words.forEach((w, i) => {
        if (w.startsWith('*') || w.startsWith('"*')) gold = true;
        const a = eo(seg(tt, wi * .13, wi * .13 + .4)) * alphaAll;
        if (a > 0) {
          TX.save(); TX.globalAlpha = a; TX.fillStyle = block.dark ? (gold ? '#a8321a' : '#2a160e') : (gold ? GOLD : CREAM);
          TX.shadowColor = block.dark ? 'rgba(255,244,222,.95)' : 'rgba(4,4,14,.92)'; TX.shadowBlur = 26; TX.shadowOffsetY = block.dark ? 0 : 3;
          TX.fillText(plain[i], x, y + 14 * (1 - a)); TX.fillText(plain[i], x, y + 14 * (1 - a)); TX.restore();
        }
        if (/\*[.,:!?"]*$/.test(w)) gold = false;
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
    if (sh.end) post.expo = 1 - .9 * ss(seg(lt, sh.t1 - sh.t0 - 1.0, sh.t1 - sh.t0 - .1));
    E.finish({ vig: sh.page ? .18 : .28, ...post });
  }
  frame.boxes = () => lastBoxes;
  return frame;
}
