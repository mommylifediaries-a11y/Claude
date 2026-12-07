// Doctor Explainer demo reel, v2. Draws frame t (seconds) on a 1080x1920 canvas.
// Every shot, caption and effect is timed to voice/take1.mp3 (see SCRIPT.md).
// v2 copies the reference's editing: B-roll panels slide down *behind* the cut-out
// doctor, real moving stock clips, whip slides, white flashes, red ink that
// spreads over the whole frame, a flipping calendar, cards that drop in.
const W = 1080, H = 1920, DUR = 74.2, FPS = 30;
const cv = document.getElementById('c');
const ctx = cv.getContext('2d');

// ---------- palette & brand (fictional) ----------
const BRAND = 'Udar Care';
const C = { green: '#1f4d3f', saffron: '#e8a33d', cream: '#f4efe7', ink: '#2b211b', red: '#d8342a' };

// ---------- assets ----------
const NAMES = ['doc-a', 'doc-b', 'b02', 'b03', 'b04', 'b05', 'b06', 'b08', 'b10', 'c1', 'c2', 'c3', 'kit'];
const CUTS = ['doc-a-cut', 'doc-b-cut'];
const IMG = {};
function loadImg(n, src) { return new Promise((res, rej) => { const i = new Image(); i.onload = () => { IMG[n] = i; res(); }; i.onerror = rej; i.src = src; }); }
const ready = Promise.all([
  ...NAMES.map(n => loadImg(n, 'assets/' + n + '.jpg')),
  ...CUTS.map(n => loadImg(n, 'assets/' + n + '.png')),
  document.fonts.load('100px Anton'), document.fonts.load('700 40px InterW'), document.fonts.load('400 40px InterW'),
  document.fonts.load('600 40px InterW'), document.fonts.load('800 40px InterW'),
]).then(() => { makeTextures(); document.body.dataset.ready = '1'; });

// ---------- stock clips (Mixkit, free licence; see CREDITS) ----------
// build.sh unpacks clips/<name>.mp4 to out/vf/<name>/0001.jpg... at 30 fps.
// d = clip length in seconds.
const CLIPS = { eat: { d: 2.4 }, pills: { d: 2.2 }, sofa: { d: 3.6 }, belly: { d: 2.8 }, spin: { d: 1.5 }, grab: { d: 4.6 }, bact: { d: 2.4 }, lying: { d: 2.2 } };
const VF = new Map(), WANT = new Set(), LAST = {};
const BLANK = (() => { const c = document.createElement('canvas'); c.width = 16; c.height = 9; const g = c.getContext('2d'); g.fillStyle = '#2a2a2a'; g.fillRect(0, 0, 16, 9); return c; })();
function vload(key) { const i = new Image(); i.src = 'out/vf/' + key + '.jpg'; VF.set(key, i); i.decode().catch(() => {}); return i; }
// frame of clip `name` at local time lt (holds the last frame past the end)
function vf(name, lt) {
  const n = Math.floor(CLIPS[name].d * FPS) - 2;
  const idx = Math.max(0, Math.min(n - 1, Math.floor(lt * FPS))) + 1;
  const key = name + '/' + String(idx).padStart(4, '0');
  const im = VF.get(key);
  if (im && im.complete && im.naturalWidth) { LAST[name] = im; return im; }
  WANT.add(key); if (!im) vload(key);
  return LAST[name] || BLANK;
}
// render.js calls this before each frame so every clip frame is decoded first
async function prepare(t) {
  WANT.clear(); drawFrame(t);
  await Promise.all([...WANT].map(k => (VF.get(k) || vload(k)).decode().catch(() => {})));
  if (VF.size > 500) for (const k of [...VF.keys()].slice(0, VF.size - 250)) VF.delete(k);
}

// ---------- maths ----------
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ease = k => (k = clamp(k), k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2);
const easeOut = k => 1 - Math.pow(1 - clamp(k), 3);
const easeIn = k => Math.pow(clamp(k), 2.2);
const back = k => { k = clamp(k); const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); };
const prog = (t, a, d) => clamp((t - a) / d);
function rng(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }
function pop(t, at, d = .32) { return back(prog(t, at, d)); }

// ---------- offscreen layers ----------
function layer() { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; }
const L1 = layer(), L2 = layer(), L3 = layer();
let GRAIN, SLATE;
function makeTextures() {
  GRAIN = document.createElement('canvas'); GRAIN.width = 512; GRAIN.height = 512;
  const g = GRAIN.getContext('2d'), d = g.createImageData(512, 512), r = rng(7);
  for (let i = 0; i < d.data.length; i += 4) { const v = r() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
  g.putImageData(d, 0, 0);
  SLATE = layer(); const s = SLATE.getContext('2d'); // charcoal ground behind cards and app screens
  s.fillStyle = '#1b1b1c'; s.fillRect(0, 0, W, H);
  const r2 = rng(11);
  for (let i = 0; i < 9000; i++) { s.fillStyle = `rgba(255,255,255,${r2() * 0.045})`; s.fillRect(r2() * W, r2() * H, 1 + r2() * 3, 1 + r2() * 3); }
  for (let i = 0; i < 40; i++) { s.fillStyle = `rgba(255,255,255,${0.012 + r2() * 0.02})`; s.beginPath(); s.ellipse(r2() * W, r2() * H, 80 + r2() * 260, 30 + r2() * 120, r2() * 3, 0, 7); s.fill(); }
  const v = s.createRadialGradient(W / 2, H / 2, 300, W / 2, H / 2, 1250); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.65)');
  s.fillStyle = v; s.fillRect(0, 0, W, H);
}

// ---------- drawing helpers ----------
// where an image lands when it covers rect (x,y,w,h), zoom z about focal point (fx,fy)
function fit(img, x, y, w, h, z = 1, fx = .5, fy = .5) {
  const s = Math.max(w / img.width, h / img.height) * z, iw = img.width * s, ih = img.height * s;
  let ox = x + w / 2 - fx * iw, oy = y + h / 2 - fy * ih;
  ox = Math.min(x, Math.max(x + w - iw, ox)); oy = Math.min(y, Math.max(y + h - ih, oy));
  return { ox, oy, iw, ih, at: (u, v) => [ox + u * iw, oy + v * ih] };
}
function cover(c, img, x, y, w, h, z = 1, fx = .5, fy = .5) {
  const f = fit(img, x, y, w, h, z, fx, fy);
  c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); c.drawImage(img, f.ox, f.oy, f.iw, f.ih); c.restore();
  return f;
}
function rrect(c, x, y, w, h, r) { c.beginPath(); c.roundRect(x, y, w, h, r); }
function shadowed(c, blur, oy, alpha, fn) { c.save(); c.shadowColor = `rgba(0,0,0,${alpha})`; c.shadowBlur = blur; c.shadowOffsetY = oy; fn(); c.restore(); }

