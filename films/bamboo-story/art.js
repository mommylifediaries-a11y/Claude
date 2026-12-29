// All drawings for the bamboo story (Canvas2D paper cut-outs). Item: {c, w, h, ax, ay} in world units, anchor from top-left (0..1)
import { cv, finishCut, sh, blob, smoothOpen, rr, INK, paperFill, GRAIN } from './paper.js';
import { mulberry, TAU, lerp } from '/core/lib.js';
export const S = 300;                     // pixels per unit
export function item(w, h, ax, ay, fn, border = 12, k = 1) {   // w,h in units; fn draws in px at S*k
  const s = S * k, c = cv(w * s, h * s), x = c.getContext('2d'); fn(x, w * s, h * s, s); return { c: finishCut(c, border * k), w, h, ax, ay };
}
const L = (x, pts, lw, col) => { x.beginPath(); smoothOpen(x, pts); x.lineWidth = lw; x.lineCap = x.lineJoin = 'round'; x.strokeStyle = col; x.stroke(); };
const tube = (x, pts, w, col) => { L(x, pts, w + 12, INK); L(x, pts, w, col); };

// ---- people: body (feet at anchor), head, arm
export function body(o) {
  return item(1.2, 1.5, .5, .975, (x, W, H) => {
    const cx = W / 2;
    // legs + shoes
    for (const s of [-1, 1]) { tube(x, [[cx + s * 32, H * .7], [cx + s * 34, H * .92]], 28, o.skin); blob(x, cx + s * 42, H * .945, 34, 15, .02, 2); sh(x, o.shoe || '#8a4b2a', 6); }
    if (o.saree) {
      x.beginPath(); x.moveTo(cx - 52, H * .2); x.quadraticCurveTo(cx - 100, H * .6, cx - 108, H * .87); x.quadraticCurveTo(cx, H * .92, cx + 108, H * .87); x.quadraticCurveTo(cx + 98, H * .55, cx + 52, H * .2); x.closePath(); sh(x, o.top, 7);
      x.save(); x.clip(); x.fillStyle = o.bot; x.beginPath(); x.moveTo(cx + 60, H * .15); x.lineTo(cx - 120, H * .62); x.lineTo(cx - 120, H * .78); x.lineTo(cx + 90, H * .3); x.fill(); x.fillStyle = o.trim; x.fillRect(0, H * .82, W, 14); x.restore();
    } else {
      // dhoti
      x.beginPath(); x.moveTo(cx - 66, H * .52); x.quadraticCurveTo(cx - 92, H * .7, cx - 72, H * .83); x.quadraticCurveTo(cx - 34, H * .87, cx - 4, H * .74); x.quadraticCurveTo(cx + 34, H * .87, cx + 72, H * .83); x.quadraticCurveTo(cx + 92, H * .7, cx + 66, H * .52); x.closePath(); sh(x, o.bot, 7);
      L(x, [[cx - 30, H * .62], [cx - 44, H * .72], [cx - 40, H * .8]], 4, 'rgba(58,42,36,.45)'); L(x, [[cx + 30, H * .62], [cx + 44, H * .72], [cx + 40, H * .8]], 4, 'rgba(58,42,36,.45)');
      // kurta
      x.beginPath(); x.moveTo(cx - 54, H * .19); x.quadraticCurveTo(cx - 84, H * .42, cx - 88, H * .6); x.quadraticCurveTo(cx, H * .65, cx + 88, H * .6); x.quadraticCurveTo(cx + 84, H * .42, cx + 54, H * .19); x.closePath(); sh(x, o.top, 7);
      x.save(); x.clip(); x.fillStyle = 'rgba(90,50,30,.13)'; x.beginPath(); x.ellipse(cx - 100, H * .45, 60, 150, 0, 0, TAU); x.fill(); x.fillStyle = o.trim; x.fillRect(0, H * .575, W, 9); x.restore();
      L(x, [[cx, H * .22], [cx, H * .36]], 4, INK); for (const y of [.27, .32]) { x.beginPath(); x.arc(cx + 9, H * y, 4, 0, TAU); x.fillStyle = INK; x.fill(); }
      if (o.scarf) { L(x, [[cx - 46, H * .2], [cx - 30, H * .34], [cx - 34, H * .47]], 26, INK); L(x, [[cx - 46, H * .2], [cx - 30, H * .34], [cx - 34, H * .47]], 16, o.scarf); }
    }
    tube(x, [[cx, H * .12], [cx, H * .2]], 26, o.skin);
  });
}
export function head(o, f) {      // f: calm | blink | sad | happy | laugh | talk | wow
  return item(1.0, 1.0, .5, .84, (x, W, H) => {
    const cx = W / 2, cy = H * .56, R = 78;
    if (o.saree) { x.beginPath(); x.ellipse(cx, cy - 4, 104, 108, 0, 0, TAU); sh(x, o.bot, 7); }
    for (const s of [-1, 1]) { blob(x, cx + s * 80, cy + 6, 16, 20, .02, 3); sh(x, o.skin, 6); }
    blob(x, cx, cy, R, 76, .012, 4); sh(x, o.skin, 7);
    x.fillStyle = 'rgba(230,95,70,.35)'; for (const s of [-1, 1]) { x.beginPath(); x.ellipse(cx + s * 48, cy + 24, 15, 10, 0, 0, TAU); x.fill(); }
    if (o.saree) { x.beginPath(); x.ellipse(cx, cy - 40, 74, 38, 0, Math.PI, TAU); sh(x, '#33241f', 0); x.beginPath(); x.moveTo(cx - 74, cy - 34); x.quadraticCurveTo(cx - 40, cy - 40, cx, cy - 66); x.quadraticCurveTo(cx + 40, cy - 40, cx + 74, cy - 34); x.quadraticCurveTo(cx, cy - 110, cx - 74, cy - 34); x.fillStyle = '#33241f'; x.fill(); x.beginPath(); x.arc(cx, cy - 30, 7, 0, TAU); x.fillStyle = '#c8202c'; x.fill(); }
    else {   // turban
      x.beginPath(); x.moveTo(cx - 92, cy - 26); x.bezierCurveTo(cx - 118, cy - 128, cx + 100, cy - 146, cx + 92, cy - 26); x.quadraticCurveTo(cx, cy - 62, cx - 92, cy - 26); x.closePath(); sh(x, o.turb, 7);
      x.save(); x.clip(); for (let i = 0; i < 4; i++) L(x, [[cx - 104, cy - 34 - i * 22], [cx - 10, cy - 78 - i * 20], [cx + 104, cy - 58 - i * 24]], 5, o.turb2); x.restore();
      blob(x, cx + 6, cy - 82, 17, 14, .02, 5); sh(x, o.turb2, 6);
    }
    const ex = 29, ey = cy - 4, lk = o.look ?? 5;
    const eye = (r) => { for (const s of [-1, 1]) { x.beginPath(); x.ellipse(cx + s * ex + 3, ey, r, r * 1.15, 0, 0, TAU); sh(x, '#fff', 4); x.beginPath(); x.arc(cx + s * ex + 3 + lk, ey + (f === 'sad' ? 5 : f === 'wow' ? -5 : 3), r * .55, 0, TAU); x.fillStyle = INK; x.fill(); x.beginPath(); x.arc(cx + s * ex + lk, ey - 2, r * .2, 0, TAU); x.fillStyle = '#fff'; x.fill(); } };
    const arc = up => { for (const s of [-1, 1]) L(x, [[cx + s * ex - 13, ey + (up ? 5 : -2)], [cx + s * ex, ey + (up ? -9 : 8)], [cx + s * ex + 13, ey + (up ? 5 : -2)]], 7, INK); };
    if (f === 'blink') arc(false); else if (f === 'happy' || f === 'laugh') arc(true); else eye(f === 'wow' ? 18 : 14);
    if (f === 'sad') for (const s of [-1, 1]) L(x, [[cx + s * 14, ey - 27], [cx + s * 30, ey - 24], [cx + s * 46, ey - 16]], 6, INK);
    else if (!o.saree || f === 'wow') for (const s of [-1, 1]) L(x, [[cx + s * 14, ey - 22], [cx + s * 30, ey - 28], [cx + s * 44, ey - 22]], 6, o.hair || INK);
    L(x, [[cx + 2, cy + 8], [cx + 10, cy + 18], [cx, cy + 20]], 5, INK);
    const my = cy + 42;
    const open = (w, h) => { x.beginPath(); x.moveTo(cx - w, my - 4); x.quadraticCurveTo(cx, my + 2, cx + w, my - 4); x.quadraticCurveTo(cx + w * .8, my + h, cx, my + h); x.quadraticCurveTo(cx - w * .8, my + h, cx - w, my - 4); x.closePath(); sh(x, '#8d2b2b', 5); x.save(); x.clip(); x.fillStyle = '#f08a80'; x.beginPath(); x.ellipse(cx, my + h, w * .6, h * .45, 0, 0, TAU); x.fill(); x.restore(); };
    if (f === 'laugh') open(30, 28); else if (f === 'talk') open(17, 17); else if (f === 'happy') open(26, 20); else if (f === 'wow') { x.beginPath(); x.ellipse(cx, my + 4, 11, 14, 0, 0, TAU); sh(x, '#8d2b2b', 5); }
    else L(x, f === 'sad' ? [[cx - 16, my + 8], [cx, my], [cx + 16, my + 8]] : [[cx - 18, my], [cx, my + 8], [cx + 18, my]], 6, INK);
    if (o.mous) { for (const s of [-1, 1]) { x.beginPath(); x.moveTo(cx, my - 14); x.quadraticCurveTo(cx + s * 26, my - 22, cx + s * 46, my - 16); x.quadraticCurveTo(cx + s * 30, my + 2, cx, my - 5); x.closePath(); x.fillStyle = o.mous; x.fill(); } }
  }, 12, 1.25);
}
export const arm = (o, hand = true) => item(.95, .4, .16, .5, (x, W, H) => { const y = H / 2; tube(x, [[W * .16, y], [W * .5, y + 4], [W * .78, y]], 24, o.skin); L(x, [[W * .16, y], [W * .42, y + 3]], 50, INK); L(x, [[W * .16, y], [W * .42, y + 3]], 38, o.saree ? o.top : o.top); x.beginPath(); x.arc(W * .82, y, 19, 0, TAU); sh(x, o.skin, 6); });
export const can = () => item(1.0, .72, .3, .22, (x, W, H) => {       // held by the top handle
  x.beginPath(); x.moveTo(W * .5, H * .72); x.lineTo(W * .82, H * .36); x.lineTo(W * .87, H * .42); x.lineTo(W * .5, H * .9); x.closePath(); sh(x, '#3f9db0', 7);
  x.save(); x.translate(W * .855, H * .37); x.rotate(.75); rr(x, -12, -28, 20, 56, 7); sh(x, '#f2b632', 6); x.restore();
  x.beginPath(); x.ellipse(W * .3, H * .4, 52, 46, 0, Math.PI, TAU); x.lineWidth = 26; x.strokeStyle = INK; x.stroke(); x.lineWidth = 14; x.strokeStyle = '#f2b632'; x.stroke();
  x.beginPath(); x.moveTo(W * .1, H * .42); x.lineTo(W * .5, H * .42); x.lineTo(W * .54, H * .93); x.lineTo(W * .06, H * .93); x.closePath(); sh(x, '#4fb3c6', 7);
  x.save(); x.clip(); x.fillStyle = '#3f9db0'; x.fillRect(0, 0, W * .15, H); x.fillStyle = '#f2b632'; x.fillRect(0, H * .56, W, 12); x.restore();
});
export const seed = () => item(.3, .3, .5, .5, (x, W, H) => { x.save(); x.translate(W / 2, H / 2); x.rotate(.5); x.beginPath(); x.moveTo(0, -30); x.quadraticCurveTo(26, 4, 0, 30); x.quadraticCurveTo(-26, 4, 0, -30); sh(x, '#d98f3c', 6); L(x, [[-3, -14], [-6, 2], [-2, 14]], 4, '#f7cf87'); x.restore(); }, 8, 1.4);
export const drop = () => item(.13, .18, .5, .5, (x, W, H) => { x.beginPath(); x.moveTo(W / 2, 8); x.bezierCurveTo(W * .95, H * .55, W * .8, H - 8, W / 2, H - 8); x.bezierCurveTo(W * .2, H - 8, W * .05, H * .55, W / 2, 8); x.fillStyle = '#4db4e6'; x.fill(); x.fillStyle = '#d6f1ff'; x.beginPath(); x.ellipse(W * .4, H * .62, 4, 7, .3, 0, TAU); x.fill(); }, 4, 1.4);
export const mound = () => item(.95, .34, .5, .93, (x, W, H) => { x.beginPath(); x.moveTo(20, H * .9); x.quadraticCurveTo(W * .24, H * .2, W * .5, H * .2); x.quadraticCurveTo(W * .76, H * .2, W - 20, H * .9); x.closePath(); sh(x, '#9a6238', 7); x.save(); x.clip(); x.fillStyle = '#7d4c2a'; x.beginPath(); x.ellipse(W * .5, H * 1.1, W * .5, H * .42, 0, 0, TAU); x.fill(); const R = mulberry(5); for (let i = 0; i < 14; i++) { x.fillStyle = i % 2 ? '#b98050' : '#6b3f22'; x.beginPath(); x.ellipse(R() * W, H * (.4 + R() * .5), 6, 4, R(), 0, TAU); x.fill(); } x.restore(); }, 10, 1.4);
const leaf = (x, a, b, w, ang, col) => { x.save(); x.translate(a, b); x.rotate(ang); x.beginPath(); x.moveTo(0, 0); x.quadraticCurveTo(w * .4, -w * .24, w, 0); x.quadraticCurveTo(w * .4, w * .2, 0, 0); sh(x, col, 5); L(x, [[6, 0], [w * .45, -1], [w * .8, 0]], 3, 'rgba(40,80,30,.6)'); x.restore(); };
export const shoot = () => item(.7, .75, .5, .96, (x, W, H) => { tube(x, [[W * .5, H * .96], [W * .49, H * .7], [W * .52, H * .42]], 15, '#8ccf4d'); leaf(x, W * .51, H * .46, 88, -.55, '#6cc04a'); leaf(x, W * .51, H * .48, 88, Math.PI + .5, '#86d158'); leaf(x, W * .52, H * .44, 62, -1.5, '#a5e06c'); }, 10, 1.4);
export const segm = (i, hue) => item(.34, .62, .5, .94, (x, W, H) => { const c = ['#6db544', '#84c552', '#5aa33c'][hue], d = ['#4f9434', '#66a83e', '#42862c'][hue]; x.beginPath(); x.moveTo(W * .31, H * .95); x.lineTo(W * .34, H * .06); x.lineTo(W * .66, H * .06); x.lineTo(W * .69, H * .95); x.closePath(); sh(x, c, 6); x.save(); x.clip(); x.fillStyle = d; x.fillRect(0, 0, W * .43, H); x.fillStyle = 'rgba(255,255,220,.4)'; x.fillRect(W * .57, 0, 5, H); x.restore(); rr(x, W * .25, H * .91, W * .5, 13, 6); sh(x, '#cfe28a', 5); }, 8);
export const leaves = (s, hue) => item(.95, .8, s > 0 ? .06 : .94, .5, (x, W, H) => { const cols = [['#4f9f3a', '#6fbf4a'], ['#77c04c', '#9bd765'], ['#3f8c34', '#5cab42']][hue]; x.save(); if (s < 0) { x.translate(W, 0); x.scale(-1, 1); } L(x, [[W * .06, H * .5], [W * .22, H * .44], [W * .34, H * .4]], 8, INK); leaf(x, W * .22, H * .46, 165, .5, cols[0]); leaf(x, W * .3, H * .42, 180, .02, cols[1]); leaf(x, W * .26, H * .42, 140, -.62, cols[0]); x.restore(); }, 9);
export const tree = (seed, col, col2) => item(1.5, 2.1, .5, .98, (x, W, H) => { tube(x, [[W * .5, H * .97], [W * .49, H * .7], [W * .51, H * .45]], 34, '#96613a'); L(x, [[W * .5, H * .72], [W * .62, H * .6]], 16, INK); blob(x, W * .5, H * .33, W * .4, H * .27, .12, seed); sh(x, col, 8); x.save(); x.clip(); blob(x, W * .58, H * .27, W * .36, H * .24, .12, seed + 1); x.fillStyle = col2; x.fill(); const R = mulberry(seed); for (let i = 0; i < 12; i++) { const a = W * (.2 + R() * .6), b = H * (.12 + R() * .4); L(x, [[a - 12, b], [a, b + 8], [a + 12, b]], 5, 'rgba(50,80,30,.4)'); } x.restore(); });
export const hut = () => item(1.6, 1.3, .5, .97, (x, W, H) => { rr(x, W * .2, H * .45, W * .6, H * .5, 6); sh(x, '#f0c98e', 8); rr(x, W * .42, H * .6, W * .17, H * .35, 8); sh(x, '#a65432', 7); for (const a of [.27, .67]) { rr(x, W * a, H * .62, W * .08, H * .13, 4); sh(x, '#5b86a8', 6); } x.beginPath(); x.moveTo(W * .08, H * .52); x.quadraticCurveTo(W * .28, H * .1, W * .5, H * .08); x.quadraticCurveTo(W * .72, H * .1, W * .92, H * .52); x.closePath(); sh(x, '#d99b45', 8); x.save(); x.clip(); for (let i = 0; i < 16; i++) L(x, [[W * .5 + (i - 8) * 14, H * .06], [W * .5 + (i - 8) * 30, H * .55]], 4, 'rgba(110,70,25,.45)'); x.restore(); });
export const hill = (w, h, seed, col, col2) => item(w, h, .5, 1, (x, W, H) => { const R = mulberry(seed), p = []; for (let i = 0; i <= 8; i++) p.push([W * i / 8, H * (.22 + .4 * R())]); x.beginPath(); x.moveTo(0, H); x.lineTo(0, p[0][1]); smoothOpen(x, p, false); x.lineTo(W, H); x.closePath(); sh(x, col, 8); x.save(); x.clip(); for (let i = 0; i < 40; i++) { const a = R() * W, b = H * (.35 + R() * .6); L(x, [[a, b], [a + 5, b - 16]], 4, col2); L(x, [[a + 8, b], [a + 16, b - 12]], 4, col2); } x.restore(); });
export const grass = (seed) => item(.8, .42, .5, .95, (x, W, H) => { const R = mulberry(seed); for (let i = 0; i < 9; i++) { const a = W * (.18 + i * .08), l = H * (.4 + R() * .4), d = (i - 4) * 9; x.beginPath(); x.moveTo(a - 9, H * .95); x.quadraticCurveTo(a + d * .3, H * .95 - l * .6, a + d, H * .95 - l); x.quadraticCurveTo(a + d * .3 + 12, H * .95 - l * .5, a + 9, H * .95); x.closePath(); sh(x, i % 2 ? '#5fae43' : '#7cc553', 5); } });
export const flower = (col, seed) => item(.42, .62, .5, .97, (x, W, H) => { tube(x, [[W * .5, H * .96], [W * .47, H * .7], [W * .5, H * .4]], 8, '#5fae43'); for (let i = 0; i < 6; i++) { const a = i / 6 * TAU + seed; blob(x, W * .5 + Math.cos(a) * 23, H * .32 + Math.sin(a) * 23, 16, 16, .02, i); sh(x, col, 5); } x.beginPath(); x.arc(W * .5, H * .32, 13, 0, TAU); sh(x, '#ffd34d', 5); });
export const cloud = (dark) => item(1.5, .85, .5, .12, (x, W, H) => { x.beginPath(); x.arc(W * .28, H * .58, 62, Math.PI * .5, Math.PI * 1.5); x.arc(W * .43, H * .36, 66, Math.PI, Math.PI * 1.8); x.arc(W * .65, H * .42, 58, Math.PI * 1.3, Math.PI * 2.1); x.arc(W * .76, H * .62, 50, -Math.PI * .5, Math.PI * .5); x.closePath(); sh(x, dark ? '#8fa3b8' : '#ffffff', 7, dark ? '#4a5868' : '#8aa8bd'); });
export const sunMoon = () => item(4.4, 4.4, .5, .5, (x, W, H) => { const c = W / 2; const sun = [c, H * .17], moon = [c, H * .83];
  for (let i = 0; i < 14; i++) { const a = i / 14 * TAU; x.save(); x.translate(...sun); x.rotate(a); x.beginPath(); x.moveTo(-15, 92); x.lineTo(0, 142); x.lineTo(15, 92); x.closePath(); sh(x, '#f79a2e', 6); x.restore(); } x.beginPath(); x.arc(...sun, 92, 0, TAU); sh(x, '#ffd24a', 8);
  x.beginPath(); x.arc(moon[0], moon[1], 96, 0, TAU); sh(x, '#fdf3cf', 8, '#5a6a92'); x.fillStyle = '#e2d6a8'; for (const [a, b, r] of [[-30, -20, 18], [26, 22, 24], [20, -42, 11]]) { x.beginPath(); x.arc(moon[0] + a, moon[1] + b, r, 0, TAU); x.fill(); } }, 13);
