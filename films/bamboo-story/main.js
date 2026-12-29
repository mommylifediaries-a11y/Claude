// "बांस का बीज": a paper pop-up book film, 1080x1920. window.render(t) draws the frame at t seconds.
import * as THREE from 'three';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import { makePost } from '/core/three/post.js';
import { clamp, lerp, seg, ss, eio, eo, ei, back, spring, track, mulberry, hash, TAU } from '/core/lib.js';
import * as A from './art.js';
import { cv, paperFill } from './paper.js';
await document.fonts.load('800 80px Baloo', 'बांस का बीज'); await document.fonts.ready;
const V = .5, words = (await (await fetch('audio/words.json')).json()).map(([w, t]) => [w, t + V]);
const DUR = window.DUR = 34.4;

const W = 1080, H = 1920, renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
renderer.setSize(W, H, false); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.NeutralToneMapping; document.getElementById('stage').appendChild(renderer.domElement);
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(35, W / H, .3, 80);
const hdr = await new RGBELoader().loadAsync('/core/assets/polyhaven/lythwood_lounge_2k.hdr'); hdr.mapping = THREE.EquirectangularReflectionMapping;
scene.environment = hdr; const bgh = await new RGBELoader().loadAsync('/core/assets/polyhaven/photo_studio_loft_hall_2k.hdr'); bgh.mapping = THREE.EquirectangularReflectionMapping; scene.background = bgh; scene.backgroundBlurriness = .16; scene.backgroundRotation.set(0, +(new URLSearchParams(location.search).get('bg') ?? 1.2), 0); scene.environmentRotation.set(0, 2.2, 0);
const post = makePost(renderer, scene, cam, W, H, { ao: false });

// ---------- materials ----------
const texOf = (c, lin) => { const t = new THREE.CanvasTexture(c); t.colorSpace = lin ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const G = new THREE.Group(); scene.add(G);
function card(it, o = {}) {      // flat paper cut-out; origin = its anchor
  const tex = it.tex ||= texOf(it.c), g = new THREE.PlaneGeometry(it.w, it.h); g.translate(it.w / 2 - it.ax * it.w, it.ay * it.h - it.h / 2, 0);
  it.mat ||= new THREE.MeshStandardMaterial({ map: tex, alphaTest: .5, alphaToCoverage: true, roughness: .9, side: THREE.DoubleSide });
  it.dep ||= new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: .5, side: THREE.DoubleSide });
  const m = new THREE.Mesh(g, it.mat); m.customDepthMaterial = it.dep; m.castShadow = o.shadow ?? true; m.receiveShadow = true; return m;
}
const put = (m, x, y, z, p = G) => { m.position.set(x, y, z); p.add(m); return m; };

// ---------- room ----------
const tl = new THREE.TextureLoader(), wood = await tl.loadAsync('/core/assets/polyhaven/walnut_diff.jpg'), woodR = await tl.loadAsync('/core/assets/polyhaven/walnut_rough.jpg');
for (const t of [wood, woodR]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3); t.anisotropy = 8; } wood.colorSpace = THREE.SRGBColorSpace;
const table = new THREE.Mesh(new THREE.PlaneGeometry(40, 26), new THREE.MeshStandardMaterial({ map: wood, roughnessMap: woodR, color: '#f3cfa6' })); table.rotation.x = -Math.PI / 2; table.position.z = 3; table.receiveShadow = true; scene.add(table);

