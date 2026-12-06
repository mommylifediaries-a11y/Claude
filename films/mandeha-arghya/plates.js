// Reference illustrations for every painted plate (9:16). Each is drawn flat with Canvas2D (Ref.fill / Ref.line)
// and turned into palette-knife strokes by paintRef(). Plate units: 1188 x 2112 (1.1 x the 1080 x 1920 frame).
import { Ref, paintRef, rnd, seedRng } from './engine/plate.js';
import { KNIFE, BRUSH, DAB, Strokes, hex } from './engine/impasto.js';

export const PW = 1188, PH = 2112, CX = PW / 2, CY = PH / 2;
const P = pts => c => { c.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]); c.closePath(); };
const E = (x, y, rx, ry, rot = 0) => c => c.ellipse(x, y, rx, ry, rot, 0, Math.PI * 2);
const RR = (x, y, w, h, r) => c => c.roundRect(x, y, w, h, r);
const lin = (x0, y0, x1, y1, stops) => c => { const g = c.createLinearGradient(x0, y0, x1, y1); stops.forEach(([o, col]) => g.addColorStop(o, col)); return g; };
const rad = (x, y, r0, r1, stops) => c => { const g = c.createRadialGradient(x, y, r0, x, y, r1); stops.forEach(([o, col]) => g.addColorStop(o, col)); return g; };
const hash = n => { n = Math.sin(n * 127.1 + 311.7) * 43758.5453; return n - Math.floor(n); };
const rect = (x, y, w, h) => P([[x, y], [x + w, y], [x + w, y + h], [x, y + h]]);
const PATH = f => c => f(c);

// ---------------------------------------------------------------- shared motifs
function sky(R, y1, stops, o = {}) { R.fill(rect(0, 0, PW, y1 + 20), lin(0, 0, 0, y1, stops), { dir: 0, fallback: 0, group: 'sky', maxR: 40, jit: .06, detail: 2.2, aj: .3, ...o }); }
function glow(R, x, y, r, col) { R.tint(E(x, y, r, r), rad(x, y, 0, r, [[0, col], [1, col.replace(/[\d.]+\)$/, '0)')]])); }
function sunDisc(R, x, y, r, o = {}) {
  if (o.rays) {
    const n = 28;
    for (let i = 0; i < n; i++) {
      const a = i / n * Math.PI * 2 + .06, long = i % 2 ? 1.55 : 1.9, w = Math.PI / n * (i % 2 ? .55 : .75);
      const tip = r * long * (o.rays || 1);
      R.fill(P([[x + Math.cos(a - w) * r * .92, y + Math.sin(a - w) * r * .92], [x + Math.cos(a) * tip, y + Math.sin(a) * tip], [x + Math.cos(a + w) * r * .92, y + Math.sin(a + w) * r * .92]]),
        i % 2 ? '#f39a32' : '#f8c650', { dir: a * 180 / Math.PI, group: 'rays', maxR: 10, aj: .15 });
    }
  }
  R.fill(E(x, y, r, r), rad(x - r * .2, y - r * .25, r * .05, r * 1.05, [[0, '#fff6d0'], [.45, '#fbd76a'], [.85, '#f2a23a'], [1, '#e9862c']]),
    { dir: { radial: [x, y], off: 90 }, group: 'sun', maxR: o.maxR || 16, jit: .05, aj: .25, detail: .7 });
}
// a stack of short horizontal knife dabs: light on water
export function reflection(st, x, y0, y1, w0, w1, col, seed = 1) {
  seedRng(seed); const n = Math.round((y1 - y0) / 11);
  for (let i = 0; i < n; i++) {
    const f = i / n, y = y0 + f * (y1 - y0), w = w0 + (w1 - w0) * f;
    const k = 1 + (rnd() > .5 ? 1 : 0);
    for (let j = 0; j < k; j++) {
      if (rnd() < f * .45) continue;
      const xx = x + (rnd() - .5) * w * 1.1, L = (18 + rnd() * 50) * (1 - f * .4);
      const c = col.map(v => Math.min(1, v * (.85 + rnd() * .25)));
      st.push({ x: xx, y, ang: (rnd() - .5) * .05, len: L, wid: 5 + rnd() * 5, c, c2: c.map(v => v * .9), type: KNIFE, seed: rnd() * 1000, hgt: 1.1, alpha: .9 - f * .4 });
    }
  }
}
function stars(st, y1, n, seed = 2) { seedRng(seed); for (let i = 0; i < n; i++) { const y = rnd() * y1, r = 2 + rnd() * 3.5; st.push({ x: rnd() * PW, y, len: r * 1.3, wid: r, c: [1, .95, .8], type: DAB, seed: rnd() * 1000, alpha: .5 + rnd() * .5 * (1 - y / y1), hgt: .6 }); } }
function eyes(st, x, y, s = 1, col = [1, .45, .15]) { for (const dx of [-1, 1]) st.push({ x: x + dx * 9 * s, y, ang: dx * .25, len: 9 * s, wid: 5 * s, c: col, c2: [1, .8, .4], type: DAB, seed: x + dx, hgt: 1.3 }); }

