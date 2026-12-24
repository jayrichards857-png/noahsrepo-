  // ================= MORE PROPS =================
  const bumpK = (t, c, w) => Math.max(0, 1 - Math.abs(t - c) / w), easeIn = k => k * k * k;
  const freePts = (k, n, x0, x1, z0, z1, seed, gap = 1.02, rad = 0.46, avoid = [], taken = []) => { const r = rng(seed), O = S.obst[k] || [], out = []; for (let i = 0; i < 9000 && out.length < n; i++) { const x = lerp(x0, x1, r()), z = lerp(z0, z1, r()); if (avoid.some(([a, b, c, d]) => x > a - rad && x < b + rad && z > c - rad && z < d + rad)) continue; if (O.some(([a, b, c, d]) => { const dx = Math.max(a - x, 0, x - b), dz = Math.max(c - z, 0, z - d); return dx * dx + dz * dz < rad * rad; })) continue; if ([...out, ...taken].every(p => Math.hypot(p[0] - x, p[1] - z) > gap)) out.push([x, z, 0]); } return out; };
  // first-person hands: one solid rounded block each with a chunky cuff and sleeve, as in every Short
  const povArm = (sl = '#e6dcc4', sk0 = '#dca882') => { const G = G3(), sk = M(sk0, 0.7); at(mesh(rbox(0.15, 0.15, 0.2, 0.035), sk), 0, 0, 0, G); at(mesh(rbox(0.142, 0.138, 0.1, 0.03), sk), 0, 0, 0.13, G); at(mesh(rbox(0.188, 0.184, 0.08, 0.022), M(shade(sl, -0.07), 0.92)), 0, 0, 0.2, G); at(mesh(rbox(0.172, 0.168, 0.56, 0.035), M(sl, 0.93)), 0, 0, 0.48, G); for (const z of [0.36, 0.52]) at(mesh(rbox(0.175, 0.172, 0.014, 0.006), M(shade(sl, -0.1), 0.95), { cast: false }), 0, 0, z, G); return G; };
  const POVL = prop('POVL', povArm(), true), POVR = prop('POVR', povArm(), true);
  const _zv = V(0, 0, 1);
  const camP = (x, y, z) => camera.localToWorld(V(x, y, z));
  const hand = (O, p, elbow, roll = 0, sc = 0.78) => { O.visible = true; O.position.copy(p); O.scale.setScalar(sc); const d = elbow.clone().sub(p).normalize(); const up = V(0, 1, 0).applyQuaternion(camera.quaternion), x = up.clone().cross(d).normalize(), y = d.clone().cross(x); O.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, d)); if (roll) O.rotateZ(roll); };
  const HAM = prop('HAM', (() => { const G = G3(), st = M('#5c6064', 0.45, { metal: 0.5 }); at(mesh(cyl(0.021, 0.025, 0.98, 9), M('#a8794a', 0.75)), 0, 0.42, 0, G); at(mesh(rbox(0.13, 0.13, 0.27, 0.018), st), 0, 0.87, 0, G); for (const s of [-1, 1]) at(mesh(rbox(0.144, 0.144, 0.035, 0.012), M('#8a8e92', 0.35, { metal: 0.6 })), 0, 0.87, s * 0.125, G); at(mesh(cyl(0.03, 0.03, 0.03, 9), M('#3a2a1c', 0.8)), 0, 0.945, 0, G); return G; })(), true);
  const LAN = many('LAN', 2, () => lantern(), true), TOR = many('TOR', 4, () => torch(), true), CLA = many('CLA', 3, () => { const G = G3(); oilLamp(G, 0, 0, 0, 0, 1.25); return G; }, true);
  const STONE = prop('STONE', wheelDoor(GATE.r, GATE.th)), LEVER = prop('LEVER', (() => { const G = G3(); at(mesh(cyl(0.028, 0.034, 1.7, 8), M('#7a5636', 0.8)), 0, 0, 0, G); return G; })(), true);
  const PICK = prop('PICK', (() => { const G = G3(); at(mesh(cyl(0.02, 0.024, 0.72, 8), M('#a8794a', 0.75)), 0, 0.2, 0, G); const h = at(mesh(rbox(0.06, 0.06, 0.24, 0.012), M('#5c6064', 0.45, { metal: 0.5 })), 0, 0.53, 0.05, G); void h; at(mesh(new THREE.ConeGeometry(0.035, 0.15, 4), M('#5c6064', 0.45, { metal: 0.5 })), 0, 0.53, 0.24, G).rotation.x = Math.PI / 2; return G; })(), true);
  const LADLE = prop('LADLE', (() => { const G = G3(); at(mesh(cyl(0.014, 0.014, 0.62, 7), M('#8e6844', 0.8)), 0, 0, 0, G); at(mesh(cyl(0.05, 0.035, 0.05, 10), M('#8e6844', 0.8)), 0, -0.31, 0, G); return G; })(), true);
  const PINM = prop('PINM', (() => { const G = G3(), r = M('#c4302a', 0.35); at(mesh(new THREE.ConeGeometry(0.012, 0.07, 10), M('#c9cdd1', 0.3, { metal: 0.7 })), 0, 0.035, 0, G).rotation.x = Math.PI; at(mesh(ico(0.03, 2), r), 0, 0.09, 0, G); return G; })(), true), RING = prop('RING', (() => { const G = G3(); const o = at(mesh(new THREE.TorusGeometry(1, 0.02, 5, 48), new THREE.MeshBasicMaterial({ color: '#c4302a', transparent: true, opacity: 1, fog: false }), { cast: false }), 0, 0, 0, G); o.rotation.x = Math.PI / 2; G.userData.m = o.material; return G; })(), true);
  const BUCK = prop('BUCK', (() => { const G = G3(); at(mesh(cyl(0.17, 0.13, 0.26, 12), M('#7a5636', 0.85)), 0, 0, 0, G); for (const y of [-0.07, 0.08]) at(mesh(cyl(0.166 + y * 0.12, 0.162 + y * 0.12, 0.022, 12), M('#3a342e', 0.5)), 0, y, 0, G); at(mesh(cyl(0.15, 0.15, 0.01, 12), M('#3f7484', 0.15)), 0, 0.126, 0, G); at(mesh(new THREE.TorusGeometry(0.16, 0.009, 5, 16, Math.PI), M('#3a342e', 0.5)), 0, 0.12, 0, G); at(mesh(cyl(0.013, 0.013, 24, 6), M('#c9ad78', 0.95)), 0, 12.28, 0, G); return G; })(), true);

  // the walled-up gap: loose blocks that can be knocked through, one by one
  const BZ = CEL.zw - 0.21, BL = CEL.blocks.map((b, i) => { const g = G3(); at(mesh(rbox(b.w, b.h, 0.36, 0.02), new THREE.MeshStandardMaterial({ map: R.t2, bumpMap: R.t2, bumpScale: 1.4, roughness: 0.95, color: ['#efe0c4', '#d8c4a2', '#f6e8cc', '#cdb592'][i % 4] })), 0, 0, 0, g); { const o = g.children[0], uv = o.geometry.attributes.uv; for (let j = 0; j < uv.count; j++) uv.setXY(j, uv.getX(j) * 0.14 + hsh(i, 1), uv.getY(j) * 0.14 + hsh(i, 2)); } return prop('BL' + i, g, true); });
  const BR = CEL.blocks.map((b, i) => { const row = Math.floor(b.y / (CEL.hole[3] / 6)); if (i < 4) return { row, x: [-0.95, -0.42, 0.36, 0.86][i], y: b.h / 2, z: -2.02 + 0.22 * hsh(i, 6), ry: (hsh(i, 7) - 0.5) * 1.2 }; const j = i - 4, c = j % 3, r = Math.floor(j / 3); if (r > 4) return { row, x: -0.28 + 0.5 * c, y: b.h * 1.5 + 0.01, z: -3.5 - 0.45 * c, ry: 0.5 - 0.6 * c }; return { row, x: -0.5 + 0.5 * c + 0.05 * (hsh(i, 8) - 0.5), y: b.h / 2, z: -3.24 - r * 0.42 + 0.06 * (hsh(i, 9) - 0.5), ry: (hsh(i, 7) - 0.5) * 0.7 }; });
  const wallState = (fall, t) => BL.forEach((o, i) => { const b = CEL.blocks[i], q = BR[i], t0 = fall(q.row, i), u = t0 === null ? 0 : clamp((t - t0) / (0.46 + 0.1 * hsh(i, 4))), e = u * u; o.visible = true; o.scale.setScalar(1); o.position.set(lerp(b.x, q.x, u), lerp(b.y, q.y, e) + 0.28 * u * (1 - u), lerp(BZ, q.z, u)); const n = (i % 2 ? 1 : -1) * (i % 3 ? 1 : 2); o.rotation.set(n * Math.PI * u, q.ry * u, 0); });
  const SOLID = () => null, OPEN = () => -9;

  // ================= PEOPLE =================
  const pickPose = (kd, i, lvl) => kd === 'sit' ? (i % 2 ? 'floor' : 'floor2') : kd === 'kb' ? 'bench' : kd === 'pri' ? 'bless' : kd.startsWith('fam') ? (kd === 'fam1' ? 'floor2' : 'floor') : lvl === 7 && kd !== 'k' ? 'pray' : ['stand', 'talk', 'reach', 'cross', 'talk'][Math.floor(hsh(i, 21) * 5)];
  const pickKey = (kd, i) => ({ m: MK[(i * 5 + 1) % 6], w: WK[(i * 5 + 2) % 6], k: KK[i % 3], kb: KK[(i + 1) % 3], pri: 'pri', sit: i % 2 ? MK[(i * 7) % 6] : WK[(i * 7 + 1) % 6], fam0: 'v0', fam1: 'w0', fam2: 'k0' }[kd]);
  const FOLK = Array.from({ length: 9 }, (_, k) => { const G = prop('FOLK' + k, G3(), true); G.userData.f = []; return G; });
  SPOTS.forEach(([x, y, z, yw, kd, lvl], i) => { const p = pickPose(kd, i, lvl), f = fig(pickKey(kd, i), POSES[p], p), G = FOLK[lvl + 1]; f.position.set(x, y + 0.004, z); f.rotation.y = yw; f.scale.setScalar(kd[0] === 'k' ? 0.72 : 0.96); f.userData.b = [y + 0.004, yw, hsh(i, 3) * 6, p.startsWith('floor') || p === 'bench' ? 'stand' : p]; G.add(f); G.userData.f.push(f); });
  const gentle = (G, t) => { G.visible = true; for (const f of G.userData.f) { const [y, r, ph, p] = f.userData.b, k = p === 'stand' ? 0.35 : 1; f.position.y = y + 0.014 * k * Math.abs(Math.sin(t * 2.6 + ph)); f.rotation.y = r + 0.13 * k * Math.sin(t * 1.3 + ph); } };
  const TOWN = crowd('TOWN', [[-1.6, -0.35], [2.6, -2.6], [-2.4, -5.2], [2.2, -9.0], [-1.2, -12.5], [1.4, -16.5], [-2.8, -15.4], [3.1, -14.2], [-0.6, -20.4], [1.1, -23.2], [-3.4, -21.8]].map(p => [...p, 0]), (x, z, i) => [0.9, -1.2, 1.4, -0.4, 0.2, 2.9, 1.0, -1.5, 0.3, -0.8, 1.2][i], ['stand', 'talk', 'walkA', 'cross', 'walkB'], 3, VK);
  const TOPV = crowd('TOPV', [[4.1, -3.6], [-9.0, -4.2], [10.9, -1.0], [-11.4, -1.0], [2.2, -4.9], [-10.0, -9.5], [8.3, -8.6], [15.2, -0.62], [-15.0, -0.62], [0.9, -9.0]].map(p => [...p, 0.232]), (x, z, i) => [-0.6, 0.8, -1.0, 0.9, 2.2, 0.3, -0.7, -1.2, 1.1, 0.2][i], ['stand', 'talk', 'cross', 'walkA'], 5, VK);
  const HR = [[1.0, -4.9], [-3.0, -5.6], [4.6, -5.9], [-5.6, -11], [2.0, -10.6]], HSIT = HR.flatMap(([x, z], i) => [[x - 1.12, z + 0.08, 0.022], [x + 1.18, z - 0.06, 0.022], ...(i % 2 ? [] : [[x + 0.05, z - 1.22, 0.022]])]);
  const SITS = crowd('SITS', HSIT, (x, z) => { const c = HR.map(q => [Math.hypot(q[0] - x, q[1] - z), q]).sort((a, b) => a[0] - b[0])[0][1]; return Math.atan2(c[0] - x, c[1] - z); }, ['floor', 'floor2'], 2, CK);
  const HALLC = crowd('HALLC', freePts('hall', 46, -6.9, 6.9, -17.4, -2.0, 77, 0.98, 0.44, [[-1.5, 1.5, -3.0, 0], [-1.2, 3.2, -6.9, -3.6], [-4.7, -1.3, -6.6, -4.6], [2.9, 6.3, -7.6, -5.0], [-7.3, -3.9, -12, -10], [0.3, 3.7, -12.3, -9.6]], HSIT), (x, z, i) => -x * 0.1 + (hsh(i, 14) - 0.5) * 3.2, ['stand', 'talk', 'cross', 'reach', 'talk', 'walkA'], 7, CK);
  const CHC = crowd('CHC', [...freePts('church', 9, -1.75, -0.82, -10.2, -4.1, 21, 0.86, 0.26), ...freePts('church', 9, 0.82, 1.75, -10.2, -4.1, 22, 0.86, 0.26), ...freePts('church', 5, -4.9, -2.5, -9.1, -6.8, 23, 0.95, 0.4), ...freePts('church', 5, 2.5, 4.9, -9.1, -6.8, 24, 0.95, 0.4)], (x, z, i) => Math.PI + x * 0.12 + (hsh(i, 31) - 0.5) * 0.5, ['pray', 'stand', 'pray', 'pray'], 4, CK);

  // ================= LAMPS =================
  const flames = (set, t, { s = 1, lo = -99, near = null, R = 1e9, g = 1 } = {}) => { (FL[set] || []).forEach((p, i) => { if (p.y < lo || (near && p.distanceTo(near) > R)) return; const k = 1 + 0.12 * Math.sin(t * 9 + i * 2.1) + 0.06 * Math.sin(t * 17 + i); spr(3, p.clone().add(V(0.004 * Math.sin(t * 6 + i), 0.028 * s, 0)), 0.05 * s, 0.11 * s * k, '#ffdf9a', 1); spr(2, p.clone().add(V(0, 0.03 * s, 0.02)), 0.62 * s * g, 0.62 * s * g, '#ffb050', 0.3 * k); }); };
  // light from whichever lamps are close to a point; it fades to nothing with distance, so no lamp ever pops on
  const lampsNear = (set, c, R, I0, { lo = -99, from = 0, n = 6, up = 0.12, fwd = 0.25, dist = 7 } = {}) => { const I = I0 * 0.72; const q = (FL[set] || []).filter(p => p.y >= lo).map(p => [p.distanceTo(c), p]).filter(p => p[0] < R).sort((a, b) => a[0] - b[0]).slice(0, n - from); q.forEach(([d, p], i) => { const k = 1 - d / R; lamp(from + i, p.clone().add(V(0, up, fwd)), '#ffbe78', I * k * (2 - k), dist, 1.4); }); };
  const heads = (set, t) => (ANIM[set] || []).forEach((o, i) => { const h = o.userData.head; if (h) { h.rotation.x = 0.16 * Math.sin(t * 1.7 + i * 1.9) + (i % 3 === 0 ? 0.25 * Math.max(0, Math.sin(t * 2.6 + i)) : 0); h.rotation.y = 0.22 * Math.sin(t * 0.9 + i * 2.3); } });
  const dust = (t, t0, c, n, sz, col = '#d8bc90', dur = 1.6, op = 0.5) => { const u = range(t, t0, t0 + dur); if (u <= 0 || u >= 1) return; for (let i = 0; i < n; i++) { const a = hsh(i, 51) * 6.283, r = sz * (0.25 + 1.1 * Math.sqrt(u)) * hsh(i, 52); spr(0, V(c.x + r * Math.cos(a), c.y + r * 0.7 * Math.sin(a) + 0.2 * u, c.z + (hsh(i, 53) - 0.3) * sz * 0.6), sz * (0.5 + u), sz * (0.5 + u), col, op * (1 - u) * (1 - u) * Math.min(1, u * 14), hsh(i, 54) * 6); } };

  // ================= SHOTS =================
  const SHOTS = [
    ['hook', 0, 2.72, t => { hook(t); }],
    ['reveal', 2.72, 5.25, t => { reveal(t); }],
    ['street', 5.25, 8.04, t => { street(t); }],
    ['reno', 8.04, 10.12, t => { reno(t); }],
    ['passage', 10.12, 12.35, t => { passage(t); }],
    ['nar2', 12.35, 14.72, t => { nar2(t); }],
    ['map', 14.72, 16.32, t => { mapShot(t); }],
    ['descend', 16.32, 20.74, t => { descend(t); }],
    ['tunnel', 20.74, 22.24, t => { tunnelShot(t); }],
    ['kitchen', 22.24, 23.04, t => { kitchenShot(t); }],
    ['store', 23.04, 23.98, t => { storeShot(t); }],
    ['well', 23.98, 24.62, t => { wellShot(t); }],
    ['church', 24.62, 26.68, t => { churchShot(t); }],
    ['hall', 26.68, 28.72, t => { hallShot(t); }],
    ['door', 28.72, 32.22, t => { doorShot(t); }],
    ['raid', 32.22, 33.88, t => { raid(t); }],
    ['life', 33.88, 37.92, t => { life(t); }],
    ['crazy', 37.92, 41.44, t => { crazy(t); }],
    ['home', 41.44, 43.2, t => { home(t); }],
    ['last', 43.2, 47.6, t => { last(t); }],
  ];