export const snail = () => item(.5, .36, .5, .93, (x, W, H) => { x.beginPath(); x.moveTo(W * .1, H * .9); x.lineTo(W * .74, H * .9); x.quadraticCurveTo(W * .95, H * .85, W * .88, H * .45); x.quadraticCurveTo(W * .76, H * .4, W * .74, H * .62); x.lineTo(W * .3, H * .7); x.closePath(); sh(x, '#f2c08a', 6); for (const s of [0, 14]) { L(x, [[W * .83 + s - 6, H * .46], [W * .85 + s, H * .22]], 5, INK); x.beginPath(); x.arc(W * .85 + s, H * .2, 6, 0, TAU); x.fillStyle = INK; x.fill(); } blob(x, W * .43, H * .5, 50, 44, .02, 2); sh(x, '#d8604a', 6); L(x, [[W * .43, H * .5], [W * .5, H * .42], [W * .4, H * .34], [W * .33, H * .52], [W * .45, H * .68], [W * .58, H * .55]], 6, '#ffd9a8'); }, 9, 1.4);
export const wing = (col) => item(.3, .36, .02, .5, (x, W, H) => { x.beginPath(); x.moveTo(4, H * .5); x.bezierCurveTo(W * .3, -H * .05, W * 1.05, H * .05, W * .86, H * .46); x.bezierCurveTo(W * 1.0, H * .95, W * .3, H * 1.0, 4, H * .5); sh(x, col, 5); x.beginPath(); x.arc(W * .58, H * .32, 10, 0, TAU); x.fillStyle = '#fff3c4'; x.fill(); x.beginPath(); x.arc(W * .5, H * .7, 7, 0, TAU); x.fill(); }, 6, 1.4);
export const worm = () => item(.7, .3, .5, .5, (x, W, H) => { const p = [[W * .1, H * .6], [W * .28, H * .35], [W * .46, H * .62], [W * .66, H * .4], [W * .86, H * .5]]; tube(x, p, 24, '#f0938a'); L(x, [[W * .77, H * .4], [W * .8, H * .45], [W * .84, H * .4]], 4, INK); L(x, [[W * .8, H * .56], [W * .84, H * .6], [W * .88, H * .56]], 4, INK); }, 8, 1.3);

