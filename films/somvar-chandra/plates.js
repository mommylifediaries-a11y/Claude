// Somvar aur Chandra — reference illustrations for every painted plate (9:16), drawn flat with Canvas2D
// and turned into palette-knife strokes by paintRef(). Plate units: 1188 x 2112 (1.1 x the 1080 x 1920 frame).
// Moons that change phase are NOT painted here: film.js lays them live, stroke by stroke.
import { Ref, paintRef, rnd, seedRng } from './engine/plate.js';
import { KNIFE, DAB } from './engine/impasto.js';

export const PW = 1188, PH = 2112, CX = PW / 2, CY = PH / 2;
const PI = Math.PI, TAU = PI * 2;
const P = pts => c => { c.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]); c.closePath(); };
const E = (x, y, rx, ry, rot = 0) => c => c.ellipse(x, y, rx, ry, rot, 0, TAU);
const RR = (x, y, w, h, r) => c => c.roundRect(x, y, w, h, r);
const lin = (x0, y0, x1, y1, stops) => c => { const g = c.createLinearGradient(x0, y0, x1, y1); stops.forEach(([o, col]) => g.addColorStop(o, col)); return g; };
const rad = (x, y, r0, r1, stops) => c => { const g = c.createRadialGradient(x, y, r0, x, y, r1); stops.forEach(([o, col]) => g.addColorStop(o, col)); return g; };
const hash = n => { n = Math.sin(n * 127.1 + 311.7) * 43758.5453; return n - Math.floor(n); };
const rect = (x, y, w, h) => P([[x, y], [x + w, y], [x + w, y + h], [x, y + h]]);
const PATH = f => c => f(c);
const NAVY = [[0, '#060a20'], [.5, '#0e1a44'], [1, '#1c2c62']];

// ---------------------------------------------------------------- shared motifs
function sky(R, y1, stops, o = {}) { R.fill(rect(0, 0, PW, y1 + 20), lin(0, 0, 0, y1, stops), { dir: 0, fallback: 0, group: 'sky', maxR: 40, jit: .06, detail: 2.2, aj: .3, ...o }); }
function glow(R, x, y, r, col) { R.tint(E(x, y, r, r), rad(x, y, 0, r, [[0, col], [1, col.replace(/[\d.]+\)$/, '0)')]])); }
function stars(st, y1, n, seed = 2, x0 = 0, x1 = PW, y0 = 0) { seedRng(seed); for (let i = 0; i < n; i++) { const y = y0 + rnd() * (y1 - y0), r = 2 + rnd() * 3.5; st.push({ x: x0 + rnd() * (x1 - x0), y, len: r * 1.3, wid: r, c: [1, .93, .75], type: DAB, seed: rnd() * 1000, alpha: .5 + rnd() * .5, hgt: .6 }); } }
// a static full moon (plates where it never changes)
function moonDisc(R, x, y, r, o = {}) {
  R.fill(E(x, y, r, r), rad(x - r * .25, y - r * .3, r * .1, r * 1.05, [[0, '#fffbea'], [.6, '#ece4c8'], [1, '#c8c0a6']]), { group: o.group || 'moon', maxR: o.maxR || 8, dir: { radial: [x, y], off: 90 }, detail: .6 });
  seedRng(o.seed || 9); for (let i = 0; i < 7; i++) { const a = rnd() * TAU, d = rnd() * r * .6; R.tint(E(x + Math.cos(a) * d, y + Math.sin(a) * d, r * (.12 + rnd() * .16), r * (.08 + rnd() * .12), rnd() * 3), 'rgba(150,145,130,.45)'); }
}
// Indian-miniature clouds: rows of round puffs with a pale rim
function cloudRow(R, y, col, rim, g, o = {}) {
  const n = o.n || 9, w = (PW + 200) / n;
  for (let i = 0; i < n; i++) { const x = -100 + i * w + (o.off || 0) + hash(i + y) * 30, r = w * (.55 + hash(i * 3 + y) * .2);
    R.fill(PATH(c => { c.moveTo(x - r, y + r * 1.4); c.arc(x - r * .45, y, r * .55, PI, 0); c.arc(x + r * .2, y - r * .25, r * .6, PI * 1.1, 0); c.arc(x + r * .75, y + r * .05, r * .45, PI * 1.2, PI * .2); c.lineTo(x + r, y + r * 1.4); c.closePath(); }), col, { group: g + i, maxR: 10, dir: 'edge', run: 0 });
    R.line(PATH(c => { c.arc(x - r * .45, y, r * .55, PI * 1.05, PI * 1.9); }), rim, 6, { group: g + 'r' + i, maxR: 3 });
    R.line(PATH(c => { c.arc(x + r * .2, y - r * .25, r * .6, PI * 1.15, PI * 1.85); }), rim, 6, { group: g + 's' + i, maxR: 3 }); }
  R.fill(rect(-10, y + w * .3, PW + 20, PH), col, { group: g + 'base', maxR: 18, dir: 0 });
}
// curling sea waves with cream foam (Hokusai-like rows)
function waves(R, y0, rows, cols, g = 'wv') {
  for (let r = 0; r < rows; r++) for (let k = 0; k < 9; k++) { const x = k * 150 - 30 + (r % 2) * 75, y = y0 + r * 70 + (k % 3) * 12;
    R.fill(PATH(c => { c.moveTo(x - 110, y + 120); c.quadraticCurveTo(x - 90, y - 10, x + 10, y - 30); c.quadraticCurveTo(x + 90, y - 40, x + 100, y + 20); c.quadraticCurveTo(x + 50, y - 10, x + 30, y + 30); c.quadraticCurveTo(x + 60, y + 90, x + 130, y + 120); c.closePath(); }), lin(0, y - 40, 0, y + 120, [[0, cols[0]], [1, cols[1]]]), { group: g + r + k, maxR: 8, dir: 'edge', run: 0 });
    R.line(PATH(c => { c.moveTo(x - 80, y + 20); c.quadraticCurveTo(x - 50, y - 26, x + 10, y - 30); c.quadraticCurveTo(x + 80, y - 34, x + 96, y + 14); }), '#efe3c4', 8, { group: g + 'f' + r + k, maxR: 3 }); }
}
function sea(R, y0, top, bot, g = 'sea') { R.fill(rect(0, y0, PW, PH - y0), lin(0, y0, 0, PH, [[0, top], [1, bot]]), { dir: 0, fallback: 0, group: g, maxR: 22, aj: .2 }); }
// lit windows for night towns
function windows(R, x, y, w, h, col, g, seed) { seedRng(seed); for (let yy = y + 14; yy < y + h - 20; yy += 34) for (let xx = x + 10; xx < x + w - 16; xx += 26) if (rnd() > .45) R.fill(rect(xx, yy, 12, 16), col, { group: g, maxR: 2 }); }