// Bold condensed caption, typed on letter by letter like the reference.
// opts.align 'left' starts the lines at cx (the reference's top-left panel captions).
const TYPE_CPS = 30;
function caption(c, t, at, lines, cx, cy, size = 118, opts = {}) {
  if (t < at) return;
  const font = opts.font || 'Anton', lh = size * (opts.lh || 1.08);
  const total = lines.join('').length;
  const shown = Math.floor((t - at) * TYPE_CPS);
  const out = opts.out != null ? clamp(1 - (t - opts.out) / .18) : 1;
  if (out <= 0) return;
  c.save(); c.globalAlpha = out;
  c.font = `${opts.weight || ''} ${size}px ${font}`.trim(); c.textAlign = 'left'; c.textBaseline = 'middle';
  let used = 0;
  lines.forEach((ln, i) => {
    const y = opts.align === 'left' ? cy + i * lh : cy + (i - (lines.length - 1) / 2) * lh;
    const wFull = c.measureText(ln).width; let x = opts.align === 'left' ? cx : cx - wFull / 2;
    for (let j = 0; j < ln.length; j++) {
      const k = used + j; if (k > shown) break;
      const ch = ln[j], cw = c.measureText(ch).width;
      const fresh = k === shown && shown < total; // the letter arriving now flickers in smaller
      c.save();
      if (fresh) { c.globalAlpha *= .55; c.translate(x + cw / 2, y); c.scale(.8, .8); c.translate(-(x + cw / 2), -y); }
      c.shadowColor = 'rgba(0,0,0,.75)'; c.shadowBlur = 22; c.shadowOffsetY = 5;
      c.fillStyle = opts.color || '#fff'; c.fillText(ch, x, y);
      c.shadowBlur = 0; c.shadowOffsetY = 0;
      if (opts.stroke !== false) { c.lineWidth = 2; c.strokeStyle = 'rgba(0,0,0,.35)'; c.strokeText(ch, x, y); }
      c.restore();
      x += cw;
    }
    used += ln.length;
  });
  c.restore();
}

// ---------- presenter ----------
// A still of the stand-in doctor, kept alive with slow push-ins, a gentle handheld
// drift and a new framing on every cut. cut=true draws the cut-out (no background).
const DOC = { a: { img: 'doc-a', fx: .47, fy: .27 }, b: { img: 'doc-b', fx: .5, fy: .3 } };
function presenter(c, t, s, v = 'a', z0 = 1, z1 = 1.05, yoff = 0, cut = false) {
  const d = DOC[v], lt = t - s;
  const z = lerp(z0, z1, ease(lt / 5)) * (1 + .006 * Math.sin(t * 1.3));
  const dx = 6 * Math.sin(t * .7 + 1), dy = 5 * Math.sin(t * .9);
  if (!cut) { c.fillStyle = '#0d1f19'; c.fillRect(0, 0, W, H); }
  cover(c, IMG[d.img + (cut ? '-cut' : '')], dx - 8, yoff + dy - 8, W + 16, H + 16, z, d.fx, d.fy);
}

// ---------- split screen: a panel slides down from the top BEHIND the doctor ----------
// The doctor is pushed down at the same time, so his head overlaps the panel's
// lower edge. At o.outAt the panel grows to full screen and the doctor blurs away.
const PANEL_H = 780, SHIFT = 240;
function split(c, t, s, o) {
  const kin = o.inAt != null ? easeOut(prog(t, o.inAt, .45)) : 1;
  const kout = o.outAt != null ? ease(prog(t, o.outAt, .34)) : 0;
  const yoff = SHIFT * kin;
  presenter(c, t, s, o.v, o.z0, o.z1, yoff);
  const ph = lerp(PANEL_H, H, kout), py = -PANEL_H * (1 - kin);
  if (kin > 0) {
    c.save(); c.beginPath(); c.rect(0, py, W, ph); c.clip(); c.translate(0, py);
    o.panel(c, t, ph); c.restore();
    const g = c.createLinearGradient(0, py + ph - 6, 0, py + ph + 34); g.addColorStop(0, 'rgba(0,0,0,.5)'); g.addColorStop(1, 'rgba(0,0,0,0)');
    c.fillStyle = g; c.fillRect(0, py + ph - 6, W, 40);
  }
  if (kout < 1) {
    c.save(); c.globalAlpha = 1 - kout; if (kout > 0) c.filter = `blur(${kout * 24}px)`;
    presenter(c, t, s, o.v, o.z0, o.z1, yoff + kout * 200, true); c.restore();
  }
}

// ---------- effects ----------
// ragged ink blob with spatter, radius R about (cx,cy)
function inkPath(c, cx, cy, R, seed, t) {
  const r = rng(seed), ph = [0, 0, 0, 0, 0].map(() => r() * 6.28), N = 160;
  c.beginPath();
  for (let i = 0; i <= N; i++) {
    const a = i / N * Math.PI * 2;
    const k = 1 + .2 * Math.sin(a * 3 + ph[0] + t * .7) + .11 * Math.sin(a * 7 + ph[1] - t) + .06 * Math.sin(a * 13 + ph[2] + t * 2) + .035 * Math.sin(a * 31 + ph[3]) + .02 * Math.sin(a * 57 + ph[4]);
    const x = cx + Math.cos(a) * R * k, y = cy + Math.sin(a) * R * k * 1.2;
    i ? c.lineTo(x, y) : c.moveTo(x, y);
  }
  c.closePath();
  for (let j = 0; j < 34; j++) { // spatter droplets just beyond the edge
    const a = r() * 6.28, d = R * (1.08 + r() * .4), rr = Math.max(2, R * (.015 + r() * .06));
    const x = cx + Math.cos(a) * d, y = cy + Math.sin(a) * d * 1.2;
    c.moveTo(x + rr, y); c.arc(x, y, rr, 0, 7);
  }
}
// red ink spreading over the whole frame: inside the ink the picture turns
// grayscale and is multiplied red (the reference's "pain" treatment)
function redInk(c, drawFn, cx, cy, k, seed, t) {
  if (k <= 0) return;
  const R = easeIn(k) * 2600 + k * 60;
  c.save(); inkPath(c, cx, cy, R, seed, t); c.clip();
  c.filter = 'grayscale(1) contrast(1.25) brightness(1.15)'; drawFn(); c.filter = 'none';
  c.globalCompositeOperation = 'multiply'; c.fillStyle = '#ff1408'; c.fillRect(0, 0, W, H);
  c.globalCompositeOperation = 'source-over'; c.fillStyle = 'rgba(90,0,0,.18)'; c.fillRect(0, 0, W, H);
  c.restore();
}
// colour drains to black-and-white behind a soft vertical edge moving left to right
function bwWipe(c, drawFn, k) {
  if (k <= 0) return;
  const x = k * (W + 120) - 60;
  c.save(); c.beginPath(); c.rect(0, 0, x, H); c.clip(); c.filter = 'grayscale(1) contrast(1.15)'; drawFn(); c.filter = 'none'; c.restore();
  if (k < 1) { const g = c.createLinearGradient(x - 40, 0, x + 6, 0); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(255,255,255,.7)'); c.fillStyle = g; c.fillRect(x - 40, 0, 46, H); }
}
function glow(c, x, y, r, col, a) {
  if (a <= 0) return;
  c.save(); c.globalCompositeOperation = 'screen';
  const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, col.replace('A', a)); g.addColorStop(1, col.replace('A', 0));
  c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); c.restore();
}
function lightLeak(c, t, a, k) { // warm burn sweeping across, k 0..1 strength
  if (k <= 0) return;
  c.save(); c.globalCompositeOperation = 'screen';
  const x = lerp(-200, W + 200, clamp((t - a) / 1.2));
  const g = c.createRadialGradient(x, H * .62, 50, x, H * .62, 950);
  g.addColorStop(0, `rgba(255,214,120,${.95 * k})`); g.addColorStop(.35, `rgba(255,140,40,${.7 * k})`); g.addColorStop(1, 'rgba(255,60,0,0)');
  c.fillStyle = g; c.fillRect(0, 0, W, H);
  const g2 = c.createLinearGradient(0, 0, W, H); g2.addColorStop(0, `rgba(255,120,40,${.35 * k})`); g2.addColorStop(1, 'rgba(0,0,0,0)');
  c.fillStyle = g2; c.fillRect(0, 0, W, H); c.restore();
}
// floating particles (bacteria, enzymes, dust) drifting through a shot
function particles(c, t, seed, n, col, rMin, rMax, speed) {
  const r = rng(seed);
  c.save();
  for (let i = 0; i < n; i++) {
    const x0 = r() * W, y0 = r() * H, rad = lerp(rMin, rMax, r()), sp = speed * (.5 + r()), ph = r() * 6.28;
    const x = (x0 + Math.sin(t * .8 + ph) * 40 + t * sp * .3) % (W + 80) - 40;
    const y = ((y0 - t * sp) % (H + 80) + H + 80) % (H + 80) - 40;
    c.globalAlpha = .35 + .35 * Math.sin(t * 2 + ph) ** 2;
    c.fillStyle = col; c.beginPath(); c.arc(x, y, rad, 0, 7); c.fill();
  }
  c.restore();
}