// ---------- book ----------
const BW = 4.4, BD = 5.7, PY = .3;
const cream = new THREE.MeshStandardMaterial({ color: '#f1e6cd', roughness: .95 }), cloth = new THREE.MeshStandardMaterial({ color: '#1f6b4f', roughness: .85 });
const box = (w, h, d, m, x, y, z, p = G) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.castShadow = b.receiveShadow = true; return put(b, x, y, z, p); };
box(BW + .16, .07, BD + .1, cloth, 0, .035, BD / 2); box(BW, .23, BD, cream, 0, .185, BD / 2);
const hinge = new THREE.Group(); put(hinge, 0, PY, 0);
const skyT = texOf(A.sky(BW, BD, false)), nightT = texOf(A.sky(BW, BD, true)), covT = texOf(A.cover(BW + .16, BD + .1));
// cover board lies towards the reader when closed (local +z), its outside faces up
const board = new THREE.Group(); hinge.add(board);
const cb = box(BW + .16, .08, BD + .1, cloth, 0, .05, BD / 2, board);
const cf = new THREE.Mesh(new THREE.PlaneGeometry(BW + .16, BD + .1), new THREE.MeshStandardMaterial({ map: covT, roughness: .75 })); cf.rotation.x = -Math.PI / 2; cf.receiveShadow = true; put(cf, 0, .095, BD / 2, board);
const inner = (tex, y, extra) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(BW, BD), new THREE.MeshStandardMaterial({ map: tex, roughness: .95, ...extra })); m.rotation.x = Math.PI / 2; m.receiveShadow = true; return put(m, 0, y, BD / 2, board); };
inner(skyT, .008); const night = inner(nightT, .002, { transparent: true, opacity: 0, depthWrite: false });
// (inside face looks down when closed, forward when standing; its top edge is far from the hinge)