// ---------------------------------------------------------------- figures
// a front-facing seated figure (cross-legged). (x, y) = seat centre; height ~ 330*s.
function seated(R, x, y, s, o = {}) {
  const g = o.group || 'sf', pr = (k, e) => ({ group: g + k, maxR: o.maxR || 5, dir: 'edge', fallback: 90, run: 0, detail: .6, ...e });
  const skin = o.skin || '#d9a070', skinD = o.skinD || '#a86c46', cl = o.cloth || '#c8402a', clD = o.clothD || '#8a2a1e', cl2 = o.cloth2 || '#e8b040', hair = o.hair || '#1a1010';
  const hy = y - 262 * s;
  if (o.halo) { R.fill(E(x, hy - 8 * s, 66 * s, 66 * s), rad(x, hy, 10 * s, 66 * s, [[0, o.halo[0]], [1, o.halo[1]]]), pr('hl', { dir: { radial: [x, hy], off: 90 } })); R.line(PATH(c => c.arc(x, hy - 8 * s, 66 * s, 0, TAU)), o.haloRim || '#f2cf6a', 5 * s, pr('hr')); }
  // lap / crossed legs
  R.fill(E(x, y - 28 * s, 148 * s, 46 * s), lin(x - 148 * s, 0, x + 148 * s, 0, [[0, clD], [.5, cl], [1, clD]]), pr('lap', { dir: 0 }));
  // torso
  R.fill(PATH(c => { c.moveTo(x - 60 * s, y - 206 * s); c.quadraticCurveTo(x, y - 214 * s, x + 60 * s, y - 206 * s); c.lineTo(x + 78 * s, y - 50 * s); c.lineTo(x - 78 * s, y - 50 * s); c.closePath(); }), lin(x - 70 * s, 0, x + 70 * s, 0, [[0, o.top || skin], [1, o.topD || skinD]]), pr('t', { dir: 90 }));
  if (o.sash !== false) R.fill(P([[x - 62 * s, y - 206 * s], [x - 30 * s, y - 210 * s], [x + 80 * s, y - 60 * s], [x + 50 * s, y - 50 * s]]), cl2, pr('sash', { dir: 60 }));
  // arms: hands joined (namaste) or resting on knees
  for (const sd of [-1, 1]) {
    if (o.namaste) R.line(PATH(c => { c.moveTo(x + sd * 62 * s, y - 196 * s); c.quadraticCurveTo(x + sd * 82 * s, y - 120 * s, x + sd * 10 * s, y - 150 * s); }), sd < 0 ? skin : skinD, 26 * s, pr('a' + sd));
    else R.line(PATH(c => { c.moveTo(x + sd * 62 * s, y - 196 * s); c.quadraticCurveTo(x + sd * 96 * s, y - 120 * s, x + sd * 110 * s, y - 50 * s); }), sd < 0 ? skin : skinD, 24 * s, pr('a' + sd));
  }
  if (o.namaste) R.fill(E(x, y - 168 * s, 13 * s, 30 * s), skin, pr('hd'));
  R.fill(RR(x - 16 * s, hy + 26 * s, 32 * s, 34 * s, 6 * s), skinD, pr('n'));
  if (o.necklace !== false) R.line(PATH(c => { c.moveTo(x - 40 * s, y - 206 * s); c.quadraticCurveTo(x, y - 160 * s, x + 40 * s, y - 206 * s); }), '#f0c050', 7 * s, pr('nk'));
  // head
  R.fill(E(x, hy, 32 * s, 40 * s), lin(x - 30 * s, 0, x + 30 * s, 0, [[0, skin], [1, skinD]]), pr('h'));
  R.fill(PATH(c => { c.moveTo(x - 34 * s, hy + 4 * s); c.quadraticCurveTo(x - 36 * s, hy - 44 * s, x, hy - 44 * s); c.quadraticCurveTo(x + 36 * s, hy - 44 * s, x + 34 * s, hy + 4 * s); c.quadraticCurveTo(x, hy - 26 * s, x - 34 * s, hy + 4 * s); c.closePath(); }), hair, pr('hr2'));
  if (o.bun) R.fill(E(x, hy - 46 * s, 20 * s, 15 * s), hair, pr('bun'));
  if (o.veil) R.fill(PATH(c => { c.moveTo(x - 70 * s, y - 196 * s); c.quadraticCurveTo(x - 50 * s, hy - 60 * s, x, hy - 52 * s); c.quadraticCurveTo(x + 50 * s, hy - 60 * s, x + 70 * s, y - 196 * s); c.lineTo(x + 46 * s, y - 200 * s); c.quadraticCurveTo(x + 40 * s, hy - 30 * s, x, hy - 38 * s); c.quadraticCurveTo(x - 40 * s, hy - 30 * s, x - 46 * s, y - 200 * s); c.closePath(); }), o.veil, pr('veil'));
  // face
  for (const sd of [-1, 1]) R.line(PATH(c => { c.moveTo(x + sd * 6 * s, hy - 2 * s); c.quadraticCurveTo(x + sd * 13 * s, hy + 2 * s, x + sd * 21 * s, hy - 2 * s); }), '#2a1610', 3.5 * s, pr('e' + sd, { maxR: 2 }));
  R.fill(E(x, hy + 22 * s, 7 * s, 3.5 * s), '#a03a3a', pr('lip', { maxR: 2 }));
  if (o.bindi) R.fill(E(x, hy - 16 * s, 3.5 * s, 3.5 * s), '#d02020', pr('bd', { maxR: 2 }));
  if (o.crown) R.fill(P([[x - 32 * s, hy - 30 * s], [x - 36 * s, hy - 70 * s], [x - 16 * s, hy - 60 * s], [x, hy - 100 * s], [x + 16 * s, hy - 60 * s], [x + 36 * s, hy - 70 * s], [x + 32 * s, hy - 30 * s]]), lin(0, hy - 100 * s, 0, hy - 30 * s, [[0, '#fbe08a'], [1, '#c8902a']]), pr('cr', { dir: 90 }));
  if (o.crescent) R.fill(PATH(c => { c.arc(x, hy - 76 * s, 22 * s, 0, TAU); c.moveTo(x + 10 * s, hy - 84 * s); c.arc(x + 8 * s, hy - 84 * s, 20 * s, 0, TAU, true); }), '#f6f2dc', pr('cc', { rule: 'evenodd' }));
  if (o.beard) { R.fill(PATH(c => { c.moveTo(x - 30 * s, hy + 6 * s); c.quadraticCurveTo(x - 40 * s, hy + 90 * s, x, hy + 130 * s); c.quadraticCurveTo(x + 40 * s, hy + 90 * s, x + 30 * s, hy + 6 * s); c.quadraticCurveTo(x, hy + 30 * s, x - 30 * s, hy + 6 * s); c.closePath(); }), lin(0, hy, 0, hy + 130 * s, [[0, '#f4f0e8'], [1, '#c8c0b4']]), pr('brd', { dir: 90 }));
    R.line(PATH(c => { c.moveTo(x - 18 * s, hy + 14 * s); c.quadraticCurveTo(x, hy + 6 * s, x + 18 * s, hy + 14 * s); }), '#e8e4dc', 7 * s, pr('mst')); }
  return { hy };
}
// a kneeling woman seen from behind: veil over the head, a halo
function backFig(R, x, y, s, col, colD, g, o = {}) {
  const pr = (k, e) => ({ group: g + k, maxR: 4, dir: 'edge', fallback: 90, run: 0, ...e });
  if (o.halo !== false) R.line(PATH(c => c.arc(x, y - 150 * s, 34 * s, 0, TAU)), '#e8c060', 4 * s, pr('h'));
  R.fill(PATH(c => { c.moveTo(x - 30 * s, y - 150 * s); c.quadraticCurveTo(x - 32 * s, y - 188 * s, x, y - 188 * s); c.quadraticCurveTo(x + 32 * s, y - 188 * s, x + 30 * s, y - 150 * s); c.quadraticCurveTo(x + 46 * s, y - 120 * s, x + 64 * s, y - 70 * s); c.quadraticCurveTo(x + 84 * s, y - 10 * s, x + 70 * s, y); c.lineTo(x - 70 * s, y); c.quadraticCurveTo(x - 84 * s, y - 10 * s, x - 64 * s, y - 70 * s); c.quadraticCurveTo(x - 46 * s, y - 120 * s, x - 30 * s, y - 150 * s); c.closePath(); }), lin(x - 70 * s, 0, x + 70 * s, 0, [[0, colD], [.45, col], [1, colD]]), pr('b', { dir: 90 }));
  R.line(PATH(c => { c.moveTo(x - 28 * s, y - 160 * s); c.quadraticCurveTo(x - 60 * s, y - 80 * s, x - 66 * s, y - 4 * s); }), o.border || '#e8b040', 5 * s, pr('bd'));
}
// a standing person seen from behind (modern): shirt / sari, h = height, (x, y) = feet
function walker(R, x, y, h, o = {}) {
  const s = h / 600, g = o.group || 'wk', pr = (k, e) => ({ group: g + k, maxR: 5, dir: 'edge', fallback: 90, run: 0, ...e });
  const top = y - h;
  if (o.sari) {
    R.fill(PATH(c => { c.moveTo(x - 60 * s, top + 110 * s); c.lineTo(x + 60 * s, top + 110 * s); c.quadraticCurveTo(x + 80 * s, top + 400 * s, x + 96 * s, y); c.lineTo(x - 96 * s, y); c.quadraticCurveTo(x - 80 * s, top + 400 * s, x - 60 * s, top + 110 * s); c.closePath(); }), lin(x - 90 * s, 0, x + 90 * s, 0, [[0, o.sariD], [.5, o.sari], [1, o.sariD]]), pr('s', { dir: 90 }));
    R.fill(P([[x - 64 * s, top + 108 * s], [x + 10 * s, top + 108 * s], [x + 40 * s, top + 330 * s], [x - 20 * s, top + 360 * s]]), o.pallu || '#c83a2a', pr('p', { dir: 70 }));
    R.fill(E(x, top + 52 * s, 38 * s, 46 * s), '#1a1010', pr('h'));
    R.fill(E(x, top + 100 * s, 24 * s, 30 * s), '#1a1010', pr('bn'));
  } else {
    R.fill(P([[x - 52 * s, top + 330 * s], [x + 52 * s, top + 330 * s], [x + 50 * s, y], [x + 8 * s, y], [x, top + 420 * s], [x - 8 * s, y], [x - 50 * s, y]]), o.legs || '#3a3e4a', pr('l', { dir: 90 }));
    R.fill(PATH(c => { c.moveTo(x - 70 * s, top + 116 * s); c.quadraticCurveTo(x, top + 100 * s, x + 70 * s, top + 116 * s); c.lineTo(x + 58 * s, top + 340 * s); c.lineTo(x - 58 * s, top + 340 * s); c.closePath(); }), lin(x - 70 * s, 0, x + 70 * s, 0, [[0, o.shirt], [1, o.shirtD]]), pr('t', { dir: 90 }));
    for (const sd of [-1, 1]) R.line(PATH(c => { c.moveTo(x + sd * 66 * s, top + 128 * s); c.quadraticCurveTo(x + sd * 82 * s, top + 240 * s, x + sd * 74 * s, top + 330 * s); }), sd < 0 ? o.shirt : o.shirtD, 30 * s, pr('a' + sd));
    R.fill(E(x, top + 60 * s, 40 * s, 48 * s), o.hair || '#1a1210', pr('h'));
    R.fill(RR(x - 18 * s, top + 96 * s, 36 * s, 24 * s, 6 * s), '#a86c46', pr('n'));
    if (o.bag) R.fill(RR(x + 40 * s, top + 220 * s, 60 * s, 90 * s, 10 * s), o.bag, pr('bag'));
  }
}

// Shiva's face, front view, for the portrait plate. Big: the face spans x 364..824
function shivaFace(R) {
  const x = CX, fy = 900; // face centre
  const BLUE = '#93a8c8', BLUE_L = '#c0cfe2', BLUE_D = '#5d7298', HAIR = '#0a0f22';
  const pr = (k, e) => ({ group: 'sh' + k, maxR: 6, dir: 'edge', fallback: 90, run: 0, detail: .6, ...e });
  // matted hair: tall bun + falling locks both sides
  R.fill(PATH(c => { c.moveTo(x - 300, 1560); c.quadraticCurveTo(x - 330, 1000, x - 250, 700); c.quadraticCurveTo(x - 210, 560, x - 130, 520); c.quadraticCurveTo(x - 150, 300, x - 60, 150); c.quadraticCurveTo(x, 100, x + 60, 150); c.quadraticCurveTo(x + 150, 300, x + 130, 520); c.quadraticCurveTo(x + 210, 560, x + 250, 700); c.quadraticCurveTo(x + 330, 1000, x + 300, 1560); c.closePath(); }), lin(x - 300, 0, x + 300, 0, [[0, '#141c3c'], [.5, HAIR], [1, '#141c3c']]), pr('hair', { dir: 90, maxR: 10 }));
  // locks: wavy strands with blue light
  for (let i = 0; i < 26; i++) { const sd = i % 2 ? 1 : -1, k = Math.floor(i / 2), x0 = x + sd * (200 + (k % 5) * 22), y0 = 640 + k * 40;
    R.line(PATH(c => { c.moveTo(x0, y0); c.bezierCurveTo(x0 + sd * 40, y0 + 200, x0 - sd * 30, y0 + 380, x0 + sd * 30, y0 + 620); }), k % 3 ? '#2a3a6a' : '#3c5088', 7, pr('lk' + i, { maxR: 3 })); }
  for (let i = 0; i < 9; i++) { const yy = 170 + i * 44, w = 70 + Math.sin(i / 8 * PI) * 70; R.line(PATH(c => { c.moveTo(x - w, yy + 30); c.quadraticCurveTo(x, yy - 14, x + w, yy + 30); }), i % 2 ? '#2a3a6a' : '#3c5088', 7, pr('bn' + i, { maxR: 3 })); }
  // gold bands on the bun, rudraksha
  R.fill(RR(x - 120, 500, 240, 26, 10), '#d8a840', pr('band', { dir: 0 }));
  for (let i = 0; i < 9; i++) R.fill(E(x - 100 + i * 25, 513, 9, 9), '#7a3a1e', pr('rb' + i, { maxR: 2 }));
  // Ganga: a thin silver stream from the top of the bun
  R.line(PATH(c => { c.moveTo(x + 30, 120); c.bezierCurveTo(x + 90, 230, x + 70, 360, x + 120, 470); }), '#d8e8f4', 9, pr('gg'));
  // face
  R.fill(PATH(c => { c.moveTo(x - 210, 700); c.quadraticCurveTo(x - 238, 900, x - 190, 1080); c.quadraticCurveTo(x - 120, 1230, x, 1236); c.quadraticCurveTo(x + 120, 1230, x + 190, 1080); c.quadraticCurveTo(x + 238, 900, x + 210, 700); c.quadraticCurveTo(x, 600, x - 210, 700); c.closePath(); }), rad(x - 40, 840, 30, 420, [[0, BLUE_L], [.55, BLUE], [1, BLUE_D]]), pr('face', { maxR: 8, dir: { radial: [x, 880], off: 90 } }));
  // hairline over the forehead
  R.fill(PATH(c => { c.moveTo(x - 260, 760); c.quadraticCurveTo(x - 200, 620, x, 610); c.quadraticCurveTo(x + 200, 620, x + 260, 760); c.quadraticCurveTo(x + 150, 668, x, 664); c.quadraticCurveTo(x - 150, 668, x - 260, 760); c.closePath(); }), HAIR, pr('hl'));
  // ears + gold hoops
  for (const sd of [-1, 1]) { R.fill(E(x + sd * 222, 930, 26, 56), BLUE_D, pr('ear' + sd)); R.line(PATH(c => c.arc(x + sd * 226, 1040, 44, 0, TAU)), '#e8b440', 13, pr('ring' + sd)); }
  // tripundra (three ash lines) + third eye
  for (let i = 0; i < 3; i++) R.line(PATH(c => { c.moveTo(x - 140, 712 + i * 26); c.quadraticCurveTo(x, 698 + i * 26, x + 140, 712 + i * 26); }), '#f2f0ea', 11, pr('tp' + i, { maxR: 3 }));
  R.fill(PATH(c => { c.moveTo(x, 690); c.quadraticCurveTo(x + 22, 740, x, 790); c.quadraticCurveTo(x - 22, 740, x, 690); c.closePath(); }), '#f0e4d0', pr('te'));
  R.fill(E(x, 740, 8, 18), '#3a2418', pr('tei', { maxR: 2 }));
  R.fill(E(x, 702, 7, 7), '#c82a2a', pr('tdot', { maxR: 2 }));
  // brows, half-closed eyes (serene), nose, lips
  for (const sd of [-1, 1]) {
    const ex = x + sd * 92;
    R.line(PATH(c => { c.moveTo(x + sd * 28, 812); c.quadraticCurveTo(x + sd * 90, 782, x + sd * 160, 808); }), '#1a1a2e', 12, pr('br' + sd, { maxR: 3 }));
    R.fill(PATH(c => { c.moveTo(ex - 62, 872); c.quadraticCurveTo(ex, 846, ex + 62, 868); c.quadraticCurveTo(ex, 898, ex - 62, 872); c.closePath(); }), '#f2eee4', pr('ew' + sd, { maxR: 3 }));
    R.fill(PATH(c => { c.moveTo(ex - 26, 866); c.quadraticCurveTo(ex, 856, ex + 26, 866); c.quadraticCurveTo(ex, 892, ex - 26, 866); c.closePath(); }), '#2a1c14', pr('ei' + sd, { maxR: 2 }));
    R.line(PATH(c => { c.moveTo(ex - 66, 874); c.quadraticCurveTo(ex, 842, ex + 70, 866); }), '#141424', 9, pr('lid' + sd, { maxR: 2 }));
    R.tint(E(x + sd * 120, 1000, 70, 50), 'rgba(80,100,150,.25)');
  }
  R.line(PATH(c => { c.moveTo(x - 6, 860); c.quadraticCurveTo(x - 14, 950, x - 30, 990); c.quadraticCurveTo(x, 1006, x + 30, 990); }), '#5d7298', 7, pr('ns', { maxR: 2 }));
  R.fill(PATH(c => { c.moveTo(x - 62, 1082); c.quadraticCurveTo(x - 20, 1058, x, 1068); c.quadraticCurveTo(x + 20, 1058, x + 62, 1082); c.quadraticCurveTo(x, 1094, x - 62, 1082); c.closePath(); }), '#7a5068', pr('ul', { maxR: 2 }));
  R.fill(PATH(c => { c.moveTo(x - 56, 1084); c.quadraticCurveTo(x, 1128, x + 56, 1084); c.quadraticCurveTo(x, 1096, x - 56, 1084); c.closePath(); }), '#93627a', pr('ll', { maxR: 2 }));
  // neck, shoulders, chest
  R.fill(PATH(c => { c.moveTo(x - 120, 1180); c.lineTo(x - 130, 1380); c.quadraticCurveTo(x - 420, 1400, x - 560, 1560); c.lineTo(x - 600, PH); c.lineTo(x + 600, PH); c.lineTo(x + 560, 1560); c.quadraticCurveTo(x + 420, 1400, x + 130, 1380); c.lineTo(x + 120, 1180); c.closePath(); }), rad(x - 80, 1500, 60, 700, [[0, BLUE_L], [.5, BLUE], [1, BLUE_D]]), pr('body', { maxR: 12, dir: 90 }));
  // tiger skin over the left shoulder
  R.fill(P([[x + 250, 1400], [x + 600, 1520], [x + 600, PH], [x + 330, PH], [x + 280, 1700]]), lin(x + 250, 0, x + 600, 0, [[0, '#e8a040'], [1, '#c87020']]), pr('tg', { dir: 70 }));
  for (let i = 0; i < 7; i++) R.line(PATH(c => { c.moveTo(x + 300 + i * 40, 1480 + i * 30); c.quadraticCurveTo(x + 330 + i * 40, 1560 + i * 40, x + 310 + i * 40, 1660 + i * 50); }), '#3a2010', 12, pr('ts' + i, { maxR: 3 }));
  // rudraksha mala
  for (let i = 0; i < 34; i++) { const f = i / 33, a = PI * (.15 + .7 * f), mx = x + Math.cos(a) * -260, my = 1330 + Math.sin(a) * 520; R.fill(E(mx, my, 15, 15), i % 2 ? '#6a2e18' : '#8a4224', pr('m' + i, { maxR: 2 })); }
  // the serpent around the neck: a green band, hood on the right shoulder
  R.line(PATH(c => { c.moveTo(x - 210, 1440); c.quadraticCurveTo(x - 160, 1320, x, 1330); c.quadraticCurveTo(x + 170, 1330, x + 220, 1400); }), '#4a6a4a', 44, pr('snk'));
  R.line(PATH(c => { c.moveTo(x - 200, 1430); c.quadraticCurveTo(x - 150, 1330, x, 1344); c.quadraticCurveTo(x + 160, 1344, x + 210, 1396); }), '#9ab88a', 8, pr('snl', { maxR: 2 }));
  R.fill(PATH(c => { c.moveTo(x + 210, 1420); c.quadraticCurveTo(x + 220, 1250, x + 280, 1220); c.quadraticCurveTo(x + 340, 1250, x + 330, 1330); c.quadraticCurveTo(x + 290, 1400, x + 240, 1430); c.closePath(); }), lin(x + 210, 0, x + 340, 0, [[0, '#5a7a50'], [1, '#2e4a30']]), pr('hood'));
  R.fill(E(x + 285, 1262, 7, 5), '#f0d040', pr('se', { maxR: 2 }));
}