// white wall calendar whose pages flip over: the reference's "months later" counter
function calendar(c, t, at, x, y, months, every) {
  const k = pop(t, at, .35); if (k <= 0) return;
  const n = months.length, i = clamp(Math.floor((t - at - .35) / every), 0, n - 1);
  const flipK = i < n - 1 ? prog(t, at + .35 + i * every + every - .22, .22) : 0;
  const w = 250, h = 270;
  c.save(); c.translate(x + w / 2, y + h / 2); c.scale(k, k); c.translate(-w / 2, -h / 2);
  const page = (m, sy, dark) => {
    c.save(); c.translate(0, 64); c.scale(1, sy); c.translate(0, -64);
    rrect(c, 0, 50, w, h - 50, 22); c.fillStyle = dark ? '#d9d9d9' : '#fff'; c.fill();
    c.fillStyle = '#222'; c.font = (m.length > 6 ? 44 : 54) + 'px Anton'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText(m, w / 2, 168); c.restore();
  };
  shadowed(c, 30, 10, .45, () => { rrect(c, 0, 20, w, h - 20, 26); c.fillStyle = '#fff'; c.fill(); });
  page(months[Math.min(n - 1, i + (flipK > 0 ? 1 : 0))], 1, false);       // page underneath
  if (flipK > 0 && flipK < 1) page(months[i], Math.cos(flipK * Math.PI / 2), true); // page lifting away
  else if (flipK === 0) page(months[i], 1, false);
  rrect(c, 0, 20, w, 80, [26, 26, 0, 0]); c.fillStyle = '#e5322b'; c.fill(); // red header with binder rings
  [70, w - 70].forEach(rx => { rrect(c, rx - 11, 0, 22, 52, 11); c.fillStyle = '#3a3a3a'; c.fill(); rrect(c, rx - 6, 4, 12, 40, 6); c.fillStyle = '#8a8a8a'; c.fill(); });
  c.restore();
}

// symptom card (photo + label) used in the drop-in stacks
function card(c, img, lab, x, y, rot, fx, alpha = 1) {
  const w = 700, h = 440;
  c.save(); c.globalAlpha = alpha; c.translate(x + w / 2, y + h / 2); c.rotate(rot * Math.PI / 180);
  shadowed(c, 40, 14, .6, () => { rrect(c, -w / 2 - 10, -h / 2 - 10, w + 20, h + 20, 26); c.fillStyle = '#fff'; c.fill(); });
  c.save(); rrect(c, -w / 2, -h / 2, w, h, 18); c.clip(); cover(c, IMG[img], -w / 2, -h / 2, w, h, 1.05, fx, .45); c.restore();
  c.font = '42px Anton'; const tw = c.measureText(lab).width + 56;
  shadowed(c, 14, 4, .35, () => { rrect(c, -tw / 2, 120, tw, 74, 14); c.fillStyle = '#fff'; c.fill(); });
  c.fillStyle = '#1b1b1c'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(lab, 0, 158);
  c.restore();
}
// a card falling in from above the frame, with vertical motion-blur ghosts while fast
function dropCard(c, t, at, img, lab, x, y, rot, fx) {
  if (t < at) return;
  const k = prog(t, at, .42), e = back(k), yy = lerp(-700, y, e), v = (1 - k) * (1 - k);
  if (v > .05) for (let j = 3; j >= 1; j--) card(c, img, lab, x, yy - j * 70 * v, rot * (1 - e * .6), fx, .18);
  card(c, img, lab, x, yy, rot * (1 - e * .6) + 0, fx, 1);
}
const CARDS = [['c1', 'HEARTBURN & ACIDITY', 190, 200, -2.2, .5, 31.45], ['c2', 'GAS & BLOATING', 190, 760, 1.8, .4, 35.25], ['c3', 'CONSTIPATION', 190, 1320, -1.4, .55, 36.0]];

// round icon callout that pops out on a line from an anchor point
function callout(c, t, at, ax, ay, x, y, lab) {
  const k = pop(t, at); if (k <= 0) return;
  c.save(); c.globalAlpha = clamp(k);
  c.lineWidth = 4; c.strokeStyle = 'rgba(255,255,255,.95)';
  c.beginPath(); c.moveTo(ax, ay); c.lineTo(lerp(ax, x, clamp(k)), lerp(ay, y, clamp(k))); c.stroke();
  c.beginPath(); c.arc(ax, ay, 9, 0, 7); c.fillStyle = '#fff'; c.fill();
  c.translate(x, y); c.scale(k, k);
  shadowed(c, 20, 6, .5, () => { c.beginPath(); c.arc(0, 0, 76, 0, 7); c.fillStyle = '#fff'; c.fill(); });
  c.lineWidth = 7; c.strokeStyle = C.red; c.beginPath(); c.arc(0, 0, 68, 0, 7); c.stroke();
  c.fillStyle = C.red; c.font = '38px Anton'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(lab, 0, 2);
  c.restore();
}

// arrow chevrons travelling along a line (acid rising / calm settling)
function chevrons(c, t, x, y0, y1, col, n = 3, period = .6, size = 46) {
  for (let j = 0; j < n; j++) {
    const k = ((t / period) + j / n) % 1, y = lerp(y0, y1, k), a = Math.sin(k * Math.PI);
    const dir = Math.sign(y1 - y0); // -1 up, +1 down
    c.save(); c.globalAlpha = a; c.translate(x, y); c.lineWidth = 14; c.lineCap = 'round'; c.lineJoin = 'round'; c.strokeStyle = col;
    c.shadowColor = col; c.shadowBlur = 24;
    c.beginPath(); c.moveTo(-size, size * .55 * -dir); c.lineTo(0, -size * .45 * -dir); c.lineTo(size, size * .55 * -dir); c.stroke(); c.restore();
  }
}
function bubbles(c, t, seed, cx, cy, wR, hR, n, col) {
  const r = rng(seed);
  c.save();
  for (let i = 0; i < n; i++) {
    const x0 = cx + (r() - .5) * 2 * wR, life = .9 + r() * .9, ph = r() * life, rad = 5 + r() * 16;
    const k = ((t + ph) % life) / life, y = cy + hR - k * 2 * hR, x = x0 + Math.sin((t + ph) * 5) * 8;
    c.globalAlpha = Math.sin(k * Math.PI) * .9;
    c.lineWidth = 3; c.strokeStyle = col; c.beginPath(); c.arc(x, y, rad, 0, 7); c.stroke();
    c.fillStyle = 'rgba(255,255,255,.55)'; c.beginPath(); c.arc(x - rad * .35, y - rad * .35, rad * .25, 0, 7); c.fill();
  }
  c.restore();
}