// ---------- stage: a paper box of earth that rises from the page ----------
const GH = 2.5, GD = 3.1, ST = new THREE.Group(); put(ST, 0, PY, .06);            // ST.y rises; local y=0 is the grass
const top = new THREE.Mesh(new THREE.BoxGeometry(BW - .1, .04, GD), [cream, cream, new THREE.MeshStandardMaterial({ map: texOf(A.ground(BW - .1, GD)), roughness: .95 }), cream, cream, cream]); top.castShadow = top.receiveShadow = true; put(top, 0, -.02, GD / 2, ST);
const lip = put(card(A.grassLip(BW - .1), { shadow: true }), 0, .0, GD + .03, ST);
const boxG = new THREE.Group(); put(boxG, 0, PY, .06);                             // side walls and inside, scaled up with the rise
const wallTex = texOf(A.soilWall(BW - .1, GH, false)), inTex = texOf(A.soilWall(BW - .1, GH, true));
const wmat = new THREE.MeshStandardMaterial({ map: wallTex, roughness: .95, side: THREE.DoubleSide }), imat = new THREE.MeshStandardMaterial({ map: inTex, roughness: .95, side: THREE.DoubleSide });
const pl = (w, h, m) => { const q = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); q.geometry.translate(0, h / 2, 0); q.castShadow = q.receiveShadow = true; return q; };
for (const s of [-1, 1]) { const q = pl(GD, GH, wmat); q.rotation.y = Math.PI / 2; put(q, s * (BW / 2 - .05), 0, GD / 2, boxG); }
put(pl(BW - .1, GH, imat), 0, 0, GD - 1.0, boxG);
const flap = new THREE.Group(); put(flap, 0, 0, GD, boxG);
flap.add(pl(BW - .1, GH, new THREE.MeshStandardMaterial({ map: wallTex, roughness: .95 }))); { const q = pl(BW - .1, GH, new THREE.MeshStandardMaterial({ color: '#a9774c', roughness: .95, side: THREE.BackSide })); q.castShadow = false; flap.add(q); }
// roots
const SX = .55, SZ = 2.12;                                                         // the seed's place
const grow = { value: 0 }, rootCards = [];
[[7, 5, '#c99a5e', '#e3bd86', 15, -.78], [19, 6, '#e6bf82', '#fbe3b4', 20, -.5], [42, 5, '#f7dca6', '#fff4d6', 24, -.22]].forEach(([sd, n, c, c2, th, dz]) => {
  const it = A.roots(BW - .2, GH - .12, sd, n, c, c2, th), ord = texOf(it.order, true), m = card(it);
  const patch = mat => { mat.onBeforeCompile = s => { s.uniforms.ord = { value: ord }; s.uniforms.grow = grow; s.fragmentShader = 'uniform sampler2D ord; uniform float grow;\n' + s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n if (texture2D(ord, vMapUv).r >= grow) discard;'); }; mat.customProgramCacheKey = () => 'root' + sd; };
  patch(it.mat); patch(it.dep); put(m, SX * .3, GH - .04, GD + dz, boxG); m.scale.x = .87; rootCards.push(m);
});
const bugs = [[A.worm(), -1.45, .55, -.12], [A.worm(), 1.35, .4, -.36]].map(([it, x, y, z]) => put(card(it), x, y, GD + z, boxG));
const glow = new THREE.PointLight('#ffca7a', 0, 5, 1.6); put(glow, 0, 1.35, GD + .75, boxG);

// ---------- pop-ups on the grass ----------
const pops = []; const pop = (it, x, z, t0, sway = .02) => { const m = put(card(it), x, 0, z, ST); pops.push({ m, t0, sway, ph: x * 3 + z }); return m; };
const wheel = put(card(A.sunMoon()), 0, .75, .1, ST);
pop(A.hill(BW - .15, 1.35, 3, '#a8d58a', '#86bd68'), 0, .28, 1.0, 0); pop(A.hill(BW - .15, .95, 12, '#7fc160', '#5fa546'), 0, .52, 1.1, 0);
pop(A.hut(), -1.35, .85, 1.25, 0); pop(A.tree(3, '#5aa84a', '#7cc65c'), 1.6, .75, 1.3); pop(A.tree(9, '#6bb552', '#8fd068'), -2.0, 1.15, 1.4).scale.setScalar(.72);
const gr = [A.grass(1), A.grass(2)], fl = [A.flower('#f2708a', 0), A.flower('#f5a13d', .4), A.flower('#b88be0', .2)];
[[-1.9, 2.75], [1.85, 2.8], [1.9, 1.7], [-1.95, 1.9]].forEach(([x, z], i) => pop(gr[i % 2], x, z, 1.5 + i * .06, .05));
[[-1.6, 2.6, 0], [1.55, 2.62, 1], [2.0, 2.3, 2], [-2.0, 2.35, 1]].forEach(([x, z, k], i) => pop(fl[k], x, z, 1.6 + i * .07, .07).scale.setScalar(.8));
const mound = put(card(A.mound()), SX, 0, SZ, ST);
const cl = [A.cloud(false), A.cloud(true)], thr = new THREE.MeshStandardMaterial({ color: '#8a7a66' });
const clouds = [[-1.3, 1.95, .75, 0], [1.55, 2.2, .6, 0], [-.95, 2.55, 1.5, 1], [.75, 2.75, 1.7, 1]].map(([x, y, z, d]) => { const g = new THREE.Group(); const k0 = card(cl[d]); k0.scale.setScalar(d ? 1 : .72); g.add(k0); const l = new THREE.Mesh(new THREE.CylinderGeometry(.006, .006, 6, 5), thr); l.position.y = 3; g.add(l); put(g, x, y, z, ST); return { g, x, y, z, d }; });

// ---------- people ----------
function person(o, scale) {
  const g = new THREE.Group(), b = card(A.body(o)); g.add(b); const heads = {};
  const hg = new THREE.Group(); hg.position.set(0, 1.2, .03); g.add(hg);
  for (const f of o.faces) { heads[f] = card(A.head(o, f)); hg.add(heads[f]); }
  const aI = A.arm(o), arm = new THREE.Group(), arm2 = new THREE.Group(); arm.add(card(aI)); arm2.add(card(aI)); arm.position.set(.1, 1.08, .06); arm2.position.set(-.14, 1.08, -.03); g.add(arm, arm2); g.scale.setScalar(scale); ST.add(g);
  return { g, b, hg, heads, arm, arm2, face(f) { for (const k in heads) heads[k].visible = k === f; } };
}
const F = person({ skin: '#c98a5a', top: '#fff3d8', bot: '#f7ead0', trim: '#e0803a', turb: '#e8622f', turb2: '#ffb347', mous: '#4a332a', scarf: '#d8453a', look: 6, faces: ['calm', 'blink', 'sad', 'happy', 'wow'] }, .95);
const can = card(A.can()); can.position.set(.63, 0, .02); const canG = new THREE.Group(); canG.position.set(.63, 0, .03); can.position.set(0, 0, 0); canG.add(can); F.arm.add(canG);
const seed = put(card(A.seed()), 0, 0, 0, ST);
const VF = ['laugh', 'talk', 'wow', 'happy', 'blink'];
const vil = [person({ skin: '#b97a4c', top: '#7fb2d9', bot: '#f5efe0', trim: '#2f6f9f', turb: '#3f7fc0', turb2: '#8cc3ef', mous: '#3a2a24', look: 5, faces: VF }, .92), person({ skin: '#d39a6a', top: '#c2447a', bot: '#f2a33c', trim: '#ffd56a', saree: true, look: -5, faces: VF }, .88), person({ skin: '#a86c42', top: '#f0c24a', bot: '#efe4cf', trim: '#a9622a', turb: '#5aa05a', turb2: '#a6dc8c', mous: '#efe9dc', hair: '#efe9dc', look: -5, faces: VF }, .9)];
const vp = [[-1.6, 1.6], [1.3, 1.4], [1.86, 1.85]];

// ---------- bamboo ----------
const shoot = put(card(A.shoot()), SX, .08, SZ - .02, ST);
const segI = [0, 1, 2].map(h => A.segm(0, h)), lvI = [0, 1, 2].map(h => [A.leaves(-1, h), A.leaves(1, h)]), SEG = .54;
const stalks = [[0, 0, 10, 0, 1.0], [-.27, -.12, 9, 1, .9], [.29, -.1, 8, 2, .9], [.13, -.26, 11, 1, .92], [-.42, -.24, 7, 2, .82], [.47, -.28, 7, 0, .82]].map(([x, z, n, h, s], i) => {
  const root = new THREE.Group(); root.position.set(SX + x, .06, SZ + z - .05); root.scale.set(s, s, 1); ST.add(root); let par = root; const seg = [];
  for (let k = 0; k < n; k++) { const g = new THREE.Group(); g.position.set(0, k ? SEG : 0, .002); par.add(g); const c = card(segI[h]); g.add(c); const lv = []; if (k > 1) { const sd = (k + i) % 2; lv.push(card(lvI[h][sd])); if (k === n - 1) lv.push(card(lvI[h][1 - sd])); lv.forEach((l, q) => { l.position.set(0, .52, .012 + q * .004); l.scale.setScalar(.9); g.add(l); }); } seg.push({ g, c, lv }); par = g; }
  return { root, seg, n, i };
});
// ---------- small life ----------
const snail = put(card(A.snail()), 0, 0, 2.5, ST);
const wI = A.wing('#f7843c'), bf = new THREE.Group(), w1 = card(wI), w2 = card(wI); bf.add(w1, w2); ST.add(bf);
const dI = A.drop(), drops = [...Array(46)].map(() => { const d = card(dI, { shadow: false }); ST.add(d); return d; });
const crumbs = [...Array(14)].map((_, i) => { const m = new THREE.Mesh(new THREE.CircleGeometry(.025 + hash(i) * .03, 6), new THREE.MeshStandardMaterial({ color: i % 2 ? '#8c5930' : '#c08a58', side: THREE.DoubleSide })); m.castShadow = true; ST.add(m); return m; });

// ---------- light ----------
const sun = new THREE.DirectionalLight('#fff0d8', 2.3); sun.position.set(-4.5, 11, 9); sun.target.position.set(0, 2, 2); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0008; sun.shadow.normalBias = .012; sun.shadow.radius = 5;
Object.assign(sun.shadow.camera, { left: -5, right: 5, top: 6.5, bottom: -6, near: 1, far: 26 }); scene.add(sun, sun.target);
const hemi = new THREE.HemisphereLight('#ffffff', '#e9dccb', 1.7); scene.add(hemi); post.vig.uniforms.warm && (post.vig.uniforms.warm.value = 0);

// ---------- camera: [t, [px,py,pz, tx,ty,tz, aperture]] ----------
const camT = track([
  [0, [0, 13.2, 10.6, 0, .3, 2.75, 8]], [.45, [0, 12.4, 11.0, 0, .5, 2.7, 8]], [1.9, [0, 5.2, 13.6, 0, 3.75, 1.5, 12]], [3.6, [-.1, 4.5, 11.4, 0, 3.75, 1.9, 16]], [5.1, [.25, 3.95, 9.4, .12, 3.72, 2.0, 22]],
  [7.0, [.05, 3.95, 9.1, 0, 3.8, 2.0, 22]], [8.0, [.2, 3.85, 8.4, .15, 3.75, 2.0, 22]], [8.5, [.5, 3.6, 6.9, .45, 3.42, 2.3, 18]], [8.95, [.5, 3.6, 6.8, .45, 3.42, 2.3, 18]], [9.7, [.0, 4.05, 9.6, .0, 3.85, 1.9, 20]], [10.25, [.0, 4.0, 9.4, .0, 3.8, 1.9, 20]],
  [11.0, [.05, 4.1, 10.2, .0, 3.8, 1.9, 18]], [11.9, [.05, 4.15, 13.3, .05, 3.75, 1.8, 12]], [16.7, [.05, 4.1, 12.8, .05, 3.75, 1.8, 12]], [17.6, [-1.3, 3.8, 8.6, .02, 3.7, 2.0, 24]], [19.1, [-.9, 3.8, 8.4, .05, 3.7, 2.0, 24]], [20.8, [.55, 3.35, 5.6, .55, 3.12, 2.1, 34]], [22.35, [.55, 3.4, 5.3, .55, 3.2, 2.1, 34]],
  [23.6, [.1, 4.6, 12.2, 0, 4.45, 2.0, 12]], [24.9, [-.05, 5.5, 14.3, -.1, 5.0, 2.0, 8]], [26.75, [-.05, 5.4, 14.0, -.1, 4.95, 2.0, 8]], [28.05, [.1, 2.85, 10.9, .1, 2.35, 2.9, 14]], [29.6, [.1, 2.6, 10.5, .1, 2.0, 3.0, 14]], [30.35, [.1, 2.6, 10.5, .1, 2.0, 3.0, 14]], [31.6, [-.02, 4.9, 15.6, -.05, 3.75, 2.2, 7]], [34.4, [0, 4.95, 16.2, -.03, 3.8, 2.2, 7]]]);

// ---------- captions: groups of words, on their words ----------
const groups = [[0, 3], [3, 8], [8, 13], [13, 19], [19, 23], [23, 25], [25, 29], [29, 31], [31, 36], [36, 37], [37, 45], [45, 51], [51, 53], [53, 57], [57, 61], [61, 67], [67, 70], [70, 72], [72, 74], [74, 77], [77, 81], [81, 89], [89, 95], [95, 101]];
const caps = groups.map(([a, b], i) => ({ a: words[a][1], b: groups[i + 1] ? Math.min(words[groups[i + 1][0]][1], words[b] ? words[b][1] : 99) : 33.6, w: words.slice(a, b) })), capEl = document.getElementById('cap');
window.CAPS = caps;
// where the caption stands (px from the top of its last line's box)
const place = t => t > 8.2 && t < 8.5 ? [470, 0] : t < 22.2 ? [268, 0] : t < 26.9 ? [330, 1] : t < 29.3 ? [1370, 0] : t < 31 ? [1415, 0] : [330, 1];   // [top px, 1 = narrow column at the left]

const wk = (a, b, t) => seg(t, a, b);
const POUR = [[5.95, 7.1], [17.45, 19.0]];
const e1 = t => { const s = (t - 5.9) / 1; return s; };
window.render = t => {
  const T = Math.round(t * 60) / 60, cs = camT(t); cam.position.set(cs[0] + Math.sin(t * .7) * .03, cs[1] + Math.sin(t * .9) * .02, cs[2]); cam.lookAt(cs[3], cs[4], cs[5]); post.dof.focus = cam.position.distanceTo(new THREE.Vector3(cs[3], cs[4], cs[5])); post.dof.aper = cs[6] * 14; post.dof.maxCoc = 15;
  // book opens
  const op = eio(seg(t, .25, 1.35)); board.rotation.x = -(Math.PI / 2 + .02) * op;
  // the box rises
  const rise = back(seg(t, 1.0, 1.75), 1.0), hh = Math.max(.02, GH * rise); ST.position.y = PY + hh; boxG.scale.y = hh / GH; ST.visible = boxG.visible = t > .95;
  ST.scale.y = clamp(seg(t, .95, 1.5), .02, 1);
  for (const p of pops) { const u = back(seg(t, p.t0, p.t0 + .5), 1.6); p.m.rotation.x = -(1 - u) * 1.5; p.m.rotation.z = Math.sin(t * 1.7 + p.ph) * p.sway; }
  // sky wheel: slow by day, two quick turns in the "week", the month in one, dusk while he keeps watering, dawn
  const turns = ss(seg(t, 6.95, 8.4)) * 2 + ss(seg(t, 8.9, 10.05)) * 1 + ss(seg(t, 16.8, 17.9)) * .5 + ss(seg(t, 19.4, 21.2)) * .5;
  wheel.rotation.z = -turns * TAU - .42 + .02 * t * (t < 7 ? 1 : 0) - (t >= 7 ? .0 : 0); wheel.scale.setScalar(back(seg(t, 1.35, 1.95), 1.4) + .001);
  const nt = ss((1 - Math.cos(turns * TAU)) / 2); night.material.opacity = nt;
  const rain = ss(seg(t, 9.15, 9.55)) * (1 - ss(seg(t, 10.35, 10.85)));
  sun.intensity = lerp(2.5, .8, nt) * lerp(1, .62, rain); sun.color.set('#fff8ee').lerp(new THREE.Color('#9fb6ff'), nt * .7); scene.environmentIntensity = .12; hemi.intensity = lerp(1.75, 1.0, nt); scene.backgroundIntensity = .75;
  for (const c of clouds) { const k = c.d ? rain : back(seg(t, 1.5, 2.1), 1) * (1 - rain); c.g.position.set(c.x + Math.sin(t * .5 + c.z) * .08, c.y + (1 - k) * 4 + Math.sin(t * .9 + c.x) * .03, c.z); c.g.rotation.z = Math.sin(t * 1.1 + c.x) * .03; c.g.visible = k > .01; }
  // farmer
  const laugh = t > 11.4 && t < 16.7, pour = Math.max(...POUR.map(([a, b]) => Math.min(ss(seg(t, a - .25, a + .1)), 1 - ss(seg(t, b, b + .3)))));
  const canOn = back(seg(t, 5.3, 5.65), 1.5) * (1 - ss(seg(t, 21.2, 21.5))); canG.visible = canOn > .01; canG.scale.setScalar(Math.max(.01, canOn));
  const fx = -.62 - ss(seg(t, 19.2, 20.4)) * .3 , stp = Math.min(ss(seg(t, 2.0, 2.2)), 1 - ss(seg(t, 3.1, 3.3))), walk = ss(seg(t, 2.0, 3.3));
  const joy = seg(t, 21.75, 22.0) * (1 - seg(t, 27, 27.4)), hop = Math.abs(Math.sin((t - 21.8) * 6.2)) * .13 * joy * (t < 25.2 ? 1 : 0);
  F.g.position.set(lerp(-2.0, fx, walk), hop + Math.abs(Math.sin(t * 13)) * .05 * stp, 2.0); F.g.rotation.x = -(1 - back(seg(t, 1.55, 2.05), 1.5)) * 1.5; F.g.rotation.z = Math.sin(t * 13) * .05 * stp - ss(seg(t, 4.0, 4.4)) * (1 - ss(seg(t, 4.95, 5.25))) * .14 - pour * .05 + Math.sin(t * 1.4) * .008;
  const sad = (t > 8.3 && t < 9.0) || (t > 10.4 && t < 11.3) || (t > 12.1 && t < 17.0), bl = (T * 1000 % 2700) < 130;
  F.face(t > 21.7 ? (t < 22.5 ? 'wow' : 'happy') : sad ? 'sad' : bl ? 'blink' : 'calm');
  F.hg.rotation.z = (sad ? -.1 : 0) - (t > 4 && t < 7 ? .06 : 0) + Math.sin(t * 1.9) * .025 + joy * .06;
  const reach = ss(seg(t, 3.7, 4.2)) * (1 - ss(seg(t, 4.95, 5.25)));
  let arm = lerp(-1.15, -.12, Math.max(reach, canOn > .5 ? .55 : 0)); arm = lerp(arm, .22, pour); arm = lerp(arm, 1.0 + Math.sin(t * 12) * .12, ss(seg(t, 21.75, 22.0)) * (1 - ss(seg(t, 25.3, 25.8)) * .75)); F.arm.rotation.z = arm;
  F.arm2.scale.x = -1; F.arm2.rotation.z = lerp(1.2, -1.0 - Math.sin(t * 12) * .12, ss(seg(t, 21.75, 22.0)) * (1 - ss(seg(t, 25.3, 25.8)))); canG.rotation.z = -F.arm.rotation.z - F.g.rotation.z - pour * .5;
  F.g.updateMatrixWorld(true);
  // seed
  const hand = new THREE.Vector3(.64, -.08, .05); F.arm.localToWorld(hand); ST.worldToLocal(hand); const sd = ei(seg(t, 4.5, 4.88)); seed.visible = t > 1.6 && t < 4.95; seed.position.set(lerp(hand.x, SX, Math.min(1, sd * 1.2)), lerp(hand.y, .12, sd), SZ + .05); seed.rotation.z = sd * 5;
  const mk = back(seg(t, 4.85, 5.15), 2.2); mound.scale.set(.9 + .1 * mk, Math.max(.12, mk) * (1 + .07 * Math.max(0, Math.sin((t - 8.4) * 9)) * (t > 28 ? 0 : 0)), 1);
  // water: from the can, and rain
  const sp = new THREE.Vector3(.56, -.1, .04); canG.localToWorld(sp); ST.worldToLocal(sp);
  drops.forEach((d, i) => { d.visible = false; if (i < 18) { const per = .42, ph = (t + i / 18 * per * 1), n = Math.floor(ph / per), u = ph / per - n, born = t - u * per; if (POUR.some(([a, b]) => born > a && born < b) && canG.visible) { const j = hash(i * 7 + n) - .5; d.visible = true; d.position.set(sp.x + u * (.16 + j * .24), lerp(sp.y, .08, u * u * .75 + u * .25), SZ + .06 + j * .1); d.scale.setScalar(.72); d.rotation.z = .3; } }
    else if (rain > .3) { const per = .5, ph = t + hash(i) * per, n = Math.floor(ph / per), u = ph / per - n; d.visible = true; d.position.set((hash(i * 3 + n) - .5) * 3.4, 2.1 * (1 - u), 1.2 + hash(i * 5) * 1.6); d.rotation.z = 0; d.scale.setScalar(.8 * rain); } });
  // villagers pop up one by one, laugh, speak, fold down; come back amazed
  vil.forEach((v, i) => { const u = Math.max(back(seg(t, 11.2 + i * .16, 11.6 + i * .16), 1.8) * (1 - ei(seg(t, 16.65 + i * .1, 16.95 + i * .1))), back(seg(t, 23.0 + i * .18, 23.4 + i * .18), 1.8)); v.g.visible = u > .01; const early = t < 20, lg = early && (t < 13.0 || i > 0), q = Math.sin(t * 17 + i * 2);
    const P = early ? vp[i] : [[-1.6, 1.6], [1.5, 2.3], [2.02, 1.7]][i]; v.g.position.set(P[0], lg ? Math.abs(q) * .045 : 0, P[1]); v.g.rotation.x = -(1 - u) * 1.5; v.g.rotation.z = lg ? Math.sin(t * 8.5 + i) * .04 : Math.sin(t * 1.5 + i) * .012;
    const mouth = Math.floor(t * 8) % 3 !== 0 && t > 13.05 && t < 16.4; v.face(early ? (lg ? 'laugh' : mouth ? 'talk' : 'happy') : t < 25.6 ? 'wow' : 'happy'); v.hg.rotation.z = lg ? q * .07 : early ? Math.sin(t * 6) * .05 : (vp[i][0] < SX ? .14 : -.14);
    const pt = early && i === 0 && t > 13 ? 1 : 0; v.arm.rotation.z = pt ? -.05 + Math.sin(t * 7) * .1 : lg ? -.75 + q * .08 : -1.2; v.arm2.scale.x = -1; v.arm2.rotation.z = 1.2; });
  // shoot and bamboo
  const so = back(seg(t, 21.55, 22.0), 2.4) * (1 - seg(t, 22.95, 23.2)); shoot.visible = so > .01; shoot.scale.set(so * 1.0, so * 1.0, 1); shoot.rotation.z = Math.sin((t - 21.6) * 9) * .13 * Math.exp(-(t - 21.6) * 1.4) + .02 * Math.sin(t * 2);
  for (const s of stalks) { const g0 = 22.25 + s.i * .09, g = seg(t, g0, 25.1) ; const len = (g < .5 ? 1.6 * g * g + .1 * g : lerp(.45, 1, eo((g - .5) * 2))) * s.n; s.root.visible = t > g0; s.seg.forEach((q, k) => { const u = clamp(len - k); q.g.visible = u > .02; q.c.scale.y = Math.max(.02, u); if (q.g.parent !== s.root) q.g.position.y = SEG * clamp(len - k + 1); q.g.rotation.z = (Math.sin(t * 1.3 + s.i + k * .3) * .006 + (s.i - 2) * .004) + (k ? 0 : (s.i % 2 ? .02 : -.02) * (s.i > 2 ? 1.6 : 1)); q.lv.forEach((l, z) => { const lu = back(clamp((len - k - .6) * 1.6), 2); l.visible = lu > .02; l.position.y = .52 * u; l.scale.setScalar(.9 * Math.max(.02, lu)); l.rotation.z = Math.sin(t * 2 + k + s.i * 2 + z) * .05; }); }); }
  // snail (week), butterfly (month, and later round the bamboo)
  snail.visible = t > 7.6 && t < 9.6; snail.position.set(lerp(-.2, 1.25, seg(t, 7.7, 9.6)), 0, 2.55); snail.scale.set(.72 * (1 + .06 * Math.sin(t * 9)), .72, 1);
  const bt = t > 26 ? 1 : 0; bf.visible = (t > 10.7 && t < 14.5) || t > 25.9; { const a = t < 20 ? track1(t) : [SX + .75 + Math.sin(t * .9) * .5, 2.4 + Math.sin(t * 1.7) * .5, 2.6]; bf.position.set(...a); const f = Math.sin(t * 21) * .95; w1.rotation.y = f * .8 - .2; w2.rotation.y = Math.PI - f * .8 + .2; bf.rotation.z = Math.sin(t * 2.3) * .3; bf.scale.setScalar(.8); }
  crumbs.forEach((m, i) => { let vis = false; for (const t0 of [4.87, 21.55]) { const u = t - t0; if (u > 0 && u < .7) { vis = true; const a = (hash(i * 3) - .5) * 1.7, v = 1.1 + hash(i * 5) * .9; m.position.set(SX + a * u, .12 + v * u - 3.4 * u * u, SZ + .08 + hash(i) * .1); m.rotation.set(u * 9, u * 7 + i, 0); } } m.visible = vis && m.position.y > 0; });
  // the wall of earth opens and the roots grow
  const fo = seg(t, 29.55, 30.35), fall = fo < 1 ? ei(fo) * .3 + ss(fo) * .7 : 1 + 0; flap.rotation.x = (Math.PI / 2 - .015) * (fall + (t > 30.35 ? -.03 * Math.abs(Math.sin((t - 30.35) * 14)) * Math.exp(-(t - 30.35) * 7) : 0));
  { const a = Math.max(0, flap.rotation.x), z = GH * Math.sin(a), push = t < 29.5 ? 0 : a < .62 ? Math.asin(Math.min(1, z / .34 + (z > .002 ? .12 : 0))) : 0, back0 = 29.55 + .8 * .5; lip.rotation.x = -(a < .62 ? push : (Math.PI / 2) * Math.exp(-(t - 29.98) * 5) * Math.cos((t - 29.98) * 9)); }   // the falling wall pushes the grass fringe out, it swings back
  grow.value = .1 + .92 * ss(seg(t, 29.8, 32.5)); glow.intensity = 7 * ss(seg(t, 30.25, 31.5)); bugs.forEach((b, i) => { b.rotation.z = Math.sin(t * 3 + i * 2) * .12; b.position.x = [-1.45, 1.35][i] + Math.sin(t * 1.3 + i) * .06; });
  post.vig.uniforms.fade && (post.vig.uniforms.fade.value = 1);
  post.composer.render();
  // caption
  const c = caps.find(q => t >= q.a - .03 && t < q.b - .03); capEl.innerHTML = '';
  if (c) { const [cy, col] = place(c.a); capEl.style.top = cy + 'px'; capEl.style.width = col ? '400px' : '940px'; capEl.style.left = col ? '48px' : '70px'; capEl.style.textAlign = col ? 'left' : 'center'; for (const [w, wt] of c.w) { const e = document.createElement('span'), u = seg(t, wt - .05, wt + .15); e.textContent = w; e.style.opacity = u; e.style.transform = `translateY(${(1 - eo(u)) * 26}px) scale(${lerp(.86, 1, back(u, 1.8))})`; capEl.appendChild(e); capEl.append(' '); } }
};
function track1(t) { const u = seg(t, 10.7, 14.5); return [lerp(1.7, -1.9, ss(u)), 2.0 + Math.sin(t * 3) * .12 + u * .8, 1.0]; }
window.EV = []; window.render(0); window.READY = true;