// a demon: hunched, broad-shouldered, long horns and a spiky mane. (x, y) = feet centre, h = height. rim = rim-light colour.
function demon(R, x, y, h, o = {}) {
  const g = o.group || 'dm' + Math.round(x) + '_' + Math.round(y), s = h / 300, f = o.flip ? -1 : 1;
  const body = o.col || '#161a2c', rim = o.rim ?? 'rgba(232,110,50,.45)';
  const pr = { group: g, maxR: o.maxR || 8, dir: 'edge', fallback: 90, run: 0, detail: .8 };
  const X = dx => x + dx * s * f, Y = dy => y - dy * s;
  // legs, bent
  R.fill(P([[X(-14), Y(120)], [X(-52), Y(60)], [X(-40), Y(0)], [X(-62), Y(-4)], [X(-70), Y(62)], [X(-36), Y(128)]]), body, pr);
  R.fill(P([[X(14), Y(120)], [X(48), Y(64)], [X(34), Y(0)], [X(58), Y(-4)], [X(68), Y(66)], [X(36), Y(128)]]), body, pr);
  // torso: narrow waist, broad hunched shoulders leaning forward
  R.fill(PATH(c => { c.moveTo(X(-34), Y(110)); c.quadraticCurveTo(X(-50), Y(170), X(-78), Y(212)); c.quadraticCurveTo(X(-40), Y(250), X(20), Y(246)); c.quadraticCurveTo(X(78), Y(236), X(82), Y(206)); c.quadraticCurveTo(X(52), Y(160), X(36), Y(110)); c.closePath(); }), body, pr);
  // head set low between the shoulders
  const hx = X(16), hy = Y(246);
  R.fill(E(hx, hy, 26 * s, 30 * s), body, pr);
  // spiky mane behind the head
  R.fill(PATH(c => { const n = 9; for (let i = 0; i <= n; i++) { const a = Math.PI * .9 + i / n * Math.PI * 1.2, rr = (i % 2 ? 34 : 54) * s; const px = hx + Math.cos(a) * rr * f, py = hy + Math.sin(a) * rr - 4 * s; i ? c.lineTo(px, py) : c.moveTo(px, py); } c.closePath(); }), body, pr);
  // long curved horns
  for (const sd of [-1, 1]) R.fill(PATH(c => { c.moveTo(hx + sd * 10 * s, hy - 22 * s); c.quadraticCurveTo(hx + sd * 40 * s, hy - 40 * s, hx + sd * 46 * s, hy - 84 * s); c.quadraticCurveTo(hx + sd * 26 * s, hy - 46 * s, hx + sd * 20 * s, hy - 14 * s); c.closePath(); }), body, pr);
  // arms: long, sinewy, ending in claws
  const arm = (sx, sy, ex, ey, w) => { R.line(PATH(c => { c.moveTo(sx, sy); c.quadraticCurveTo((sx + ex) / 2 + 24 * s * f, (sy + ey) / 2 + 10 * s, ex, ey); }), body, w * s, { ...pr, cap: 'round' }); claw(R, ex, ey, s * .8, body, pr, Math.atan2(ey - sy, ex - sx)); };
  if (o.reach) arm(X(60), Y(222), X(84), Y(450), 24); else arm(X(66), Y(210), X(120), Y(90), 22);
  arm(X(-62), Y(206), X(-118), o.reach2 ? Y(380) : Y(80), 22);
  // rim light: a thin warm crescent across the head and shoulders on the light side
  if (rim) R.tint(E(hx - 6 * s * f, hy - 14 * s, 90 * s, 40 * s), rad(hx, hy - 30 * s, 2, 90 * s, [[0, rim], [1, rim.replace(/[\d.]+\)$/, '0)')]]));
  return { hx, hy, s };
}
// a demon seen close: indigo skin lit warm from above, wild mane, bulging white eyes, red mouth with fangs, gold jewellery.
// (x, y) = head centre, r = head radius. o.reach = [x, y] for one arm stretched up to a point.
const SKIN = '#161b33', SKIN_L = '#2a3358', HAIR = '#05060b', GOLD = '#e2a83a';
function demonBust(R, x, y, r, o = {}) {
  const g = o.group || 'db' + Math.round(x), f = o.flip ? -1 : 1;
  const pr = k => ({ group: g + k, maxR: Math.max(3, r / 12), dir: 'edge', fallback: 90, run: 0, detail: .6 });
  // shoulders and chest
  R.fill(PATH(c => { c.moveTo(x - r * 2.1, y + r * 3.2); c.quadraticCurveTo(x - r * 2.2, y + r * 1.3, x - r * .9, y + r * 1.0); c.quadraticCurveTo(x, y + r * .8, x + r * .9, y + r * 1.0); c.quadraticCurveTo(x + r * 2.2, y + r * 1.3, x + r * 2.1, y + r * 3.2); c.closePath(); }),
    lin(x, y + r, x, y + r * 3, [[0, SKIN_L], [.35, SKIN], [1, '#0a0d1c']]), pr('t'));
  R.tint(E(x + r * 1.2 * f, y + r * 1.25, r * .9, r * .35), 'rgba(255,130,60,.45)');
  R.line(PATH(c => { c.moveTo(x - r * .8, y + r * 1.25); c.quadraticCurveTo(x, y + r * 1.9, x + r * .8, y + r * 1.25); }), GOLD, r * .12, pr('n'));
  // arms: one up (reaching), one bent; gold armbands; claws
  const arm = (sx, sy, ex, ey, k) => { R.line(PATH(c => { c.moveTo(sx, sy); c.quadraticCurveTo((sx + ex) / 2 + r * .5 * f, (sy + ey) / 2 + r * .3, ex, ey); }), SKIN, r * .55, pr('a' + k));
    const mx = sx + (ex - sx) * .45, my = sy + (ey - sy) * .45; R.fill(E(mx, my, r * .32, r * .12, Math.atan2(ey - sy, ex - sx) + 1.57), GOLD, pr('g' + k));
    claw(R, ex, ey, r / 34, SKIN, pr('c' + k), Math.atan2(ey - sy, ex - sx));
    R.tint(PATH(c => { c.moveTo(ex, ey); c.lineTo(sx, sy); c.lineTo(sx + r * .25, sy); c.lineTo(ex + r * .2, ey); c.closePath(); }), 'rgba(255,140,70,.2)'); };
  if (o.reach) arm(x + r * 1.3 * f, y + r * 1.2, o.reach[0], o.reach[1], 'R');
  else if (o.armUp) arm(x + r * 1.4 * f, y + r * 1.3, x + r * 2.4 * f, y - r * 2.4, 'U');
  arm(x - r * 1.4 * f, y + r * 1.4, x - r * 2.3 * f, y - (o.armUp ? r * .6 : -r * .4), 'B');
  // mane
  R.fill(PATH(c => { const n = 13; for (let i = 0; i <= n; i++) { const a = Math.PI * .75 + i / n * Math.PI * 1.5, rr = r * (i % 2 ? 1.25 : (o.hairLong ? 1.9 : 1.6)); const px = x + Math.cos(a) * rr, py = y + Math.sin(a) * rr * (o.hairLong && Math.sin(a) > 0 ? 1.8 : 1); i ? c.lineTo(px, py) : c.moveTo(px, py); } c.closePath(); }), HAIR, pr('h'));
  // horns
  for (const sd of [-1, 1]) R.fill(PATH(c => { c.moveTo(x + sd * r * .35, y - r * .75); c.quadraticCurveTo(x + sd * r * .9, y - r * 1.2, x + sd * r * .8, y - r * 1.75); c.quadraticCurveTo(x + sd * r * .6, y - r * 1.15, x + sd * r * .1, y - r * .8); c.closePath(); }), '#d8c8a0', pr('hn'));
  // face: brow ridge, lit forehead, open red mouth with fangs
  R.fill(E(x, y, r * .82, r * .95), lin(x, y - r, x, y + r, [[0, SKIN_L], [.5, SKIN], [1, '#0e1226']]), pr('f'));
  R.tint(E(x + r * .45 * f, y - r * .3, r * .45, r * .6), 'rgba(255,140,70,.3)');
  // snarling mouth: dark red, tongue, four fangs
  R.fill(PATH(c => { c.moveTo(x - r * .46, y + r * .34); c.quadraticCurveTo(x, y + r * .22, x + r * .46, y + r * .34); c.quadraticCurveTo(x + r * .3, y + r * .78, x, y + r * .8); c.quadraticCurveTo(x - r * .3, y + r * .78, x - r * .46, y + r * .34); c.closePath(); }), '#5a0a10', pr('m'));
  R.fill(E(x, y + r * .66, r * .2, r * .1), '#c8323a', pr('tg'));
  for (const [dx, up] of [[-.3, 1], [-.12, 0], [.12, 0], [.3, 1]]) R.fill(up ? P([[x + (dx - .07) * r, y + r * .32], [x + (dx + .07) * r, y + r * .32], [x + dx * r, y + r * .62]]) : P([[x + (dx - .05) * r, y + r * .78], [x + (dx + .05) * r, y + r * .78], [x + dx * r, y + r * .6]]), '#f6eed8', pr('fg'));
  // angry brows in a V
  for (const sd of [-1, 1]) R.fill(P([[x + sd * r * .08, y - r * .16], [x + sd * r * .7, y - r * .5], [x + sd * r * .74, y - r * .36], [x + sd * r * .12, y - r * .02]]), '#05060c', pr('br'));
  // gold earrings
  for (const sd of [-1, 1]) R.line(E(x + sd * r * .88, y + r * .35, r * .14, r * .18), GOLD, r * .07, pr('e'));
  return { x, y, r, f };
}
function bustEyes(st, b) {
  const { x, y, r } = b;
  for (const sd of [-1, 1]) {
    const ex = x + sd * r * .33, ey = y + r * .06;
    st.push({ x: ex, y: ey, ang: -sd * .35, len: r * .38, wid: r * .17, c: [1, .9, .55], c2: [1, .75, .35], type: DAB, seed: ex, hgt: 1.4 });
    st.push({ x: ex - sd * r * .03, y: ey + r * .01, len: r * .13, wid: r * .13, c: [.85, .12, .06], type: DAB, seed: ex + 1, hgt: 1.5 });
    st.push({ x: ex - sd * r * .03, y: ey + r * .01, len: r * .05, wid: r * .06, c: [.05, .02, .02], type: DAB, seed: ex + 2, hgt: 1.6 });
  }
}
function claw(R, x, y, s, col, pr, a = -Math.PI / 2) { for (let i = -2; i <= 2; i++) { const b = a + i * .32, L = (30 + (2 - Math.abs(i)) * 8) * s; R.line(PATH(c => { c.moveTo(x, y); c.quadraticCurveTo(x + Math.cos(b) * L * .6, y + Math.sin(b) * L * .6, x + Math.cos(b + .35) * L, y + Math.sin(b + .35) * L); }), col, 6 * s, pr); } }