// ---------- panel contents ----------
function panelOpen(c, t, h) { // 0 → 4.12: burger, then the tablets, then the sofa (which grows full screen)
  if (t < 1.9) {
    cover(c, vf('eat', t - .12), 0, 0, W, h, lerp(1.08, 1.16, (t - .12) / 2), .45, .4);
    glow(c, 640, 520, 260, 'rgba(255,70,20,A)', .35 + .2 * Math.sin(t * 6)); // heartburn glow beginning
  } else if (t < 3.8) {
    cover(c, vf('pills', t - 1.9), 0, 0, W, h, lerp(1.1, 1.18, (t - 1.9) / 1.9), .45, .45);
    caption(c, t, 2.1, ['ACIDITY', 'TABLETS'], 46, 110, 118, { align: 'left', lh: 1.0 });
  } else sofa(c, t, h);
}
function sofa(c, t, h) {
  const z = lerp(1.0, 1.1, ease((t - 3.8) / 3.3));
  const draw = () => cover(c, vf('sofa', t - 3.8), 0, 0, W, h, z, .47, .5);
  draw();
  bwWipe(c, draw, ease(prog(t, 6.05, .45)));
}
function panelRelief(c, t, h) { // 16.9 → 24.44: tablets, acid stomach, then pain with callouts
  if (t < 18.0) cover(c, vf('spin', t - 16.9), 0, 0, W, h, lerp(1.05, 1.15, (t - 16.9) / 1.1), .5, .5);
  else if (t < 20.2) {
    const f = cover(c, IMG.b04, 0, 0, W, h, lerp(1.0, 1.08, (t - 18) / 2.2), .5, .55);
    const [bx, by] = f.at(.5, .62); bubbles(c, t, 4, bx, by, 300, 140, 22, 'rgba(255,230,140,.9)');
    glow(c, bx, by, 380, 'rgba(255,120,20,A)', .3 + .15 * Math.sin(t * 5));
    caption(c, t, 18.1, ['ONLY SURFACE', 'RELIEF'], 46, 110, 108, { align: 'left', lh: 1.0 });
  } else {
    const f = cover(c, vf('grab', t - 20.2 + .3), 0, 0, W, h, lerp(1.0, 1.06, (t - 20.2) / 4.2), .5, .55);
    const [ax, ay] = f.at(.5, .6);
    glow(c, ax, ay, 220, 'rgba(255,60,20,A)', ease(prog(t, 20.35, .4)) * (.6 + .25 * Math.sin(t * 7)));
    [['ACID', 150, 150, 20.6], ['GAS', 930, 150, 20.9], ['BLOAT', 150, 470, 21.2], ['PAIN', 930, 470, 21.5]]
      .forEach(([lab, x, y, at]) => callout(c, t, at, ax, ay, x, y, lab));
  }
}

