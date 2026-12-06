// One-theme explainer: maroon night, cream line-art, one gold bindu that carries the story.
// draw(t) is a pure function of time; data.js supplies T (phrase times), TOTAL and CH (word timings).
const W = 1080, H = 1920;
const cv = document.getElementById('c'); cv.width = W; cv.height = H;
const g = cv.getContext('2d');
const S = i => T[i][0], E = i => T[i][1];
const CREAM = '243,230,207', GOLD = '242,172,64', RED = '235,92,58', DIMC = '200,170,140';
const cl = x => x < 0 ? 0 : x > 1 ? 1 : x;
const pr = (t, a, b) => cl((t - a) / (b - a));
const lerp = (a, b, p) => a + (b - a) * p;
const eo = x => 1 - Math.pow(1 - cl(x), 3);
const eio = x => { x = cl(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const eback = x => { x = cl(x); const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const env = (t, a, b, fi = .35, fo = .35) => Math.min(pr(t, a, a + fi), 1 - pr(t, b - fo, b));
const rnd = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const FD = "'Tiro Devanagari Hindi'", FL = "'Cormorant Garamond'", FS = "'Mukta'";
const clean = w => w.replace(/[,।!?…“”‘’]/g, '');
function wt(ph, w, k = 0) {
  let n = 0;
  for (const c of CH) if (c.ph === ph) for (let j = 0; j < c.words.length; j++)
    if (clean(c.words[j]).includes(w)) { if (n++ === k) return c.times[j]; }
  throw new Error('word ' + ph + ' ' + w);
}
// ---------------------------------------------------------------- key times
const tONE = wt(2, 'एक');                 // swarm collapses to one
const tBURST = wt(6, '3306');            // bindu bursts into 3,306
const t33 = wt(8, '33');
const tSTAGE = [wt(17, '6'), wt(18, '3'), wt(19, '2'), wt(20, 'डेढ़'), wt(21, 'एक')];
const tPRANA = wt(23, 'प्राण');
const TS = wt(33, 'गिर');                 // the line snaps
const tQ = wt(34, 'आखिर');
const tPART = wt(35, 'Part');
const PUNCH = [tONE, tBURST, t33, S(10), S(11), S(12), S(13), S(14), ...tSTAGE, tPRANA, wt(26, 'कोटि'), wt(28, 'प्रकार'), TS, tQ + .05, tPART];
// heartbeats (same schedule as the sound bed)
const HB = [];
{ let t = S(16) - .2, gap = .82; while (t < E(21)) { HB.push(t); t += gap; gap = Math.max(.46, gap * .9); }
  t = S(32); while (t < TS - .3) { HB.push(t); t += .7; } }
const beat = t => { let v = 0; for (const b of HB) if (t >= b && t < b + 1) v += Math.exp(-(t - b) * 7) + .6 * Math.exp(-Math.max(0, t - b - .16) * 7) * (t > b + .16); return Math.min(1.3, v); };
// ---------------------------------------------------------------- drawing helpers
function font(o) { return `${o.it ? 'italic ' : ''}${o.w || 400} ${o.sz || 60}px ${o.f || FD}`; }
function tw(s, o) { g.save(); g.font = font(o); if (o.ls) g.letterSpacing = o.ls + 'px'; const w = g.measureText(s).width; g.restore(); return w; }
function txt(s, x, y, o = {}) {
  const a = o.a ?? 1; if (a <= .003) return;
  g.save(); g.globalAlpha = a; g.font = font(o); g.textAlign = o.al || 'center'; g.textBaseline = 'middle';
  if (o.ls) g.letterSpacing = o.ls + 'px';
  const col = o.c || CREAM;
  g.translate(x, y); if (o.rot) g.rotate(o.rot); if (o.sc && o.sc !== 1) g.scale(o.sc, o.sc);
  if (o.glow) { g.shadowColor = `rgba(${col},${o.glow})`; g.shadowBlur = o.gb || 34; }
  else { g.shadowColor = 'rgba(0,0,0,.45)'; g.shadowBlur = 14; }
  g.fillStyle = `rgb(${col})`; g.fillText(s, 0, 0);
  if (o.glow) { g.shadowBlur = 0; g.fillText(s, 0, 0); }
  g.restore();
}
// centred run of differently coloured pieces: segs = [[text, colour, alpha?], ...]
function run(segs, x, y, o = {}) {
  const ws = segs.map(s => tw(s[0], o)); const tot = ws.reduce((a, b) => a + b, 0);
  let cx = x - tot * (o.sc || 1) / 2;
  segs.forEach((s, i) => { txt(s[0], cx + ws[i] * (o.sc || 1) / 2, y, { ...o, c: s[1], a: (o.a ?? 1) * (s[2] ?? 1), glow: s[1] === GOLD ? (o.glow ?? .45) : o.glow2 }); cx += ws[i] * (o.sc || 1); });
}
function arcPts(cx, cy, r, a0, a1, n = 56) { const P = []; for (let i = 0; i <= n; i++) { const a = lerp(a0, a1, i / n); P.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); } return P; }
function ellPts(cx, cy, rx, ry, a0, a1, n = 64) { const P = []; for (let i = 0; i <= n; i++) { const a = lerp(a0, a1, i / n); P.push([cx + rx * Math.cos(a), cy + ry * Math.sin(a)]); } return P; }
function quadPts(p0, c, p1, n = 24) { const P = []; for (let i = 0; i <= n; i++) { const s = i / n, u = 1 - s; P.push([u * u * p0[0] + 2 * u * s * c[0] + s * s * p1[0], u * u * p0[1] + 2 * u * s * c[1] + s * s * p1[1]]); } return P; }
function bezPts(p0, p1, p2, p3, n = 28) { const P = []; for (let i = 0; i <= n; i++) { const s = i / n, u = 1 - s; P.push([0, 1].map(k => u * u * u * p0[k] + 3 * u * u * s * p1[k] + 3 * u * s * s * p2[k] + s * s * s * p3[k])); } return P; }
const xf = (P, ox, oy, s = 1) => P.map(([x, y]) => [ox + x * s, oy + y * s]);
function plen(P) { let L = 0; for (let i = 1; i < P.length; i++) L += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); return L; }
function pointAt(P, q) {
  let rem = plen(P) * cl(q);
  for (let i = 1; i < P.length; i++) { const d = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); if (d >= rem) { const k = d ? rem / d : 0; return [lerp(P[i - 1][0], P[i][0], k), lerp(P[i - 1][1], P[i][1], k)]; } rem -= d; }
  return P[P.length - 1];
}
function line(P, p = 1, o = {}) {
  const a = o.a ?? 1; if (p <= 0 || a <= .003) return;
  let rem = plen(P) * cl(p);
  g.save(); g.globalAlpha = a; g.strokeStyle = `rgb(${o.c || CREAM})`; g.lineWidth = o.lw || 3; g.lineCap = 'round'; g.lineJoin = 'round';
  if (o.glow) { g.shadowColor = `rgba(${o.c || CREAM},${o.glow})`; g.shadowBlur = o.gb || 18; }
  if (o.dash) g.setLineDash(o.dash);
  g.beginPath(); g.moveTo(P[0][0], P[0][1]);
  for (let i = 1; i < P.length && rem > 0; i++) {
    const d = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]);
    if (d <= rem) { g.lineTo(P[i][0], P[i][1]); rem -= d; }
    else { const k = rem / d; g.lineTo(lerp(P[i - 1][0], P[i][0], k), lerp(P[i - 1][1], P[i][1], k)); rem = 0; }
  }
  g.stroke(); g.restore();
}
function polys(PS, p, o = {}) { const Ls = PS.map(plen); let rem = Ls.reduce((a, b) => a + b, 0) * cl(p); for (let i = 0; i < PS.length && rem > 0; i++) { line(PS[i], Math.min(1, rem / Ls[i]), o); rem -= Ls[i]; } }
function dot(x, y, r, o = {}) {
  const a = o.a ?? 1; if (a <= .003 || r <= .05) return;
  g.save(); g.globalAlpha = a; const col = o.c || GOLD; g.fillStyle = `rgb(${col})`;
  if (o.glow !== 0) { g.shadowColor = `rgba(${col},${o.glow ?? .95})`; g.shadowBlur = o.gb || r * 3; }
  g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.restore();
}
function ring(x, y, r, o = {}) { line(arcPts(x, y, r, (o.a0 ?? -Math.PI / 2), (o.a0 ?? -Math.PI / 2) + Math.PI * 2, 90), o.p ?? 1, o); }
function flashRing(t, t0, x, y, R = 320, col = GOLD) { if (t < t0 || t > t0 + .9) return; const p = pr(t, t0, t0 + .9); ring(x, y, 20 + R * eo(p), { c: col, a: (1 - p) * .9, lw: 4 * (1 - p) + 1, glow: .8 }); }
// ---------------------------------------------------------------- cosmic background: nebula, galaxy, stars
const GR = [];
for (let k = 0; k < 4; k++) {
  const c = document.createElement('canvas'); c.width = 540; c.height = 960; const x = c.getContext('2d'); const id = x.createImageData(540, 960);
  for (let i = 0; i < id.data.length; i += 4) { const v = rnd(i * .37 + k * 9.1) * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; }
  x.putImageData(id, 0, 0); GR.push(c);
}
const dark = t => pr(t, S(29) - .2, S(29) + 2.4);
const ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const hsh = (i, j, s) => { const x = Math.sin(i * 127.1 + j * 311.7 + s * 74.7) * 43758.5453; return x - Math.floor(x); };
function vn(x, y, s) { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi, u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf); return lerp(lerp(hsh(xi, yi, s), hsh(xi + 1, yi, s), u), lerp(hsh(xi, yi + 1, s), hsh(xi + 1, yi + 1, s), u), v); }
function fbm(x, y, s) { let r = 0, a = .5; for (let o = 0; o < 6; o++) { r += a * vn(x, y, s + o * 13); x *= 2.03; y *= 2.03; a *= .5; } return r / .97; }
const NW = 1300, NH = 2300;
function nebula(sd, col) {
  const cw = NW / 4, ch = NH / 4, c = document.createElement('canvas'); c.width = cw; c.height = ch;
  const x = c.getContext('2d'), id = x.createImageData(cw, ch);
  for (let j = 0; j < ch; j++) for (let i = 0; i < cw; i++) {
    const q = fbm(i / 60 + sd, j / 60, sd + 1), r = fbm(i / 44 + 2.6 * q, j / 44 + 2.6 * q, sd + 2);
    const [R, G, B, A] = col(r, q, i / cw, j / ch), k = (j * cw + i) * 4;
    id.data[k] = R; id.data[k + 1] = G; id.data[k + 2] = B; id.data[k + 3] = A * 255;
  }
  x.putImageData(id, 0, 0); return c;
}
const mixc = (a, b, p) => a.map((v, i) => lerp(v, b[i], p));
const band = (u, v) => Math.exp(-Math.pow((u - .5 - (v - .5) * .55) / .3, 2));
const NEB_A = nebula(3, (r, q, u, v) => { const b = band(u, v), d = ss(.4, .8, r) * (.3 + .7 * b); const c = mixc(mixc([28, 20, 80], [120, 52, 165], ss(.2, .7, d)), [255, 175, 215], ss(.75, 1, d) * .7); return [...c, d * .95]; });
const NEB_B = nebula(11, (r, q, u, v) => { const b = band(u, v), d = ss(.55, .82, r) * (.25 + .75 * b); const c = mixc([35, 150, 180], [240, 175, 90], ss(.42, .62, q)); return [...c, d * .6]; });
const NEB_R = nebula(23, (r, q, u, v) => { const d = ss(.42, .8, r); const c = mixc([110, 12, 22], [255, 90, 55], ss(.5, 1, d)); return [...c, d * .9]; });
// a quiet spiral galaxy behind the stage
const GAL = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 1000; const x = c.getContext('2d');
  const cg = x.createRadialGradient(500, 500, 0, 500, 500, 160); cg.addColorStop(0, 'rgba(255,225,180,.55)'); cg.addColorStop(1, 'rgba(255,200,150,0)'); x.fillStyle = cg; x.fillRect(0, 0, 1000, 1000);
  for (let i = 0; i < 9000; i++) {
    const arm = i % 2, s = Math.pow(rnd(i * 1.7), .7), th = s * 9.5 + arm * Math.PI + (rnd(i * 2.3) - .5) * .9 * (1 - s * .5), r = 30 + s * 450 + (rnd(i * 3.1) - .5) * 40;
    const px = 500 + r * Math.cos(th), py = 500 + r * Math.sin(th), b = (1 - s) * .55 + .12;
    x.fillStyle = rnd(i * 5.3) < .3 ? `rgba(170,200,255,${b})` : `rgba(255,230,200,${b})`; x.fillRect(px, py, 1.6, 1.6);
  }
  return c;
})();
const STARS = [];
for (let i = 0; i < 1300; i++) { const L = i < 1000 ? 0 : i < 1260 ? 1 : 2; STARS.push({ L, r: 1160 * Math.sqrt(rnd(i * 1.31)), a: rnd(i * 2.71) * 6.283, s: [.9, 1.6, 2.6][L] * (.6 + .6 * rnd(i * 3.9)), b: [.45, .75, 1][L] * (.5 + .5 * rnd(i * 4.7)), f: 1 + 3 * rnd(i * 6.1), ph: rnd(i * 7.3) * 6.283, c: rnd(i * 8.9) < .3 ? '190,215,255' : rnd(i * 8.9) > .85 ? '255,215,170' : '255,255,255' }); }
const METEORS = [9.6, 40.6, 64.2, 79.2];
function bg(t) {
  const dk = dark(t), bt = beat(t) * (t > S(31) ? 1 : .35);
  g.fillStyle = '#02030b'; g.fillRect(0, 0, W, H);
  g.imageSmoothingQuality = 'high';
  g.save(); g.globalAlpha = .82 * (1 - .75 * dk); g.translate(540, 900); g.rotate(-.12 + t * .0025); g.drawImage(NEB_A, -NW / 2 + 40 * Math.sin(t * .05), -NH / 2 + 50 * Math.sin(t * .037), NW, NH); g.restore();
  const cg = g.createRadialGradient(540, 880, 0, 540, 880, 760); cg.addColorStop(0, `rgba(120,90,210,${.22 * (1 - dk)})`); cg.addColorStop(1, 'rgba(60,40,120,0)'); g.fillStyle = cg; g.fillRect(0, 0, W, H);
  g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = .28 * (1 - .8 * dk); g.translate(540, 880); g.rotate(t * .012); g.scale(1, .5); g.rotate(-.5); g.drawImage(GAL, -650, -650, 1300, 1300); g.restore();
  g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = .6 * (1 - .8 * dk); g.translate(540, 900); g.rotate(.15 - t * .004); g.drawImage(NEB_B, -NW / 2 - 50 * Math.sin(t * .045), -NH / 2 + 60 * Math.cos(t * .03), NW, NH); g.restore();
  if (dk > 0) { g.save(); g.globalAlpha = dk * Math.min(1, .42 + .6 * bt); g.translate(540, 900); g.rotate(t * .003); g.drawImage(NEB_R, -NW / 2, -NH / 2, NW, NH); g.restore(); }
  // stars, three depths turning at different speeds
  const om = [.004, .009, .016];
  for (const s of STARS) {
    const an = s.a + om[s.L] * t, x = 540 + s.r * Math.cos(an), y = 900 + s.r * Math.sin(an);
    if (x < -5 || x > W + 5 || y < -5 || y > H + 5) continue;
    const b = s.b * (.65 + .35 * Math.sin(t * s.f + s.ph)) * (1 - .3 * dk);
    if (s.L < 2) { g.globalAlpha = b; g.fillStyle = `rgb(${s.c})`; g.fillRect(x - s.s / 2, y - s.s / 2, s.s, s.s); }
    else { dot(x, y, s.s * .7, { c: s.c, a: b, gb: 12 }); line([[x - 9 * s.s, y], [x + 9 * s.s, y]], 1, { c: s.c, lw: 1, a: b * .45 }); line([[x, y - 9 * s.s], [x, y + 9 * s.s]], 1, { c: s.c, lw: 1, a: b * .45 }); }
  }
  g.globalAlpha = 1;
  for (const m of METEORS) { const q = pr(t, m, m + .7); if (q <= 0 || q >= 1) continue; const x0 = 980 - 700 * q, y0 = 180 + 330 * q; const gr = g.createLinearGradient(x0, y0, x0 + 200, y0 - 95); gr.addColorStop(0, `rgba(255,245,220,${.8 * Math.sin(q * Math.PI)})`); gr.addColorStop(1, 'rgba(255,245,220,0)'); g.strokeStyle = gr; g.lineWidth = 2; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x0 + 200, y0 - 95); g.stroke(); }
}
function grain(t) { g.save(); g.globalAlpha = .035; g.globalCompositeOperation = 'overlay'; g.drawImage(GR[Math.floor(t * 30) % 4], 0, 0, W, H); g.restore(); }
// ---------------------------------------------------------------- glowing rishi outlines (SVG paths sampled to polylines)
const PD = {
  head: 'M 0 -382 C 26 -382 42 -360 42 -330 C 42 -296 24 -270 0 -270 C -24 -270 -42 -296 -42 -330 C -42 -360 -26 -382 0 -382 Z',
  bun: 'M -22 -378 C -32 -400 -22 -430 0 -434 C 22 -430 32 -400 22 -378',
  band: 'M -25 -394 C -8 -388 8 -388 25 -394',
  ear: 'M -42 -338 C -53 -340 -53 -316 -41 -313',
  eye: 'M -25 -333 C -19 -326 -11 -326 -6 -332',
  tilak: 'M 0 -368 L 0 -350',
  beardL: 'M -40 -312 C -46 -268 -32 -228 -14 -206 C -8 -198 -3 -190 0 -182 C 3 -190 8 -198 14 -206 C 32 -228 46 -268 40 -312',
  beardS: 'M -40 -314 C -40 -284 -24 -258 0 -254 C 24 -258 40 -284 40 -314',
  mous: 'M -18 -297 C -10 -303 -4 -301 0 -297 C 4 -301 10 -303 18 -297',
  arm: 'M -16 -268 C -20 -254 -28 -248 -44 -245 C -84 -239 -114 -230 -128 -206 C -142 -182 -144 -150 -150 -118 C -158 -86 -170 -58 -160 -38 C -152 -26 -134 -22 -116 -28',
  torso: 'M -104 -196 C -100 -160 -96 -120 -92 -80',
  armUp: 'M 16 -268 C 20 -254 28 -248 44 -245 C 84 -239 114 -230 128 -206 C 142 -186 154 -166 162 -148 C 168 -178 170 -220 166 -256 C 164 -272 156 -288 162 -298 C 168 -306 180 -300 182 -286 C 186 -270 184 -256 178 -248',
  armIn: 'M 140 -158 C 146 -190 150 -222 150 -252',
  cloth: 'M -62 -243 C -20 -200 30 -150 92 -92',
  legs: 'M -92 -80 C -150 -72 -232 -52 -238 -16 C -242 10 -180 22 -100 22 L 100 22 C 180 22 242 10 238 -16 C 232 -52 150 -72 92 -80',
  fold: 'M -160 -30 C -100 -50 -36 -42 22 -12',
  mat: 'M -270 34 C -150 56 150 56 270 34',
  mala: 'M -30 -262 C -34 -220 -16 -176 0 -170 C 16 -176 34 -220 30 -262',
};
const mirrorD = d => { let k = 0; return d.replace(/-?\d+(\.\d+)?/g, m => (k++ % 2 === 0 ? String(-parseFloat(m)) : m)); };
const SVGNS = 'http://www.w3.org/2000/svg', SVGE = document.createElementNS(SVGNS, 'svg'); document.body.appendChild(SVGE);
function samp(d, step = 5) { const p = document.createElementNS(SVGNS, 'path'); p.setAttribute('d', d); SVGE.appendChild(p); const L = p.getTotalLength(), n = Math.max(2, Math.ceil(L / step)), P = []; for (let i = 0; i <= n; i++) { const q = p.getPointAtLength(L * i / n); P.push([q.x, q.y]); } p.remove(); return P; }
const both = k => [PD[k], mirrorD(PD[k])];
const FIGSPEC = {
  Y: [PD.head, PD.bun, PD.band, ...both('ear'), ...both('eye'), PD.beardL, PD.mous, PD.arm, ...both('torso'), PD.armUp, PD.armIn, PD.cloth, PD.legs, ...both('fold'), ['tilak', PD.tilak], ['mat', PD.mat]],
  S: [PD.head, PD.bun, PD.band, ...both('ear'), ...both('eye'), PD.beardS, PD.mous, ...both('arm'), ...both('torso'), PD.cloth, PD.legs, ...both('fold'), ['tilak', PD.tilak], ['mala', PD.mala], ['mat', PD.mat]],
  H: [PD.head, ...both('ear'), ...both('eye'), ...both('arm'), ...both('torso'), PD.legs, ...both('fold'), ['mat', PD.mat]],
};
const FIG = {}, FIGD = {};
for (const k in FIGSPEC) { FIG[k] = FIGSPEC[k].map(e => Array.isArray(e) ? { k: e[0], P: samp(e[1]) } : { P: samp(e) }); FIGD[k] = FIG[k].filter(e => !e.k).flatMap(e => e.P).filter((_, i) => i % 3 === 0); }
const SIL = [[-16, -272], [-44, -245], [-128, -206], [-150, -118], [-165, -50], [-238, -16], [-200, 18], [0, 22], [200, 18], [238, -16], [165, -50], [150, -118], [128, -206], [44, -245], [16, -272]];
const CS = '150,205,255', CYG = '255,198,105', CW = '243,222,185';
// o: t (for stardust), rot, nodust, dis (0..1 dissolve into falling dust)
function glowFig(kind, x, y, s, p, col, a, o = {}) {
  if (a <= .01 || p <= 0) return;
  const rot = o.rot || 0, cs = Math.cos(rot), sn = Math.sin(rot);
  const tr = ([px, py]) => { const X = px * s, Y = py * s; return [x + X * cs - Y * sn, y + X * sn + Y * cs]; };
  const T_ = P => P.map(tr);
  const dis = o.dis || 0, fa = a * (1 - ss(0, .6, dis));
  const [ax, ay] = tr([0, -210]);
  const gr = g.createRadialGradient(ax, ay, 0, ax, ay, 320 * s); gr.addColorStop(0, `rgba(${col},${.2 * fa * p})`); gr.addColorStop(1, `rgba(${col},0)`); g.fillStyle = gr; g.fillRect(ax - 320 * s, ay - 320 * s, 640 * s, 640 * s);
  if (kind !== 'H') { const [hx, hy] = tr([0, -330]); ring(hx, hy, 84 * s, { c: col, a: fa * .4 * pr(p, .55, 1), lw: Math.max(1, 2.2 * s / .8), glow: 1, gb: 22 }); }
  const F = FIG[kind], PS = F.filter(e => !e.k).map(e => T_(e.P));
  { const fp = pr(p, .5, 1) * fa; if (fp > .01) { g.save(); g.fillStyle = `rgba(6,7,22,${.62 * fp})`; g.beginPath();
    const B = T_(SIL); g.moveTo(...B[0]); for (const q of B) g.lineTo(...q); g.closePath();
    const Hd = T_(FIG[kind][0].P); g.moveTo(...Hd[0]); for (const q of Hd) g.lineTo(...q); g.closePath(); g.fill('nonzero'); g.restore(); } }
  const lw = Math.max(1.4, 3.6 * s / .8);
  if (fa > .01) {
    polys(PS, p, { c: col, lw: lw * 3.2, a: fa * .15, glow: 1, gb: 36 * s / .8 + 6 });
    polys(PS, p, { c: col, lw, a: fa * .95, glow: .9, gb: 14 * s / .8 + 3 });
    polys(PS, p, { c: '255,252,244', lw: lw * .38, a: fa * .85 });
    for (const e of F.filter(e => e.k)) {
      const P = T_(e.P), q = pr(p, .75, 1);
      if (e.k === 'mat') line(P, q, { c: col, lw: lw * .8, a: fa * .35, glow: .6 });
      else if (e.k === 'tilak') line(P, q, { c: '255,120,60', lw: lw * 1.3, a: fa, glow: 1 });
      else line(P, q, { c: GOLD, lw: lw * 1.5, a: fa * .9, dash: [.1, lw * 3.2], glow: .8 });
    }
  }
  const D = FIGD[kind], tt = o.t || 0;
  if (!o.nodust && dis <= 0) for (let i = 0; i < 40; i++) {
    const b = D[Math.floor(rnd(i * 4.1) * D.length)], ph = (tt * .28 + rnd(i * 3.3)) % 1;
    const [bx, by] = tr(b); dot(bx + 10 * s * Math.sin(tt * 1.3 + i), by - 90 * s * ph, Math.max(.8, 2.3 * s / .8), { c: col, a: Math.sin(ph * Math.PI) * .7 * a * p, glow: 0 });
  }
  if (dis > 0) for (let i = 0; i < D.length; i += 2) {
    const [bx, by] = tr(D[i]), an = rnd(i * 1.9) * 6.283, v = 40 + 160 * rnd(i * 2.9);
    dot(bx + Math.cos(an) * v * dis, by + Math.sin(an) * v * dis + 520 * dis * dis, Math.max(.8, 2.4 * s / .8) * (1 - dis * .6), { c: col, a: a * (1 - dis), glow: 0 });
  }
}
// ---------------------------------------------------------------- A: the 33-crore swarm
const ICN = [];
for (let r = 0; r < 26; r++) for (let c = 0; c < 13; c++) { const i = r * 13 + c; ICN.push({ x: (c - 6) * 90 + (r % 2) * 45 + (rnd(i) - .5) * 24, y: (r - 12.5) * 86 + (rnd(i + 99) - .5) * 24, k: Math.floor(rnd(i + 7) * 7), s: .85 + rnd(i + 3) * .45, gold: rnd(i + 11) < .1, ph: rnd(i + 5) * 6.28 }); }
function icon(k, x, y, s, a, col) {
  if (a <= .01) return;
  g.save(); g.translate(x, y); g.scale(s, s); g.globalAlpha = a; g.strokeStyle = `rgb(${col})`; g.fillStyle = `rgb(${col})`; g.lineWidth = 2.2; g.lineCap = 'round'; g.beginPath();
  if (k === 0) { g.moveTo(0, 10); g.quadraticCurveTo(-9, -2, 0, -15); g.quadraticCurveTo(9, -2, 0, 10); g.moveTo(-2, 10); g.quadraticCurveTo(-16, 4, -15, -8); g.moveTo(2, 10); g.quadraticCurveTo(16, 4, 15, -8); g.moveTo(-14, 12); g.lineTo(14, 12); g.stroke(); }
  else if (k === 1) { g.arc(0, 0, 13, Math.PI * .3, Math.PI * 1.7); g.arc(6, 0, 10.5, Math.PI * 1.6, Math.PI * .4, true); g.closePath(); g.stroke(); }
  else if (k === 2) { g.moveTo(0, -14); g.lineTo(0, 16); g.moveTo(-10, -13); g.quadraticCurveTo(-10, 0, 0, 0); g.quadraticCurveTo(10, 0, 10, -13); g.stroke(); }
  else if (k === 3) { g.moveTo(0, -15); g.bezierCurveTo(9, -4, 8, 5, 0, 7); g.bezierCurveTo(-8, 5, -9, -4, 0, -15); g.moveTo(-13, 9); g.quadraticCurveTo(0, 18, 13, 9); g.stroke(); }
  else if (k === 4) { for (let j = 0; j < 10; j++) { const r = j % 2 ? 6 : 14, an = -Math.PI / 2 + j * Math.PI / 5; j ? g.lineTo(r * Math.cos(an), r * Math.sin(an)) : g.moveTo(r * Math.cos(an), r * Math.sin(an)); } g.closePath(); g.stroke(); }
  else if (k === 5) { g.arc(0, 0, 12, 0, 7); g.stroke(); g.beginPath(); g.arc(0, 0, 3.5, 0, 7); g.fill(); }
  else { g.font = `400 34px ${FD}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('ॐ', 0, 3); }
  g.restore();
}
function fmtIN(n) { n = Math.max(0, Math.round(n)); const s = String(n); if (s.length <= 3) return s; const l3 = s.slice(-3), rest = s.slice(0, -3).replace(/\B(?=(\d{2})+(?!\d))/g, ','); return rest + ',' + l3; }
function swarm(t, a0, cy = 960) {
  if (a0 <= .01) return;
  const zf = lerp(1.35, .88, eo(pr(t, 0, 8)));
  const vort = 1.4 * eio(pr(t, S(1), tONE));
  const col = pr(t, S(2), tONE);
  const pc = Math.pow(col, 1.6);
  for (let i = 0; i < ICN.length; i++) {
    const it = ICN[i];
    let x = it.x * zf, y = it.y * zf + 10 * Math.sin(t * .8 + it.ph);
    const r = Math.hypot(x, y), an = Math.atan2(y, x) + vort * (420 / (r + 260)) + pc * 4;
    const rr = r * (1 - pc);
    x = 540 + rr * Math.cos(an); y = cy + rr * Math.sin(an);
    if (y < -40 || y > H + 40 || x < -40 || x > W + 40) continue;
    const tw_ = .5 + .5 * Math.sin(t * 2.2 + it.ph * 3);
    icon(it.k, x, y, it.s * (1 - .7 * pc), a0 * (it.gold ? .55 + .4 * tw_ : .3 + .12 * tw_) * (1 - pc * pc), it.gold ? GOLD : CREAM);
  }
}
function sceneA(t) {
  if (t > S(3) + .8) return;
  const fin = pr(t, .05, 1.1), fout = 1 - pr(t, S(3) - .3, S(3) + .3);
  swarm(t, fin * (t < tONE + .1 ? 1 : 0));
  // counter: up to 33 crore, struck, then rolls all the way down to 1
  let v = 33e7 * eo(pr(t, .9, wt(0, 'करोड़') + .1));
  const pd = eio(pr(t, wt(2, 'जवाब'), tONE));
  if (pd > 0) v = Math.exp(lerp(Math.log(33e7), 0, pd));
  const strike = pr(t, S(1) + .15, S(1) + .55) * (1 - pr(t, S(2) - .2, S(2) + .2));
  const pop = t > tONE ? 1 + .25 * Math.exp(-(t - tONE) * 7) : 1;
  const ca = fin * fout * (1 - .5 * strike);
  const s = fmtIN(v);
  txt(s, 540, 360, { sz: 128, c: GOLD, a: ca, glow: .5, sc: pop });
  if (strike > 0) { const w = tw(s, { sz: 128 }); line([[540 - w / 2 - 14, 352], [540 + w / 2 + 14, 352]], strike, { c: CREAM, lw: 6, a: fout }); }
  const l1 = env(t, wt(0, 'देवी-देवताओं'), S(1) + .5, .3, .3), l2 = env(t, S(1) + .45, S(2) + .2, .3, .3), l3 = env(t, tONE, S(3) + .3, .2, .3);
  txt('देवी-देवता', 540, 480, { sz: 62, a: l1 * fout });
  run([['असल गिनती ', CREAM], ['?', GOLD]], 540, 480, { sz: 62, a: l2 * fout });
  txt('सिर्फ़ एक', 540, 480, { sz: 66, c: GOLD, a: l3, glow: .5 });
  flashRing(t, tONE, 540, 960, 420);
  const tr = wt(1, 'ऋषि');
  glowFig('S', 540, 1290, .68, eo(pr(t, tr - .3, tr + 1.0)), CS, env(t, tr - .3, S(2) + .5, .3, .5), { t });
}
// ---------------------------------------------------------------- title → header
const tT0 = S(3) - .1, tH0 = S(4) - .15, tH1 = S(4) + .5;
function leaf(p, a) {
  const x0 = 110, x1 = 970, y0 = 880, y1 = 1060, r = 40;
  const P = [[x0 + r, y0], [x1 - r, y0], ...arcPts(x1 - r, y0 + r, r, -Math.PI / 2, 0, 10), [x1, y1 - r], ...arcPts(x1 - r, y1 - r, r, 0, Math.PI / 2, 10), [x0 + r, y1], ...arcPts(x0 + r, y1 - r, r, Math.PI / 2, Math.PI, 10), [x0, y0 + r], ...arcPts(x0 + r, y0 + r, r, Math.PI, Math.PI * 1.5, 10)];
  line(P, p, { a, lw: 3, glow: .3 });
  ring(150, 970, 10, { p: pr(p, .8, 1), a, lw: 2.5 }); ring(930, 970, 10, { p: pr(p, .8, 1), a, lw: 2.5 });
  line([[150, 905], [930, 905]], pr(p, .6, 1), { a: a * .35, lw: 2 }); line([[150, 1035], [930, 1035]], pr(p, .6, 1), { a: a * .35, lw: 2 });
}
function sceneTitle(t) {
  if (t < tT0 || t > tH1 + .1) return;
  const la = 1 - pr(t, tH0 - .1, tH0 + .3);
  leaf(eo(pr(t, tT0 + .1, tT0 + 1.0)), la);
  txt('अध्याय 3 · ब्राह्मण 9', 540, 815, { sz: 38, f: FS, w: 500, ls: 4, a: .75 * env(t, tT0 + .4, tH0 + .2, .4, .3) });
  txt('राजा जनक की सभा · लगभग 700 ई.पू.', 540, 1135, { sz: 36, f: FS, w: 500, a: .7 * env(t, tT0 + .9, tH0 + .2, .4, .3) });
  for (let i = 0; i < 7; i++) glowFig(i === 3 ? 'Y' : i % 2 ? 'S' : 'H', 170 + i * 123, 1345 - 30 * Math.cos((i - 3) / 3 * 1.3), .2, eo(pr(t, tT0 + .5 + i * .08, tT0 + 1.5 + i * .08)), i === 3 ? CYG : CW, .75 * la, { t, nodust: true });
  const m = eio(pr(t, tH0, tH1));
  const y = lerp(972, 178, m), sc = lerp(1, .39, m);
  const wp = eo(pr(t, tT0 + .3, tT0 + 1.1));
  g.save(); g.beginPath(); g.rect(0, 0, 120 + 860 * wp, H); g.clip();
  txt('बृहदारण्यक उपनिषद', 540, y, { sz: 92, sc, a: 1 - pr(t, tH1 - .1, tH1 + .1), glow: .25 * (1 - m) });
  g.restore();
}
function header(t) {
  if (t < tH1 - .1) return;
  const a = pr(t, tH1 - .1, tH1 + .1) * (1 - .45 * dark(t)) * (1 - pr(t, tQ - .4, tQ));
  const s = 'बृहदारण्यक उपनिषद · 3.9';
  const w = tw(s, { sz: 36 });
  txt(s, 540, 178, { sz: 36, a: a * .85 });
  dot(540 - w / 2 - 26, 180, 5, { a }); dot(540 + w / 2 + 26, 180, 5, { a });
}
// ---------------------------------------------------------------- B: the two sages
const SX = 300, YX = 780, SGY = 1060, HEADY = 640, FSC = .8;
function sceneSages(t) {
  const t0 = S(4), t1 = tBURST - .15;
  if (t < t0 - .1 || t > t1 + .1) return;
  const fa = 1 - pr(t, t1 - .5, t1), ty = wt(4, 'याज्ञवल्क्य');
  const sp = eo(pr(t, t0 + .1, t0 + 1.4)), yp = eo(pr(t, ty - .3, ty + 1.0));
  const sSpeak = env(t, S(5) - .1, E(5) + .3, .2, .3), ySpeak = env(t, S(6), t1, .2, .3);
  glowFig('S', SX, SGY, FSC, sp, CS, fa * (.7 + .3 * sSpeak), { t });
  glowFig('Y', YX, SGY, FSC, yp, CYG, fa * (.7 + .3 * ySpeak), { t });
  txt('शाकल्य', SX, 1140, { sz: 66, a: fa * pr(t, t0 + .6, t0 + 1.0) });
  txt('Śākalya', SX, 1196, { sz: 34, it: true, c: CS, a: .75 * fa * pr(t, t0 + .8, t0 + 1.2) });
  txt('याज्ञवल्क्य', YX, 1140, { sz: 66, a: fa * pr(t, ty, ty + .4) });
  txt('Yājñavalkya', YX, 1196, { sz: 34, it: true, c: CYG, a: .75 * fa * pr(t, ty + .2, ty + .6) });
  line(quadPts([SX, HEADY], [540, 470], [YX, HEADY], 40), eo(pr(t, S(5) - .2, S(5) + .5)), { a: fa * .5, lw: 2.5, dash: [3, 14] });
  const qp = eback(pr(t, S(5), S(5) + .45));
  txt('“देवता कितने हैं?”', 540, 400, { sz: 78, sc: .6 + .4 * qp, a: fa * pr(t, S(5), S(5) + .2), glow: .2 });
}
// ---------------------------------------------------------------- C: 3,306 → 33
const N3 = 3306, DCX = 540, DCY = 930, DR = 330;
const SEL = Array.from({ length: 33 }, (_, k) => Math.round((k + .5) * N3 / 33));
const RINGS = [[8, 120], [11, 200], [12, 280]];
function ringPos(k, t, cx = DCX, cy = DCY, s = 1) { // k in 0..32 → group index & xy
  let base = 0;
  for (let gi = 0; gi < 3; gi++) { const [n, r] = RINGS[gi]; if (k < base + n) { const a = -Math.PI / 2 + (k - base) * 2 * Math.PI / n + t * [.25, -.18, .12][gi]; return [gi, cx + s * r * Math.cos(a), cy + s * r * Math.sin(a)]; } base += n; }
  return [k === 31 ? 3 : 4, cx + s * (k === 31 ? -30 : 30), cy];
}
const GSTART = [0, 8, 19, 31, 32];
const SLOTX = [130, 300, 470, 640, 810], BARY = 300;
function sceneDisc(t) {
  if (t < tBURST - .05 || t > S(14) + .8) return;
  const tc = t33 - .4;                       // collapse
  const cp = eio(pr(t, tc, tc + .6));
  const rot = .06 * (t - tBURST);
  // the 3,306 field
  if (cp < 1) {
    g.save(); g.fillStyle = `rgb(${CREAM})`; g.globalAlpha = .85 * (1 - cp); g.beginPath();
    for (let i = 0; i < N3; i++) {
      const q = Math.sqrt((i + .5) / N3);
      const gp = eback(pr(t, tBURST + .5 * q, tBURST + .5 * q + .55));
      const jit = env(t, S(7), tc, .3, .2) * 3;
      const r = DR * q * gp * (1 - cp), a = i * 2.39996 + rot;
      const x = DCX + r * Math.cos(a) + jit * (rnd(i + Math.floor(t * 12)) - .5), y = DCY + r * Math.sin(a) + jit * (rnd(i * 3 + Math.floor(t * 12)) - .5);
      g.moveTo(x + 3.3, y); g.arc(x, y, 3.3, 0, 7);
    }
    g.fill(); g.restore();
  }
  // the 33 that survive, flying from the field into three rings + two
  const mini = eio(pr(t, S(10) - .3, S(10) + .15));
  const mcx = DCX, mcy = lerp(DCY, 1335, mini), ms = lerp(1, .36, mini);
  if (cp > 0) {
    for (let k = 0; k < 33; k++) {
      const i = SEL[k], q = Math.sqrt((i + .5) / N3), a = i * 2.39996 + rot;
      const x0 = DCX + DR * q * Math.cos(a), y0 = DCY + DR * q * Math.sin(a);
      const [gi, x1, y1] = ringPos(k, t, mcx, mcy, ms);
      let x = lerp(x0, x1, cp), y = lerp(y0, y1, cp), r = lerp(3.3, 9, cp) * lerp(1, .8, mini), a_ = 1;
      // each group leaves for its slot in the equation
      const tf = S(10 + gi), fp = eio(pr(t, tf - .05, tf + .35));
      if (fp > 0) { x = lerp(x, SLOTX[gi], fp); y = lerp(y, BARY - 10, fp); a_ = 1 - pr(fp, .7, 1); }
      const hi = env(t, tf - .25, tf + .1, .15, .1);
      dot(x, y, r * (1 + .5 * hi), { a: a_, glow: .8 });
    }
    const ra = pr(t, t33 + .1, t33 + .5) * (1 - pr(t, S(10) + .4, S(14)));
    for (let gi = 0; gi < 3; gi++) ring(mcx, mcy, RINGS[gi][1] * ms, { a: ra * .22 * (1 - pr(t, S(10 + gi) - .05, S(10 + gi) + .3)), lw: 2 });
  }
  // numerals
  const fa = 1 - pr(t, tc - .1, tc + .2);
  txt(fmtIN(3306 * eo(pr(t, tBURST, tBURST + .8))), 540, 470, { sz: 150, c: GOLD, glow: .45, a: pr(t, tBURST, tBURST + .15) * fa * (1 - .45 * pr(t, wt(7, 'नहीं'), wt(7, 'नहीं') + .3)) });
  const st = pr(t, wt(7, 'नहीं') - .1, wt(7, 'नहीं') + .3);
  if (st > 0) line([[320, 462], [760, 462]], st, { c: CREAM, lw: 7, a: fa });
  run([['“नहीं, ', CREAM], ['असल', GOLD], [' में कितने?”', CREAM]], 540, 1330, { sz: 64, a: env(t, wt(7, 'नहीं'), tc + .2, .25, .3) });
  // 33 → flies into the equation bar
  const fly = eio(pr(t, S(9) + .05, S(9) + .6));
  const p33 = pr(t, t33 - .05, t33 + .3);
  txt('33', lerp(540, 975, fly), lerp(470, BARY - 8, fly), { sz: 240, sc: lerp(1, .3, fly) * (.6 + .4 * eback(p33)), c: GOLD, glow: .5, a: p33 * (1 - pr(t, S(9) + .55, S(9) + .62)) });
  txt('?', 540, mcy, { sz: 110, a: env(t, S(9) + .3, S(10) - .2, .25, .2), c: CREAM });
}
// equation bar
const NAMES = ['वसु', 'रुद्र', 'आदित्य', 'इंद्र', 'प्रजापति'], NUMS = ['8', '11', '12', '1', '1'];
function sceneBar(t) {
  if (t < S(9) || t > tSTAGE[0] + .5) return;
  const a = 1 - pr(t, tSTAGE[0] - .25, tSTAGE[0] + .2), dy = -40 * pr(t, tSTAGE[0] - .25, tSTAGE[0] + .2);
  const bp = pr(t, S(9), S(9) + .6);
  for (let k = 0; k < 5; k++) {
    line([[SLOTX[k] - 55, BARY + 30 + dy], [SLOTX[k] + 55, BARY + 30 + dy]], pr(bp, k * .12, k * .12 + .4), { a: a * .7, lw: 2.5 });
    if (k < 4) txt('+', (SLOTX[k] + SLOTX[k + 1]) / 2, BARY - 6 + dy, { sz: 46, a: a * .6 * pr(bp, k * .12 + .2, k * .12 + .5) });
    const tf = S(10 + k) + .3, fp = pr(t, tf, tf + .25);
    txt(NUMS[k], SLOTX[k], BARY - 10 + dy, { sz: 66, c: GOLD, glow: .4, a: a * fp, sc: .5 + .5 * eback(fp) });
    txt(NAMES[k], SLOTX[k], BARY + 62 + dy, { sz: 28, f: FS, w: 600, a: a * .8 * fp });
  }
  const done = pr(t, S(14) + .55, S(14) + .8);
  txt('=', 890, BARY - 6 + dy, { sz: 50, a: a * .6 * pr(bp, .7, 1) });
  txt('33', 975, BARY - 8 + dy, { sz: 72, c: GOLD, a: a * pr(t, S(9) + .55, S(9) + .62) * (.55 + .45 * done), glow: .3 + .6 * done * Math.exp(-Math.max(0, t - S(14) - .55) * 2) });
}
// the five icons (8 vasu, 11 rudra, 12 aditya, indra, prajapati)
const ICX = 540, ICY = 880;
const VASU = ['अग्नि', 'पृथ्वी', 'वायु', 'अंतरिक्ष', 'आदित्य', 'द्यौ', 'चंद्रमा', 'नक्षत्र'];
const DESC = ['प्रकृति के आठ तत्व', 'दस प्राण + एक आत्मा', 'साल के बारह महीने', 'गरजता बादल · वज्र', 'यज्ञ'];
function iconScene(k, t, p, a) {
  if (a <= .01) return;
  const o = { a, lw: 3.2, glow: .3 };
  if (k === 0) {
    const PS = [];
    for (let j = 0; j < 8; j++) { const an = -Math.PI / 2 + j * Math.PI / 4, P = (r, d) => [ICX + r * Math.cos(an + d), ICY + r * Math.sin(an + d)]; PS.push([...quadPts(P(40, 0), P(125, .42), P(205, 0), 14), ...quadPts(P(205, 0), P(125, -.42), P(40, 0), 14)]); }
    polys(PS, p, o); ring(ICX, ICY, 34, { ...o, p });
    for (let j = 0; j < 8; j++) { const an = -Math.PI / 2 + j * Math.PI / 4, q = pr(p, .3 + j * .07, .45 + j * .07); dot(ICX + 228 * Math.cos(an), ICY + 228 * Math.sin(an), 7 * q, { a }); txt(VASU[j], ICX + 292 * Math.cos(an), ICY + 255 * Math.sin(an), { sz: 34, f: FS, w: 600, a: a * q }); }
  } else if (k === 1) {
    glowFig('H', ICX, ICY + 170, .82, p, CW, a, { t });
    const pts = [[0, -382], [-25, -330], [25, -330], [-128, -206], [128, -206], [-160, -38], [160, -38], [-238, -16], [238, -16], [0, 22]];
    pts.forEach(([x, y], j) => dot(ICX + x * .82, ICY + 170 + y * .82, 7 * pr(p, .35 + j * .05, .5 + j * .05), { a }));
    dot(ICX, ICY + 170 - 200 * .82, 14 * pr(p, .85, 1), { a, gb: 44 });
  } else if (k === 2) {
    ring(ICX, ICY, 74, { ...o, p: pr(p, 0, .4) });
    for (let j = 0; j < 12; j++) { const an = -Math.PI / 2 + j * Math.PI / 6, q = pr(p, .2 + j * .05, .4 + j * .05); line([[ICX + 104 * Math.cos(an), ICY + 104 * Math.sin(an)], [ICX + 236 * Math.cos(an), ICY + 236 * Math.sin(an)]], q, o); dot(ICX + 252 * Math.cos(an), ICY + 252 * Math.sin(an), 7 * q, { a }); }
    dot(ICX, ICY, 16 * pr(p, .3, .6), { a });
  } else if (k === 3) {
    const C = [...arcPts(ICX - 120, ICY - 120, 70, Math.PI * .8, Math.PI * 1.75, 20), ...arcPts(ICX, ICY - 160, 95, Math.PI * 1.1, Math.PI * 1.95, 24), ...arcPts(ICX + 125, ICY - 110, 65, Math.PI * 1.25, Math.PI * 2.2, 20)];
    line(C, pr(p, 0, .5), o);
    line([[ICX + 20, ICY - 90], [ICX - 60, ICY + 60], [ICX + 30, ICY + 60], [ICX - 50, ICY + 250]], pr(p, .35, 1), { ...o, c: GOLD, lw: 5, glow: .9 });
  } else {
    const B = [[ICX - 170, ICY + 60], [ICX + 170, ICY + 60], [ICX + 110, ICY + 230], [ICX - 110, ICY + 230], [ICX - 170, ICY + 60]];
    line(B, pr(p, 0, .5), o); line([[ICX - 150, ICY + 115], [ICX + 150, ICY + 115]], pr(p, .3, .6), { ...o, a: a * .5 });
    line([[ICX - 130, ICY + 172], [ICX + 130, ICY + 172]], pr(p, .35, .65), { ...o, a: a * .5 });
    [[0, 175, 0], [-75, 115, 1.3], [75, 120, 2.6]].forEach(([dx, h, ph]) => {
      const f = 1 + .07 * Math.sin(t * 13 + ph), x = ICX + dx, y = ICY + 50;
      const F = [...bezPts([x, y], [x - 48, y - h * .35], [x - 10, y - h * .7 * f], [x + 4 * Math.sin(t * 9 + ph), y - h * f], 16), ...bezPts([x + 4 * Math.sin(t * 9 + ph), y - h * f], [x + 14, y - h * .65 * f], [x + 48, y - h * .35], [x, y], 16)];
      line(F, pr(p, .45, 1), { ...o, c: GOLD, glow: .9 });
    });
  }
}
function sceneIcons(t) {
  if (t < S(10) - .1 || t > S(15) + .5) return;
  for (let k = 0; k < 5; k++) {
    const t0 = S(10 + k), t1 = k < 4 ? S(11 + k) : S(15) + .2;
    if (t < t0 - .05 || t > t1 + .1) continue;
    const a = env(t, t0 - .05, t1 + .1, .12, .18), p = eo(pr(t, t0, t0 + .5));
    iconScene(k, t, p, a);
    const pop = eback(pr(t, t0, t0 + .3));
    run([[NUMS[k] + ' ', GOLD], [NAMES[k], CREAM]], 540, 500, { sz: 104, a, sc: .7 + .3 * pop });
    txt(DESC[k], 540, 585, { sz: 42, f: FS, w: 500, a: a * .85 * pr(t, t0 + .12, t0 + .3) });
  }
}
// mid debate: the two rishis on one line, the bindu carries the question back and forth
const LY = 930, LX0 = 120, LX1 = 960;
function sceneDebateMid(t) {
  const t0 = S(15) - .1, t1 = tSTAGE[0] + .1;
  if (t < t0 || t > t1) return;
  const a = env(t, t0, t1, .3, .3);
  line([[540, LY], [LX0, LY]], eo(pr(t, t0, t0 + .6)), { a: a * .6, lw: 2.5 }); line([[540, LY], [LX1, LY]], eo(pr(t, t0, t0 + .6)), { a: a * .6, lw: 2.5 });
  const sS = env(t, S(15), E(15) + .3), sY = env(t, S(16), E(16) + .2);
  glowFig('S', 235, LY - 20, .5, eo(pr(t, t0, t0 + .7)), CS, a * (.7 + .3 * sS), { t });
  glowFig('Y', 845, LY - 20, .5, eo(pr(t, t0 + .1, t0 + .8)), CYG, a * (.7 + .3 * sY), { t });
  txt('शाकल्य', 235, LY + 60, { sz: 52, a: a * pr(t, t0 + .2, t0 + .5), c: sS > .5 ? GOLD : CREAM });
  txt('याज्ञवल्क्य', 845, LY + 60, { sz: 52, a: a * pr(t, t0 + .3, t0 + .6), c: sY > .5 ? GOLD : CREAM });
  txt('?', 235, LY - 290, { sz: 90, c: GOLD, glow: .6, a: a * env(t, wt(15, 'सवाल'), S(16) + .3, .2, .3), sc: .6 + .4 * eback(pr(t, wt(15, 'सवाल'), wt(15, 'सवाल') + .3)) });
}
// ---------------------------------------------------------------- D: 6 → 3 → 2 → 1½ → 1
const CCX = 540, CCY = 875;
function stagePos(st, j) {
  if (st === 0) return [CCX, CCY];
  if (st === 1) { const a = -Math.PI / 2 + j * Math.PI / 3; return [CCX + 215 * Math.cos(a), CCY + 215 * Math.sin(a)]; }
  if (st === 2) { const a = -Math.PI / 2 + Math.floor(j / 2) * 2 * Math.PI / 3; return [CCX + 235 * Math.cos(a), CCY + 20 + 235 * Math.sin(a)]; }
  if (st === 3) return [CCX + (j < 3 ? -175 : 175), CCY];
  if (st === 4) return [CCX + (j < 3 ? -120 : 140), CCY];
  return [CCX, CCY];
}
const LEDGER = [['6', 'छह — अग्नि, पृथ्वी, वायु…'], ['3', 'तीन लोक'], ['2', 'अन्न और प्राण'], ['1½', 'वायु, जो बहता है'], ['1', '?']];
const BIGN = ['6', '3', '2', 'डेढ़', 'एक'];
function sceneCount(t) {
  if (t < tSTAGE[0] - .1 || t > S(25) + .4) return;
  const fa = 1 - pr(t, S(25) - .3, S(25) + .3);
  // tracked dots
  let st = 0; for (let k = 0; k < 5; k++) if (t >= tSTAGE[k] - .05) st = k + 1;
  if (t < tSTAGE[4] + .05) {
    const tp = st > 0 ? tSTAGE[st - 1] - .05 : 0, q = eio(pr(t, tp, tp + .38));
    for (let j = 0; j < 6; j++) {
      const [x0, y0] = stagePos(st - 1 < 0 ? 0 : st - 1, j), [x1, y1] = stagePos(st, j);
      dot(lerp(x0, x1, q), lerp(y0, y1, q), 11 * (1 + .25 * beat(t)), { glow: .9 });
    }
  }
  const sa = k => env(t, tSTAGE[k] - .05, k < 4 ? tSTAGE[k + 1] + .05 : tSTAGE[k] + .3, .3, .15);
  // hexagon
  { const a = sa(0), p = pr(t, tSTAGE[0], tSTAGE[0] + .45); const P = []; for (let j = 0; j <= 6; j++) P.push(stagePos(1, j % 6)); line(P, p, { a: a * .75, lw: 2.5 });
    for (let j = 0; j < 6; j++) { const an = -Math.PI / 2 + j * Math.PI / 3; txt(['अग्नि', 'पृथ्वी', 'वायु', 'अंतरिक्ष', 'आदित्य', 'द्यौ'][j], CCX + 300 * Math.cos(an), CCY + 268 * Math.sin(an), { sz: 34, f: FS, w: 600, a: a * pr(t, tSTAGE[0] + .2 + j * .05, tSTAGE[0] + .4 + j * .05) }); } }
  { const a = sa(1), p = pr(t, tSTAGE[1], tSTAGE[1] + .4); const P = [0, 2, 4, 0].map(j => stagePos(2, j)); line(P, p, { a: a * .75, lw: 2.5 });
    ['पृथ्वी', 'अंतरिक्ष', 'द्यौ'].forEach((s, v) => { const an = -Math.PI / 2 + v * 2 * Math.PI / 3; txt(s, CCX + 310 * Math.cos(an), CCY + 20 + 300 * Math.sin(an) + (v ? 30 : -10), { sz: 36, f: FS, w: 600, a: a * pr(t, tSTAGE[1] + .2, tSTAGE[1] + .4) }); }); }
  { const a = sa(2), p = pr(t, tSTAGE[2], tSTAGE[2] + .5); const P = []; for (let i = 0; i <= 120; i++) { const s = i / 120 * Math.PI * 2, d = 1 + Math.sin(s) ** 2; P.push([CCX + 270 * Math.cos(s) / d, CCY + 270 * Math.sin(s) * Math.cos(s) / d]); } line(P, p, { a: a * .8, lw: 2.5 });
    txt('अन्न', CCX - 175, CCY + 95, { sz: 38, f: FS, w: 600, a: a * pr(t, tSTAGE[2] + .2, tSTAGE[2] + .4) }); txt('प्राण', CCX + 175, CCY + 95, { sz: 38, f: FS, w: 600, a: a * pr(t, tSTAGE[2] + .25, tSTAGE[2] + .45) }); }
  { const a = sa(3), p = pr(t, tSTAGE[3], tSTAGE[3] + .45); ring(CCX - 120, CCY, 95, { p, a: a * .8, lw: 2.5 }); line([...arcPts(CCX + 140, CCY, 95, -Math.PI / 2, Math.PI / 2, 40), [CCX + 140, CCY - 95]], p, { a: a * .8, lw: 2.5 });
    txt('वायु · जो बहता है', CCX, CCY + 170, { sz: 38, f: FS, w: 600, a: a * pr(t, tSTAGE[3] + .2, tSTAGE[3] + .4) }); }
  flashRing(t, tSTAGE[4], CCX, CCY, 380);
  // big numeral
  for (let k = 0; k < 5; k++) {
    const t0 = tSTAGE[k], t1 = k < 4 ? tSTAGE[k + 1] : wt(22, 'कौन') - .2;
    const a = env(t, t0 - .05, t1, .1, .15), pop = eback(pr(t, t0 - .05, t0 + .25));
    txt(BIGN[k], 540, 470, { sz: k === 3 ? 170 : k === 4 ? 190 : 220, c: k === 4 ? CREAM : GOLD, glow: .45, a, sc: .6 + .4 * pop });
  }
  // ledger
  const lx = 250, ly = 1195;
  for (let k = 0; k < 5; k++) {
    const a = fa * pr(t, tSTAGE[k] + .1, tSTAGE[k] + .35);
    txt(LEDGER[k][0], lx, ly + k * 56, { sz: 44, c: GOLD, al: 'right', a });
    const isP = k === 4 && t > tPRANA;
    txt(isP ? 'प्राण' : LEDGER[k][1], lx + 34, ly + k * 56 + 2, { sz: 38, f: FS, w: isP ? 700 : 500, al: 'left', a: a * (isP ? 1 : .8), c: isP ? GOLD : CREAM });
  }
}
// ---------------------------------------------------------------- E: prana
function scenePrana(t) {
  if (t < S(22) || t > S(25) + .4) return;
  const fa = 1 - pr(t, S(25) - .3, S(25) + .3);
  const qa = env(t, wt(22, 'कौन') - .25, tPRANA + .05, .25, .12);
  run([['वो ', CREAM], ['एक', GOLD], [' कौन?', CREAM]], 540, 470, { sz: 96, a: qa });
  // searching orbit
  const oa = env(t, wt(22, 'पूछा'), tPRANA + .1, .4, .2);
  if (oa > 0) { const a0 = t * 2.4; line(arcPts(CCX, CCY, 120, a0, a0 + Math.PI * 1.5, 60), 1, { a: oa * .6, lw: 2.5, dash: [2, 12] }); }
  const pp = pr(t, tPRANA - .05, tPRANA + .3);
  txt('प्राण', 540, 450, { sz: 200, c: GOLD, glow: .55, a: pp * fa, sc: .6 + .4 * eback(pp) });
  txt('श्वास · जीवन का आधार', 540, 585, { sz: 46, f: FS, w: 500, a: fa * .9 * pr(t, wt(24, 'जीवन') - .1, wt(24, 'जीवन') + .3) });
  const br = 1 + .07 * Math.sin((t - tPRANA) * 2 * Math.PI / 3.2);
  [95, 175, 260].forEach((r, i) => ring(CCX, CCY, r * br, { p: eo(pr(t, tPRANA + i * .15, tPRANA + .6 + i * .15)), a: fa * [.8, .5, .28][i], lw: 3 - i * .5, glow: .4 }));
  flashRing(t, tPRANA, CCX, CCY, 460);
}
// ---------------------------------------------------------------- F: koti
const KJ = [540, 735], KL = [285, 880], KR = [795, 880];
const CLX = [200, 375, 560, 735, 880];
function clusterPos(k) { let gi = 0; while (gi < 4 && k >= GSTART[gi + 1]) gi++; const j = k - GSTART[gi], cols = [4, 4, 4, 1, 1][gi]; const n = [8, 11, 12, 1, 1][gi]; const rows = Math.ceil(n / cols); const c = j % cols, r = Math.floor(j / cols); return [gi, CLX[gi] + (c - (Math.min(cols, n) - 1) / 2) * 26, 1235 + (r - (rows - 1) / 2) * 26]; }
function sceneKoti(t) {
  const t0 = S(25), t1 = S(29) + .3;
  if (t < t0 || t > t1) return;
  const fa = 1 - pr(t, S(29) - .35, S(29) + .25);
  // callback: the faint swarm of "33 crore" returns for the question
  const sw = env(t, wt(25, 'करोड़') - .6, S(26) + .3, .5, .6) * .5;
  if (sw > .01) swarm(4.5 + (t - S(25)) * .3, sw);
  const tK = wt(25, 'कोटि'), mv = eio(pr(t, S(26) - .15, S(26) + .55));
  const w33 = tw('33 ', { sz: 150 }), wK = tw('कोटि', { sz: 150 }), x0 = 540 - (w33 + wK) / 2;
  const a33 = pr(t, wt(25, '33') - .05, wt(25, '33') + .2) * (1 - mv);
  txt('33', x0 + w33 / 2 - 30 - 120 * mv, 580, { sz: 150, c: GOLD, glow: .4, a: a33 });
  const ka = pr(t, tK - .05, tK + .2) * fa;
  txt('कोटि', lerp(x0 + w33 + wK / 2, 540, mv), lerp(580, 560, mv), { sz: 150, sc: lerp(1, 1.45, mv) * (.8 + .2 * eback(pr(t, tK - .05, tK + .25))), a: ka, glow: .2 + .3 * mv });
  const tC = wt(25, 'करोड़');
  const ca = env(t, tC - .3, S(26) + .1, .2, .3);
  run([['= ', CREAM], [fmtIN(33e7 * eo(pr(t, tC - .3, tC + .5))), GOLD], [' ?', CREAM]], 540, 760, { sz: 92, a: ca, rot: 0 });
  // the branch
  txt('koṭi', 540, 662, { sz: 40, it: true, a: fa * .65 * pr(t, S(26) + .5, S(26) + .9) });
  line([[540, 690], KJ], pr(t, S(26) + .6, S(26) + .8), { a: fa * .85, lw: 3 });
  const tL = wt(26, 'करोड़'), tR = wt(27, 'प्रकार');
  line(bezPts(KJ, [540, 800], [KL[0], 760], KL), eo(pr(t, tL - .4, tL + .1)), { a: fa * .85, lw: 3 });
  line(bezPts(KJ, [540, 800], [KR[0], 760], KR), eo(pr(t, tR - .4, tR + .1)), { a: fa * .85, lw: 3 });
  const dimL = 1 - .55 * pr(t, wt(28, 'प्रकार') - .2, wt(28, 'प्रकार') + .3);
  txt('करोड़', KL[0], 945, { sz: 86, a: fa * dimL * pr(t, tL - .05, tL + .25) });
  txt('10,00,00,000', KL[0], 1012, { sz: 36, f: FS, w: 500, a: fa * dimL * .7 * pr(t, tL + .2, tL + .5) });
  txt('प्रकार', KR[0], 945, { sz: 86, c: GOLD, glow: .45, a: fa * pr(t, tR - .05, tR + .25), sc: .7 + .3 * eback(pr(t, tR - .05, tR + .3)) });
  txt('या श्रेणी', KR[0], 1012, { sz: 40, f: FS, w: 500, a: fa * .85 * pr(t, wt(27, 'श्रेणी') - .1, wt(27, 'श्रेणी') + .2) });
  // 33 कोटि = 33 प्रकार, and 33 kinds fly out of the node
  run([['33 कोटि = 33 ', CREAM], ['प्रकार', GOLD]], 540, 1110, { sz: 70, a: fa * pr(t, wt(28, 'कोटि') - .1, wt(28, 'कोटि') + .3) });
  const tf = wt(28, 'प्रकार');
  for (let k = 0; k < 33; k++) {
    const [gi, x1, y1] = clusterPos(k), q = eio(pr(t, tf + k * .02, tf + .5 + k * .02));
    if (q <= 0) continue;
    const P = quadPts([KR[0] + 120, 960], [lerp(KR[0] + 120, x1, .6), 1330], [x1, y1], 12);
    const [x, y] = pointAt(P, q); dot(x, y, 7, { a: fa, glow: .7 });
  }
  NAMES.forEach((s, gi) => txt(s, CLX[gi], 1325, { sz: 32, f: FS, w: 600, a: fa * .85 * pr(t, tf + .6 + gi * .08, tf + .9 + gi * .08) }));
}
// ---------------------------------------------------------------- G: the warning
const FY = 960, FX0 = 140, FX1 = 940;
const QL = []; for (let j = 0; j < 9; j++) QL.push(wt(30, 'लगातार') - .2 + 1.45 * Math.sqrt(j / 8));
function sceneFinal(t) {
  if (t < S(29) - .1) return;
  const endA = 1 - pr(t, tQ - .45, tQ);
  const lp = eo(pr(t, S(29) + .4, S(29) + 2.2));
  const vib = pr(t, S(32), TS) * 5;
  const wav = x => vib * Math.sin(x * .045 + t * 38) * Math.sin((x - FX0) / (FX1 - FX0) * Math.PI);
  const sn = t >= TS;
  if (!sn) {
    const P = []; for (let x = 540; x >= lerp(540, FX0, lp); x -= 10) P.push([x, FY + wav(x)]);
    const Q = []; for (let x = 540; x <= lerp(540, FX1, lp); x += 10) Q.push([x, FY + wav(x)]);
    if (P.length > 1) line(P, 1, { lw: 3.2, a: .9, glow: .2 }); if (Q.length > 1) line(Q, 1, { lw: 3.2, a: .9, glow: .2 });
  } else {
    // snapped: the left half swings down from its anchor, the right half recoils
    const th = 1.25 * eback(pr(t, TS, TS + .75)), L = 400;
    line([[FX0, FY], [FX0 + L * Math.cos(th), FY + L * Math.sin(th)]], 1, { lw: 3.2, a: .9 * endA });
    const rr = -.1 * Math.sin((t - TS) * 18) * Math.exp(-(t - TS) * 4);
    line([[FX1, FY], [FX1 - L * Math.cos(rr), FY - L * Math.sin(rr)]], 1, { lw: 3.2, a: .9 * endA });
    for (let i = 0; i < 26; i++) { const dt = t - TS; if (dt > .9) break; const an = -Math.PI * rnd(i + 3), v = 300 + 600 * rnd(i + 8); dot(540 + Math.cos(an) * v * dt, FY + Math.sin(an) * v * dt + 1500 * dt * dt, 3.5 * (1 - dt / .9), { a: 1 - dt / .9 }); }
  }
  txt('अभी बाकी है…', 540, 700, { sz: 64, a: .8 * env(t, wt(29, 'बाकी') - .2, S(30) + .3, .3, .3) });
  // names, Shakalya's falls with his half of the line
  const sa = pr(t, S(30), S(30) + .35), ya = pr(t, wt(30, 'याज्ञवल्क्य'), wt(30, 'याज्ञवल्क्य') + .35);
  const dimS = 1 - .55 * pr(t, wt(31, 'नहीं'), wt(31, 'नहीं') + .4);
  const fall = sn ? (t - TS) : 0;
  const th = sn ? 1.25 * eback(pr(t, TS, TS + .75)) : 0, sd = 95;
  const yS = env(t, wt(31, 'याज्ञवल्क्य'), wt(31, 'पूछ'), .2, .3);
  glowFig('S', FX0 + sd * Math.cos(th), FY - 14 + sd * Math.sin(th), .48, eo(pr(t, S(30) - .1, S(30) + .7)), CS, dimS * (1 - pr(t, tQ - .5, tQ)), { t, rot: th, dis: sn ? pr(t, TS + .05, TS + 1.3) : 0 });
  glowFig('Y', 845, FY - 14, .48, eo(pr(t, wt(30, 'याज्ञवल्क्य') - .2, wt(30, 'याज्ञवल्क्य') + .6)), CYG, endA * (.75 + .25 * yS), { t });
  txt('शाकल्य', 235 + 120 * fall, FY + 62 + 900 * fall * fall, { sz: 56, a: sa * dimS * (1 - pr(fall, .4, .9)), rot: 1.6 * fall * fall });
  txt('याज्ञवल्क्य', 845, FY + 62, { sz: 56, a: ya * endA, c: yS > .5 ? GOLD : CREAM });
  // the barrage of questions
  QL.forEach((l, j) => { const q = pr(t, l, l + .55); if (q <= 0 || q >= 1) return; const P = quadPts([330, 790], [540, 640 - 40 * (j % 3)], [750, 790], 20); const [x, y] = pointAt(P, eio(q)); txt('?', x, y, { sz: 54, a: Math.sin(q * Math.PI) * .9 }); });
  // one question back, slow and gold
  const tq = wt(31, 'सवाल'), qq = eio(pr(t, tq - .3, tq + 1.1));
  const qa = env(t, tq - .4, wt(32, 'चेतावनी') - .2, .3, .4);
  if (qa > 0) { const [x, y] = pointAt(quadPts([845, 620], [540, 460], [235, 620], 30), qq); txt('?', x, y, { sz: 130, c: GOLD, glow: .8, a: qa, rot: (1 - qq) * .5 }); }
  txt('…', 345, 760, { sz: 70, a: .7 * env(t, wt(31, 'नहीं') + .2, S(33), .3, .3) });
  txt('चेतावनी', 540, 690, { sz: 92, c: RED, glow: .6, a: env(t, wt(32, 'चेतावनी') - .1, S(33) - .05, .2, .2) });
  // the quote
  const q1 = env(t, S(33) - .05, tQ, .25, .35), q2 = env(t, wt(33, 'तो') - .05, tQ, .2, .35);
  g.save(); g.beginPath(); g.rect(0, 0, 80 + 960 * eo(pr(t, S(33) - .05, S(33) + .8)), H); g.clip();
  txt('“अगर इसका जवाब नहीं दिया…', 540, 720, { sz: 66, a: q1 });
  g.restore();
  run([['…तो तुम्हारा ', CREAM], ['सिर गिर जाएगा!”', RED]], 540, 1190, { sz: 66, a: q2, glow: .55, glow2: 0 });
  txt('— बृहदारण्यक उपनिषद 3.9.26', 540, 1268, { sz: 34, f: FS, w: 500, a: .65 * env(t, TS + .4, tQ, .4, .35) });
  // the question, then Part 2
  const qp = pr(t, tQ - .05, tQ + .35), up = eio(pr(t, S(35) - .1, S(35) + .6));
  txt('?', 540, lerp(820, 520, up), { sz: 440, c: GOLD, glow: .7 + .25 * Math.sin(t * 5), a: qp * (1 - pr(t, TOTAL - .5, TOTAL)), sc: (.6 + .4 * eback(qp)) * lerp(1, .55, up) });
  const pa = pr(t, tPART - .45, tPART - .05);
  txt('Part 2', 540, 930, { sz: 190, f: FL, w: 600, c: GOLD, glow: .5, a: pa, sc: .75 + .25 * eback(pa) });
  txt('वो सवाल, जिसकी कीमत एक सिर थी', 540, 1070, { sz: 50, a: .9 * pr(t, tPART + .4, tPART + .8) });
}
// ---------------------------------------------------------------- the bindu
const DK = [ // t, x, y, r, a, [via]
  [0, 540, 960, 0, 0], [tONE - .02, 540, 960, 0, 0], [tONE + .08, 540, 960, 17, 1],
  [S(3) - .2, 540, 960, 17, 1], [S(3) + .4, 540, 700, 13, 1],
  [S(4) - .1, 540, 700, 13, 1], [S(4) + .6, SX, HEADY, 13, 1],
  [S(5) + .2, SX, HEADY, 13, 1], [S(5) + 1.0, YX, HEADY, 13, 1, [540, 470]],
  [tBURST - .55, YX, HEADY, 13, 1], [tBURST - .1, DCX, DCY, 17, 1, [700, 820]], [tBURST + .05, DCX, DCY, 0, 1],
  [S(15) - .2, 370, LY - 120, 0, 0], [S(15) + .2, 370, LY - 120, 13, 1],
  [wt(15, 'सवाल') - .2, 370, LY - 120, 13, 1], [wt(15, 'सवाल') + .6, 710, LY - 120, 13, 1, [540, 720]],
  [S(16) + .5, 710, LY - 120, 13, 1], [tSTAGE[0] - .1, CCX, CCY, 14, 1, [700, 760]], [tSTAGE[0] - .05, CCX, CCY, 0, 0],
  [tSTAGE[4], CCX, CCY, 0, 0], [tSTAGE[4] + .05, CCX, CCY, 22, 1],
  [wt(25, '33') - .5, CCX, CCY, 22, 1], [wt(25, '33') + .1, CCX, 600, 0, 0, [540, 760]],
  [S(26) + .6, KJ[0], KJ[1], 0, 0], [S(26) + .8, KJ[0], KJ[1], 12, 1],
  [S(29) - .2, KJ[0], KJ[1], 12, 1], [S(29) + .4, 540, FY, 15, 1],
];
function drawDot(t) {
  let k = 0; while (k < DK.length - 1 && DK[k + 1][0] <= t) k++;
  let x, y, r, a;
  if (k === DK.length - 1) [, x, y, r, a] = DK[k];
  else {
    const A = DK[k], B = DK[k + 1], q = eio(pr(t, A[0], B[0]));
    if (B[5]) [x, y] = pointAt(quadPts([A[1], A[2]], B[5], [B[1], B[2]], 30), q); else { x = lerp(A[1], B[1], q); y = lerp(A[2], B[2], q); }
    r = lerp(A[3], B[3], q); a = lerp(A[4], B[4], q);
  }
  if (t >= TS) { const d = t - TS; x += 60 * d; y += 1100 * d * d; a *= 1 - pr(d, .4, .8); }
  if (t > tPRANA && t < S(25)) r *= 1 + .08 * Math.sin((t - tPRANA) * 2 * Math.PI / 3.2);
  if (t > S(30) && t < S(31)) { x += 3 * Math.sin(t * 60); }
  r *= 1 + .3 * beat(t);
  dot(x, y, r, { a, glow: 1, gb: r * 3.5 });
  if (a > .5 && r > 8) dot(x, y, r * .45, { c: '255,240,210', a, glow: 0 });
}
// ---------------------------------------------------------------- subtitles
const SUP = new Set([5, 7, 10, 11, 12, 13, 14, 17, 18, 19, 20, 23, 33]);
function subs(t) {
  let c = null; for (const x of CH) if (t >= x.times[0] - .04 && t < x.end) c = x;
  if (!c || SUP.has(c.ph)) return;
  const a = pr(t, c.times[0] - .04, c.times[0] + .08) * (1 - pr(t, c.end - .06, c.end));
  let cur = 0; c.words.forEach((w, j) => { if (t >= c.times[j] - .03) cur = j; });
  const o = { sz: 56, f: FS, w: 700 };
  const ws = c.words.map(w => tw(w, o)), sp = 16, tot = ws.reduce((x, y) => x + y, 0) + sp * (ws.length - 1);
  let x = 540 - tot / 2;
  c.words.forEach((w, j) => { txt(w, x + ws[j] / 2, 1500, { ...o, c: j === cur ? GOLD : CREAM, a: a * (j === cur ? 1 : .85), glow: j === cur ? .35 : 0 }); x += ws[j] + sp; });
}
function flashes(t) {
  for (const [t0, s] of [[TS, .55], [S(13), .25], [tONE, .25]]) { if (t >= t0 && t < t0 + .35) { g.fillStyle = `rgba(255,236,200,${s * (1 - (t - t0) / .35)})`; g.fillRect(0, 0, W, H); } }
  // edge vignette
  const v = g.createRadialGradient(540, 900, 600, 540, 900, 1250); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.5)'); g.fillStyle = v; g.fillRect(0, 0, W, H);
  if (t > TOTAL - .6) { g.fillStyle = `rgba(0,0,0,${pr(t, TOTAL - .6, TOTAL) * .6})`; g.fillRect(0, 0, W, H); }
}
function draw(t) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.shadowBlur = 0; g.globalCompositeOperation = 'source-over';
  bg(t);
  let z = 1 + .012 * Math.sin(t * .35);
  for (const p of PUNCH) if (t >= p && t < p + 1) z += .03 * Math.exp(-(t - p) * 6);
  let sx = 0, sy = 0;
  if (t >= TS && t < TS + .5) { const k = Math.exp(-(t - TS) * 7) * 18; sx = (rnd(Math.floor(t * 60)) - .5) * 2 * k; sy = (rnd(Math.floor(t * 60) + 3) - .5) * 2 * k; }
  g.save(); g.translate(540 + sx, 900 + sy); g.scale(z, z); g.translate(-540, -900);
  sceneA(t); sceneTitle(t); header(t); sceneSages(t); sceneDisc(t); sceneBar(t); sceneIcons(t); sceneDebateMid(t); sceneCount(t); scenePrana(t); sceneKoti(t); sceneFinal(t);
  drawDot(t);
  g.restore();
  subs(t);
  flashes(t);
  grain(t);
}
window.draw = draw;
window.ready = true;
