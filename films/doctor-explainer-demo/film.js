// Doctor Explainer demo reel. Draws frame t (seconds) on a 1080x1920 canvas.
// Every shot, caption and effect is timed to voice/take1.mp3 (see SCRIPT.md).
const W = 1080, H = 1920, DUR = 74.2;
const cv = document.getElementById('c');
const ctx = cv.getContext('2d');

// ---------- palette & brand (fictional) ----------
const BRAND = 'Udar Care';
const C = { green: '#1f4d3f', saffron: '#e8a33d', cream: '#f4efe7', ink: '#2b211b', red: '#d8342a' };

// ---------- assets ----------
const NAMES = ['doc-a', 'doc-b', 'doc-wide', 'b01', 'b02', 'b03', 'b04', 'b05', 'b06', 'b07', 'b08', 'b10', 'b11', 'c1', 'c2', 'c3', 'kit'];
const IMG = {};
const ready = Promise.all([
  ...NAMES.map(n => new Promise((res, rej) => { const i = new Image(); i.onload = () => { IMG[n] = i; res(); }; i.onerror = rej; i.src = 'assets/' + n + '.jpg'; })),
  document.fonts.load('100px Anton'), document.fonts.load('700 40px InterW'), document.fonts.load('400 40px InterW'),
  document.fonts.load('600 40px InterW'), document.fonts.load('800 40px InterW'),
]).then(() => { makeTextures(); document.body.dataset.ready = '1'; });

// ---------- maths ----------
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ease = k => (k = clamp(k), k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2);
const easeOut = k => 1 - Math.pow(1 - clamp(k), 3);
const back = k => { k = clamp(k); const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); };
const prog = (t, a, d) => clamp((t - a) / d);
function rng(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }

// ---------- offscreen layers ----------
function layer() { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; }
const L1 = layer(), L2 = layer();
let GRAIN, SLATE;
function makeTextures() {
  GRAIN = document.createElement('canvas'); GRAIN.width = 512; GRAIN.height = 512;
  const g = GRAIN.getContext('2d'), d = g.createImageData(512, 512), r = rng(7);
  for (let i = 0; i < d.data.length; i += 4) { const v = r() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
  g.putImageData(d, 0, 0);
  // charcoal chalk-board ground used behind cards and phone screens
  SLATE = layer(); const s = SLATE.getContext('2d');
  s.fillStyle = '#1b1b1c'; s.fillRect(0, 0, W, H);
  const r2 = rng(11);
  for (let i = 0; i < 9000; i++) { s.fillStyle = `rgba(255,255,255,${r2() * 0.045})`; s.fillRect(r2() * W, r2() * H, 1 + r2() * 3, 1 + r2() * 3); }
  for (let i = 0; i < 40; i++) { s.fillStyle = `rgba(255,255,255,${0.012 + r2() * 0.02})`; s.beginPath(); s.ellipse(r2() * W, r2() * H, 80 + r2() * 260, 30 + r2() * 120, r2() * 3, 0, 7); s.fill(); }
  const v = s.createRadialGradient(W / 2, H / 2, 300, W / 2, H / 2, 1250); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.65)');
  s.fillStyle = v; s.fillRect(0, 0, W, H);
}

// ---------- drawing helpers ----------
// draw image covering rect, zoom z about focal point (fx,fy) of the image
function cover(c, img, x, y, w, h, z = 1, fx = .5, fy = .5) {
  const s = Math.max(w / img.width, h / img.height) * z;
  const iw = img.width * s, ih = img.height * s;
  let ox = x + w / 2 - fx * iw, oy = y + h / 2 - fy * ih;
  ox = Math.min(x, Math.max(x + w - iw, ox)); oy = Math.min(y, Math.max(y + h - ih, oy));
  c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
  c.drawImage(img, ox, oy, iw, ih); c.restore();
}
function rrect(c, x, y, w, h, r) { c.beginPath(); c.roundRect(x, y, w, h, r); }
function shadowed(c, blur, oy, alpha, fn) { c.save(); c.shadowColor = `rgba(0,0,0,${alpha})`; c.shadowBlur = blur; c.shadowOffsetY = oy; fn(); c.restore(); }