// ---- soil: outside wall and inside layers
export function soilWall(w, h, open) { const c = cv(w * S, h * S), x = c.getContext('2d'), R = mulberry(open ? 21 : 11), W = c.width, H = c.height;
  const bands = open ? ['#7a4a2a', '#5f3820', '#4a2a18', '#3a2013'] : ['#a56b3e', '#94592f', '#834b27', '#733f20'];
  paperFill(x, W, H, bands[0], 3);
  for (let b = 1; b < 4; b++) { x.beginPath(); x.moveTo(0, H); const y0 = H * (.06 + b * .24); const p = []; for (let i = 0; i <= 10; i++) p.push([W * i / 10, y0 + (R() - .5) * 46]); x.lineTo(p[0][0], p[0][1]); smoothOpen(x, p, false); x.lineTo(W, H); x.closePath(); x.save(); x.shadowColor = 'rgba(0,0,0,.45)'; x.shadowBlur = 16; x.shadowOffsetY = -5; x.fillStyle = bands[b]; x.fill(); x.restore(); }
  for (let i = 0; i < 46; i++) { const a = R() * W, b = H * (.12 + R() * .86), r = 7 + R() * 20; blob(x, a, b, r * 1.3, r, .1, i); sh(x, ['#c79a6b', '#b98a5e', '#8f6a4c', '#d9b58a'][i % 4], open ? 4 : 5, open ? '#24140c' : INK); }
  x.globalAlpha = .9; x.fillStyle = x.createPattern(GRAIN, 'repeat'); x.fillRect(0, 0, W, H); return c; }