// a person seen from behind: bare back, white dhoti, saffron cloth. (x, y) = feet centre, h = height
function devotee(R, x, y, h, o = {}) {
  const s = h / 600, g = o.group || 'fig';
  const skin = o.skin || '#9a5a38', skinL = '#c9824f', white = '#efe6d2', saff = '#e9822a';
  const pr = (k, extra) => ({ group: g + k, maxR: 6, dir: 'edge', fallback: 90, run: 0, detail: .7, ...extra });
  const top = y - h;
  const sh = top + 105 * s; // shoulder line
  // dhoti (legs to waist)
  if (!o.noLegs) R.fill(P([[x - 70 * s, y - 330 * s], [x + 70 * s, y - 330 * s], [x + 82 * s, y], [x + 8 * s, y], [x, y - 120 * s], [x - 8 * s, y], [x - 82 * s, y]]), lin(x - 80 * s, 0, x + 80 * s, 0, [[0, '#cbbfa8'], [.5, white], [1, '#d7ccb4']]), pr('d', { dir: 90 }));
  // torso (back)
  R.fill(PATH(c => { c.moveTo(x - 92 * s, sh); c.quadraticCurveTo(x, sh - 18 * s, x + 92 * s, sh); c.lineTo(x + 74 * s, y - 330 * s); c.lineTo(x - 74 * s, y - 330 * s); c.closePath(); }), lin(x - 90 * s, 0, x + 90 * s, 0, [[0, skinL], [.55, skin], [1, '#6e3c26']]), pr('t', { dir: 90 }));
  // arms
  if (o.armsUp) {
    // both arms raised above the head, hands together at (hx, hy)
    const [hx, hy] = o.armsUp;
    for (const sd of [-1, 1]) R.line(PATH(c => { c.moveTo(x + sd * 80 * s, sh + 8 * s); c.quadraticCurveTo(x + sd * 110 * s, sh - 90 * s, hx + sd * 28 * s, hy + 30 * s); }), sd < 0 ? skinL : skin, 38 * s, pr('a' + sd));
  } else for (const sd of [-1, 1]) R.line(PATH(c => { c.moveTo(x + sd * 88 * s, sh + 10 * s); c.quadraticCurveTo(x + sd * 104 * s, sh + 130 * s, x + sd * 92 * s, sh + 250 * s); }), sd < 0 ? skinL : skin, 36 * s, pr('a' + sd));
  // head + bun
  R.fill(E(x, top + 50 * s, 44 * s, 52 * s), '#1c1412', pr('h'));
  R.fill(E(x + 4 * s, top + 6 * s, 26 * s, 22 * s), '#120c0a', pr('h'));
  R.fill(RR(x - 24 * s, top + 90 * s, 48 * s, 30 * s, 8 * s), skin, pr('n'));
  // saffron cloth over the left shoulder, falling down the back
  R.fill(P([[x - 96 * s, sh - 6 * s], [x - 40 * s, sh - 12 * s], [x - 52 * s, sh + 300 * s], [x - 96 * s, sh + 330 * s]]), lin(0, sh, 0, sh + 330 * s, [[0, '#f29a3a'], [1, saff]]), pr('s', { dir: 90 }));
  return { sh, top, s };
}

// copper lota (a round water pot with a flared neck). (x, y) = base centre, r = belly radius
function lota(R, x, y, r, o = {}) {
  const g = o.group || 'lota', pr = { group: g, maxR: o.maxR || 5, dir: { radial: [x, y - r], off: 90 }, run: 0, detail: .6, hgt: 1.3 };
  const cy = y - r;
  R.fill(PATH(c => { c.moveTo(x - r * .45, y); c.bezierCurveTo(x - r * 1.25, y - r * .1, x - r * 1.15, cy - r * .9, x - r * .38, cy - r * .95); c.lineTo(x - r * .34, cy - r * 1.2); c.lineTo(x - r * .62, cy - r * 1.42); c.lineTo(x + r * .62, cy - r * 1.42); c.lineTo(x + r * .34, cy - r * 1.2); c.lineTo(x + r * .38, cy - r * .95); c.bezierCurveTo(x + r * 1.15, cy - r * .9, x + r * 1.25, y - r * .1, x + r * .45, y); c.closePath(); }),
    rad(x - r * .35, cy - r * .3, r * .05, r * 1.3, [[0, '#ffd2a0'], [.25, '#e8894c'], [.65, '#b4532a'], [1, '#5e2614']]), pr);
  R.fill(E(x, cy - r * 1.42, r * .62, r * .1), '#7a3418', { ...pr, group: g + 'rim', dir: 0 });
  R.line(PATH(c => { c.moveTo(x - r * .98, cy - r * .1); c.quadraticCurveTo(x, cy + r * .12, x + r * .98, cy - r * .1); }), '#f0b07a', r * .05, { ...pr, group: g + 'b', dir: 'edge' });
}