// Shiva standing (for his appearance at Prabhas). (x, y) = feet, h = height
function shivaStanding(R, x, y, h, g = 'sv') {
  const s = h / 900, pr = (k, e) => ({ group: g + k, maxR: 6, dir: 'edge', fallback: 90, run: 0, detail: .6, ...e });
  const BLUE = '#8ea4c8', BLUE_D = '#5a7098', top = y - h;
  // legs
  for (const sd of [-1, 1]) R.fill(P([[x + sd * 14 * s, top + 600 * s], [x + sd * 70 * s, top + 600 * s], [x + sd * 56 * s, y - 20 * s], [x + sd * 20 * s, y - 20 * s]]), sd < 0 ? BLUE : BLUE_D, pr('lg' + sd, { dir: 90 }));
  for (const sd of [-1, 1]) R.fill(E(x + sd * 40 * s, y - 14 * s, 36 * s, 14 * s), BLUE_D, pr('ft' + sd));
  // tiger-skin wrap
  R.fill(PATH(c => { c.moveTo(x - 90 * s, top + 430 * s); c.lineTo(x + 90 * s, top + 430 * s); c.lineTo(x + 104 * s, top + 640 * s); c.lineTo(x + 40 * s, top + 680 * s); c.lineTo(x, top + 640 * s); c.lineTo(x - 50 * s, top + 690 * s); c.lineTo(x - 104 * s, top + 640 * s); c.closePath(); }), lin(0, top + 430 * s, 0, top + 690 * s, [[0, '#f0b048'], [1, '#d07a24']]), pr('tg', { dir: 90 }));
  for (let i = 0; i < 6; i++) R.line(PATH(c => { c.moveTo(x - 80 * s + i * 32 * s, top + 470 * s); c.quadraticCurveTo(x - 70 * s + i * 32 * s, top + 540 * s, x - 84 * s + i * 32 * s, top + 610 * s); }), '#3a2010', 7 * s, pr('ts' + i, { maxR: 2 }));
  // torso
  R.fill(PATH(c => { c.moveTo(x - 100 * s, top + 190 * s); c.quadraticCurveTo(x, top + 176 * s, x + 100 * s, top + 190 * s); c.lineTo(x + 76 * s, top + 440 * s); c.lineTo(x - 76 * s, top + 440 * s); c.closePath(); }), lin(x - 100 * s, 0, x + 100 * s, 0, [[0, '#b8c8e0'], [.5, BLUE], [1, BLUE_D]]), pr('t', { dir: 90 }));
  // arms: right (viewer's left) raised in blessing, left holding the trishul
  R.line(PATH(c => { c.moveTo(x - 92 * s, top + 204 * s); c.quadraticCurveTo(x - 150 * s, top + 300 * s, x - 120 * s, top + 330 * s); c.lineTo(x - 104 * s, top + 250 * s); }), BLUE, 34 * s, pr('ar'));
  R.fill(PATH(c => { c.moveTo(x - 124 * s, top + 260 * s); c.lineTo(x - 128 * s, top + 196 * s); c.quadraticCurveTo(x - 110 * s, top + 186 * s, x - 94 * s, top + 196 * s); c.lineTo(x - 96 * s, top + 260 * s); c.closePath(); }), '#c8d4e8', pr('palm'));
  R.line(PATH(c => { c.moveTo(x + 92 * s, top + 204 * s); c.quadraticCurveTo(x + 150 * s, top + 290 * s, x + 168 * s, top + 330 * s); }), BLUE_D, 34 * s, pr('al'));
  // trishul (with a damru)
  R.line(PATH(c => { c.moveTo(x + 172 * s, top - 40 * s); c.lineTo(x + 172 * s, y - 10 * s); }), '#c8a050', 12 * s, pr('tr'));
  R.line(PATH(c => { c.moveTo(x + 130 * s, top + 20 * s); c.quadraticCurveTo(x + 130 * s, top + 70 * s, x + 172 * s, top + 70 * s); c.quadraticCurveTo(x + 214 * s, top + 70 * s, x + 214 * s, top + 20 * s); }), '#d8b060', 10 * s, pr('tp'));
  for (const dx of [-42, 0, 42]) R.fill(P([[x + 172 * s + dx * s, top + (dx ? 0 : -60) * s], [x + 164 * s + dx * s, top + (dx ? 30 : -10) * s], [x + 180 * s + dx * s, top + (dx ? 30 : -10) * s]]), '#e8c870', pr('tq' + dx, { maxR: 2 }));
  R.fill(P([[x + 150 * s, top + 100 * s], [x + 194 * s, top + 100 * s], [x + 172 * s, top + 124 * s], [x + 194 * s, top + 148 * s], [x + 150 * s, top + 148 * s], [x + 172 * s, top + 124 * s]]), '#a8502a', pr('dm'));
  // mala + serpent + neck + head
  R.line(PATH(c => { c.moveTo(x - 60 * s, top + 196 * s); c.quadraticCurveTo(x, top + 380 * s, x + 60 * s, top + 196 * s); }), '#7a3a1e', 10 * s, pr('ml'));
  R.fill(RR(x - 22 * s, top + 140 * s, 44 * s, 56 * s, 10 * s), BLUE_D, pr('n'));
  R.line(PATH(c => { c.moveTo(x - 50 * s, top + 196 * s); c.quadraticCurveTo(x, top + 230 * s, x + 50 * s, top + 196 * s); }), '#4a6a4a', 14 * s, pr('sn'));
  R.fill(E(x, top + 106 * s, 44 * s, 54 * s), lin(x - 44 * s, 0, x + 44 * s, 0, [[0, '#b8c8e0'], [1, BLUE_D]]), pr('h'));
  R.fill(PATH(c => { c.moveTo(x - 50 * s, top + 100 * s); c.quadraticCurveTo(x - 56 * s, top + 40 * s, x - 30 * s, top - 30 * s); c.quadraticCurveTo(x, top - 120 * s, x + 30 * s, top - 30 * s); c.quadraticCurveTo(x + 56 * s, top + 40 * s, x + 50 * s, top + 100 * s); c.quadraticCurveTo(x, top + 50 * s, x - 50 * s, top + 100 * s); c.closePath(); }), '#121a36', pr('jt'));
  R.fill(PATH(c => { c.moveTo(x - 50 * s, top + 100 * s); c.quadraticCurveTo(x - 80 * s, top + 200 * s, x - 70 * s, top + 280 * s); c.lineTo(x - 46 * s, top + 200 * s); c.closePath(); }), '#121a36', pr('jl'));
  R.fill(PATH(c => { c.moveTo(x + 50 * s, top + 100 * s); c.quadraticCurveTo(x + 80 * s, top + 200 * s, x + 70 * s, top + 280 * s); c.lineTo(x + 46 * s, top + 200 * s); c.closePath(); }), '#121a36', pr('jr'));
  R.fill(PATH(c => { c.arc(x - 30 * s, top - 30 * s, 22 * s, 0, TAU); c.moveTo(x - 16 * s, top - 38 * s); c.arc(x - 20 * s, top - 38 * s, 20 * s, 0, TAU, true); }), '#f6f2dc', pr('cr', { rule: 'evenodd' }));
  for (let i = 0; i < 3; i++) R.line(PATH(c => { c.moveTo(x - 26 * s, top + 74 * s + i * 7 * s); c.lineTo(x + 26 * s, top + 74 * s + i * 7 * s); }), '#f2f0ea', 3.5 * s, pr('tp' + i, { maxR: 1.5 }));
  for (const sd of [-1, 1]) R.line(PATH(c => { c.moveTo(x + sd * 8 * s, top + 104 * s); c.quadraticCurveTo(x + sd * 17 * s, top + 100 * s, x + sd * 26 * s, top + 104 * s); }), '#1a1a2e', 3.5 * s, pr('e' + sd, { maxR: 1.5 }));
}