export function grassLip(w) { return item(w, .5, .5, .3, (x, W, H) => { const R = mulberry(8); x.beginPath(); x.moveTo(-9, H * .3); x.lineTo(-9, H * .55); let a = -9; while (a < W) { const d = 34 + R() * 26, l = H * (.2 + R() * .2); x.quadraticCurveTo(a + d * .08, H * .5 + l, a + d * .5, H * .5 + l); x.quadraticCurveTo(a + d * .92, H * .5 + l, a + d, H * .52); a += d; } x.lineTo(W + 9, H * .3); x.closePath(); sh(x, '#6cb548', 6); }, 6); }
export function ground(w, d) { const c = cv(w * 260, d * 260), x = c.getContext('2d'), R = mulberry(31); paperFill(x, c.width, c.height, '#8bc65a', 4); for (let i = 0; i < 260; i++) { const a = R() * c.width, b = R() * c.height; L(x, [[a, b], [a + 4, b - 14]], 4, i % 2 ? '#6fae45' : '#a5d873'); }
  x.beginPath(); x.ellipse(c.width * .62, c.height * .69, 250, 110, 0, 0, TAU); x.fillStyle = '#a87043'; x.fill(); x.lineWidth = 5; x.strokeStyle = 'rgba(90,55,30,.5)'; x.stroke(); for (let i = 0; i < 40; i++) { const a = R() * TAU, r = Math.sqrt(R()); x.fillStyle = i % 2 ? '#8c5930' : '#c08a58'; x.beginPath(); x.ellipse(c.width * .62 + Math.cos(a) * r * 225, c.height * .69 + Math.sin(a) * r * 92, 8, 5, R(), 0, TAU); x.fill(); } return c; }