// Bold condensed caption, typed on letter by letter like the reference.
const TYPE_CPS = 30;
function caption(c, t, at, lines, cx, cy, size = 118, opts = {}) {
  if (t < at) return;
  const font = opts.font || 'Anton', lh = size * (opts.lh || 1.08);
  const total = lines.join('').length;
  let shown = Math.floor((t - at) * TYPE_CPS);
  const out = opts.out != null ? clamp(1 - (t - opts.out) / .18) : 1;
  if (out <= 0) return;
  c.save(); c.globalAlpha = out;
  c.font = `${opts.weight || ''} ${size}px ${font}`.trim(); c.textAlign = 'left'; c.textBaseline = 'middle';
  let used = 0;
  lines.forEach((ln, i) => {
    const y = cy + (i - (lines.length - 1) / 2) * lh;
    const wFull = c.measureText(ln).width; let x = cx - wFull / 2;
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

// Presenter: a still of the stand-in doctor, kept alive with slow push-ins,
// a gentle handheld drift and punch-in framings on every cut.
const DOC = { a: { img: 'doc-a', fx: .47, fy: .27 }, b: { img: 'doc-b', fx: .5, fy: .3 } };
function presenter(c, t, s, v = 'a', z0 = 1, z1 = 1.05, yoff = 0) {
  const d = DOC[v], lt = t - s;
  const z = lerp(z0, z1, ease(lt / 5)) * (1 + .006 * Math.sin(t * 1.3));
  const dx = 6 * Math.sin(t * .7 + 1), dy = 5 * Math.sin(t * .9);
  c.fillStyle = '#0d1f19'; c.fillRect(0, 0, W, H);
  cover(c, IMG[d.img], dx - 8, yoff + dy - 8, W + 16, H + 16, z, d.fx, d.fy);
}

// Top half B-roll panel over the presenter: the reference's signature split screen.
const PANEL_H = 760, SPLIT_Y = 560;
function panel(c, t, s, img, o = {}) {
  const lt = t - s, z = lerp(o.z0 || 1.04, o.z1 || 1.14, lt / ((o.dur || 3)));
  cover(c, IMG[img], 0, 0, W, PANEL_H, z, o.fx || .5, o.fy || .5);
  const g = c.createLinearGradient(0, PANEL_H - 10, 0, PANEL_H + 40); g.addColorStop(0, 'rgba(0,0,0,.45)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  c.fillStyle = g; c.fillRect(0, PANEL_H, W, 40);
}

function grayscaleClip(c, img, path, drawFn) { c.save(); path(); c.clip(); c.filter = 'grayscale(1) contrast(1.1)'; drawFn(); c.filter = 'none'; c.restore(); }

// jagged torn edge, used by the red-tint wipe
function tornPath(c, yEdge, seed) {
  const r = rng(seed); c.beginPath(); c.moveTo(0, 0); c.lineTo(W, 0); c.lineTo(W, yEdge);
  for (let x = W; x >= 0; x -= 36) c.lineTo(x, yEdge + (r() - .5) * 70);
  c.closePath();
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

function pop(t, at, d = .32) { return back(prog(t, at, d)); }

// ---------- shots ----------
// tin: how the shot comes in. blur = defocus punch, zoomblur = stronger with flash, flare = light-leak burn.
const SHOTS = [
  { s: 0, e: 1.9, tin: 'cut', draw(c, t, s) { presenter(c, t, s, 'a', 1.0, 1.03, SPLIT_Y); panel(c, t, s, 'b03', { fy: .5, z0: 1.12, z1: 1.2, dur: 2 }); } },
  { s: 1.9, e: 3.8, tin: 'blur', draw(c, t, s) {
      presenter(c, t, s, 'a', 1.04, 1.07, SPLIT_Y); panel(c, t, s, 'b02', { fx: .52, fy: .45, dur: 2 });
      caption(c, t, 2.15, ['ACIDITY TABLETS'], W / 2, 600, 112);
  } },
  { s: 3.8, e: 7.07, tin: 'zoomblur', draw(c, t, s) {
      const z = lerp(1.0, 1.1, ease((t - s) / 3.3));
      cover(c, IMG.b01, 0, 0, W, H, z, .5, .4);
      const w = ease(prog(t, 5.35, .35)) * W; // colour drains left to right
      if (w > 0) grayscaleClip(c, null, () => { c.beginPath(); c.rect(0, 0, w, H); }, () => cover(c, IMG.b01, 0, 0, W, H, z, .5, .4));
      if (w > 0 && w < W) { c.fillStyle = 'rgba(255,255,255,.85)'; c.fillRect(w - 3, 0, 6, H); }
      caption(c, t, 3.95, ['8 MONTHS LATER...'], W / 2, 1300, 116);
      caption(c, t, 5.55, ['STILL BURNING!'], W / 2, 1430, 116);
  } },
  { s: 7.07, e: 9.47, tin: 'blur', draw(c, t, s) {
      presenter(c, t, s, 'b', 1.0, 1.04, SPLIT_Y);
      panel(c, t, s, 'c2', { fx: .4, fy: .5, dur: 2.4 });
      const k = ease(prog(t, 7.9, .45)); // red tint tears down the panel
      if (k > 0) {
        c.save(); c.beginPath(); c.rect(0, 0, W, PANEL_H); c.clip(); tornPath(c, k * (PANEL_H + 80) - 40, 5); c.clip();
        c.filter = 'grayscale(1) contrast(1.25)'; cover(c, IMG.c2, 0, 0, W, PANEL_H, lerp(1.04, 1.14, (t - s) / 2.4), .4, .5); c.filter = 'none';
        c.globalCompositeOperation = 'multiply'; c.fillStyle = '#ff1a10'; c.fillRect(0, 0, W, PANEL_H);
        c.globalCompositeOperation = 'screen'; c.fillStyle = 'rgba(120,0,0,.35)'; c.fillRect(0, 0, W, PANEL_H); c.restore();
      }
      caption(c, t, 8.0, ['BLOATED TOO'], W / 2, 600, 112);
  } },
  { s: 9.47, e: 13.1, tin: 'blur', draw(c, t, s) { presenter(c, t, s, 'a', 1.0, 1.06); } },
  { s: 13.1, e: 16.9, tin: 'cut', draw(c, t, s) { presenter(c, t, s, 'b', 1.28, 1.34); } },
  { s: 16.9, e: 20.17, tin: 'blur', draw(c, t, s) {
      presenter(c, t, s, 'b', 1.06, 1.1, SPLIT_Y); panel(c, t, s, 'b02', { fx: .55, fy: .4, z0: 1.2, z1: 1.3, dur: 3.3 });
      caption(c, t, 18.05, ['ONLY SURFACE RELIEF'], W / 2, 600, 104);
  } },
  { s: 20.17, e: 21.3, tin: 'cut', draw(c, t, s) { presenter(c, t, s, 'a', 1.14, 1.16); } },
  { s: 21.3, e: 24.44, tin: 'blur', draw(c, t, s) {
      presenter(c, t, s, 'a', 1.03, 1.06, SPLIT_Y); panel(c, t, s, 'b01', { fx: .5, fy: .42, z0: 1.05, z1: 1.1, dur: 3.2 });
      const anchor = [540, 330];
      const items = [['ACID', 175, 150, 21.55], ['GAS', 905, 150, 21.85], ['BLOAT', 170, 600, 22.15], ['PAIN', 910, 600, 22.45]];
      items.forEach(([lab, x, y, at]) => {
        const k = pop(t, at); if (k <= 0) return;
        c.save(); c.globalAlpha = clamp(k);
        c.setLineDash([10, 9]); c.lineWidth = 4; c.strokeStyle = 'rgba(255,255,255,.9)';
        c.beginPath(); c.moveTo(anchor[0], anchor[1]); c.lineTo(lerp(anchor[0], x, clamp(k)), lerp(anchor[1], y, clamp(k))); c.stroke(); c.setLineDash([]);
        c.translate(x, y); c.scale(k, k);
        shadowed(c, 20, 6, .5, () => { c.beginPath(); c.arc(0, 0, 78, 0, 7); c.fillStyle = '#fff'; c.fill(); });
        c.lineWidth = 7; c.strokeStyle = C.red; c.beginPath(); c.arc(0, 0, 70, 0, 7); c.stroke();
        c.fillStyle = C.red; c.font = '40px Anton'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(lab, 0, 2);
        c.restore();
      });
      const g = pop(t, 21.4, .4); if (g > 0) { c.save(); c.globalCompositeOperation = 'screen'; const rg = c.createRadialGradient(anchor[0], anchor[1], 0, anchor[0], anchor[1], 170 * g); rg.addColorStop(0, 'rgba(255,90,30,.85)'); rg.addColorStop(1, 'rgba(255,40,0,0)'); c.fillStyle = rg; c.fillRect(0, 0, W, PANEL_H); c.restore(); }
  } },
  { s: 24.44, e: 29.05, tin: 'zoomblur', draw(c, t, s) {
      c.filter = 'saturate(1.15)'; cover(c, IMG.b05, 0, 0, W, H, lerp(1.0, 1.14, ease((t - s) / 4.6)), .47, .55); c.filter = 'none';
      caption(c, t, 26.1, ['THE TROUBLE IS', 'INSIDE'], W / 2, 1480, 104);
  } },
  { s: 29.05, e: 33.03, tin: 'blur', draw(c, t, s) {
      cover(c, IMG.b06, 0, 0, W, H, lerp(1.0, 1.12, ease((t - s) / 4)), .46, .5);
      // magnifier bubble on the stomach lining
      const k = pop(t, 29.6, .4);
      if (k > 0) {
        const bx = 760, by = 520, R = 190 * k;
        c.save(); c.beginPath(); c.arc(bx, by, R, 0, 7); c.clip(); cover(c, IMG.b06, bx - 190, by - 190, 380, 380, 2.4, .78, .3); c.restore();
        c.lineWidth = 8; c.strokeStyle = '#fff'; c.beginPath(); c.arc(bx, by, R, 0, 7); c.stroke();
        c.lineWidth = 4; c.beginPath(); c.moveTo(560, 760); c.lineTo(lerp(560, bx - R * .7, k), lerp(760, by + R * .7, k)); c.stroke();
      }
      caption(c, t, 30.0, ['Gut lining', 'Inflammation'], W / 2, 1330, 92, { font: 'InterW', weight: 800, lh: 1.15 });
  } },
  { s: 33.03, e: 37.06, tin: 'blur', draw(c, t, s) {
      cover(c, IMG.b07, 0, 0, W, H, lerp(1.0, 1.15, ease((t - s) / 4)), .5, .5);
      caption(c, t, 33.35, ['GUT BACTERIA', 'IMBALANCE'], W / 2, 860, 120);
  } },
  { s: 37.06, e: 40.84, tin: 'blur', draw(c, t, s) {
      cover(c, IMG.b08, 0, 0, W, H, lerp(1.0, 1.12, ease((t - s) / 3.8)), .3, .42);
      caption(c, t, 37.4, ['LOW DIGESTIVE', 'ENZYMES'], W / 2, 1320, 120);
  } },
  { s: 40.84, e: 44.99, tin: 'blur', draw(c, t, s) {
      c.drawImage(SLATE, 0, 0);
      const cards = [['c1', 'HEARTBURN & ACIDITY', 50, 230, 41.0, -2.2, .5], ['c3', 'CONSTIPATION', 330, 740, 42.1, 1.8, .55], ['c2', 'GAS & BLOATING', 50, 1250, 43.15, -1.4, .4]];
      cards.forEach(([img, lab, x, y, at, rot, fx]) => {
        const k = pop(t, at, .34); if (k <= 0) return;
        const w = 700, h = 440, drift = 6 * Math.sin(t * 1.1 + x);
        c.save(); c.globalAlpha = clamp(k * 1.4); c.translate(x + w / 2, y + h / 2 + drift); c.rotate(rot * Math.PI / 180 * (2 - k)); c.scale(k, k);
        shadowed(c, 40, 14, .6, () => { rrect(c, -w / 2 - 10, -h / 2 - 10, w + 20, h + 20, 26); c.fillStyle = '#fff'; c.fill(); });
        c.save(); rrect(c, -w / 2, -h / 2, w, h, 18); c.clip(); cover(c, IMG[img], -w / 2, -h / 2, w, h, 1.05, fx, .45); c.restore();
        c.font = '42px Anton'; const tw = c.measureText(lab).width + 56;
        shadowed(c, 14, 4, .35, () => { rrect(c, -tw / 2, 20, tw, 74, 14); c.fillStyle = '#fff'; c.fill(); });
        c.fillStyle = '#1b1b1c'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(lab, 0, 58);
        c.restore();
      });
  } },
  { s: 44.99, e: 49.0, tin: 'flare', draw(c, t, s) { presenter(c, t, s, 'a', 1.0, 1.05); } },
  { s: 49.0, e: 50.6, tin: 'cut', draw(c, t, s) {
      presenter(c, t, s, 'b', 1.2, 1.24);
      const k = clamp(prog(t, 49.15, .3)) * clamp(1 - prog(t, 50.35, .25));
      if (k > 0) { c.save(); c.globalAlpha = k; c.font = '800 128px InterW'; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.shadowColor = 'rgba(0,0,0,.6)'; c.shadowBlur = 30; c.fillStyle = '#fff'; c.fillText(BRAND, W / 2, 1180 + (1 - k) * 30); c.restore(); }
  } },
  { s: 50.6, e: 56.78, tin: 'blur', draw(c, t, s) { phoneScene(c, t); } },
  { s: 56.78, e: 58.4, tin: 'blur', draw(c, t, s) { presenter(c, t, s, 'a', 1.12, 1.15); } },
  { s: 58.4, e: 60.78, tin: 'zoomblur', draw(c, t, s) {
      cover(c, IMG.kit, 0, 0, W, H, lerp(1.0, 1.06, ease((t - s) / 2.4)), .56, .45);
      caption(c, t, 58.6, ['PERSONAL', 'AYURVEDIC KIT'], W / 2, 1420, 124);
  } },
  { s: 60.78, e: 63.55, tin: 'blur', draw(c, t, s) {
      const z = lerp(1.0, 1.12, ease((t - s) / 2.8));
      cover(c, IMG.b04, 0, 0, W, H, z, .55, .5);
      const k = ease(prog(t, 61.7, .9));
      if (k > 0) { c.save(); c.globalAlpha = k; cover(c, IMG.b10, 0, 0, W, H, z, .55, .5); c.restore(); }
      caption(c, t, 62.0, ['HEALS FROM WITHIN'], W / 2, 1500, 108);
  } },
  { s: 63.55, e: 66.71, tin: 'blur', draw(c, t, s) { timelineCard(c, t, s); } },
  { s: 66.71, e: 69.66, tin: 'flare', draw(c, t, s) {
      presenter(c, t, s, 'b', 1.02, 1.06);
      caption(c, t, 66.95, ["DON'T IGNORE", 'ACIDITY'], W / 2, 1380, 132);
  } },
  { s: 69.66, e: DUR, tin: 'blur', draw(c, t, s) { endCard(c, t, s); } },
];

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
  c.lineWidth = 10; c.strokeStyle = '#0c0c0c'; rrect(c, PH.x, PH.y, PH.w, PH.h, 54); c.stroke();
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
function drawFrame(t) {
  t = clamp(t, 0, DUR - 1e-3);
  const i = shotAt(t), sh = SHOTS[i], lt = t - sh.s;
  const l = L1.getContext('2d'); l.save(); sh.draw(l, t, sh.s); l.restore();
  ctx.save(); ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  // incoming transition
  const TD = sh.tin === 'zoomblur' ? .28 : .22;
  if ((sh.tin === 'blur' || sh.tin === 'zoomblur') && lt < TD && i > 0) {
    const k = lt / TD, inv = 1 - ease(k), z = 1 + inv * (sh.tin === 'zoomblur' ? .16 : .07);
    ctx.filter = `blur(${inv * (sh.tin === 'zoomblur' ? 26 : 16)}px) brightness(${1 + inv * (sh.tin === 'zoomblur' ? .5 : .15)})`;
    ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-W / 2, -H / 2);
    ctx.drawImage(L1, 0, 0); ctx.filter = 'none';
  } else ctx.drawImage(L1, 0, 0);
  ctx.restore();
  // light-leak burns
  SHOTS.forEach(s2 => { if (s2.tin === 'flare') { const k = Math.max(0, 1 - Math.abs(t - s2.s) / .45); if (k > 0) lightLeak(ctx, t, s2.s - .45, ease(k)); } });
  // grain + vignette, the reference's soft filmic finish
  ctx.save(); ctx.globalAlpha = .05; ctx.globalCompositeOperation = 'overlay';
  const ox = Math.floor((t * 977) % 512), oy = Math.floor((t * 613) % 512);
  for (let y = -oy; y < H; y += 512) for (let x = -ox; x < W; x += 512) ctx.drawImage(GRAIN, x, y);
  ctx.restore();
  const v = ctx.createRadialGradient(W / 2, H / 2, 600, W / 2, H / 2, 1200); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.28)');
  ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
}

// sound cues for mix.py: whoosh on every blur/flare cut, pop on cards & callouts, keys while captions type
function cues() {
  const ev = [];
  SHOTS.forEach((s, i) => { if (i && s.tin !== 'cut') ev.push([s.s - .12, s.tin === 'flare' ? 'burn' : 'whoosh']); });
  [21.55, 21.85, 22.15, 22.45, 29.6, 41.0, 42.1, 43.15, 70.5].forEach(x => ev.push([x, 'pop']));
  [2.15, 3.95, 5.55, 8.0, 18.05, 26.1, 30.0, 33.35, 37.4, 50.75, 58.6, 62.0, 66.95].forEach(x => ev.push([x, 'type']));
  [51.55, 52.05].forEach(x => ev.push([x, 'click']));
  ev.push([54.2, 'ding']);
  return ev.sort((a, b) => a[0] - b[0]);
}
window.drawFrame = drawFrame; window.DUR = DUR; window.cues = cues; window.ready = ready;