// ---------------------------------------------------------------- plates
export const PLATES = {
  // 1 / 21: close on Shiva's locks as a starry night; the moon (live) sits in them
  jata: {
    draw(R) {
      R.fill(rect(0, 0, PW, PH), lin(0, 0, PW, PH, [[0, '#0a1230'], [.6, '#060a1e'], [1, '#0a1230']]), { dir: 0, group: 'bg', maxR: 30 });
      // gold halo arc, top left
      R.fill(PATH(c => { c.moveTo(0, 0); c.lineTo(760, 0); c.arc(-200, 260, 980, -.29, .78); c.lineTo(0, 1000); c.closePath(); }), rad(-200, 260, 300, 980, [[0, '#e8d6a0'], [.8, '#d0b678'], [1, '#b8964e']]), { group: 'halo', maxR: 16, dir: { radial: [-200, 260], off: 90 } });
      R.line(PATH(c => c.arc(-200, 260, 980, -.29, .78)), '#f4d880', 12, { group: 'hrim', maxR: 4 });
      for (let i = 0; i < 40; i++) { const a = -.29 + i / 39 * 1.07; R.fill(E(-200 + Math.cos(a) * 1010, 260 + Math.sin(a) * 1010, 7, 7), '#e8c060', { group: 'hd' + i, maxR: 2 }); }
      // the locks: many flowing strands sweeping down-left, blue sheen on some
      for (let i = 0; i < 70; i++) { const y0 = -300 + i * 34 + hash(i) * 20, w = 10 + hash(i * 3) * 22, cx = 160 * Math.sin(i * .7), bend = 140 + hash(i + 5) * 160;
        const col = i % 5 === 0 ? '#2c4482' : i % 3 === 0 ? '#16224c' : i % 2 ? '#0c1534' : '#070c24';
        R.line(PATH(c => { c.moveTo(PW + 80, y0); c.bezierCurveTo(900 + cx, y0 + bend, 620 - cx, y0 + 500, 120 + cx * .5, y0 + 1000 + bend * .4); }), col, w, { group: 'lk' + i, maxR: 6, dir: 'edge', run: 0 }); }
      for (let i = 0; i < 9; i++) { const x = 140 + i * 120, y = 1500 + (i % 3) * 120; R.line(PATH(c => { c.arc(x, y, 50 + i * 4, PI * .2, PI * 1.7); }), '#2c4482', 9, { group: 'cu' + i, maxR: 3 }); }
      // forehead + ash lines, bottom right
      R.fill(PATH(c => { c.moveTo(560, PH); c.quadraticCurveTo(680, 1720, PW, 1640); c.lineTo(PW, PH); c.closePath(); }), lin(560, 1640, PW, PH, [[0, '#a8b8d4'], [1, '#7086ac']]), { group: 'fh', maxR: 12 });
      for (let i = 0; i < 3; i++) R.line(PATH(c => { c.moveTo(740 + i * 10, PH - 10); c.quadraticCurveTo(840, 1840 - i * 40, PW + 10, 1800 - i * 46); }), '#f2f0ea', 14, { group: 'tp' + i, maxR: 3 });
      R.fill(PATH(c => { c.moveTo(1010, 1880); c.quadraticCurveTo(1040, 1960, 1010, 2040); c.quadraticCurveTo(980, 1960, 1010, 1880); c.closePath(); }), '#f0e4d0', { group: 'te', maxR: 3 });
      R.fill(E(1010, 1960, 9, 22), '#3a2418', { group: 'tei', maxR: 2 });
      glow(R, 640, 860, 520, 'rgba(200,210,255,.28)');
    },
    extra(st) {
      seedRng(4); for (let i = 0; i < 110; i++) { const x = rnd() * PW, y = rnd() * 1700; if (Math.hypot(x - 640, y - 860) < 300) continue; const r = 2.5 + rnd() * 4; st.push({ x, y, len: r * 1.4, wid: r, c: rnd() > .4 ? [1, .85, .45] : [1, .97, .85], type: DAB, seed: i, alpha: .6 + rnd() * .4, hgt: .8 }); }
    },
  },
  // 2 / 13 / 20: Shiva, portrait
  shiva: {
    draw(R) {
      R.fill(rect(0, 0, PW, PH), lin(0, 0, 0, PH, [[0, '#0a1230'], [1, '#141c40']]), { dir: 0, group: 'bg', maxR: 30 });
      for (const c of [R.ctx, R.idc]) { c.save(); c.translate(0, 200); }
      R.fill(E(CX, 860, 540, 540), rad(CX, 860, 200, 540, [[0, '#f0e0a8'], [.85, '#d8bc78'], [1, '#b8964e']]), { group: 'halo', maxR: 16, dir: { radial: [CX, 860], off: 90 } });
      R.line(PATH(c => c.arc(CX, 860, 548, 0, TAU)), '#f4d880', 14, { group: 'hrim', maxR: 4 });
      shivaFace(R);
      // the crescent in his locks
      R.fill(PATH(c => { c.arc(470, 400, 78, 0, TAU); c.moveTo(502, 376); c.arc(500, 374, 70, 0, TAU, true); }), rad(450, 420, 10, 90, [[0, '#fffbe8'], [1, '#e8dcb0']]), { group: 'cres', maxR: 4, rule: 'evenodd', dir: { radial: [470, 400], off: 90 } });
      glow(R, 470, 400, 220, 'rgba(255,250,220,.35)');
      for (const c of [R.ctx, R.idc]) c.restore();
    },
    extra(st) { stars(st, 300, 30, 7); stars(st, 1700, 20, 8, 0, 120, 300); stars(st, 1700, 20, 9, 1068, PW, 300); },
  },
  // 3: the 27 daughters on rows of clouds; Chandra and Rohini at the top
  sisters: {
    draw(R) {
      sky(R, PH, [[0, '#0a1436'], [.5, '#13235a'], [1, '#1c2c66']]);
      const SAREE = [['#c8402a', '#8a2a1e'], ['#e0a030', '#a87018'], ['#3a8a5a', '#225a3a'], ['#c84a8a', '#8a2a5a'], ['#e07a3a', '#a04a1e'], ['#5a6ac8', '#38448a'], ['#d8c050', '#9a8428']];
      // Chandra and Rohini at the top, on a lotus cloud; then rows of sisters, back to front, each row sitting in its clouds
      seated(R, 450, 800, 1.1, { skin: '#eef0f4', skinD: '#b8c0cc', cloth: '#e8ecf2', clothD: '#a8b0c0', cloth2: '#c8d4e8', top: '#f4f6fa', topD: '#c0c8d4', hair: '#4a4e60', crown: true, crescent: true, halo: ['#ffffff', '#c8d0e0'], haloRim: '#e8eef8', group: 'ch' });
      seated(R, 740, 800, 1.05, { cloth: '#c8282a', clothD: '#86161a', cloth2: '#f0c040', top: '#c8282a', topD: '#86161a', veil: '#d83a2a', skin: '#e8b080', skinD: '#b88050', halo: ['#ffd8a0', '#e06a2a'], haloRim: '#f8a040', bindi: true, group: 'ro' });
      cloudRow(R, 800, '#34488a', '#a8b8e0', 'top', { n: 5, off: 60 });
      const rows = [[1100, 6, .54], [1380, 6, .56], [1660, 7, .58], [1940, 7, .6]];
      let n = 0;
      rows.forEach(([y, k, s], r) => {
        for (let i = 0; i < k; i++) { const x = PW / 2 + (i - (k - 1) / 2) * (1040 / k) + (r % 2 ? 30 : -30), c = SAREE[(n * 3 + r) % 7];
          seated(R, x, y, s, { cloth: c[0], clothD: c[1], cloth2: '#f0c860', top: c[0], topD: c[1], veil: c[0], skin: '#e0a878', skinD: '#b07850', halo: ['#f8e0a0', '#d8b060'], namaste: true, bindi: true, group: 's' + n, maxR: 3 }); n++; }
        cloudRow(R, y + 10, r % 2 ? '#26386e' : '#2c3e78', '#8ea0d0', 'cl' + r, { n: 8, off: r * 40 });
      });
    },
    extra(st) { stars(st, 300, 40, 11); },
  },
  // 4: the 27 nakshatras — a ring of stars; the moon (live) walks around it
  nakshatra: {
    draw(R) {
      sky(R, PH, [[0, '#050a1e'], [.5, '#0c1640'], [1, '#162458']]);
      R.fill(E(CX, 1150, 480, 480), rad(CX, 1150, 380, 520, [[0, 'rgba(40,60,130,0)'], [.5, 'rgba(60,80,160,.5)'], [1, 'rgba(40,60,130,0)']]), { group: 'band', maxR: 20, dir: { radial: [CX, 1150], off: 90 } });
      R.line(PATH(c => c.arc(CX, 1150, 470, 0, TAU)), '#3a5090', 6, { group: 'ring', maxR: 3 });
      R.line(PATH(c => c.arc(CX, 1150, 380, 0, TAU)), '#26386e', 3, { group: 'ring2', maxR: 2 });
      cloudRow(R, 1960, '#1c2a5a', '#5a6ea8', 'cl', { n: 7 });
    },
    extra(st) { stars(st, 2000, 160, 12); },
  },
  // 5: Chandra and Rohini, close
  couple: {
    draw(R) {
      sky(R, PH, [[0, '#0a1436'], [.6, '#18285e'], [1, '#22336e']]);
      // the other sisters: dim silhouettes behind, turned away
      for (let i = 0; i < 9; i++) { const x = 90 + i * 126, y = 1500 + (i % 2) * 40; backFig(R, x, y, 1.0, '#1c2650', '#121a3a', 'bs' + i, { halo: false, border: '#2a3870' }); }
      cloudRow(R, 1560, '#2c3e78', '#8ea0d0', 'cl', { n: 6 });
      seated(R, 400, 1580, 2.2, { hair: '#4a4e60', skin: '#eef0f4', skinD: '#b8c0cc', cloth: '#e8ecf2', clothD: '#a8b0c0', cloth2: '#c8d4e8', top: '#f4f6fa', topD: '#c0c8d4', crown: true, crescent: true, halo: ['#ffffff', '#c8d0e0'], haloRim: '#e8eef8', group: 'ch', maxR: 6 });
      seated(R, 790, 1580, 2.1, { cloth: '#c8282a', clothD: '#86161a', cloth2: '#f0c040', top: '#c8282a', topD: '#86161a', veil: '#d83a2a', skin: '#e8b080', skinD: '#b88050', halo: ['#ffd8a0', '#e06a2a'], haloRim: '#f8a040', bindi: true, group: 'ro', maxR: 6 });
      // lotus at their feet
      for (let k = 0; k < 9; k++) { const a = PI + k / 8 * PI; R.fill(E(CX + Math.cos(a) * 160, 1700 + Math.sin(a) * 50, 34, 90, a + PI / 2), k % 2 ? '#f08aa0' : '#f6b4c0', { group: 'lt' + k, maxR: 4 }); }
    },
    extra(st) { stars(st, 700, 60, 13); },
  },
  // 6: Daksha's court — he sits on his throne; the daughters kneel before him
  court: {
    draw(R) {
      R.fill(rect(0, 0, PW, PH), lin(0, 0, 0, PH, [[0, '#e8d4a8'], [1, '#c8a878']]), { dir: 90, group: 'wall', maxR: 26 });
      // three arches open to the night
      [[CX, 380, 800, 520]].forEach(([x, y, w, h], i) => {
        R.fill(PATH(c => { c.moveTo(x - w / 2, y + h); c.lineTo(x - w / 2, y + w * .4); c.quadraticCurveTo(x - w / 2, y - w * .2, x, y - w * .45); c.quadraticCurveTo(x + w / 2, y - w * .2, x + w / 2, y + w * .4); c.lineTo(x + w / 2, y + h); c.closePath(); }), lin(0, y - 140, 0, y + h, NAVY), { group: 'arch' + i, maxR: 12, dir: 0 });
      });
      moonDisc(R, 930, 640, 56, { group: 'moon' });
      // pillars
      for (const x of [150, 1038]) { R.fill(rect(x - 34, 200, 68, 1100), lin(x - 34, 0, x + 34, 0, [[0, '#f4e4c0'], [1, '#c8a878']]), { group: 'pl' + x, maxR: 8, dir: 90 }); R.fill(rect(x - 50, 180, 100, 40), '#d8b870', { group: 'pc' + x, maxR: 5 }); }
      // carpet
      R.fill(P([[100, 2112], [300, 1180], [888, 1180], [1088, 2112]]), lin(0, 1180, 0, PH, [[0, '#8a2a2a'], [1, '#5a1a1e']]), { group: 'carpet', maxR: 18, dir: 90 });
      R.line(PATH(c => { c.moveTo(130, 2112); c.lineTo(316, 1196); c.lineTo(872, 1196); c.lineTo(1058, 2112); }), '#d8a840', 12, { group: 'cb', maxR: 3 });
      // throne
      R.fill(PATH(c => { c.moveTo(CX - 220, 1240); c.lineTo(CX - 230, 700); c.quadraticCurveTo(CX, 560, CX + 230, 700); c.lineTo(CX + 220, 1240); c.closePath(); }), lin(CX - 230, 0, CX + 230, 0, [[0, '#a8301e'], [.5, '#d84a2a'], [1, '#8a2418']]), { group: 'thr', maxR: 10 });
      R.line(PATH(c => { c.moveTo(CX - 230, 1240); c.lineTo(CX - 240, 700); c.quadraticCurveTo(CX, 548, CX + 240, 700); c.lineTo(CX + 230, 1240); }), '#e8b440', 24, { group: 'thf', maxR: 5 });
      seated(R, CX, 1230, 1.9, { skin: '#d8a070', skinD: '#a86c46', cloth: '#e07a24', clothD: '#a8501a', cloth2: '#c8302a', top: '#e8862a', topD: '#b05a1e', crown: true, beard: true, hair: '#e8e4dc', group: 'dk', maxR: 6 });
      R.fill(RR(CX - 260, 1230, 520, 70, 12), '#c8902a', { group: 'step', maxR: 8 });
      // daughters kneeling, from behind
      const SAREE = [['#c8402a', '#8a2a1e'], ['#e0a030', '#a87018'], ['#3a8a5a', '#225a3a'], ['#c84a8a', '#8a2a5a'], ['#e07a3a', '#a04a1e'], ['#5a6ac8', '#38448a'], ['#d8c050', '#9a8428']];
      let n = 0; [[1500, 6, .95], [1720, 7, 1.08], [1960, 6, 1.2]].forEach(([y, k, s]) => { for (let i = 0; i < k; i++) { const x = CX + (i - (k - 1) / 2) * (1080 / k), c = SAREE[(n * 2) % 7]; backFig(R, x, y, s, c[0], c[1], 'd' + n); n++; } });
    },
  },
  // 7: Daksha curses the moon (moon is live, turns grey)
  curse: {
    draw(R) {
      sky(R, 1300, NAVY);
      glow(R, 880, 380, 360, 'rgba(200,200,255,.2)');
      // palace terrace: balustrade, lake and far palaces
      R.fill(PATH(c => { c.moveTo(0, 1320); for (let x = 0; x <= PW; x += 60) c.lineTo(x, 1260 - (hash(x) > .7 ? 80 : 20) - hash(x + 3) * 30); c.lineTo(PW, 1330); c.closePath(); }), '#1a2040', { group: 'far', maxR: 6, dir: 90 });
      R.fill(rect(0, 1320, PW, 260), lin(0, 1320, 0, 1580, [[0, '#2a3a6a'], [1, '#141c3a']]), { group: 'lake', maxR: 18, dir: 0 });
      R.fill(rect(0, 1560, PW, PH - 1560), lin(0, 1560, 0, PH, [[0, '#d8c8a0'], [1, '#a8906a']]), { group: 'floor', maxR: 20, dir: 0 });
      R.fill(rect(0, 1480, PW, 30), '#e8dcc0', { group: 'rail', maxR: 5, dir: 0 });
      for (let i = 0; i < 16; i++) R.fill(RR(20 + i * 76, 1510, 30, 70, 10), '#d8c8a4', { group: 'bl' + i, maxR: 3 });
      // Daksha, standing in profile, facing right, arm thrust up toward the moon
      const x = 420, y = 2080;
      R.fill(PATH(c => { c.moveTo(x - 90, 1240); c.quadraticCurveTo(x + 10, 1210, x + 100, 1250); c.lineTo(x + 170, y); c.lineTo(x - 170, y); c.closePath(); }), lin(x - 170, 0, x + 170, 0, [[0, '#b0501a'], [.6, '#e8862a'], [1, '#c86420']]), { group: 'robe', maxR: 10, dir: 90 });
      R.fill(P([[x - 80, 1250], [x - 20, 1240], [x + 130, y], [x + 30, y]]), '#c8302a', { group: 'sash', maxR: 6, dir: 75 });
      for (let i = 0; i < 5; i++) R.line(PATH(c => { c.moveTo(x - 60 + i * 50, 1600 + i * 20); c.lineTo(x - 70 + i * 60, y - 20); }), '#e8b440', 6, { group: 'gb' + i, maxR: 2 });
      R.line(PATH(c => { c.moveTo(x + 70, 1270); c.quadraticCurveTo(x + 230, 1060, x + 330, 880); }), '#e8862a', 64, { group: 'arm', maxR: 6 });
      R.fill(E(x + 340, 860, 30, 36, -.6), '#d8a070', { group: 'hand', maxR: 3 });
      R.line(PATH(c => { c.moveTo(x + 350, 840); c.lineTo(x + 400, 760); }), '#d8a070', 14, { group: 'fing', maxR: 2 });
      R.fill(E(x + 10, 1100, 70, 86), '#d8a070', { group: 'head', maxR: 5 });
      R.fill(PATH(c => { c.moveTo(x - 30, 1110); c.quadraticCurveTo(x - 40, 1260, x + 30, 1330); c.quadraticCurveTo(x + 100, 1240, x + 76, 1120); c.closePath(); }), lin(0, 1110, 0, 1330, [[0, '#f4f0e8'], [1, '#c8c0b4']]), { group: 'beard', maxR: 5, dir: 90 });
      R.fill(P([[x - 70, 1050], [x - 60, 950], [x - 20, 990], [x + 10, 900], [x + 40, 990], [x + 76, 950], [x + 76, 1050]]), lin(0, 900, 0, 1050, [[0, '#fbe08a'], [1, '#c8902a']]), { group: 'crown', maxR: 4, dir: 90 });
      R.line(PATH(c => { c.moveTo(x + 40, 1084); c.lineTo(x + 66, 1086); }), '#2a1610', 6, { group: 'eye', maxR: 2 });
      R.line(PATH(c => { c.moveTo(x + 30, 1066); c.lineTo(x + 70, 1056); }), '#f0ece4', 9, { group: 'brow', maxR: 2 });
      // two daughters behind him, watching
      backFig(R, 900, 1900, 1.4, '#c84a8a', '#8a2a5a', 'w1'); backFig(R, 1080, 1960, 1.5, '#3a8a5a', '#225a3a', 'w2');
    },
    extra(st) { stars(st, 1200, 90, 14); },
  },
  // 8: night after night — a village with a temple; the moon (live) wanes
  village: {
    draw(R) {
      sky(R, 1300, NAVY);
      // trees and houses
      R.fill(PATH(c => { c.moveTo(0, 1360); for (let x = 0; x <= PW; x += 40) c.lineTo(x, 1220 - Math.abs(Math.sin(x / 90)) * 120 - hash(x) * 40); c.lineTo(PW, 1400); c.closePath(); }), '#0c1a20', { group: 'trees', maxR: 10 });
      // temple shikhara centre-right
      const tx = 760; R.fill(PATH(c => { c.moveTo(tx - 110, 1400); c.lineTo(tx - 100, 1100); c.quadraticCurveTo(tx - 60, 900, tx, 820); c.quadraticCurveTo(tx + 60, 900, tx + 100, 1100); c.lineTo(tx + 110, 1400); c.closePath(); }), lin(tx - 110, 0, tx + 110, 0, [[0, '#d8ccb0'], [1, '#9a8e7a']]), { group: 'tmp', maxR: 8, dir: 90 });
      for (let i = 0; i < 6; i++) R.line(PATH(c => { c.moveTo(tx - 100 + i * 8, 1100 - i * 40); c.lineTo(tx + 100 - i * 8, 1100 - i * 40); }), '#8a7e6a', 5, { group: 'tl' + i, maxR: 2 });
      R.fill(P([[tx, 760], [tx - 8, 820], [tx + 8, 820]]), '#e8b048', { group: 'kal', maxR: 2 });
      R.fill(P([[tx, 760], [tx + 50, 776], [tx, 790]]), '#e05a2a', { group: 'flag', maxR: 2 });
      seedRng(31); for (let i = 0; i < 9; i++) { const x = 40 + i * 130 + rnd() * 30, w = 100 + rnd() * 40, y = 1330 + rnd() * 60, h = 110;
        R.fill(rect(x, y, w, h + 40), '#e0d4c0', { group: 'hs' + i, maxR: 6, dir: 90 });
        R.fill(P([[x - 14, y + 4], [x + w / 2, y - 50], [x + w + 14, y + 4]]), '#7a3a2a', { group: 'rf' + i, maxR: 5 });
        R.fill(rect(x + w / 2 - 14, y + 50, 28, 40), '#f8c060', { group: 'win' + i, maxR: 2 }); }
      R.fill(rect(0, 1480, PW, PH - 1480), lin(0, 1480, 0, PH, [[0, '#18284a'], [1, '#0a1226']]), { group: 'lake', maxR: 20, dir: 0 });
      for (let i = 0; i < 7; i++) { const x = 80 + i * 170, y = 1900 + (i % 3) * 60; R.fill(E(x, y, 70, 20), '#2a5a3a', { group: 'pad' + i, maxR: 4 }); if (i % 2 == 0) for (let k = 0; k < 5; k++) { const a = -PI / 2 + (k - 2) * .45; R.fill(E(x + Math.cos(a) * 16, y - 22 + Math.sin(a) * 18, 8, 24, a + PI / 2), '#f6b4c0', { group: 'lp' + i + k, maxR: 2 }); } }
    },
    extra(st) { stars(st, 1100, 120, 15); },
  },
  // 9 / 10: Prabhas — Chandra in tapasya on the rocks; a Shivling; the sea
  prabhas: {
    draw(R) {
      sky(R, 1260, NAVY);
      R.fill(rect(0, 1250, PW, 400), lin(0, 1250, 0, 1650, [[0, '#24386a'], [1, '#14204a']]), { group: 'sea', maxR: 20, dir: 0 });
      // rocks, left
      R.fill(PATH(c => { c.moveTo(-10, 1880); c.lineTo(-10, 1440); c.quadraticCurveTo(120, 1400, 260, 1450); c.quadraticCurveTo(420, 1470, 560, 1560); c.quadraticCurveTo(640, 1620, 620, 1720); c.lineTo(600, 1880); c.closePath(); }), lin(0, 1400, 0, 1880, [[0, '#5a4a40'], [1, '#2a2220']]), { group: 'rock', maxR: 14 });
      R.fill(PATH(c => { c.moveTo(300, 1640); c.quadraticCurveTo(420, 1580, 560, 1600); c.lineTo(580, 1700); c.lineTo(300, 1720); c.closePath(); }), '#c8b490', { group: 'sand', maxR: 8 });
      // Chandra, ashen white, seated in profile facing right, eyes closed (drawn 1.45x about the rock)
      for (const c of [R.ctx, R.idc]) { c.save(); c.translate(330, 1640); c.scale(1.45, 1.45); c.translate(-330, -1640); }
      const x = 200, y = 1600, ash = '#dcdee2', ashD = '#a8acb4';
      R.fill(E(x + 10, y - 20, 140, 46), lin(x - 130, 0, x + 150, 0, [[0, ashD], [1, ash]]), { group: 'legs', maxR: 5, dir: 0 });
      R.fill(PATH(c => { c.moveTo(x - 60, y - 40); c.quadraticCurveTo(x - 80, y - 220, x - 30, y - 300); c.lineTo(x + 50, y - 300); c.quadraticCurveTo(x + 70, y - 200, x + 70, y - 40); c.closePath(); }), lin(x - 70, 0, x + 70, 0, [[0, ashD], [.6, ash], [1, '#c8ccd2']]), { group: 'torso', maxR: 5, dir: 90 });
      R.line(PATH(c => { c.moveTo(x + 40, y - 270); c.quadraticCurveTo(x + 100, y - 170, x + 120, y - 60); }), ash, 30, { group: 'arm', maxR: 4 });
      R.fill(E(x + 12, y - 352, 44, 54), ash, { group: 'head', maxR: 4 });
      R.fill(E(x - 6, y - 412, 30, 24), '#b8bcc4', { group: 'bun', maxR: 3 });
      R.line(PATH(c => { c.moveTo(x + 30, y - 352); c.lineTo(x + 46, y - 350); }), '#6a6e78', 4, { group: 'eye', maxR: 1.5 });
      R.fill(P([[x + 52, y - 350], [x + 66, y - 330], [x + 52, y - 326]]), ash, { group: 'nose', maxR: 2 });
      // Shivling on the rock
      const lx = 470, ly = 1600;
      R.fill(E(lx, ly - 10, 120, 30), '#1a1a1e', { group: 'yoni', maxR: 4 });
      R.fill(P([[lx + 100, ly - 20], [lx + 170, ly - 10], [lx + 170, ly + 6], [lx + 100, ly + 10]]), '#1a1a1e', { group: 'spout', maxR: 3 });
      R.fill(PATH(c => { c.moveTo(lx - 60, ly - 20); c.lineTo(lx - 60, ly - 120); c.quadraticCurveTo(lx, ly - 190, lx + 60, ly - 120); c.lineTo(lx + 60, ly - 20); c.closePath(); }), lin(lx - 60, 0, lx + 60, 0, [[0, '#3a3a44'], [.4, '#2a2a30'], [1, '#101014']]), { group: 'ling', maxR: 4 });
      for (let i = 0; i < 3; i++) R.line(PATH(c => { c.moveTo(lx - 46, ly - 120 + i * 14); c.quadraticCurveTo(lx, ly - 126 + i * 14, lx + 46, ly - 120 + i * 14); }), '#e8e4da', 5, { group: 'tl' + i, maxR: 1.5 });
      for (let k = 0; k < 5; k++) { const a = -PI / 2 + (k - 2) * .6; R.fill(E(lx + Math.cos(a) * 12, ly - 160 + Math.sin(a) * 14, 8, 18, a + PI / 2), '#f8f4ea', { group: 'fl' + k, maxR: 2 }); }
      for (const c of [R.ctx, R.idc]) c.restore();
      glow(R, 560, 1420, 200, 'rgba(255,220,150,.25)');
      // the waves, front
      R.fill(rect(0, 1820, PW, PH - 1820), '#14204a', { group: 'sea2', maxR: 20, dir: 0 });
      waves(R, 1800, 4, ['#2c4a8a', '#0c1430']);
    },
    extra(st) { stars(st, 1100, 120, 16); },
  },
  // Shiva, standing in the light, rising from the sea (a layer)
  shivaFull: {
    layer: true,
    draw(R) {
      R.fill(E(800, 1040, 330, 330), rad(800, 1040, 40, 330, [[0, 'rgba(255,240,190,1)'], [.7, 'rgba(250,210,120,1)'], [1, 'rgba(230,170,70,1)']]), { group: 'aura', maxR: 14, dir: { radial: [800, 1040], off: 90 } });
      R.line(PATH(c => c.arc(800, 1040, 336, 0, TAU)), '#fff0c0', 10, { group: 'arim', maxR: 3 });
      shivaStanding(R, 800, 1640, 960);
      for (let i = 0; i < 6; i++) R.fill(E(560 + i * 96, 1660 + (i % 2) * 24, 110, 60), i % 2 ? '#f4e4c0' : '#fff4d8', { group: 'cf' + i, maxR: 8 });
    },
  },
  // 11: the wheel of phases over clouds (moons are live)
  wheel: {
    draw(R) {
      sky(R, PH, [[0, '#060c24'], [.6, '#0e1a48'], [1, '#162458']]);
      R.fill(E(CX, 1080, 520, 520), rad(CX, 1080, 100, 520, [[0, 'rgba(70,90,170,.55)'], [1, 'rgba(30,40,90,0)']]), { group: 'neb', maxR: 26, dir: { radial: [CX, 1080], off: 90 } });
      cloudRow(R, 1800, '#2c3a70', '#a0b0d8', 'c1', { n: 7 });
      cloudRow(R, 1920, '#22305e', '#8090c0', 'c2', { n: 8, off: 50 });
    },
    extra(st) { stars(st, 1800, 200, 17); },
  },
  // 12: Somnath on the shore at night
  somnath: {
    draw(R) {
      sky(R, 1400, NAVY);
      moonDisc(R, 900, 330, 110, { group: 'moon', maxR: 6 });
      glow(R, 900, 330, 380, 'rgba(220,220,255,.3)');
      // temple: plinth, mandapa domes, tall shikhara
      const x = CX - 40;
      R.fill(rect(x - 380, 1240, 760, 160), lin(0, 1240, 0, 1400, [[0, '#e8d8b8'], [1, '#a89878']]), { group: 'plinth', maxR: 8, dir: 0 });
      for (let i = 0; i < 9; i++) R.fill(rect(x - 350 + i * 86, 1110, 30, 140), '#d8c8a8', { group: 'pil' + i, maxR: 3, dir: 90 });
      R.fill(rect(x - 380, 1080, 760, 40), '#e8dcc0', { group: 'ent', maxR: 5, dir: 0 });
      R.fill(PATH(c => { c.moveTo(x - 360, 1090); c.quadraticCurveTo(x - 250, 900, x - 140, 1090); c.closePath(); }), lin(0, 900, 0, 1090, [[0, '#f4e8d0'], [1, '#c8b898']]), { group: 'dome1', maxR: 6 });
      R.fill(PATH(c => { c.moveTo(x + 140, 1090); c.quadraticCurveTo(x + 250, 900, x + 360, 1090); c.closePath(); }), lin(0, 900, 0, 1090, [[0, '#f4e8d0'], [1, '#c8b898']]), { group: 'dome2', maxR: 6 });
      R.fill(PATH(c => { c.moveTo(x - 160, 1100); c.lineTo(x - 150, 700); c.quadraticCurveTo(x - 110, 430, x, 330); c.quadraticCurveTo(x + 110, 430, x + 150, 700); c.lineTo(x + 160, 1100); c.closePath(); }), lin(x - 160, 0, x + 160, 0, [[0, '#f8f0dc'], [.55, '#e0d0b0'], [1, '#a89878']]), { group: 'shik', maxR: 8, dir: 90 });
      for (let i = 0; i < 9; i++) R.line(PATH(c => { const yy = 1060 - i * 72, w = 150 - i * 9 - (i > 6 ? (i - 6) * 20 : 0); c.moveTo(x - w, yy); c.lineTo(x + w, yy); }), '#b8a888', 5, { group: 'sl' + i, maxR: 2 });
      for (const sd of [-1, 1]) R.fill(PATH(c => { c.moveTo(x + sd * 150, 1100); c.lineTo(x + sd * 150, 860); c.quadraticCurveTo(x + sd * 200, 820, x + sd * 230, 860); c.lineTo(x + sd * 240, 1100); c.closePath(); }), '#e0d0b0', { group: 'sub' + sd, maxR: 5, dir: 90 });
      R.fill(E(x, 320, 30, 24), '#e8b048', { group: 'kal', maxR: 3 });
      R.line(PATH(c => { c.moveTo(x, 300); c.lineTo(x, 180); }), '#8a6a4a', 6, { group: 'pole', maxR: 2 });
      R.fill(P([[x, 184], [x + 120, 214], [x + 40, 230], [x + 110, 262], [x, 262]]), '#f07a22', { group: 'flag', maxR: 4 });
      // lamps in the doors
      for (let i = 0; i < 5; i++) R.fill(RR(x - 200 + i * 100, 1290, 40, 70, 18), '#f8c060', { group: 'dr' + i, maxR: 2 });
      glow(R, x, 1300, 420, 'rgba(255,200,120,.25)');
      // shore + sea
      R.fill(rect(0, 1400, PW, 140), lin(0, 1400, 0, 1540, [[0, '#8a7a6a'], [1, '#4a4038']]), { group: 'shore', maxR: 12, dir: 0 });
      sea(R, 1530, '#1c2c5c', '#0a1230');
      waves(R, 1760, 5, ['#2c4a8a', '#0c1430']);
    },
    extra(st) { stars(st, 1000, 100, 18); },
  },
  // 14: a wall calendar in warm afternoon light
  calendar: {
    draw(R) {
      R.fill(rect(0, 0, PW, PH), lin(0, 0, PW, PH, [[0, '#f4c880'], [.6, '#e8a860'], [1, '#c88040']]), { dir: 30, group: 'wall', maxR: 30 });
      // leaf shadows
      seedRng(41); for (let i = 0; i < 22; i++) { const x = 760 + rnd() * 500, y = rnd() * 900, a = rnd() * 3; R.tint(E(x, y, 60, 18, a), 'rgba(140,70,30,.35)'); }
      for (let i = 0; i < 14; i++) { const x = rnd() * 260 - 40, y = 1300 + rnd() * 700, a = rnd() * 3; R.tint(E(x, y, 60, 18, a), 'rgba(140,70,30,.3)'); }
      // nail + string
      R.line(PATH(c => { c.moveTo(CX - 200, 300); c.lineTo(CX, 150); c.lineTo(CX + 200, 300); }), '#6a4a30', 5, { group: 'str', maxR: 2 });
      R.fill(E(CX, 150, 12, 12), '#5a4030', { group: 'nail', maxR: 2 });
      // calendar shadow, page, red header, rings
      R.fill(rect(CX - 360 + 26, 310 + 30, 720, 1180), 'rgba(120,60,20,.45)', { group: 'shd', maxR: 20 });
      R.fill(rect(CX - 360, 310, 720, 1180), lin(0, 310, 0, 1490, [[0, '#fffaf0'], [1, '#f0e6d2']]), { group: 'page', maxR: 22, dir: 0 });
      R.fill(rect(CX - 360, 300, 720, 60), '#b8322a', { group: 'hdr', maxR: 6, dir: 0 });
      for (let i = 0; i < 14; i++) R.line(PATH(c => { c.arc(CX - 320 + i * 49, 300, 14, PI, TAU); }), '#4a4a50', 5, { group: 'rg' + i, maxR: 2 });
      // a brass diya on a shelf bottom right
      R.fill(rect(700, 1880, 560, 40), '#8a5030', { group: 'shelf', maxR: 6, dir: 0 });
      R.fill(PATH(c => { c.moveTo(900, 1880); c.quadraticCurveTo(960, 1830, 1020, 1880); c.closePath(); }), '#c89040', { group: 'diya', maxR: 3 });
      R.fill(PATH(c => { c.moveTo(960, 1840); c.quadraticCurveTo(948, 1810, 960, 1780); c.quadraticCurveTo(972, 1810, 960, 1840); c.closePath(); }), '#fff0a0', { group: 'flame', maxR: 2 });
      glow(R, 960, 1820, 160, 'rgba(255,220,140,.5)');
    },
  },
  // 15: the city at dusk under a full moon
  city: {
    draw(R) {
      sky(R, 1500, [[0, '#2a2a6a'], [.45, '#6a4a8a'], [.8, '#c87a8a'], [1, '#f0a888']]);
      moonDisc(R, 900, 300, 130, { group: 'moon', maxR: 7 });
      glow(R, 900, 300, 400, 'rgba(255,240,220,.35)');
      [[260, 640, 220, 20], [700, 760, 260, 16], [180, 900, 200, 14]].forEach(([x, y, w, h], i) => R.fill(E(x, y, w, h), '#9a6a9a', { dir: 0, group: 'cl' + i, maxR: 8 }));
      seedRng(51);
      for (let i = 0; i < 10; i++) { const x = i * 125 - 20 + rnd() * 30, w = 70 + rnd() * 50, h = 260 + rnd() * 420, y = 1500 - h; R.fill(rect(x, y, w, h + 40), '#3a3060', { group: 'tw' + i, maxR: 6, dir: 90 }); windows(R, x, y, w, h, '#f8d080', 'tww' + i, i + 51); }
      // small temple spires among the houses
      for (const tx of [340, 860]) R.fill(PATH(c => { c.moveTo(tx - 60, 1560); c.lineTo(tx - 50, 1420); c.quadraticCurveTo(tx - 20, 1330, tx, 1300); c.quadraticCurveTo(tx + 20, 1330, tx + 50, 1420); c.lineTo(tx + 60, 1560); c.closePath(); }), '#e8d8c0', { group: 'sp' + tx, maxR: 4, dir: 90 });
      for (let i = 0; i < 12; i++) { const x = i * 100 - 10 + rnd() * 30, w = 90 + rnd() * 40, y = 1520 + rnd() * 80; R.fill(rect(x, y, w, PH - y), ['#4a3a5a', '#3a3050', '#56405e'][i % 3], { group: 'hs' + i, maxR: 8, dir: 90 }); windows(R, x, y, w, 300, '#f8c060', 'hsw' + i, i + 70); }
      // palms (silhouettes) at the edges
      for (const [px, py] of [[90, 1700], [1100, 1660]]) { R.line(PATH(c => { c.moveTo(px, PH); c.quadraticCurveTo(px + 20, py + 200, px, py); }), '#1a1424', 18, { group: 'pt' + px, maxR: 3 }); for (let k = 0; k < 7; k++) { const a = -PI + k / 6 * PI; R.line(PATH(c => { c.moveTo(px, py); c.quadraticCurveTo(px + Math.cos(a) * 80, py + Math.sin(a) * 60 - 30, px + Math.cos(a) * 150, py + Math.sin(a) * 60 + 40); }), '#1a1424', 12, { group: 'pf' + px + k, maxR: 3 }); } }
    },
    extra(st) { stars(st, 600, 40, 19); },
  },
  // 16: a neighbourhood Shiv temple in the morning; people climbing the steps
  temple: {
    draw(R) {
      sky(R, 1520, [[0, '#7ab0e0'], [.55, '#b8d4e8'], [1, '#f8e0b0']]);
      for (const c of [R.ctx, R.idc]) { c.save(); c.translate(0, 240); }
      // trees
      for (const [x, y, r] of [[80, 900, 230], [1120, 820, 260], [1000, 1150, 180]]) R.fill(E(x, y, r, r * .9), '#4a7a3a', { group: 't' + x, maxR: 12 });
      // temple: white walls, orange shikhara, flag
      const x = 700;
      R.fill(PATH(c => { c.moveTo(x - 120, 900); c.lineTo(x - 110, 640); c.quadraticCurveTo(x - 70, 480, x, 420); c.quadraticCurveTo(x + 70, 480, x + 110, 640); c.lineTo(x + 120, 900); c.closePath(); }), lin(x - 120, 0, x + 120, 0, [[0, '#f8f4ec'], [.5, '#f0a050'], [1, '#d87a30']]), { group: 'shik', maxR: 6, dir: 90 });
      for (let i = 0; i < 6; i++) R.line(PATH(c => { const yy = 860 - i * 70, w = 112 - i * 8; c.moveTo(x - w, yy); c.lineTo(x + w, yy); }), '#e07a2a', 6, { group: 'sl' + i, maxR: 2 });
      R.line(PATH(c => { c.moveTo(x, 420); c.lineTo(x, 300); }), '#8a6a4a', 6, { group: 'pole', maxR: 2 });
      R.fill(P([[x, 300], [x + 110, 330], [x, 360]]), '#f05a1a', { group: 'flag', maxR: 3 });
      R.fill(P([[x - 30, 300], [x, 250], [x + 30, 300]]), '#c8a040', { group: 'tri', maxR: 2 });
      R.fill(rect(x - 330, 880, 660, 420), lin(0, 880, 0, 1300, [[0, '#fbf6ec'], [1, '#e0d4c0']]), { group: 'hall', maxR: 12, dir: 0 });
      R.fill(rect(x - 340, 870, 680, 30), '#e8882a', { group: 'eave', maxR: 4, dir: 0 });
      R.fill(PATH(c => { c.moveTo(x - 90, 1300); c.lineTo(x - 90, 1060); c.quadraticCurveTo(x, 980, x + 90, 1060); c.lineTo(x + 90, 1300); c.closePath(); }), '#3a2418', { group: 'door', maxR: 4 });
      R.fill(E(x, 1220, 30, 50), '#141014', { group: 'ling', maxR: 2 });
      for (const sd of [-1, 1]) R.fill(rect(x + sd * 220 - 20, 950, 40, 350), '#f4ecdc', { group: 'pil' + sd, maxR: 3, dir: 90 });
      // Nandi on a plinth (left)
      R.fill(rect(150, 1240, 260, 120), '#e8dcc8', { group: 'np', maxR: 6 });
      R.fill(PATH(c => { c.moveTo(180, 1240); c.quadraticCurveTo(200, 1140, 300, 1140); c.quadraticCurveTo(360, 1110, 390, 1160); c.lineTo(390, 1240); c.closePath(); }), '#2a2a30', { group: 'nandi', maxR: 4 });
      for (const c of [R.ctx, R.idc]) c.restore();
      // steps (moved down with the temple)
      for (const c of [R.ctx, R.idc]) { c.save(); c.translate(0, 240); }
      for (let i = 0; i < 7; i++) { const y = 1300 + i * 70; R.fill(rect(-10, y, PW + 20, 70), lin(0, y, 0, y + 70, [[0, '#f6ecd8'], [1, '#c8b89c']]), { group: 'st' + i, maxR: 10, dir: 0 }); }
      R.fill(rect(-10, 1790, PW + 20, PH - 1790), lin(0, 1790, 0, PH, [[0, '#d8c8a8'], [1, '#a89070']]), { group: 'yard', maxR: 18, dir: 0 });
      for (const [px, py] of [[60, 1780], [1110, 1760]]) { R.fill(P([[px - 50, py], [px + 50, py], [px + 40, py + 90], [px - 40, py + 90]]), '#c0603a', { group: 'pot' + px, maxR: 4 }); R.fill(E(px, py - 50, 80, 60), '#5a8a3a', { group: 'pl' + px, maxR: 6 }); }
      for (const c of [R.ctx, R.idc]) c.restore();
    },
  },
  // the family walking up the steps (a layer, so they climb)
  family: {
    layer: true,
    draw(R) {
      walker(R, 330, 1980, 620, { shirt: '#f2f2f4', shirtD: '#c8c8d0', legs: '#4a4e5a', bag: '#6a4a30', group: 'm' });
      walker(R, 560, 1940, 560, { sari: '#f0e0c0', sariD: '#c8b088', pallu: '#d0482a', group: 'w' });
      walker(R, 760, 1900, 360, { shirt: '#e8eef8', shirtD: '#b8c4d8', legs: '#2a3a6a', bag: '#2a4a8a', group: 'c' });
    },
  },
  // 17: abhishek — water poured over the Shivling (stream live; the lota is a layer)
  abhishek: {
    draw(R) {
      R.fill(rect(0, 0, PW, PH), lin(0, 0, 0, PH, [[0, '#5a2018'], [.6, '#3a1410'], [1, '#1e0c0a']]), { dir: 90, group: 'wall', maxR: 26 });
      // glowing jali window
      R.fill(PATH(c => { c.moveTo(60, 1500); c.lineTo(60, 1000); c.quadraticCurveTo(200, 860, 340, 1000); c.lineTo(340, 1500); c.closePath(); }), rad(200, 1200, 40, 360, [[0, '#fff0c0'], [1, '#e8a040']]), { group: 'win', maxR: 10, dir: 90 });
      for (let i = 0; i < 6; i++) R.line(PATH(c => { c.moveTo(60 + i * 56, 1000); c.lineTo(60 + i * 56, 1500); }), '#7a3a18', 8, { group: 'jl' + i, maxR: 2 });
      for (let i = 0; i < 6; i++) R.line(PATH(c => { c.moveTo(60, 1060 + i * 80); c.lineTo(340, 1060 + i * 80); }), '#7a3a18', 8, { group: 'jh' + i, maxR: 2 });
      glow(R, 200, 1250, 480, 'rgba(255,200,120,.35)');
      // the Shivling, close and big, on its base; bilva leaves and a white flower on top
      for (const c of [R.ctx, R.idc]) { c.save(); c.translate(CX, 1900); c.scale(.85, .85); c.translate(-CX, -1900); }
      const x = CX, y = 1720;
      R.fill(E(x, y + 40, 470, 120), lin(0, y - 80, 0, y + 160, [[0, '#2a2a30'], [1, '#0c0c10']]), { group: 'yoni', maxR: 10 });
      R.fill(E(x, y - 10, 440, 90), '#1e1e24', { group: 'yt', maxR: 8 });
      R.line(PATH(c => c.ellipse(x, y - 10, 440, 90, 0, 0, TAU)), '#4a4a54', 8, { group: 'yr', maxR: 3 });
      R.fill(PATH(c => { c.moveTo(x - 240, y - 20); c.lineTo(x - 250, y - 560); c.quadraticCurveTo(x, y - 840, x + 250, y - 560); c.lineTo(x + 240, y - 20); c.closePath(); }), lin(x - 250, 0, x + 250, 0, [[0, '#2e2e36'], [.3, '#4a4a56'], [.55, '#202026'], [1, '#0a0a0e']]), { group: 'ling', maxR: 10, dir: 90 });
      for (let i = 0; i < 3; i++) R.line(PATH(c => { c.moveTo(x - 170, y - 460 + i * 44); c.quadraticCurveTo(x, y - 480 + i * 44, x + 170, y - 460 + i * 44); }), '#e8c060', 16, { group: 'tl' + i, maxR: 3 });
      R.fill(E(x, y - 416, 16, 16), '#c8202a', { group: 'tk', maxR: 2 });
      for (let k = 0; k < 3; k++) { const a = -PI / 2 + (k - 1) * .9; R.fill(E(x + Math.cos(a) * 70, y - 760 + Math.sin(a) * 50, 34, 80, a + PI / 2), '#3a7a3a', { group: 'bv' + k, maxR: 3 }); }
      for (let k = 0; k < 5; k++) { const a = k / 5 * TAU; R.fill(E(x + Math.cos(a) * 30, y - 770 + Math.sin(a) * 30, 18, 34, a + PI / 2), '#fbf8f0', { group: 'fw' + k, maxR: 2 }); }
      R.fill(E(x, y - 770, 14, 14), '#f0c030', { group: 'fc', maxR: 2 });
      for (const c of [R.ctx, R.idc]) c.restore();
      // marigolds on the base, a diya
      for (let i = 0; i < 10; i++) R.fill(E(x - 340 + i * 75, 1790 + (i % 2) * 18, 20, 20), i % 2 ? '#f08a1a' : '#f8c02a', { group: 'mg' + i, maxR: 2 });
      R.fill(PATH(c => { c.moveTo(110, 1960); c.quadraticCurveTo(170, 1900, 230, 1960); c.closePath(); }), '#c89040', { group: 'diya', maxR: 3 });
      R.fill(PATH(c => { c.moveTo(170, 1920); c.quadraticCurveTo(158, 1890, 170, 1860); c.quadraticCurveTo(182, 1890, 170, 1920); c.closePath(); }), '#fff0a0', { group: 'flame', maxR: 2 });
      glow(R, 170, 1900, 160, 'rgba(255,220,140,.5)');
    },
  },
  // the brass lota and the hand that tips it (a layer)
  lotaHand: {
    layer: true,
    draw(R) {
      for (const c of [R.ctx, R.idc]) { c.save(); c.translate(-40, 250); }
      const x = 840, y = 700, r = 120;
      R.line(PATH(c => { c.moveTo(PW + 80, 520); c.quadraticCurveTo(1060, 560, 960, 640); }), '#c88a5a', 90, { group: 'arm', maxR: 6 });
      R.fill(PATH(c => { c.moveTo(x - r * .45, y + r); c.bezierCurveTo(x - r * 1.25, y + r * .9, x - r * 1.15, y - r * .1, x - r * .38, y - r * .15); c.lineTo(x - r * .34, y - r * .4); c.lineTo(x - r * .7, y - r * .62); c.lineTo(x + r * .7, y - r * .62); c.lineTo(x + r * .34, y - r * .4); c.lineTo(x + r * .38, y - r * .15); c.bezierCurveTo(x + r * 1.15, y - r * .1, x + r * 1.25, y + r * .9, x + r * .45, y + r); c.closePath(); }),
        rad(x - r * .35, y + r * .2, r * .05, r * 1.4, [[0, '#fff0b0'], [.3, '#e8b44a'], [.7, '#a87020'], [1, '#5a3a10']]), { group: 'lota', maxR: 5, dir: { radial: [x, y], off: 90 }, hgt: 1.3 });
      R.fill(E(x, y - r * .62, r * .7, r * .1), '#7a5018', { group: 'lrim', maxR: 2, dir: 0 });
      R.fill(E(980, 640, 70, 56, -.4), '#d8986a', { group: 'hand', maxR: 4 });
      for (let i = 0; i < 4; i++) R.line(PATH(c => { c.moveTo(940 - i * 6, 600 + i * 22); c.quadraticCurveTo(900, 640 + i * 20, 930 - i * 4, 690 + i * 14); }), '#c88a5a', 22, { group: 'fg' + i, maxR: 3 });
      for (const c of [R.ctx, R.idc]) c.restore();
    },
  },
  // 18: rooftop at night — a young man on the parapet looking up at the moon (live)
  rooftop: {
    draw(R) {
      sky(R, 1300, [[0, '#0a1436'], [.6, '#1a2c66'], [1, '#2a3c7a']]);
      [[300, 500, 220, 18], [800, 300, 200, 14], [200, 760, 260, 16]].forEach(([x, y, w, h], i) => R.fill(E(x, y, w, h), '#2c3a74', { dir: 0, group: 'cl' + i, maxR: 8 }));
      seedRng(61); for (let i = 0; i < 16; i++) { const x = i * 80 - 20 + rnd() * 20, w = 60 + rnd() * 40, h = 80 + rnd() * 160, y = 1340 - h; R.fill(rect(x, y, w, h + 60), '#1a2240', { group: 'cb' + i, maxR: 5, dir: 90 }); windows(R, x, y, w, h, '#f8c860', 'cbw' + i, i + 61); }
      R.fill(PATH(c => { c.moveTo(100, 1340); c.lineTo(110, 1200); c.quadraticCurveTo(130, 1150, 140, 1120); c.quadraticCurveTo(150, 1150, 170, 1200); c.lineTo(180, 1340); c.closePath(); }), '#c8b8a0', { group: 'sp', maxR: 3 });
      // water tank, left
      R.fill(rect(30, 900, 220, 300), lin(30, 0, 250, 0, [[0, '#3a4258'], [1, '#22283a']]), { group: 'tank', maxR: 8 });
      R.fill(rect(10, 1200, 280, 300), '#3a3a48', { group: 'room', maxR: 10 });
      R.fill(rect(70, 1260, 80, 140), '#f8c060', { group: 'rwin', maxR: 3 });
      // parapet + floor
      R.fill(rect(0, 1500, PW, 120), lin(0, 1500, 0, 1620, [[0, '#8a8aa0'], [1, '#5a5a6e']]), { group: 'par', maxR: 10, dir: 0 });
      R.fill(rect(0, 1620, PW, PH - 1620), lin(0, 1620, 0, PH, [[0, '#4a4a5a'], [1, '#2a2a36']]), { group: 'floor', maxR: 20, dir: 0 });
      for (const [px, py, s] of [[140, 1820, 1.1], [1060, 1900, 1.3], [880, 1640, .8]]) { R.fill(P([[px - 50 * s, py], [px + 50 * s, py], [px + 40 * s, py + 100 * s], [px - 40 * s, py + 100 * s]]), '#8a4a30', { group: 'pot' + px, maxR: 4 }); for (let k = 0; k < 6; k++) { const a = -PI / 2 + (k - 2.5) * .45; R.line(PATH(c => { c.moveTo(px, py); c.quadraticCurveTo(px + Math.cos(a) * 60 * s, py + Math.sin(a) * 120 * s, px + Math.cos(a) * 110 * s, py + Math.sin(a) * 140 * s + 40 * s); }), '#2a4a2e', 14 * s, { group: 'lf' + px + k, maxR: 3 }); } }
      // the young man, sitting on the parapet, seen from behind, head tilted up to the right
      const x = 560, y = 1510;
      R.fill(PATH(c => { c.moveTo(x - 140, y + 10); c.quadraticCurveTo(x - 170, y - 160, x - 110, y - 260); c.quadraticCurveTo(x - 20, y - 310, x + 90, y - 270); c.quadraticCurveTo(x + 160, y - 200, x + 150, y + 10); c.closePath(); }), lin(x - 160, 0, x + 160, 0, [[0, '#6a6e80'], [.5, '#8a8ea0'], [1, '#4a4e60']]), { group: 'hoodie', maxR: 6, dir: 90 });
      R.fill(PATH(c => { c.moveTo(x - 70, y - 270); c.quadraticCurveTo(x - 10, y - 300, x + 60, y - 272); c.quadraticCurveTo(x + 40, y - 230, x - 50, y - 236); c.closePath(); }), '#5a5e70', { group: 'hood', maxR: 4 });
      R.fill(E(x + 10, y - 352, 66, 76, .35), '#1a1412', { group: 'head', maxR: 4 });
      for (let k = 0; k < 9; k++) R.fill(E(x - 40 + (k % 5) * 24, y - 410 + Math.floor(k / 5) * 26, 16, 14), '#241a16', { group: 'curl' + k, maxR: 2 });
      R.fill(PATH(c => { c.moveTo(x + 60, y - 380); c.quadraticCurveTo(x + 90, y - 360, x + 74, y - 316); c.lineTo(x + 56, y - 330); c.closePath(); }), '#9a6a4a', { group: 'cheek', maxR: 2 });
    },
    extra(st) { stars(st, 1000, 70, 20); },
  },
  // 19: a woman on a window seat at night, a cup in her hands; crescent outside (live)
  window: {
    draw(R) {
      R.fill(rect(0, 0, PW, PH), lin(0, 0, 0, PH, [[0, '#1a2440'], [1, '#2a2a3a']]), { dir: 90, group: 'wall', maxR: 26 });
      // window: night city
      R.fill(rect(200, 260, 900, 980), lin(0, 260, 0, 1240, [[0, '#0a1436'], [.7, '#1a2a5e'], [1, '#2a3a6a']]), { group: 'night', maxR: 18, dir: 0 });
      seedRng(71); for (let i = 0; i < 12; i++) { const x = 200 + i * 76, w = 60 + rnd() * 30, h = 100 + rnd() * 200, y = 1240 - h; R.fill(rect(x, y, w, h), '#121a34', { group: 'b' + i, maxR: 4, dir: 90 }); windows(R, x, y, w, h, '#f8c860', 'bw' + i, i + 71); }
      R.fill(rect(180, 240, 940, 30), '#3a2a20', { group: 'fr1', maxR: 4 }); R.fill(rect(180, 1230, 940, 30), '#3a2a20', { group: 'fr2', maxR: 4 });
      R.fill(rect(180, 240, 30, 1020), '#3a2a20', { group: 'fr3', maxR: 4 }); R.fill(rect(640, 240, 24, 1020), '#3a2a20', { group: 'fr4', maxR: 4 }); R.fill(rect(1090, 240, 30, 1020), '#3a2a20', { group: 'fr5', maxR: 4 });
      // curtain, left
      R.fill(PATH(c => { c.moveTo(60, 200); c.lineTo(250, 200); c.quadraticCurveTo(200, 800, 240, 1500); c.lineTo(40, 1500); c.closePath(); }), lin(40, 0, 250, 0, [[0, '#c8b8a0'], [1, '#e8dcc8']]), { group: 'cur', maxR: 8, dir: 90 });
      // window seat + cushions
      R.fill(rect(0, 1260, PW, 300), lin(0, 1260, 0, 1560, [[0, '#5a6a8a'], [1, '#3a4a6a']]), { group: 'seat', maxR: 12, dir: 0 });
      R.fill(rect(0, 1560, PW, PH - 1560), lin(0, 1560, 0, PH, [[0, '#4a3020'], [1, '#2a1a12']]), { group: 'floor', maxR: 18, dir: 0 });
      R.fill(RR(900, 1060, 220, 230, 40), '#c86a4a', { group: 'cush', maxR: 6 });
      // the woman, sitting with knees up, facing right toward the window, cup at her chin
      const x = 560, y = 1300, skin = '#d8a070';
      R.fill(PATH(c => { c.moveTo(x - 200, y); c.quadraticCurveTo(x - 220, y - 300, x - 130, y - 440); c.quadraticCurveTo(x - 40, y - 470, x + 10, y - 400); c.quadraticCurveTo(x + 60, y - 300, x + 40, y); c.closePath(); }), lin(x - 220, 0, x + 60, 0, [[0, '#d8d0c0'], [1, '#f4ecdc']]), { group: 'kurta', maxR: 6, dir: 90 });
      R.fill(PATH(c => { c.moveTo(x - 60, y); c.quadraticCurveTo(x + 80, y - 280, x + 200, y - 260); c.quadraticCurveTo(x + 230, y - 140, x + 220, y); c.closePath(); }), lin(0, y - 280, 0, y, [[0, '#f4ecdc'], [1, '#c8c0b0']]), { group: 'knees', maxR: 6, dir: 30 });
      for (let i = 0; i < 12; i++) R.fill(E(x - 160 + (i % 4) * 80, y - 360 + Math.floor(i / 4) * 110, 7, 7), '#5a7ab0', { group: 'dot' + i, maxR: 2 });
      R.line(PATH(c => { c.moveTo(x - 20, y - 400); c.quadraticCurveTo(x + 90, y - 360, x + 110, y - 420); }), '#f4ecdc', 50, { group: 'arm', maxR: 5 });
      R.fill(RR(x + 100, y - 490, 70, 86, 12), '#e8e4dc', { group: 'cup', maxR: 3, dir: 90 });
      R.fill(E(x + 120, y - 430, 28, 22), skin, { group: 'hand', maxR: 3 });
      // head in profile facing right, chin lifted toward the moon
      const hx = x - 40, hy = y - 580;
      R.fill(PATH(c => { c.moveTo(hx - 60, hy - 40); c.quadraticCurveTo(hx + 20, hy - 110, hx + 90, hy - 50); c.lineTo(hx + 112, hy + 10); c.lineTo(hx + 96, hy + 26); c.lineTo(hx + 104, hy + 56); c.quadraticCurveTo(hx + 70, hy + 110, hx + 20, hy + 116); c.lineTo(hx - 50, hy + 100); c.closePath(); }), lin(hx - 60, 0, hx + 110, 0, [[0, '#a8704a'], [1, '#e8b080']]), { group: 'face', maxR: 4 });
      R.line(PATH(c => { c.moveTo(hx + 50, hy - 6); c.quadraticCurveTo(hx + 62, hy - 2, hx + 74, hy - 8); }), '#3a2018', 5, { group: 'eye', maxR: 2 });
      R.fill(PATH(c => { c.moveTo(hx + 60, hy - 80); c.quadraticCurveTo(hx - 40, hy - 130, hx - 110, hy - 40); c.quadraticCurveTo(hx - 150, hy + 100, hx - 100, hy + 240); c.quadraticCurveTo(hx - 140, hy + 330, hx - 120, hy + 420); c.lineTo(hx - 70, hy + 400); c.quadraticCurveTo(hx - 70, hy + 200, hx - 40, hy + 80); c.quadraticCurveTo(hx - 10, hy - 30, hx + 60, hy - 80); c.closePath(); }), '#1a1210', { group: 'hair', maxR: 5 });
      // fairy lights along the frame
      for (let i = 0; i < 26; i++) { const f = i / 25, lx = 200 + f * 900, ly = 228 + Math.sin(f * PI * 4) * 16; R.fill(E(lx, ly, 8, 8), '#ffd880', { group: 'fl' + i, maxR: 2 }); }
    },
    extra(st) { stars(st, 700, 40, 21, 220, 1080, 280); },
  },
};

// build a plate into strokes (+ underpainting canvas)
export function buildPlate(name, seed = 3) {
  const pl = PLATES[name];
  const R = new Ref(PW, PH, 1);
  pl.draw(R);
  const st = paintRef(R, { R: [40, 20, 10, 5, 2.5], T: 13, seed,
    app: (x, y, lv) => ((x / PW) * .45 + (y / PH) * .25) + lv * .035,
    rev: (x, y) => Math.hypot(x - CX, (y - CY)) / 1400 });
  if (pl.extra) pl.extra(st, R);
  return { strokes: st, ref: R, layer: !!pl.layer };
}