export function sky(w, h, night) { const c = cv(w * 200, h * 200), x = c.getContext('2d'); paperFill(x, c.width, c.height, night ? '#263a72' : '#8fd0ea', 5); const g = x.createLinearGradient(0, 0, 0, c.height); if (night) { g.addColorStop(0, 'rgba(18,24,64,.6)'); g.addColorStop(1, 'rgba(90,90,160,.3)'); } else { g.addColorStop(0, 'rgba(70,160,215,.5)'); g.addColorStop(.75, 'rgba(255,240,200,.65)'); } x.fillStyle = g; x.fillRect(0, 0, c.width, c.height);
  if (night) { const R = mulberry(77); for (let i = 0; i < 60; i++) { const a = R() * c.width, b = R() * c.height * .6, r = 4 + R() * 8; x.save(); x.translate(a, b); x.fillStyle = '#fff2b8'; x.beginPath(); for (let k = 0; k < 10; k++) { const q = k / 10 * TAU, rr2 = k % 2 ? r * .45 : r; x.lineTo(Math.sin(q) * rr2, -Math.cos(q) * rr2); } x.fill(); x.restore(); } } return c; }
export function cover(w, h) { const s = 260, c = cv(w * s, h * s), x = c.getContext('2d'), W = c.width, H = c.height, R = mulberry(3); x.fillStyle = '#1f6b4f'; x.fillRect(0, 0, W, H);
  for (let i = 0; i < H; i += 3) { x.fillStyle = `rgba(0,0,0,${.04 + R() * .07})`; x.fillRect(0, i, W, 1.2); } for (let i = 0; i < W; i += 3) { x.fillStyle = `rgba(255,255,255,${.02 + R() * .04})`; x.fillRect(i, 0, 1.2, H); }
  x.strokeStyle = '#f0cd74'; x.lineWidth = 9; x.strokeRect(48, 48, W - 96, H - 96); x.lineWidth = 3; x.strokeRect(68, 68, W - 136, H - 136);
  x.fillStyle = '#ffe3a0'; x.textAlign = 'center'; x.font = '800 250px Baloo'; x.fillText('बांस', W / 2, H * .27); x.font = '800 170px Baloo'; x.fillText('का बीज', W / 2, H * .41);
  x.beginPath(); x.arc(W / 2, H * .69, 235, 0, TAU); x.fillStyle = '#f6ebcf'; x.fill(); x.lineWidth = 10; x.strokeStyle = '#f0cd74'; x.stroke();
  x.save(); x.beginPath(); x.arc(W / 2, H * .69, 230, 0, TAU); x.clip(); x.fillStyle = '#a56b3e'; x.beginPath(); x.ellipse(W / 2, H * .69 + 250, 300, 150, 0, 0, TAU); x.fill(); const it = shoot(); x.drawImage(it.c, W / 2 - 165, H * .69 - 195, 330, 330 * it.c.height / it.c.width); x.restore(); return c; }