// ---------- shots ----------
// tin: how the shot comes in. cut, blur (defocus punch), zoomblur, whip (horizontal
// slide with motion blur), flash (white flash), flare (warm light-leak burn).
const SHOTS = [
  { s: 0, e: 4.12, tin: 'cut', draw(c, t, s) { split(c, t, s, { v: 'a', z0: 1.0, z1: 1.04, inAt: .12, outAt: 3.8, panel: panelOpen }); } },
  { s: 4.12, e: 7.07, tin: 'cut', draw(c, t, s) {
      sofa(c, t, H);
      calendar(c, t, 4.0, 60, 1440, ['JANUARY', 'MARCH', 'MAY', 'JULY', 'AUGUST'], .34);
      caption(c, t, 4.15, ['8 MONTHS LATER...'], W / 2, 1060, 112);
      caption(c, t, 5.6, ['STILL BURNING!'], W / 2, 1190, 124, { color: '#ffd9cf' });
  } },
  { s: 7.07, e: 9.47, tin: 'whip', draw(c, t, s) {
      const z = lerp(1.04, 1.14, ease((t - s) / 2.4));
      const draw = () => cover(c, vf('belly', t - s), 0, 0, W, H, z, .5, .5);
      draw();
      redInk(c, draw, W * .5, H * .52, prog(t, 7.75, .85), 5, t);
      caption(c, t, 8.15, ['BLOATED', 'TOO'], W / 2, 1420, 140);
  } },
  { s: 9.47, e: 13.1, tin: 'whip', draw(c, t, s) { presenter(c, t, s, 'a', 1.0, 1.06); } },
  { s: 13.1, e: 16.9, tin: 'flash', draw(c, t, s) { presenter(c, t, s, 'b', 1.3, 1.36); } },
  { s: 16.9, e: 24.44, tin: 'cut', draw(c, t, s) { split(c, t, s, { v: 'a', z0: 1.04, z1: 1.1, inAt: 16.92, panel: panelRelief }); } },
  { s: 24.44, e: 29.05, tin: 'whip', draw(c, t, s) { // organs grow: colour spreads out from the stomach
      const z = lerp(1.0, 1.14, ease((t - s) / 4.6));
      const f = fit(IMG.b05, 0, 0, W, H, z, .5, .55), [sx, sy] = f.at(.535, .47);
      c.filter = 'grayscale(1) brightness(.9)'; cover(c, IMG.b05, 0, 0, W, H, z, .5, .55); c.filter = 'none';
      const k = prog(t, 24.6, 1.9);
      if (k > 0) { c.save(); inkPath(c, sx, sy, ease(k) * 1250 + 30, 9, t); c.clip(); c.filter = 'saturate(1.35)'; cover(c, IMG.b05, 0, 0, W, H, z, .5, .55); c.filter = 'none'; c.restore(); }
      glow(c, sx, sy, 300, 'rgba(255,120,30,A)', clamp(k * 2) * (.45 + .25 * Math.sin(t * 5)));
      caption(c, t, 26.1, ['THE TROUBLE IS', 'INSIDE'], W / 2, 1500, 104);
  } },
  { s: 29.05, e: 29.6, tin: 'blur', draw(c, t, s) {
      presenter(c, t, s, 'b', 1.12, 1.14);
      caption(c, t, 29.1, ['Gut lining', 'Inflammation'], W / 2, 1330, 92, { font: 'InterW', weight: 800, lh: 1.15 });
  } },
  { s: 29.6, e: 31.4, tin: 'cut', draw(c, t, s) {
      const z = lerp(1.0, 1.1, ease((t - s) / 1.8));
      const f = cover(c, IMG.b06, 0, 0, W, H, z, .47, .45), [sx, sy] = f.at(.5, .38);
      glow(c, sx, sy, 240, 'rgba(255,40,30,A)', .5 + .3 * Math.sin(t * 8));
      const k = pop(t, 29.85, .4); // magnifier bubble on the inflamed lining
      if (k > 0) {
        const bx = 770, by = 470, R = 200 * k;
        c.save(); c.beginPath(); c.arc(bx, by, R, 0, 7); c.clip(); cover(c, IMG.b06, bx - 200, by - 200, 400, 400, 1.0, .815, .3); c.restore();
        c.lineWidth = 8; c.strokeStyle = '#fff'; c.beginPath(); c.arc(bx, by, R, 0, 7); c.stroke();
        c.lineWidth = 4; c.beginPath(); c.moveTo(sx, sy); c.lineTo(lerp(sx, bx - R * .7, k), lerp(sy, by + R * .7, k)); c.stroke();
      }
      caption(c, t, 29.1, ['Gut lining', 'Inflammation'], W / 2, 1330, 92, { font: 'InterW', weight: 800, lh: 1.15 });
  } },
  { s: 31.4, e: 33.03, tin: 'blur', draw(c, t, s) { c.drawImage(SLATE, 0, 0); const a = cardArgs(0); a[4] = 740; dropCard(c, t, ...a); } },
  { s: 33.03, e: 35.1, tin: 'whip', draw(c, t, s) {
      cover(c, vf('bact', t - s), 0, 0, W, H, lerp(1.0, 1.12, ease((t - s) / 2)), .5, .5);
      particles(c, t, 21, 40, 'rgba(210,255,220,.8)', 2, 7, 60);
      caption(c, t, 33.3, ['GUT BACTERIA', 'IMBALANCE'], W / 2, 900, 120);
  } },
  { s: 35.1, e: 37.06, tin: 'blur', draw(c, t, s) {
      c.drawImage(SLATE, 0, 0);
      const a = cardArgs(0); card(c, a[1], a[2], a[3], lerp(740, a[4], ease(prog(t, 35.1, .3))) + 4 * Math.sin(t * 1.1), a[5] * .4, a[6]);
      dropCard(c, t, ...cardArgs(1)); dropCard(c, t, ...cardArgs(2));
  } },
  { s: 37.06, e: 40.84, tin: 'whip', draw(c, t, s) {
      cover(c, IMG.b08, 0, 0, W, H, lerp(1.0, 1.12, ease((t - s) / 3.8)) * (1 + .01 * Math.sin(t * 2)), .32, .42);
      particles(c, t, 33, 26, 'rgba(255,240,200,.6)', 1.5, 4, 25);
      caption(c, t, 37.4, ['LOW DIGESTIVE', 'ENZYMES'], W / 2, 1320, 120);
  } },
  { s: 40.84, e: 42.9, tin: 'blur', draw(c, t, s) { presenter(c, t, s, 'a', 1.08, 1.12); } },
  { s: 42.9, e: 44.99, tin: 'whip', draw(c, t, s) {
      const z = lerp(1.0, 1.1, ease((t - s) / 2.1));
      cover(c, vf('lying', t - s), 0, 0, W, H, z, .45, .5);
      glow(c, W * .55, H * .55, 420, 'rgba(255,50,20,A)', .25 + .2 * Math.sin(t * 6));
  } },
  { s: 44.99, e: 49.0, tin: 'flash', draw(c, t, s) { presenter(c, t, s, 'a', 1.0, 1.05); } },
  { s: 49.0, e: 50.6, tin: 'cut', draw(c, t, s) {
      presenter(c, t, s, 'b', 1.2, 1.24);
      const k = clamp(prog(t, 49.15, .3)) * clamp(1 - prog(t, 50.35, .25));
      if (k > 0) { c.save(); c.globalAlpha = k; c.font = '800 128px InterW'; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = 30; c.fillStyle = '#fff'; c.fillText(BRAND, W / 2, 1180 + (1 - k) * 30); c.restore(); }
  } },
  { s: 50.6, e: 56.78, tin: 'whip', draw(c, t, s) { phoneScene(c, t); } },
  { s: 56.78, e: 58.4, tin: 'zoomblur', draw(c, t, s) { presenter(c, t, s, 'a', 1.14, 1.17); } },
  { s: 58.4, e: 59.6, tin: 'whip', draw(c, t, s) {
      cover(c, IMG.kit, 0, 0, W, H, lerp(1.0, 1.05, (t - s) / 1.2), .56, .45);
      caption(c, t, 58.6, ['PERSONAL', 'AYURVEDIC KIT'], W / 2, 1420, 124);
  } },
  { s: 59.6, e: 60.78, tin: 'cut', draw(c, t, s) {
      cover(c, IMG.kit, 0, 0, W, H, lerp(1.6, 1.66, (t - s) / 1.2), .7, .62);
      caption(c, t, 58.6, ['PERSONAL', 'AYURVEDIC KIT'], W / 2, 1420, 124);
  } },
  { s: 60.78, e: 63.55, tin: 'blur', draw(c, t, s) { stomachHeal(c, t, s); } },
  { s: 63.55, e: 65.0, tin: 'whip', draw(c, t, s) {
      presenter(c, t, s, 'b', 1.0, 1.04);
      caption(c, t, 63.7, ['FEEL LIGHTER', 'WEEK BY WEEK'], W / 2, 1530, 118);
  } },
  { s: 65.0, e: 66.71, tin: 'flare', draw(c, t, s) { timelineZoom(c, t, s); } },
  { s: 66.71, e: 69.66, tin: 'flash', draw(c, t, s) {
      presenter(c, t, s, 'b', 1.02, 1.06);
      caption(c, t, 66.95, ["DON'T IGNORE", 'ACIDITY'], W / 2, 1380, 132);
  } },
  { s: 69.66, e: DUR, tin: 'blur', draw(c, t, s) { endCard(c, t, s); } },
];
function cardArgs(i) { const [img, lab, x, y, rot, fx, at] = CARDS[i]; return [at, img, lab, x, y, rot, fx]; }

// acid stomach → a tablet drops in → green relief spreads (b04 → b10)
function stomachHeal(c, t, s) {
  const z = lerp(1.0, 1.1, ease((t - s) / 2.8));
  const f = cover(c, IMG.b04, 0, 0, W, H, z, .52, .45);
  const [ex, ey0] = f.at(.535, .02), [, ey1] = f.at(.535, .3), [ax, ay] = f.at(.5, .62);
  const g = prog(t, 61.95, 1.0); // green spread
  bubbles(c, t, 8, ax, ay, 330, 220, 26, 'rgba(255,225,120,.9)');
  if (g < 1) chevrons(c, t, ex, ey1, ey0, '#ffd23a', 3, .55);
  glow(c, ax, ay, 420, 'rgba(255,110,20,A)', (.35 + .15 * Math.sin(t * 6)) * (1 - g));
  // tablet falls into the acid and splashes
  const fall = prog(t, 61.35, .42);
  if (fall > 0 && fall < 1) {
    const y = lerp(-120, ay - 40, easeIn(fall));
    c.save(); c.translate(ax, y); c.rotate(fall * 2.4);
    shadowed(c, 20, 6, .4, () => { rrect(c, -70, -32, 140, 64, 32); c.fillStyle = '#f6f3ea'; c.fill(); });
    c.fillStyle = '#5aa36b'; rrect(c, 0, -32, 70, 64, [0, 32, 32, 0]); c.fill(); c.restore();
  }
  const sp = prog(t, 61.77, .5);
  if (sp > 0 && sp < 1) {
    c.save(); c.globalAlpha = 1 - sp; c.lineWidth = 8 * (1 - sp); c.strokeStyle = '#fff';
    c.beginPath(); c.ellipse(ax, ay - 40, 60 + sp * 260, 18 + sp * 70, 0, 0, 7); c.stroke();
    const r = rng(3); for (let i = 0; i < 14; i++) { const a = -Math.PI * (.1 + .8 * r()), d = sp * (120 + r() * 160);
      c.beginPath(); c.arc(ax + Math.cos(a) * d, ay - 40 + Math.sin(a) * d + sp * sp * 140, 8 * (1 - sp) + 2, 0, 7); c.fillStyle = '#fff6d0'; c.fill(); }
    c.restore();
  }
  if (g > 0) {
    c.save(); inkPath(c, ax, ay - 40, easeIn(g) * 2400 + 40, 12, t); c.clip();
    const f2 = cover(c, IMG.b10, 0, 0, W, H, z, .55, .45);
    const [gx, gy] = f2.at(.6, .62), [hx, hy0] = f2.at(.48, .0), [, hy1] = f2.at(.48, .25);
    bubbles(c, t, 9, gx, gy, 300, 200, 22, 'rgba(200,255,220,.9)');
    chevrons(c, t, hx, hy0, hy1, '#5df08a', 3, .7);
    glow(c, gx, gy, 420, 'rgba(60,255,140,A)', .25 + .1 * Math.sin(t * 4));
    c.restore();
  }
  caption(c, t, 62.3, ['HEALS FROM WITHIN'], W / 2, 1560, 108);
}