// ---------------------------------------------------------------- plates
// Each plate: { draw(R), extra(st, R) } -> built once into strokes. Layers are plates with a transparent background.
export const PLATES = {
  // 1 / 5 / 9 / 13: dawn over the river; the demon pile climbs out of the dark water
  dawn: {
    draw(R) {
      sky(R, 1180, [[0, '#111735'], [.3, '#262a5c'], [.55, '#7a3550'], [.75, '#d9562c'], [.92, '#f39a3e'], [1, '#f7c06a']]);
      glow(R, CX, 880, 520, 'rgba(255,190,90,.55)');
      // thin cloud streaks
      [[200, 640, 260, 16], [930, 560, 300, 18], [300, 1010, 320, 12], [980, 1060, 240, 10]].forEach(([x, y, w, h], i) => R.fill(E(x, y, w, h), i < 2 ? '#5a3460' : '#f6b36a', { dir: 0, group: 'cl' + i, maxR: 10, aj: .2 }));
      sunDisc(R, CX, 880, 150, { rays: 1 });
      // skyline of temple spires along the far bank
      R.fill(PATH(c => { c.moveTo(0, 1190); let x = 0; while (x < PW) { const w = 30 + hash(x) * 60, hh = 12 + hash(x + 1) * 30; c.lineTo(x, 1180 - hh); if (hash(x + 2) > .7) { c.lineTo(x + w * .35, 1180 - hh - 10); c.lineTo(x + w * .5, 1180 - hh - 55 - hash(x + 3) * 30); c.lineTo(x + w * .65, 1180 - hh - 10); } c.lineTo(x + w, 1180 - hh); x += w; } c.lineTo(PW, 1192); c.closePath(); }), '#3a1d3a', { dir: 90, group: 'far', maxR: 5 });
      // river
      R.fill(rect(0, 1188, PW, PH - 1188), lin(0, 1188, 0, PH, [[0, '#8a3a3a'], [.12, '#3c2a44'], [.4, '#1b2036'], [1, '#0c0f1c']]), { dir: 0, fallback: 0, group: 'water', maxR: 26, aj: .2 });
      R.tint(rect(CX - 120, 1188, 240, 500), lin(0, 1188, 0, 1700, [[0, 'rgba(255,180,90,.7)'], [1, 'rgba(255,180,90,0)']]));
      // the pile: big, distinct demons crowding up out of the water, lit by the sun from above
      R.fill(PATH(c => { c.moveTo(-20, PH); c.lineTo(-20, 1760); c.quadraticCurveTo(250, 1600, 470, 1540); c.quadraticCurveTo(594, 1500, 720, 1540); c.quadraticCurveTo(960, 1610, PW + 20, 1740); c.lineTo(PW + 20, PH); c.closePath(); }), '#0e1224', { dir: 'edge', fallback: 70, group: 'pile', maxR: 18 });
      const B = [[150, 1720, 62, -1], [1030, 1700, 60, 1], [330, 1640, 58, -1], [850, 1630, 60, 1], [80, 1960, 78, -1], [1110, 1950, 76, 1],
                 [420, 1830, 74, 1], [760, 1820, 76, -1], [260, 1940, 70, 1], [930, 1900, 70, -1], [594, 1700, 64, 1]];
      B.sort((p, q) => p[1] - q[1]);
      this._busts = B.map(([x, y, r, f], i) => demonBust(R, x, y, r, { flip: f < 0, armUp: i % 2 === 0, group: 'b' + i }));
      // curling waves along the bottom, cream foam on the crests
      for (let k = 0; k < 9; k++) { const x = k * 150 - 30 + (k % 2) * 40, y = 2010 + (k % 3) * 30;
        R.fill(PATH(c => { c.moveTo(x - 110, y + 120); c.quadraticCurveTo(x - 90, y - 10, x + 10, y - 30); c.quadraticCurveTo(x + 90, y - 40, x + 100, y + 20); c.quadraticCurveTo(x + 50, y - 10, x + 30, y + 30); c.quadraticCurveTo(x + 60, y + 90, x + 130, y + 120); c.closePath(); }), lin(0, y - 40, 0, y + 120, [[0, '#2c3c6a'], [1, '#0c1226']]), { group: 'wv' + k, maxR: 8, dir: 'edge', run: 0 });
        R.line(PATH(c => { c.moveTo(x - 80, y + 20); c.quadraticCurveTo(x - 50, y - 26, x + 10, y - 30); c.quadraticCurveTo(x + 80, y - 34, x + 96, y + 14); }), '#efe3c4', 9, { group: 'fm' + k, maxR: 3 }); }
    },
    extra(st) {
      reflection(st, CX, 1196, 1520, 70, 220, [1, .72, .38], 3);
      stars(st, 420, 40);
      (this._busts || []).forEach(b => bustEyes(st, b));
    },
  },
  // the climber: separate layer so he can rise towards the sun
  climber: {
    layer: true,
    draw(R) {
      this._d = demonBust(R, 560, 1520, 92, { flip: false, reach: [640, 1060], hairLong: true, group: 'cl' });
    },
    extra(st) { bustEyes(st, this._d); },
  },
  // 2: the dark kitchen niche
  kitchen: {
    draw(R) {
      R.fill(rect(0, 0, PW, PH), lin(0, 0, 0, PH, [[0, '#2a2220'], [.5, '#3a2e28'], [1, '#1e1714']]), { dir: 90, fallback: 90, group: 'wall', maxR: 36, detail: 2 });
      // little window high on the left with the first blue light
      R.fill(PATH(c => { c.moveTo(140, 520); c.lineTo(140, 360); c.quadraticCurveTo(220, 270, 300, 360); c.lineTo(300, 520); c.closePath(); }), lin(0, 300, 0, 520, [[0, '#3a4a80'], [1, '#e8a060']]), { dir: 90, group: 'win', maxR: 8 });
      // painted border band
      R.fill(rect(0, 640, PW, 40), '#6a2e24', { dir: 0, group: 'band', maxR: 8 });
      for (let i = 0; i < 12; i++) R.fill(E(50 + i * 100, 660, 14, 14), '#c89a4a', { group: 'bd' + i, maxR: 4 });
      // the niche (arched alcove) with two wooden shelves
      R.fill(PATH(c => { c.moveTo(150, 1760); c.lineTo(150, 900); c.quadraticCurveTo(594, 700, 1038, 900); c.lineTo(1038, 1760); c.closePath(); }), lin(0, 760, 0, 1760, [[0, '#1a1210'], [1, '#2a1d18']]), { dir: 90, group: 'niche', maxR: 22 });
      [1260, 1700].forEach((y, i) => R.fill(rect(130, y, 928, 34), lin(0, y, 0, y + 34, [[0, '#7a4e2e'], [1, '#3e2616']]), { dir: 0, group: 'shelf' + i, maxR: 8 }));
      // brass and steel vessels on the shelves (the lota itself is a separate layer)
      const pot = (x, y, w, h, col, k) => {
        R.fill(PATH(c => { c.moveTo(x - w * .35, y); c.bezierCurveTo(x - w * .7, y - h * .1, x - w * .62, y - h * .85, x - w * .3, y - h * .9); c.lineTo(x - w * .32, y - h); c.lineTo(x + w * .32, y - h); c.lineTo(x + w * .3, y - h * .9); c.bezierCurveTo(x + w * .62, y - h * .85, x + w * .7, y - h * .1, x + w * .35, y); c.closePath(); }),
          rad(x - w * .2, y - h * .6, 2, w, [[0, col[0]], [.6, col[1]], [1, col[2]]]), { group: 'pot' + k, maxR: 6, dir: { radial: [x, y - h / 2], off: 90 }, run: 0 });
      };
      const brass = ['#a88a4a', '#5a4018', '#24180a'], steel = ['#9aa0a8', '#4a4f58', '#1a1c20'];
      const jar = (x, y, w, h, col, k) => R.fill(RR(x - w / 2, y - h, w, h, 10), lin(x - w / 2, 0, x + w / 2, 0, [[0, col[2]], [.35, col[0]], [1, col[1]]]), { group: 'jar' + k, maxR: 6, dir: 90, run: 0 });
      jar(260, 1260, 110, 190, brass, 1); jar(390, 1260, 100, 150, steel, 2); pot(800, 1260, 160, 170, brass, 3); jar(950, 1260, 90, 200, steel, 4);
      pot(280, 1700, 190, 190, steel, 5); jar(440, 1700, 100, 140, brass, 6); jar(760, 1700, 110, 220, brass, 7); pot(930, 1700, 150, 150, brass, 8);
      // spoons hanging on the left wall
      for (let i = 0; i < 2; i++) R.line(PATH(c => { c.moveTo(60 + i * 40, 900); c.lineTo(60 + i * 40, 1180); }), '#5a4a3a', 10, { group: 'sp' + i, maxR: 3 });
      // floor
      R.fill(rect(0, 1794, PW, PH - 1794), lin(0, 1794, 0, PH, [[0, '#3a2a22'], [1, '#150f0c']]), { dir: 0, group: 'floor', maxR: 24 });
      // the slanting beam of first light falling on the lower-middle of the lower shelf
      R.tint(P([[160, 420], [300, 420], [700, 1270], [470, 1270]]), 'rgba(255,190,120,.12)');
    },
  },
  lotaK: { layer: true, draw(R) { lota(R, 594, 1258, 92); } },
  // 3: the horde on the night hills
  night: {
    draw(R) {
      sky(R, 1300, [[0, '#070a22'], [.55, '#1a2a5e'], [1, '#4a64a0']]);
      // crescent moon
      R.fill(PATH(c => { c.arc(880, 380, 70, 0, Math.PI * 2); c.moveTo(905, 360); c.arc(905, 360, 62, 0, Math.PI * 2, true); }), '#f2e6b8', { group: 'moon', maxR: 5, rule: 'evenodd', dir: { radial: [880, 380], off: 90 } });
      glow(R, 880, 380, 260, 'rgba(180,190,255,.25)');
      // hills in three layers
      const hill = (y, a, col, g, f) => R.fill(PATH(c => { c.moveTo(-10, PH); c.lineTo(-10, y); for (let x = 0; x <= PW + 20; x += 20) c.lineTo(x, y - Math.sin(x / PW * Math.PI * f + a) * 90 - Math.sin(x / 140 + a) * 14); c.lineTo(PW + 10, PH); c.closePath(); }), col, { dir: 0, fallback: 0, group: g, maxR: 22 });
      hill(1250, .4, '#26345e', 'h1', 1.3); hill(1440, 2, '#141c3a', 'h2', 1.7); hill(1700, 1, '#080b1a', 'h3', 1.1);
    },
    extra(st) { stars(st, 1100, 120, 5); },
  },
  horde: {
    layer: true,
    draw(R) {
      seedRng(11);
      const list = [];
      for (let i = 0; i < 16; i++) list.push([60 + rnd() * 1080, 1300 + rnd() * 60, 120 + rnd() * 30]);
      for (let i = 0; i < 9; i++) list.push([40 + rnd() * 1110, 1560 + rnd() * 80, 230 + rnd() * 50]);
      for (let i = 0; i < 4; i++) list.push([80 + i * 330 + rnd() * 80, 2000 + rnd() * 60, 460 + rnd() * 60]);
      list.sort((a, b) => a[1] - b[1]);
      this._d = list.map(([x, y, h], i) => ({ ...demon(R, x, y, h, { col: ['#05070f', '#070a14', '#04050c'][i % 3], rim: 'rgba(150,170,255,.3)', flip: hash(i) > .5, reach2: hash(i + 3) > .7, maxR: h > 300 ? 10 : 5 }), x, y, h, f: hash(i) > .5 ? -1 : 1 }));
    },
    extra(st) { this._d.forEach(d => eyes(st, d.hx, d.hy, d.s * 1.1)); },
  },
  // 4: the curse — day above, night below, a lotus seal between
  curse: {
    draw(R) {
      R.fill(rect(0, 0, PW, 1040), lin(0, 0, 0, 1040, [[0, '#f6c870'], [.6, '#f3a24a'], [1, '#e0c08a']]), { dir: 0, group: 'dsky', maxR: 36, detail: 2 });
      glow(R, 900, 260, 380, 'rgba(255,240,180,.6)');
      sunDisc(R, 900, 260, 100, { rays: .9 });
      R.fill(PATH(c => { c.moveTo(0, 1040); c.lineTo(0, 820); c.quadraticCurveTo(400, 760, 700, 840); c.quadraticCurveTo(950, 900, PW, 820); c.lineTo(PW, 1040); c.closePath(); }), '#d29a58', { dir: 0, group: 'dune', maxR: 22 });
      // night half
      R.fill(rect(0, 1072, PW, PH - 1072), lin(0, 1072, 0, PH, [[0, '#0c1236'], [.6, '#1a2456'], [1, '#2a2e5a']]), { dir: 0, group: 'nsky', maxR: 36, detail: 2 });
      R.fill(PATH(c => { c.arc(280, 1300, 80, 0, Math.PI * 2); c.moveTo(310, 1276); c.arc(310, 1276, 72, 0, Math.PI * 2, true); }), '#f0e4b0', { group: 'moon', maxR: 5, rule: 'evenodd' });
      glow(R, 280, 1300, 300, 'rgba(170,180,255,.25)');
      R.fill(PATH(c => { c.moveTo(0, PH); c.lineTo(0, 1900); c.quadraticCurveTo(500, 1820, 800, 1880); c.quadraticCurveTo(1000, 1920, PW, 1870); c.lineTo(PW, PH); c.closePath(); }), '#0a0e24', { dir: 0, group: 'nh', maxR: 20 });
      // smoke swirls where he re-forms
      for (let i = 0; i < 6; i++) R.fill(E(560 + Math.cos(i * 1.7) * 160, 1700 + Math.sin(i * 2.1) * 120, 120, 60, i * .5), 'rgba(70,80,130,.9)', { dir: 'edge', group: 'smk' + i, maxR: 12 });
      // gold band with a lotus seal (Brahma's curse)
      R.fill(rect(0, 1040, PW, 32), '#c8952e', { dir: 0, group: 'band', maxR: 6 });
      R.fill(E(CX, 1056, 120, 120), rad(CX, 1056, 10, 120, [[0, '#fbe3a0'], [1, '#c8952e']]), { group: 'seal', maxR: 8, dir: { radial: [CX, 1056], off: 90 } });
      for (let i = 0; i < 8; i++) { const a = -Math.PI / 2 + (i - 3.5) * .32; R.fill(E(CX + Math.cos(a) * 46, 1080 + Math.sin(a) * 46, 18, 50, a + Math.PI / 2), i % 2 ? '#e86a7a' : '#f39aa8', { group: 'pet' + i, maxR: 4 }); }
      R.fill(E(CX, 1090, 70, 16), '#4a8a5a', { group: 'leaf', maxR: 4 });
    },
  },
  // the demon who dies by day (top) and the one who re-forms by night (bottom): layers, so they can break up / gather
  dayDemon: { layer: true, draw(R) { this._d = demon(R, 470, 1000, 470, { col: '#1c2036', rim: 'rgba(255,170,80,.6)', reach2: true, maxR: 7 }); }, extra(st) { eyes(st, this._d.hx, this._d.hy, this._d.s * 1.3); } },
  nightDemon: { layer: true, draw(R) { this._d = demon(R, 640, 2030, 520, { col: '#0d1126', rim: 'rgba(140,160,255,.45)', flip: true, maxR: 7 }); }, extra(st) { eyes(st, this._d.hx, this._d.hy, this._d.s * 1.3); } },
  // 6: the ghat at dawn, one figure on the steps
  ghat: {
    draw(R) {
      sky(R, 1150, [[0, '#4a4a8a'], [.35, '#c86a6a'], [.7, '#f2a05a'], [1, '#f8d08a']]);
      glow(R, 820, 1060, 420, 'rgba(255,220,140,.6)');
      sunDisc(R, 820, 1060, 90, { maxR: 10 });
      [[300, 560, 240, 22], [900, 700, 260, 18], [200, 880, 200, 14]].forEach(([x, y, w, h], i) => R.fill(E(x, y, w, h), i ? '#f4b07a' : '#9a6a8a', { dir: 0, group: 'cl' + i, maxR: 10 }));
      // far bank
      R.fill(PATH(c => { c.moveTo(0, 1160); c.lineTo(0, 1120); c.lineTo(PW, 1132); c.lineTo(PW, 1160); c.closePath(); }), '#8a6080', { dir: 0, group: 'far', maxR: 4 });
      R.fill(rect(0, 1150, PW, PH - 1150), lin(0, 1150, 0, 1700, [[0, '#f0b070'], [.3, '#8a7090'], [1, '#3a3e60']]), { dir: 0, group: 'water', maxR: 22 });
      // temple and buildings on the left bank, receding
      R.fill(P([[0, 1500], [0, 700], [140, 680], [260, 760], [300, 1260], [380, 1290], [380, 1500]]), lin(0, 0, 380, 0, [[0, '#b0704a'], [1, '#d89a68']]), { dir: 90, group: 'bld', maxR: 14 });
      R.fill(P([[60, 700], [130, 470], [200, 700]]), '#c8805a', { dir: 90, group: 'spire', maxR: 6 });
      R.fill(P([[120, 480], [130, 420], [140, 480]]), '#e8b048', { group: 'kal', maxR: 3 });
      R.fill(P([[128, 420], [128, 380], [170, 395], [128, 405]]), '#e04a2a', { group: 'flag', maxR: 3 });
      [[40, 820], [160, 840], [40, 1020], [160, 1040], [250, 1100]].forEach(([x, y], i) => R.fill(PATH(c => { c.moveTo(x, y + 90); c.lineTo(x, y + 20); c.quadraticCurveTo(x + 30, y - 10, x + 60, y + 20); c.lineTo(x + 60, y + 90); c.closePath(); }), '#4a2a2a', { group: 'w' + i, maxR: 4 }));
      // steps (foreground), stone, wet edges lit
      for (let i = 0; i < 7; i++) { const y = 1500 + i * 90; R.fill(rect(-10, y, PW + 20, 90), lin(0, y, 0, y + 90, [[0, '#e0b088'], [.2, '#a87860'], [1, '#6a4a44']]), { dir: 0, group: 'st' + i, maxR: 14 }); }
      devotee(R, 600, 1600, 560, { group: 'dv' });
    },
    extra(st) { reflection(st, 820, 1160, 1480, 50, 160, [1, .85, .55], 4); },
  },
  // 7: Surya Arghya — waist-deep, the lota raised to the rising sun
  arghya: {
    draw(R) {
      sky(R, 1240, [[0, '#7a3a5a'], [.4, '#e0643a'], [.8, '#f6a24a'], [1, '#f8c878']]);
      glow(R, CX, 960, 520, 'rgba(255,220,150,.7)');
      sunDisc(R, CX, 980, 250, { maxR: 20 });
      R.fill(PATH(c => { c.moveTo(0, 1250); c.lineTo(0, 1200); for (let x = 0; x <= PW; x += 40) c.lineTo(x, 1215 - hash(x) * 25 - (hash(x + 5) > .8 ? 50 : 0)); c.lineTo(PW, 1250); c.closePath(); }), '#6a3448', { dir: 90, group: 'far', maxR: 4 });
      R.fill(rect(0, 1240, PW, PH - 1240), lin(0, 1240, 0, PH, [[0, '#f0a058'], [.15, '#6a6a8a'], [.6, '#2c3e66'], [1, '#18223e']]), { dir: 0, group: 'water', maxR: 24 });
      // lotus pads
      [[150, 1900, 90], [1010, 1960, 110], [260, 2060, 70], [960, 1750, 60]].forEach(([x, y, r], i) => { R.fill(E(x, y, r, r * .35), '#3a6a4a', { group: 'pad' + i, maxR: 6 }); if (i % 2 == 0) { for (let k = 0; k < 5; k++) { const a = -Math.PI / 2 + (k - 2) * .45; R.fill(E(x + Math.cos(a) * 20, y - 30 + Math.sin(a) * 24, 10, 30, a + Math.PI / 2), k % 2 ? '#f08aa0' : '#f6b4c0', { group: 'lp' + i + k, maxR: 3 }); } } });
      // the devotee, waist-deep (legs under water), arms raised, lota above his head
      devotee(R, 560, 2160, 1000, { group: 'av', noLegs: true, armsUp: [596, 960] });
      R.fill(rect(0, 1580, PW, PH - 1580), lin(0, 1580, 0, PH, [[0, '#4a5a80'], [.5, '#2c3e66'], [1, '#18223e']]), { dir: 0, group: 'water2', maxR: 20 });
      R.fill(E(560, 1586, 190, 20), '#f2d2a2', { group: 'ripple', maxR: 5, dir: 0 });
      R.fill(E(560, 1640, 260, 14), '#c8a890', { group: 'ripple2', maxR: 4, dir: 0 });
    },
    extra(st) { reflection(st, 300, 1250, 1560, 60, 120, [1, .82, .5], 6); reflection(st, 900, 1250, 1560, 60, 120, [1, .82, .5], 7); reflection(st, CX, 1660, 1980, 200, 320, [1, .82, .5], 9); },
  },
  lotaA: { layer: true, draw(R) { lota(R, 600, 960, 62, { maxR: 4 }); } },
  // 8: the vajra strike — the sun close up, demons swarming, the water becomes lightning
  vajra: {
    draw(R) {
      R.fill(rect(0, 0, PW, PH), rad(CX, 860, 50, 1300, [[0, '#f8c060'], [.35, '#e8602a'], [.7, '#9a2a2a'], [1, '#3a1022']]), { dir: { radial: [CX, 860], off: 90 }, group: 'sky', maxR: 36, detail: 2 });
      sunDisc(R, CX, 860, 210, { rays: 1.05, maxR: 16 });
      R.fill(rect(0, 1660, PW, PH - 1660), lin(0, 1660, 0, PH, [[0, '#f0904a'], [.3, '#5a2a3a'], [1, '#1a1020']]), { dir: 0, group: 'water', maxR: 20 });
      R.fill(P([[820, 1660], [1188, 1660], [1188, PH], [700, PH]]), '#4a2a2a', { dir: 0, group: 'ghat', maxR: 10 });
      for (let i = 0; i < 4; i++) R.fill(rect(760 + i * 30, 1720 + i * 90, 600, 12), '#c88a5a', { group: 'edge' + i, maxR: 4, dir: 0 });
      devotee(R, 1000, 1900, 220, { group: 'tiny', armsUp: [1010, 1660] });
    },
    extra(st) { reflection(st, CX, 1670, 1900, 80, 200, [1, .8, .5], 8); },
  },
  // the swarm around the sun (layer: they burst when struck)
  swarm: {
    layer: true,
    draw(R) {
      const pos = [[200, 520, -1], [990, 470, 1], [140, 1080, -1], [1050, 1120, 1], [380, 1380, -1], [820, 1400, 1]];
      this._d = pos.map(([x, y, f], i) => ({ ...demon(R, x, y + 120, 260, { group: 'sw' + i, flip: f > 0, reach: true, col: '#1a1426', rim: 'rgba(255,150,60,.7)', maxR: 6 }), x, y }));
    },
    extra(st) { this._d.forEach(d => eyes(st, d.hx, d.hy, d.s * 1.2)); },
  },
  // 10: a city balcony at sunrise; she stands with her eyes closed in the first light
  balcony: {
    draw(R) {
      sky(R, 1200, [[0, '#86a6d0'], [.5, '#f4c6a0'], [1, '#fbe0a8']]);
      glow(R, 300, 1000, 400, 'rgba(255,230,160,.7)');
      sunDisc(R, 300, 1000, 80, { maxR: 8 });
      // city: towers far, pastel houses near
      seedRng(21);
      for (let i = 0; i < 9; i++) { const x = i * 140 + rnd() * 40, h = 80 + rnd() * 160; R.fill(rect(x, 1180 - h, 60 + rnd() * 30, h + 30), '#b0a0b8', { dir: 90, group: 'tw' + i, maxR: 6 }); }
      const pastels = ['#e8b0a0', '#f0d0a0', '#b8c8d8', '#e0a8b8', '#f2e0c0', '#a8c0b0'];
      for (let row = 0; row < 3; row++) for (let i = 0; i < 6; i++) { const w = 160 + rnd() * 80, x = i * 200 - 40 + rnd() * 40 + row * 30, y = 1200 + row * 120 + rnd() * 30, h = 140 + rnd() * 60;
        R.fill(rect(x, y, w, h + 200), pastels[(i + row * 2) % 6], { dir: 90, group: 'hs' + row + i, maxR: 10 });
        R.fill(rect(x + 20, y + 30, 26, 36), '#5a5a7a', { group: 'hw' + row + i, maxR: 3 }); R.fill(rect(x + w - 50, y + 30, 26, 36), '#5a5a7a', { group: 'hx' + row + i, maxR: 3 }); }
      // balcony floor + railing
      R.fill(rect(0, 1720, PW, PH - 1720), lin(0, 1720, 0, PH, [[0, '#d8a878'], [1, '#8a5a44']]), { dir: 0, group: 'floor', maxR: 18 });
      R.fill(rect(0, 1520, PW, 22), '#2a2a32', { dir: 0, group: 'rail', maxR: 5 });
      for (let i = 0; i < 14; i++) R.fill(rect(20 + i * 86, 1540, 10, 190), '#2a2a32', { dir: 90, group: 'bal' + i, maxR: 3 });
      // plant pot left
      R.fill(P([[60, 1730], [180, 1730], [165, 1880], [75, 1880]]), '#c0603a', { group: 'pot', maxR: 6 });
      for (let i = 0; i < 9; i++) R.fill(E(120 + Math.cos(i) * 60, 1660 - i * 18, 40, 14, i * .7), '#4a7a3a', { group: 'lf' + i, maxR: 4 });
      // the woman, three-quarter profile, facing left into the sun, eyes closed, cup at the chest
      const x = 790, y0 = 900, kurta = '#f4ece0';
      R.fill(PATH(c => { c.moveTo(x - 150, 1260); c.quadraticCurveTo(x - 170, 1700, x - 190, 2120); c.lineTo(x + 230, 2120); c.quadraticCurveTo(x + 200, 1700, x + 170, 1260); c.quadraticCurveTo(x + 10, 1210, x - 150, 1260); c.closePath(); }), lin(x - 200, 0, x + 230, 0, [[0, '#fff8ea'], [.6, kurta], [1, '#c8b8a8']]), { dir: 90, group: 'kurta', maxR: 12 });
      for (let i = 0; i < 16; i++) R.fill(E(x - 120 + (i % 4) * 90, 1400 + Math.floor(i / 4) * 160, 8, 8), '#d06a7a', { group: 'dot' + i, maxR: 2 });
      R.fill(RR(x - 40, y0 + 230, 70, 90, 20), '#c8885a', { group: 'neck', maxR: 4, dir: 90 });
      // face in profile (looking left, chin up)
      R.fill(PATH(c => { c.moveTo(x + 50, y0 + 20); c.quadraticCurveTo(x - 60, y0 - 10, x - 90, y0 + 80); c.lineTo(x - 112, y0 + 150); c.lineTo(x - 92, y0 + 166); c.lineTo(x - 98, y0 + 196); c.quadraticCurveTo(x - 70, y0 + 250, x - 20, y0 + 260); c.lineTo(x + 60, y0 + 250); c.closePath(); }), lin(x - 110, 0, x + 60, 0, [[0, '#f0b88a'], [1, '#b8784e']]), { group: 'face', maxR: 4, dir: 'edge' });
      R.line(PATH(c => { c.moveTo(x - 66, y0 + 128); c.quadraticCurveTo(x - 52, y0 + 138, x - 38, y0 + 128); }), '#3a2018', 5, { group: 'eye', maxR: 2 });
      R.fill(E(x - 92, y0 + 210, 10, 5, .3), '#b84a4a', { group: 'lip', maxR: 2 });
      // hair: a long dark braid down the back
      R.fill(PATH(c => { c.moveTo(x - 70, y0 + 40); c.quadraticCurveTo(x + 10, y0 - 70, x + 120, y0 + 30); c.quadraticCurveTo(x + 170, y0 + 140, x + 120, y0 + 260); c.quadraticCurveTo(x + 150, y0 + 480, x + 110, y0 + 700); c.lineTo(x + 70, y0 + 690); c.quadraticCurveTo(x + 90, y0 + 420, x + 40, y0 + 230); c.quadraticCurveTo(x + 10, y0 + 100, x - 70, y0 + 40); c.closePath(); }), '#1a1210', { group: 'hair', maxR: 6, dir: 'edge' });
      // arms + cup at the chest
      R.line(PATH(c => { c.moveTo(x - 110, 1290); c.quadraticCurveTo(x - 150, 1450, x - 90, 1420); }), '#f8f0e4', 70, { group: 'arm', maxR: 8 });
      R.fill(RR(x - 150, 1330, 74, 90, 14), '#c86a3a', { group: 'cup', maxR: 4, dir: 90 });
      R.fill(E(x - 78, 1360, 34, 26), '#d89a6a', { group: 'hand', maxR: 4 });
    },
  },
  // 11: the windowsill — phone face down, copper lota, tulsi, a square of sun
  sill: {
    draw(R) {
      R.fill(rect(0, 0, PW, 1150), lin(0, 0, 0, 1150, [[0, '#f4d6a8'], [1, '#f8e6c0']]), { dir: 0, group: 'out', maxR: 30, detail: 2 });
      glow(R, 700, 420, 360, 'rgba(255,240,190,.8)');
      sunDisc(R, 700, 420, 90, { maxR: 8 });
      seedRng(31); for (let i = 0; i < 7; i++) { const x = i * 180 - 40 + rnd() * 50, h = 160 + rnd() * 140; R.fill(rect(x, 1150 - h, 150, h), ['#e8c0a8', '#d8c8b0', '#f0d8c0'][i % 3], { dir: 90, group: 'ob' + i, maxR: 10 }); }
      // green window frame
      R.fill(rect(0, 0, 90, 1300), '#2e6a5a', { dir: 90, group: 'fl', maxR: 8 }); R.fill(rect(PW - 90, 0, 90, 1300), '#2e6a5a', { dir: 90, group: 'fr', maxR: 8 }); R.fill(rect(0, 0, PW, 70), '#2e6a5a', { dir: 0, group: 'ft', maxR: 8 });
      R.fill(rect(574, 0, 40, 1150), '#3a7a68', { dir: 90, group: 'fm', maxR: 6 });
      // the sill (stone) and the wall below
      R.fill(P([[-10, 1150], [PW + 10, 1150], [PW + 10, 1560], [-10, 1560]]), lin(0, 1150, 0, 1560, [[0, '#f2dcc0'], [1, '#c8a888']]), { dir: 0, group: 'sill', maxR: 16 });
      R.fill(rect(-10, 1560, PW + 20, 60), '#8a6a54', { dir: 0, group: 'lip', maxR: 6 });
      R.fill(rect(-10, 1620, PW + 20, PH - 1620), lin(0, 1620, 0, PH, [[0, '#b84a3a'], [1, '#6a2420']]), { dir: 90, group: 'wall', maxR: 24 });
      // sunlight square on the sill
      R.tint(P([[160, 1180], [1000, 1180], [1100, 1540], [100, 1540]]), 'rgba(255,230,170,.35)');
      // phone, face down
      R.fill(P([[150, 1390], [430, 1330], [520, 1420], [240, 1490]]), '#1c2440', { dir: -12, group: 'phone', maxR: 5, run: 0 });
      R.line(P([[150, 1390], [430, 1330], [520, 1420], [240, 1490]]), '#4a5a8a', 6, { group: 'phE', maxR: 2 });
      // tulsi pot + plant
      R.fill(P([[790, 1460], [1010, 1460], [980, 1260], [820, 1260]]), lin(790, 0, 1010, 0, [[0, '#d8784a'], [1, '#9a4a2a']]), { group: 'tp', maxR: 6, dir: 90 });
      R.fill(rect(800, 1240, 200, 30), '#c06a3a', { group: 'tpr', maxR: 4 });
      for (let i = 0; i < 26; i++) { const a = -Math.PI / 2 + (hash(i) - .5) * 2.2, d = 60 + hash(i + 7) * 260; R.fill(E(900 + Math.cos(a) * d * .7, 1230 + Math.sin(a) * d, 24, 12, a), i % 3 ? '#4a8a3a' : '#6aa04a', { group: 'tl' + i, maxR: 4 }); }
    },
  },
  lotaS: { layer: true, draw(R) { lota(R, 610, 1450, 105, { maxR: 5 }); } },
  // 12: noon — the friend still asleep; the demons peek through the window
  sleep: {
    draw(R) {
      R.fill(rect(0, 0, PW, PH), lin(0, 0, 0, PH, [[0, '#e8d0a8'], [1, '#c8a880']]), { dir: 90, group: 'wall', maxR: 30, detail: 2 });
      // window with harsh noon light
      R.fill(rect(300, 260, 600, 640), '#f8f4e0', { dir: 90, group: 'win', maxR: 14 });
      R.fill(rect(270, 230, 660, 30), '#4a6a5a', { group: 'wf1', maxR: 5 }); R.fill(rect(270, 900, 660, 30), '#4a6a5a', { group: 'wf2', maxR: 5 });
      R.fill(rect(270, 230, 30, 700), '#4a6a5a', { group: 'wf3', maxR: 5 }); R.fill(rect(900, 230, 30, 700), '#4a6a5a', { group: 'wf4', maxR: 5 });
      // curtains
      R.fill(P([[180, 180], [330, 180], [300, 980], [150, 1000]]), '#2a6a5a', { dir: 90, group: 'cu1', maxR: 10 }); R.fill(P([[870, 180], [1020, 180], [1050, 1000], [900, 980]]), '#2a6a5a', { dir: 90, group: 'cu2', maxR: 10 });
      // wall clock at noon
      R.fill(E(1040, 1120, 70, 70), '#f8f0d8', { group: 'clk', maxR: 5 }); R.line(E(1040, 1120, 70, 70), '#6a4a2a', 10, { group: 'clkr', maxR: 3 });
      R.line(PATH(c => { c.moveTo(1040, 1120); c.lineTo(1040, 1070); }), '#2a1a10', 8, { group: 'h1', maxR: 2 }); R.line(PATH(c => { c.moveTo(1040, 1120); c.lineTo(1040, 1060); }), '#2a1a10', 5, { group: 'h2', maxR: 2 });
      // bed: frame, mattress, quilt over the sleeper
      R.fill(rect(-10, 1300, PW + 20, 200), '#5a2e20', { dir: 0, group: 'head', maxR: 10 });
      R.fill(rect(-10, 1460, PW + 20, 520), '#f0e8d8', { dir: 0, group: 'sheet', maxR: 14 });
      R.fill(PATH(c => { c.moveTo(380, 1560); c.quadraticCurveTo(700, 1420, PW + 20, 1520); c.lineTo(PW + 20, 1990); c.lineTo(330, 1990); c.closePath(); }), lin(0, 1450, 0, 1990, [[0, '#e05a4a'], [1, '#a83a34']]), { dir: 0, group: 'quilt', maxR: 14 });
      for (let i = 0; i < 18; i++) R.fill(E(430 + (i % 6) * 130, 1620 + Math.floor(i / 6) * 120, 18, 18), '#f8d07a', { group: 'qd' + i, maxR: 3 });
      R.fill(rect(-10, 1980, PW + 20, 140), '#4a2418', { dir: 0, group: 'frame', maxR: 10 });
      // pillow + sleeping head (mouth open)
      R.fill(E(240, 1540, 210, 80), '#fbf6ec', { group: 'pil', maxR: 8 });
      R.fill(E(300, 1500, 80, 64, -.3), '#c8885a', { group: 'face', maxR: 4 });
      R.fill(PATH(c => { c.moveTo(230, 1470); c.quadraticCurveTo(260, 1410, 360, 1430); c.quadraticCurveTo(320, 1450, 300, 1470); c.quadraticCurveTo(250, 1490, 230, 1470); c.closePath(); }), '#1a1210', { group: 'hair', maxR: 4 });
      R.line(PATH(c => { c.moveTo(290, 1490); c.lineTo(318, 1482); }), '#3a2010', 5, { group: 'eye', maxR: 2 });
      R.fill(E(338, 1530, 12, 9), '#5a2420', { group: 'mouth', maxR: 2 });
      // phone dropped on the floor
      R.fill(RR(150, 2040, 140, 50, 10), '#1c2440', { group: 'ph', maxR: 3 });
    },
  },
  // the three demons in the window, laughing (layer)
  peek: {
    layer: true, clip: [300, 260, 600, 640],
    draw(R) {
      this._d = [[420, 900, 1], [600, 900, 1], [780, 900, -1]].map(([x, y, f], i) => demon(R, x, y + 40, 300, { group: 'pk' + i, flip: f < 0, reach2: i === 1, col: '#1c2440', rim: 'rgba(255,240,200,.5)', maxR: 5 }));
    },
    extra(st) { this._d.forEach(d => eyes(st, d.hx, d.hy, d.s * 1.4)); },
  },
// 5: "ek yudh" — a giant claw reaches across the sun (extreme close-up)
  clawSky: {
    draw(R) {
      sky(R, 1500, [[0, '#2a1030'], [.3, '#8a2030'], [.65, '#e0502a'], [1, '#f6a040']]);
      glow(R, CX, 760, 620, 'rgba(255,200,110,.6)');
      [[180, 300, 280, 30], [1000, 260, 260, 26], [880, 1240, 320, 22], [200, 1320, 240, 18]].forEach(([x, y, w, h], i) => R.fill(E(x, y, w, h), i < 2 ? '#4a1838' : '#f2a05a', { dir: 0, group: 'cl' + i, maxR: 10 }));
      sunDisc(R, CX, 760, 330, { rays: .95, maxR: 22 });
      R.fill(rect(0, 1500, PW, PH - 1500), lin(0, 1500, 0, PH, [[0, '#c0502e'], [.2, '#4a2038'], [1, '#100c18']]), { dir: 0, group: 'water', maxR: 22 });
      // the pile, small, along the far bank: we are far above it now
      R.fill(PATH(c => { c.moveTo(0, 1520); for (let x = 0; x <= PW; x += 24) c.lineTo(x, 1500 - 20 - hash(x) * 40 - (hash(x + 3) > .75 ? 60 : 0)); c.lineTo(PW, 1520); c.closePath(); }), '#140c18', { dir: 90, group: 'pile', maxR: 4 });
    },
    extra(st) { reflection(st, CX, 1510, 1900, 120, 300, [1, .7, .4], 12); stars(st, 220, 20, 9); },
  },
  bigClaw: {
    layer: true,
    draw(R) {
      const col = '#0a0c16', pr = { group: 'claw', maxR: 10, dir: 'edge', fallback: 60, run: 0, detail: .8 };
      // forearm from the bottom-left corner up to the wrist
      R.fill(PATH(c => { c.moveTo(-60, PH + 40); c.quadraticCurveTo(120, 1600, 330, 1290); c.lineTo(470, 1350); c.quadraticCurveTo(300, 1700, 240, PH + 40); c.closePath(); }), col, pr);
      // palm
      R.fill(PATH(c => { c.moveTo(310, 1300); c.quadraticCurveTo(340, 1150, 470, 1120); c.quadraticCurveTo(560, 1130, 560, 1210); c.quadraticCurveTo(540, 1320, 470, 1360); c.closePath(); }), col, pr);
      // four long fingers reaching up and right, plus the thumb
      const fing = [[400, 1140, 400, 860, 18], [450, 1130, 520, 820, 18], [500, 1140, 640, 870, 17], [540, 1170, 740, 960, 15], [330, 1260, 230, 1060, 18]];
      fing.forEach(([x0, y0, x1, y1, w], i) => {
        const mx = (x0 + x1) / 2 + (i === 4 ? -40 : 30), my = (y0 + y1) / 2;
        R.line(PATH(c => { c.moveTo(x0, y0); c.quadraticCurveTo(mx, my, x1, y1); }), col, w * 2, pr);
        const a = Math.atan2(y1 - my, x1 - mx);
        R.fill(P([[x1 + Math.cos(a + 1.57) * w, y1 + Math.sin(a + 1.57) * w], [x1 + Math.cos(a) * 70 + Math.cos(a + 1.2) * 20, y1 + Math.sin(a) * 70 + Math.sin(a + 1.2) * 20], [x1 + Math.cos(a - 1.57) * w, y1 + Math.sin(a - 1.57) * w]]), '#1a1420', pr);
      });
      // knuckle ridges and veins catching the sun
      R.tint(PATH(c => { c.moveTo(300, 1100); c.lineTo(800, 820); c.lineTo(820, 900); c.lineTo(330, 1200); c.closePath(); }), 'rgba(255,140,60,.22)');
    },
  },
  // 9: "kartavya nahi nibhata" — the lota left lying on an empty ghat; a shadow eats the sun
  neglect: {
    draw(R) {
      sky(R, 960, [[0, '#3a3a5a'], [.6, '#c87a5a'], [1, '#f0b880']]);
      sunDisc(R, 760, 520, 140, { maxR: 12 });
      // steps seen close, receding up the frame
      for (let i = 0; i < 9; i++) { const y = 960 + i * i * 15 + i * 40, h = 30 + i * 26; R.fill(rect(-10, y, PW + 20, h), lin(0, y, 0, y + h, [[0, '#e4c0a0'], [.18, '#b08a74'], [1, '#6a4e48']]), { dir: 0, group: 'st' + i, maxR: 8 + i * 2 }); }
      // spilled water stain and a few fallen marigolds
      R.fill(E(700, 1640, 230, 40), '#4a3a3e', { dir: 0, group: 'stain', maxR: 8 });
      [[300, 1560], [340, 1600], [980, 1820], [930, 1790], [1010, 1760]].forEach(([x, y], i) => R.fill(E(x, y, 22, 18), '#e8902a', { group: 'mg' + i, maxR: 4 }));
    },
  },
  lotaN: { layer: true, draw(R) { lota(R, 520, 1640, 110, { maxR: 5 }); } },
  shadow: {
    layer: true,
    draw(R) { // a bank of black smoke with a claw in it
      [[1000, 520, 170, 140], [920, 430, 130, 100], [930, 640, 140, 90], [1060, 380, 120, 110], [1070, 670, 110, 100], [850, 540, 100, 80]].forEach(([x, y, rx, ry], i) => R.fill(E(x, y, rx, ry, i * .4), i % 2 ? '#0c0a12' : '#121018', { group: 'sm', maxR: 14, dir: 'edge', run: .3 }));
      claw(R, 770, 520, 2.0, '#0c0a12', { group: 'sm', maxR: 6 }, Math.PI * 1.05); },
  },
  // 13: night again — the eyes open in the black water
  eyes: {
    draw(R) {
      sky(R, 760, [[0, '#04050e'], [1, '#141a3a']]);
      R.fill(PATH(c => { c.arc(300, 360, 60, 0, Math.PI * 2); c.moveTo(322, 342); c.arc(322, 342, 54, 0, Math.PI * 2, true); }), '#e8dcb0', { group: 'moon', maxR: 4, rule: 'evenodd' });
      R.fill(PATH(c => { c.moveTo(0, 780); for (let x = 0; x <= PW; x += 30) c.lineTo(x, 760 - hash(x) * 20 - (hash(x + 1) > .8 ? 50 : 0)); c.lineTo(PW, 780); c.closePath(); }), '#0a0a18', { dir: 90, group: 'far', maxR: 4 });
      R.fill(rect(0, 770, PW, PH - 770), lin(0, 770, 0, PH, [[0, '#1a2040'], [.3, '#0a0e22'], [1, '#03040a']]), { dir: 0, group: 'water', maxR: 26 });
    },
    extra(st) { stars(st, 700, 70, 13); reflection(st, 300, 790, 1300, 30, 110, [.85, .85, .7], 14); },
  },
  hands: {
    layer: true,
    draw(R) { this._d = [[230, 1380, 420], [640, 1520, 520], [960, 1330, 380]].map(([x, y, h], i) => { const s = h / 300, col = '#161a34', pr = { group: 'hn' + i, maxR: 6, dir: 'edge', run: 0 };
      R.line(PATH(c => { c.moveTo(x - 20 * s, y + 700); c.quadraticCurveTo(x + 30 * s, y + 150 * s, x + 10 * s, y); }), col, 40 * s, pr); claw(R, x + 10 * s, y, s * 1.5, col, pr);
      R.tint(rect(x - 60 * s, y - 80 * s, 50 * s, 900), 'rgba(170,180,255,.5)'); return [x, y]; }); },
  },

};

// build a plate into strokes (+ underpainting canvas)
export function buildPlate(name, seed = 3) {
  const pl = PLATES[name];
  const R = new Ref(PW, PH, 1);
  const clip = pl.clip;
  if (clip) for (const c of [R.ctx, R.idc]) { c.save(); c.beginPath(); c.rect(...clip); c.clip(); }
  pl.draw(R);
  if (clip) for (const c of [R.ctx, R.idc]) c.restore();
  const st = paintRef(R, { R: [40, 20, 10, 5, 2.5], T: 13, seed,
    app: (x, y, lv) => ((x / PW) * .45 + (y / PH) * .25) + lv * .035,
    rev: (x, y) => Math.hypot(x - CX, (y - CY)) / 1400 });
  if (pl.extra) pl.extra(st, R);
  return { strokes: st, ref: R, layer: !!pl.layer };
}