// ---- roots: art plus an order map (0..1 along the growth), so they grow in the shader
export function roots(w, h, seedN, n, col, col2, thick) {
  const s = S * .85, W = w * s, H = h * s, a = cv(W, H), o = cv(W, H), x = a.getContext('2d'), y = o.getContext('2d'), R = mulberry(seedN), segs = [];
  const grow = (px, py, ang, th, len, d0, depth) => { let d = d0; const st = 13, N = Math.floor(len / st); for (let i = 0; i < N; i++) { const k = i / N; ang += (R() - .5) * .34; ang += (Math.PI / 2 - ang) * .035; const nx = px + Math.cos(ang) * st, ny = py + Math.sin(ang) * st; if (nx < 26 || nx > W - 26 || ny > H - 24) break; const t = th * (1 - k * .8); segs.push([px, py, nx, ny, t, d, d + st]); px = nx; py = ny; d += st;
      if (depth < 3 && i > 3 && R() < .105) grow(px, py, ang + (R() < .5 ? -1 : 1) * (.55 + R() * .6), t * .68, (len - i * st) * (.45 + R() * .4), d, depth + 1); } };
  for (let i = 0; i < n; i++) { const f = n > 1 ? i / (n - 1) - .5 : 0; grow(W / 2 + f * 90, 10, Math.PI / 2 - f * 2.5, thick * (.8 + R() * .4), H * (.95 + Math.abs(f) * .5), 0, 0); }
  const mx = Math.max(...segs.map(q => q[6]));
  segs.sort((p, q) => q[5] - p[5]);
  const ln = (k, q, lw, c) => { k.lineCap = 'round'; k.lineWidth = lw; k.strokeStyle = c; k.beginPath(); k.moveTo(q[0], q[1]); k.lineTo(q[2], q[3]); k.stroke(); };
  for (const q of segs) ln(x, q, q[4] + 9, INK); for (const q of segs) ln(x, q, q[4], col); for (const q of segs) if (q[4] > 6) ln(x, [q[0] + q[4] * .16, q[1] - 1, q[2] + q[4] * .16, q[3] - 1], q[4] * .3, col2);
  for (const q of segs) { const v = Math.round(q[5] / mx * 255); ln(y, q, q[4] + 34, `rgb(${v},${v},${v})`); }
  return { c: finishCut(a, 6), order: o, w, h, ax: .5, ay: 0 };
}