// the "what to expect" card: starts tight on the headline with a hand-drawn
// circle, then pulls back to show the whole timeline
function timelineZoom(c, t, s) {
  const l = L3.getContext('2d'); l.save(); timelineCard(l, t, s);
  const u = ease(prog(t, s + .1, .55));
  if (u > 0) {
    l.save(); l.strokeStyle = '#e5322b'; l.lineWidth = 9; l.lineCap = 'round';
    l.beginPath(); const a0 = -2.6; for (let i = 0; i <= 60 * u; i++) { const a = a0 + i / 60 * Math.PI * 2.15; const x = 350 + Math.cos(a) * (300 + 8 * Math.sin(a * 3)), y = 302 + Math.sin(a) * (64 + 5 * Math.cos(a * 2)); i ? l.lineTo(x, y) : l.moveTo(x, y); }
    l.stroke(); l.restore();
  }
  l.restore();
  const k = ease(prog(t, s + .55, .9)), z = lerp(1.7, 1, k), cx = lerp(420, W / 2, k), cy = lerp(290, H / 2, k);
  c.fillStyle = C.cream; c.fillRect(0, 0, W, H);
  c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy); c.drawImage(L3, 0, 0); c.restore();
}
// ---------- phone screens (Free gut test) ----------
const PH = { x: 200, y: 560, w: 680, h: 1240 };
function phoneScene(c, t) {
  c.drawImage(SLATE, 0, 0);
  caption(c, t, 50.75, ['FREE GUT TEST'], W / 2, 300, 132);
  if (t > 51.3) { c.save(); c.globalAlpha = clamp((t - 51.3) / .3) * .8; c.fillStyle = '#fff'; c.font = '600 36px InterW'; c.textAlign = 'center'; c.fillText('2 minutes  ·  from home', W / 2, 430); c.restore(); }
  const enter = easeOut(prog(t, 50.65, .45));
  const zoom = ease(prog(t, 55.35, .45));
  c.save();
  c.translate(0, (1 - enter) * 900);
  if (zoom > 0) c.filter = `blur(${zoom * 7}px) brightness(${1 - zoom * .35})`;
  shadowed(c, 60, 24, .6, () => { rrect(c, PH.x, PH.y, PH.w, PH.h, 54); c.fillStyle = '#fbf8f3'; c.fill(); });
  c.save(); rrect(c, PH.x, PH.y, PH.w, PH.h, 54); c.clip();
  const sl1 = ease(prog(t, 52.35, .35)), sl2 = ease(prog(t, 54.0, .35));
  c.save(); c.translate(-sl1 * PH.w, 0); screen1(c, t); c.restore();
  c.save(); c.translate((1 - sl1) * PH.w - sl2 * PH.w, 0); screen2(c, t); c.restore();
  c.save(); c.translate((1 - sl2) * PH.w, 0); screen3(c, t, false); c.restore();
  c.restore();
  c.restore();
  if (zoom > 0) { // the reasons list lifts off the blurred phone
    c.save(); const cx = W / 2, cy = 1440; c.translate(cx, cy); c.scale(lerp(1, 1.42, zoom), lerp(1, 1.42, zoom)); c.translate(-cx, -cy);
    reasonRows(c, t, PH.x, true, zoom); c.restore();
  }
}
function topBar(c, title) {
  c.fillStyle = C.green; c.font = '700 30px InterW'; c.textAlign = 'center'; c.textBaseline = 'middle';
  c.fillText(title, PH.x + PH.w / 2, PH.y + 70);
  c.textAlign = 'left'; c.fillText('←', PH.x + 40, PH.y + 70);
  c.fillStyle = '#e7e1d8'; c.fillRect(PH.x + 40, PH.y + 110, PH.w - 80, 3);
  c.fillStyle = C.green; c.fillRect(PH.x + 40, PH.y + 110, (PH.w - 80) * .33, 3);
}
function screen1(c, t) {
  const X = PH.x, Y = PH.y; topBar(c, BRAND);
  c.fillStyle = C.ink; c.font = '700 40px InterW'; c.textAlign = 'left'; c.textBaseline = 'alphabetic';
  c.fillText("What's troubling", X + 44, Y + 200); c.fillText('your gut most?', X + 44, Y + 250);
  const opts = [['Acidity', 'Burning in the chest after meals'], ['Gas & bloating', 'Tight, heavy, full stomach'], ['Constipation', 'Hard or fewer than one a day'], ['Loose motions', 'More than three a day']];
  const sel = t > 51.55;
  opts.forEach(([a, b], i) => {
    const y = Y + 300 + i * 150, on = sel && i === 1;
    rrect(c, X + 40, y, PH.w - 80, 128, 18); c.fillStyle = on ? '#e8f1ec' : '#fff'; c.fill();
    c.lineWidth = on ? 4 : 2; c.strokeStyle = on ? C.green : '#e5ded4'; c.stroke();
    c.fillStyle = C.ink; c.font = '600 32px InterW'; c.fillText(a, X + 70, y + 56);
    c.fillStyle = '#8a8178'; c.font = '400 23px InterW'; c.fillText(b, X + 70, y + 94);
    rrect(c, X + PH.w - 110, y + 44, 40, 40, 8); c.fillStyle = on ? C.green : '#fff'; c.fill(); c.lineWidth = 2; c.strokeStyle = on ? C.green : '#cfc6ba'; c.stroke();
    if (on) { c.strokeStyle = '#fff'; c.lineWidth = 5; c.beginPath(); c.moveTo(X + PH.w - 100, y + 64); c.lineTo(X + PH.w - 92, y + 74); c.lineTo(X + PH.w - 78, y + 54); c.stroke(); }
  });
  const press = t > 52.05 && t < 52.3 ? .96 : 1;
  c.save(); c.translate(X + PH.w / 2, Y + PH.h - 110); c.scale(press, press);
  rrect(c, -(PH.w - 80) / 2, -45, PH.w - 80, 90, 45); c.fillStyle = '#4a2c1d'; c.fill();
  c.fillStyle = '#fff'; c.font = '700 32px InterW'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('Next', 0, 0); c.restore();
}
function screen2(c, t) {
  const X = PH.x, Y = PH.y, cx = X + PH.w / 2, cy = Y + 400;
  topBar(c, BRAND);
  const k = clamp((t - 52.4) / 1.5);
  c.lineWidth = 16; c.strokeStyle = '#e7e1d8'; c.beginPath(); c.arc(cx, cy, 150, 0, 7); c.stroke();
  c.strokeStyle = C.green; c.lineCap = 'round'; c.beginPath(); c.arc(cx, cy, 150, -Math.PI / 2, -Math.PI / 2 + k * Math.PI * 2); c.stroke(); c.lineCap = 'butt';
  c.fillStyle = C.green; c.font = '800 76px InterW'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(Math.round(k * 100) + '%', cx, cy);
  c.fillStyle = C.ink; c.font = '700 40px InterW'; c.fillText('Just a moment', cx, Y + 660);
  ['Reading your gut patterns', 'Finding the root causes', 'Building your plan'].forEach((s, i) => {
    const a = clamp((t - 52.6 - i * .4) / .25); if (a <= 0) return;
    const y = Y + 760 + i * 80; c.save(); c.globalAlpha = a;
    c.beginPath(); c.arc(X + 90, y, 20, 0, 7); c.fillStyle = '#2f9e5b'; c.fill();
    c.strokeStyle = '#fff'; c.lineWidth = 4; c.beginPath(); c.moveTo(X + 80, y); c.lineTo(X + 88, y + 8); c.lineTo(X + 101, y - 8); c.stroke();
    c.fillStyle = C.ink; c.font = '400 30px InterW'; c.textAlign = 'left'; c.fillText(s, X + 130, y); c.restore();
  });
}
function screen3(c, t) {
  const X = PH.x, Y = PH.y; topBar(c, BRAND);
  c.textAlign = 'left'; c.textBaseline = 'alphabetic';
  c.fillStyle = C.ink; c.font = '700 34px InterW'; c.fillText('Hi Rohan,', X + 44, Y + 190);
  c.fillStyle = '#8a8178'; c.font = '400 26px InterW'; c.fillText('Your gut needs some attention.', X + 44, Y + 234);
  rrect(c, X + 40, Y + 280, PH.w - 80, 250, 22); c.fillStyle = '#f7d35b'; c.fill();
  const k = clamp((t - 54.2) / .9), score = Math.round(k * 38);
  c.fillStyle = C.ink; c.font = '800 112px InterW'; c.fillText(String(score), X + 80, Y + 410);
  const sw = c.measureText(String(score)).width; c.font = '600 34px InterW'; c.fillText('/100', X + 90 + sw, Y + 410);
  c.font = '700 22px InterW'; c.fillStyle = '#7a2a12'; c.textAlign = 'right'; c.fillText('GUT SCORE', X + PH.w - 80, Y + 330); c.textAlign = 'left';
  const bx = X + 80, bw = PH.w - 160, by = Y + 465;
  const g = c.createLinearGradient(bx, 0, bx + bw, 0); g.addColorStop(0, '#e2432f'); g.addColorStop(.5, '#f0a53a'); g.addColorStop(1, '#2f9e5b');
  rrect(c, bx, by, bw, 14, 7); c.fillStyle = g; c.fill();
  c.beginPath(); c.arc(bx + bw * .38 * k, by + 7, 16, 0, 7); c.fillStyle = '#fff'; c.fill(); c.lineWidth = 5; c.strokeStyle = '#e2432f'; c.stroke();
  c.fillStyle = C.ink; c.font = '700 32px InterW'; c.fillText('Why this score?', X + 44, Y + 610);
  reasonRows(c, t, X, false, 0);
}
function reasonRows(c, t, X, lifted, z) {
  const Y = PH.y, rows = [['Slow digestion', 'Food sits too long after meals'], ['Gut lining sensitivity', 'The lining is irritated and inflamed'], ['Bacteria imbalance', 'Good and bad bacteria are off balance']];
  rows.forEach(([a, b], i) => {
    const y = Y + 650 + i * 145;
    c.save(); if (lifted) { c.shadowColor = `rgba(0,0,0,${.5 * z})`; c.shadowBlur = 30; c.shadowOffsetY = 10; }
    rrect(c, X + 40, y, PH.w - 80, 126, 18); c.fillStyle = '#fff'; c.fill(); c.restore();
    c.lineWidth = 2; c.strokeStyle = '#e5ded4'; rrect(c, X + 40, y, PH.w - 80, 126, 18); c.stroke();
    c.beginPath(); c.arc(X + 92, y + 63, 24, 0, 7); c.fillStyle = '#fbe3dc'; c.fill();
    c.fillStyle = '#e2432f'; c.font = '800 26px InterW'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('!', X + 92, y + 64);
    c.textAlign = 'left'; c.textBaseline = 'alphabetic';
    c.fillStyle = C.green; c.font = '700 29px InterW'; c.fillText(a, X + 136, y + 56);
    c.fillStyle = '#8a8178'; c.font = '400 22px InterW'; c.fillText(b, X + 136, y + 92);
    c.strokeStyle = '#b9b0a4'; c.lineWidth = 3; c.beginPath(); c.moveTo(X + PH.w - 96, y + 56); c.lineTo(X + PH.w - 84, y + 68); c.lineTo(X + PH.w - 72, y + 56); c.stroke();
  });
}

// ---------- "what to expect" card ----------
function timelineCard(c, t, s) {
  c.fillStyle = C.cream; c.fillRect(0, 0, W, H);
  const a = easeOut(prog(t, s, .4));
  c.save(); c.globalAlpha = a; c.fillStyle = '#3b2a20'; c.font = '800 84px InterW'; c.textAlign = 'left'; c.textBaseline = 'alphabetic';
  c.fillText('Feel lighter,', 90, 230); c.fillText('week by week', 90, 330); c.restore();
  const u = ease(prog(t, s + .3, .6)); // brush underline
  if (u > 0) { c.save(); c.strokeStyle = C.saffron; c.lineWidth = 16; c.lineCap = 'round'; c.globalAlpha = .85; c.beginPath(); c.moveTo(92, 360); c.quadraticCurveTo(330, 378, lerp(92, 600, u), 352); c.stroke(); c.restore(); }
  const ci = easeOut(prog(t, s + .15, .5));
  c.save(); c.globalAlpha = ci; c.translate(0, (1 - ci) * 40);
  shadowed(c, 30, 10, .18, () => { rrect(c, 90, 430, 900, 560, 36); c.fillStyle = '#ebe3d7'; c.fill(); });
  c.save(); rrect(c, 90, 430, 900, 560, 36); c.clip(); cover(c, IMG.b10, 90, 430, 900, 560, 1.1, .55, .55); c.restore(); c.restore();
  const items = [['WEEK 1', 'Lighter after meals', 'Less heaviness and burning'], ['MONTH 1', 'Digestion settles', 'Fewer bad days'], ['MONTH 2', 'Root causes addressed', 'The gut starts to heal'], ['MONTH 3', 'A steadier gut', 'Comfort that lasts']];
  items.forEach(([w, a2, b], i) => {
    const k = easeOut(prog(t, s + .45 + i * .5, .35)); if (k <= 0) return;
    const y = 1080 + i * 175;
    c.save(); c.globalAlpha = k; c.translate((1 - k) * -40, 0);
    if (i < 3) { c.setLineDash([6, 8]); c.strokeStyle = '#2f9e5b'; c.lineWidth = 3; c.beginPath(); c.moveTo(118, y + 18); c.lineTo(118, y + 175); c.stroke(); c.setLineDash([]); }
    c.beginPath(); c.arc(118, y, 14, 0, 7); c.fillStyle = '#2f9e5b'; c.fill();
    c.fillStyle = '#3b2a20'; c.font = '700 26px InterW'; c.textBaseline = 'middle'; c.fillText(w, 160, y);
    c.fillStyle = '#b5653a'; c.font = '600 44px InterW'; c.fillText(a2, 160, y + 56);
    c.fillStyle = '#8a8178'; c.font = '400 28px InterW'; c.fillText(b, 160, y + 104);
    c.restore();
  });
  c.fillStyle = '#9a9086'; c.font = '400 24px InterW'; c.fillText('*Illustration for this sample. Results vary.', 90, 1830);
}

// ---------- end card ----------
function endCard(c, t, s) {
  presenter(c, t, s, 'a', 1.06, 1.0);
  const g = c.createLinearGradient(0, H * .55, 0, H); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,.85)');
  c.fillStyle = g; c.fillRect(0, 0, W, H);
  const a = easeOut(prog(t, 69.9, .4));
  c.save(); c.globalAlpha = a; c.translate(0, (1 - a) * 40);
  c.fillStyle = '#fff'; c.font = '800 96px InterW'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(BRAND, W / 2, 1360); c.restore();
  const b = pop(t, 70.5, .4);
  if (b > 0) {
    c.save(); c.translate(W / 2, 1530); c.scale(b, b);
    const pulse = 1 + .03 * Math.sin((t - 70.5) * 6) * clamp(t - 71);
    c.scale(pulse, pulse);
    shadowed(c, 30, 10, .5, () => { rrect(c, -420, -70, 840, 140, 70); c.fillStyle = C.saffron; c.fill(); });
    c.fillStyle = '#2b1608'; c.font = '62px Anton'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('TAKE THE FREE GUT TEST', 0, 4); c.restore();
  }
  const d = clamp((t - 71) / .5);
  if (d > 0) { c.save(); c.globalAlpha = d * .75; c.fillStyle = '#fff'; c.font = '400 25px InterW'; c.textAlign = 'center'; c.fillText('Sample ad · fictional brand and doctor · not medical advice', W / 2, 1820); c.restore(); }
}

// ---------- frame ----------
function shotAt(t) { for (let i = SHOTS.length - 1; i >= 0; i--) if (t >= SHOTS[i].s) return i; return 0; }
function drawShot(l, i, t) { l.save(); l.clearRect(0, 0, W, H); SHOTS[i].draw(l, t, SHOTS[i].s); l.restore(); }
// draw a layer shifted by x with a horizontal motion-blur smear of width m
function smear(img, x, m) {
  if (m < 2) { ctx.drawImage(img, x, 0); return; }
  const n = 12;
  for (let j = 0; j < n; j++) { ctx.globalAlpha = 1 / (j + 1); ctx.drawImage(img, x + (j / (n - 1) - .5) * m, 0); }
  ctx.globalAlpha = 1;
}
const WHIP = .3;
function drawFrame(t) {
  t = clamp(t, 0, DUR - 1e-3);
  const i = shotAt(t), sh = SHOTS[i], lt = t - sh.s;
  drawShot(L1.getContext('2d'), i, t);
  ctx.save(); ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  const TD = sh.tin === 'zoomblur' ? .28 : .22;
  if (sh.tin === 'whip' && lt < WHIP && i > 0) {
    // the old shot is flung off to the left as the new one slides in from the right
    drawShot(L2.getContext('2d'), i - 1, t);
    const e = ease(lt / WHIP), m = Math.sin(e * Math.PI) * 260;
    smear(L2, -W * e, m); smear(L1, W * (1 - e), m);
  } else if ((sh.tin === 'blur' || sh.tin === 'zoomblur') && lt < TD && i > 0) {
    const k = lt / TD, inv = 1 - ease(k), z = 1 + inv * (sh.tin === 'zoomblur' ? .16 : .07);
    ctx.filter = `blur(${inv * (sh.tin === 'zoomblur' ? 26 : 16)}px) brightness(${1 + inv * (sh.tin === 'zoomblur' ? .5 : .15)})`;
    ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-W / 2, -H / 2);
    ctx.drawImage(L1, 0, 0); ctx.filter = 'none';
  } else ctx.drawImage(L1, 0, 0);
  ctx.restore();
  SHOTS.forEach(s2 => {
    if (s2.tin === 'flare') { const k = Math.max(0, 1 - Math.abs(t - s2.s) / .45); if (k > 0) lightLeak(ctx, t, s2.s - .45, ease(k)); }
    if (s2.tin === 'flash') { // white flash that peaks on the cut
      const d = t - s2.s, k = d < 0 ? clamp(1 + d / .1) : clamp(1 - d / .3);
      if (k > 0) { ctx.fillStyle = `rgba(255,255,255,${Math.pow(k, 1.4)})`; ctx.fillRect(0, 0, W, H); }
    }
  });
  // grain + vignette, the reference's soft filmic finish
  ctx.save(); ctx.globalAlpha = .05; ctx.globalCompositeOperation = 'overlay';
  const ox = Math.floor((t * 977) % 512), oy = Math.floor((t * 613) % 512);
  for (let y = -oy; y < H; y += 512) for (let x = -ox; x < W; x += 512) ctx.drawImage(GRAIN, x, y);
  ctx.restore();
  const v = ctx.createRadialGradient(W / 2, H / 2, 600, W / 2, H / 2, 1200); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.28)');
  ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
}

// sound cues for mix.py
function cues() {
  const ev = [];
  SHOTS.forEach((s, i) => {
    if (!i) return;
    if (s.tin === 'whip') ev.push([s.s - .1, 'whip']);
    else if (s.tin === 'flash') ev.push([s.s - .05, 'hit']);
    else if (s.tin === 'flare') ev.push([s.s - .12, 'burn']);
    else if (s.tin !== 'cut') ev.push([s.s - .12, 'whoosh']);
  });
  ev.push([.1, 'whoosh'], [16.9, 'whoosh'], [3.78, 'whoosh']); // panels sliding in / growing
  ev.push([7.72, 'ink'], [24.7, 'burn'], [61.9, 'burn']);         // red ink, organs glowing, green spreading
  [4.47, 4.81, 5.15, 5.49].forEach(x => ev.push([x, 'flip']));    // calendar pages
  CARDS.forEach(cd => ev.push([cd[6], 'drop']));
  [4.0, 20.6, 20.9, 21.2, 21.5, 29.85, 70.5].forEach(x => ev.push([x, 'pop']));
  ev.push([61.75, 'splash']);
  [2.1, 4.15, 5.6, 8.15, 18.1, 26.1, 29.1, 33.3, 37.4, 50.75, 58.6, 62.3, 63.7, 66.95].forEach(x => ev.push([x, 'type']));
  [51.55, 52.05].forEach(x => ev.push([x, 'click']));
  ev.push([54.2, 'ding']);
  return ev.sort((a, b) => a[0] - b[0]);
}
window.drawFrame = drawFrame; window.prepare = prepare; window.DUR = DUR; window.cues = cues; window.ready = ready;
