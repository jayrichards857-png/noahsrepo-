
  // ================= MORE PROPS =================
  // the viewer's own arms in forbidden cloth: puffed purple silk slashed with gold, lace at the wrist
  const sleeve = (s, coins) => { const G = G3(), silk = M('#5e1f86', 0.42), dk = M('#4a1670', 0.5), au = M('#e0b44a', 0.35, { metal: 0.5 }), ln = M('#fbf7ec', 0.9), sk = M('#efc6a0', 0.7), A = at(G3(), 0, 0, 0, G); A.rotation.set(0.2, -0.16 * s, 0); at(mesh(rbox(0.15, 0.14, 0.24, 0.04), silk), 0, -0.02, 0.2, A); at(mesh(rbox(0.215, 0.2, 0.36, 0.075), silk), 0, -0.03, 0.46, A); for (const z of [0.115, 0.3]) at(mesh(rbox(0.166, 0.156, 0.022, 0.01), au), 0, -0.02, z, A); for (let i = 0; i < 3; i++) at(mesh(rbox(0.02, 0.012, 0.24, 0.005), au), -0.06 + i * 0.06, 0.071, 0.46, A); for (let i = 0; i < 2; i++) at(mesh(rbox(0.012, 0.014, 0.13, 0.005), dk), -0.035 + i * 0.07, 0.049, 0.21, A);
    for (let i = 0; i < 14; i++) { const a = i / 14 * 6.283, p = at(mesh(rbox(0.05, 0.014, 0.075, 0.006), ln, { cast: false }), Math.cos(a) * 0.088, Math.sin(a) * 0.082 - 0.012, 0.065, A); p.rotation.set(0, 0, a + Math.PI / 2); p.rotateX(0.35); }
    at(mesh(rbox(0.125, coins ? 0.055 : 0.1, 0.14, 0.03), sk), 0, 0, -0.03, G); const th = at(mesh(rbox(0.045, 0.045, 0.1, 0.018), sk), -s * 0.078, coins ? 0.02 : 0.02, -0.035, G); th.rotation.y = s * 0.35; at(mesh(rbox(0.12, coins ? 0.04 : 0.075, 0.075, 0.02), sk), 0, coins ? 0.004 : -0.012, -0.115, G).rotation.x = coins ? 0.15 : -0.35; at(mesh(new THREE.TorusGeometry(0.02, 0.006, 5, 12), au), s * 0.03, coins ? 0.02 : 0.02, -0.11, G).rotation.x = 0.2; if (coins) for (const [x, z, r] of [[-0.025, -0.045, 0.3], [0.028, -0.02, 1.2], [0.012, -0.075, 0]]) at(mesh(cyl(0.02, 0.02, 0.006, 14), M('#cfcdc4', 0.3, { metal: 0.7 })), x, 0.031 + 0.0004 * r, z, G); return G; };
  const POVR = prop('POVR', sleeve(1, false), true), POVL = prop('POVL', sleeve(-1, false), true), POVC = prop('POVC', sleeve(-1, true), true);
  const inCam = (O, x, y, z, rot = [0, 0, 0]) => { O.visible = true; camera.updateMatrixWorld(true); _pm.compose(V(x, y, z), _pq.setFromEuler(_pe.set(...rot)), _ps.setScalar(1)); O.matrix.multiplyMatrices(camera.matrixWorld, _pm); O.matrix.decompose(O.position, O.quaternion, O.scale); };
  const STAFF = many('STAFF', 3, () => { const G = G3(); at(mesh(cyl(0.018, 0.022, 1.75, 8), M('#5a3c26', 0.7)), 0, 0.1, 0, G); at(mesh(ico(0.04, 1), M('#cfa040', 0.35, { metal: 0.6 })), 0, 0.99, 0, G); return G; }, true);
  const PURSE = prop('PURSE', (() => { const G = G3(); at(mesh(ico(0.075, 1), M('#7a4a2a', 0.85)), 0, 0, 0, G).scale.y = 1.1; at(mesh(cyl(0.05, 0.03, 0.05, 10), M('#6a3e22', 0.85)), 0, 0.09, 0, G); at(mesh(new THREE.TorusGeometry(0.032, 0.008, 5, 12), M('#cfa040', 0.4)), 0, 0.07, 0, G).rotation.x = Math.PI / 2; return G; })(), true);
  const TABLET = prop('TABLET', (() => { const G = G3(); at(mesh(box(0.24, 0.32, 0.02), M('#5a3c26', 0.8)), 0, 0, 0, G); at(mesh(box(0.2, 0.28, 0.006), M('#f2e8cf', 0.95)), 0, 0, 0.013, G); for (let i = 0; i < 9; i++) at(mesh(box(0.15 - 0.05 * hsh(i, 3), 0.007, 0.003), M('#3a2a1c', 0.9)), -0.015, 0.11 - i * 0.026, 0.0175, G); return G; })(), true);
  const QUILL = many('QUILL', 2, () => { const G = G3(); const q3 = at(mesh(box(0.008, 0.22, 0.035), M('#f6f1e2', 0.9)), 0, 0.09, 0, G); void q3; return G; }, true);
  const BLOCK = prop('BLOCK', (() => { const G = G3(); for (const [w, h, y, c] of [[1.7, 0.2, 0.1, '#7a5636'], [1.3, 0.2, 0.3, '#85603e']]) { at(mesh(box(w, h, w * 0.8), M(c, 0.9)), 0, y, 0, G); for (let i = 1; i < 5; i++) at(mesh(box(0.014, 0.012, w * 0.8 - 0.04), M('#4a3424', 0.9)), -w / 2 + i * w / 5, y + h / 2 + 0.001, 0, G); } return G; })());
  const WOOLP = prop('WOOLP', (() => { const G = G3(); for (let i = 0; i < 2; i++) at(mesh(rbox(0.5, 0.075, 0.34, 0.03), M(['#8a7a5c', '#7d6e52'][i], 0.95)), 0, 0.038 + i * 0.076, 0, G); return G; })(), true);

  // ================= SHARED STAGINGS =================
  const LO = S.lanes.lond, CH = S.lanes.cheap, lc = LO.curve, cc = CH.curve;
  const chims = (L2, t, n = 14, col = '#e8e0d4', op = 0.2, z0 = 12, z1 = -60) => { let k = 0; for (const c of L2.chims) { if (k >= n || c.z > z0 || c.z < z1) continue; k++; smoke(c, t, 5, 5.5, 0.75, col, op, k * 7 + 3, V(0.8, 0, 0.2), 0.13); } };
  const HALBH = (i, P, side = 0) => { arm(P, side, -0.62, 0.16); upright(HALB[i], P, side, 0.0, 0); HALB[i].position.y = P.root.position.y + 0.92; };
  const bow = (pts, c) => pts.map(([x, z]) => [x + c(z), z]);
  const mill = (x, z, i) => (hsh(i, 3) < 0.5 ? 0 : Math.PI) + (hsh(i, 4) - 0.5) * 2.4;
  // market crowds: uneven gaps, heights and headings; clear lanes are left where the named people move
  const CR = [[0.6, -25, 3.5]];
  const MKTF = crowd('MKTF', bow(scatterPts(58, -1.62, 1.62, -40, -7.6, 21, 1.02, 1.05, CR), cc), mill, ['stand', 'stand', 'cross', 'stand'], 3);
  const MKTN = crowd('MKTN', bow(scatterPts(8, -1.62, 1.62, -6.6, -4.5, 23, 1.0, 1.0, []), cc), mill, ['stand', 'cross', 'stand'], 5);
  const STRF = crowd('STRF', bow(scatterPts(46, -3.0, 3.0, -44, -5.4, 25, 1.25, 1.3), lc), mill, ['stand', 'stand', 'cross', 'stand'], 4);
  const side2 = (x, z, i) => (x > lc(z) ? -1 : 1) * Math.PI / 2 + (hsh(i, 5) - 0.5) * 0.6;
  const SIDEF = crowd('SIDEF', bow([...scatterPts(52, -3.25, -2.62, -46, 6.5, 41, 0.98, 0.94), ...scatterPts(52, 2.62, 3.25, -46, 6.5, 42, 0.98, 0.94)], lc), side2, ['stand', 'stand', 'cross', 'stand'], 7);
  const keepers = (t, a = 0) => { [['shop', -4.05, 0.35, 1.5], ['b1', 4.2, -1.12, -1.6], ['a3', -4.25, -4.7, 1.3], ['b2', 4.0, -6.2, -1.4]].forEach(([n, x, z, y], i) => { const P = C[n]; stand(P, x, z, y); idle(P, t, i); arm(P, 0, (i === 1 ? -1.35 : -0.95) - 0.2 * Math.sin(t * 1.7 + i * 2), 0.05); P.body.rotation.y = 0.15 * Math.sin(t * 0.8 + i); void a; }); };
  const market = (t, near = true) => { S.useLane('cheap', { market: true }); look(L.SUN, { focus: V(0, 0, -3), size: 24 }); chims(CH, t, 9); sway(MKTF, t, 0.012, 1.3); if (near) sway(MKTN, t, 0.012, 1.3); keepers(t); motes(t, V(0, 2.2, 0), V(6, 3.5, 8), 26, '#ffe8b8', 0.5, 0.03); };
  const reach = (P, i, tg, k = 1, r0) => mixArm(P, i, tg, k, r0);

  // ================= SHOTS =================
  // the hook, through the viewer's eyes: admiring the sleeves, then the law walks up
  const HX = 0.12, HZ = 3.2;
  const pov = (t, cut) => { market(t); const s = ease(range(t, 0.25, 1.45)), P = C.con; { const z = lerp(-3.2, 0.75, s), d = 3.95 * s; stroll(P, HX - 0.05 + 0.05 * (1 - s), z, faceYaw(V(HX, 0, z), V(HX, 0, HZ)), d, { k: 0.85, fade: 1 - ease(range(t, 1.05, 1.5)) }); }
    { const Q = C.con2, s2 = ease(range(t, 0.45, 1.75)); stroll(Q, 1.18, lerp(-2.75, 0.05, s2), -0.28, 2.8 * s2, { k: 0.8, fade: 1 - ease(range(t, 1.35, 1.8)) }); HALBH(0, Q, 1); blink(Q, t, 2); }
    blink(P, t, 1); return P; };
  const folk = t => { [['b0', -1.35, -0.55, 0.5], ['a4', -1.75, -2.05, 0.7], ['b6', 2.05, -3.0, -0.4], ['a2', -1.0, -3.5, 0.2], ['c1', -1.02, 0.35, 0.35]].forEach(([n, x, z, y], i) => { const P = C[n]; stand(P, x, z, y, 0, n[0] === 'c' ? 0.82 : 1); idle(P, t, i * 1.3); const k = ease(range(t, 1.2 + 0.1 * i, 1.7 + 0.1 * i)); lookAt(P, V(HX, 1.55, HZ), 0.3 + 0.7 * k); if (i === 0) { arm(P, 0, lerp(0, -2.2, k), lerp(0.06, -0.38, k)); } if (i === 1) arm(P, 1, lerp(0, -1.35, k), 0.05); }); };
  const SHOTS = [
    ['hook', 0, 2.68, t => { const P = pov(t); folk(t); const pt = ease(range(t, 1.35, 1.75)); arm(P, 1, lerp(-0.2, -0.35, pt), 0.3); reach(P, 0, V(HX - 0.05, 1.28, HZ - 0.75), pt, [-0.2, 0.08]); P.arms[0].sh.rotation.x += 0.07 * Math.sin(t * 9) * pt; P.neck.rotation.set(0.05, 0.06 * Math.sin(t * 2.4), 0.05 * Math.sin(t * 3)); P.body.rotation.x = 0.06 * pt;
      const up = ease(range(t, 0.75, 1.5)); cam(V(HX, 1.62, HZ).add(hold(t, 0.014)).add(V(0, 0, 0.12 * ease(range(t, 1.3, 1.7)))), V(HX + 0.02, lerp(1.2, 1.42, up), -0.6).add(hold(t + 3, 0.03)), 50);
      const dn = ease(range(t, 1.2, 1.7)), b = 0.01 * Math.sin(t * 2.6), tw = Math.sin(t * 2.6) * 0.28 * (1 - dn); inCam(POVR, 0.13 + 0.05 * dn, -0.1 - 0.2 * dn + b, -0.98, [1.0 - 0.1 * dn, 0.12, 0.18 + tw]); inCam(POVL, -0.14 - 0.05 * dn, -0.13 - 0.19 * dn - b, -0.96, [1.0 - 0.1 * dn, -0.12, -0.18 + tw * 0.7]); }],
    ['poor', 2.68, 4.72, t => { market(t); const P = C.con; stand(P, -1.12, -0.12, 0.75); const Q = C.con2; stand(Q, -0.3, -2.35, 0.4); HALBH(0, Q, 1); blink(Q, t, 2); const d = 1.02 * (t - 2.4), E = C.earl, x = -1.0 + 0.05, z0 = -0.75; void x; void z0; { const ex = lerp(1.2, -0.05, range(t, 2.5, 4.9)), ez = lerp(-1.95, 0.15, range(t, 2.5, 4.9)), y = Math.atan2(-1.25, 2.1); stroll(E, ex, ez, y, d, { k: 0.62 }); arm(E, 1, -0.55, 0.5); E.neck.rotation.set(-0.12, 0.42, 0); blink(E, t, 3); const lx = ex + 0.92, lz = ez - 0.55; stroll(C.lady1, lx, lz, y, d + 0.3, { k: 0.4 }); C.lady1.neck.rotation.y = 0.25; arm(C.lady1, 0, -0.8, -0.1); arm(C.lady1, 1, -0.8, -0.1); blink(C.lady1, t, 1); }
      const bw = ease(range(t, 2.95, 3.35)) * (1 - 0.6 * ease(range(t, 4.35, 4.8))); P.root.rotation.y = 1.2; P.body.rotation.x = 0.62 * bw; P.neck.rotation.x = 0.25 * bw; arm(P, 0, -0.3 * bw, 0.1 + 0.45 * bw); arm(P, 1, -0.75 * bw, -0.3 * bw); blink(P, t); [['b0', -1.75, -0.75, 0.9], ['a4', -1.6, -2.1, 0.7], ['c1', -1.9, 0.75, 1.4]].forEach(([n, x2, z2, y2], i) => { const R = C[n]; stand(R, x2, z2, y2, 0, n[0] === 'c' ? 0.82 : 1); idle(R, t, i); if (i < 2) { R.body.rotation.x = 0.3 * bw; } lookAt(R, E.root.position.clone().add(V(0, 1.4, 0)), 0.8); });
      const u = ease(range(t, 2.68, 3.2)); cam(V(HX, 1.62, HZ + 0.1).add(hold(t, 0.014)), V(HX - 0.02, lerp(1.12, 1.16, u), -0.4).add(hold(t + 3, 0.025)), 50); inCam(POVC, -0.085, lerp(-0.4, -0.17, easeOut(range(t, 2.6, 3.0))) + 0.006 * Math.sin(t * 3), -0.82, [0.78, -0.1, 0.02 + 0.05 * Math.sin(t * 5)]); }],
    ['who', 4.72, 6.4, t => { S.useLane('lond', {}); look(L.SUN, { focus: V(0, 0, -4), size: 26 }); chims(LO, t, 8); sway(STRF, t, 0.012, 1.3); const P = C.nar, u = range(t, 4.72, 6.6), cp = V(lerp(0.95, 0.4, ease(u)), 1.62, lerp(6.3, 5.5, ease(u))); nar(P, t, V(-0.1, 0, 2.1), cp, [[5.35, 0.55], [6.15, 0.4]], 0);
      stroll(C.a4, 2.0, -5.6 + 2.0 * u, -0.1, 2.0 * u, { k: 0.75 }); blink(C.a4, t); stroll(C.b1, 1.35, 0.5 - 1.9 * u, Math.PI - 0.1, 1.9 * u); stroll(C.a1, -1.35, -4.6 + 2.0 * u, 0.1, 2 * u, { k: 0.75 }); arm(C.a1, 0, -0.9, -0.05); stand(C.a6, 3.0, 0.7, -2.0); cross(C.a6, t); stand(C.c2, -2.3, -0.75, 0.9, 0, 0.84); idle(C.c2, t, 2); stand(C.b3, -3.0, 0.35, 1.9); idle(C.b3, t, 1); arm(C.b3, 0, -1.0, -0.1); stand(C.b5, -2.55, -2.3, 0.6); idle(C.b5, t, 4); stand(C.a5, 3.05, -2.6, -0.7); cross(C.a5, t, 2); dog(-1.55, 0.2 + 0.9 * u, 0.5, t, 0.8); motes(t, V(0, 2, 2), V(5, 3, 5), 22, '#ffe8b8', 0.5, 0.025); lamp(0, V(0.9, 2.1, 4.6), '#fff0d8', 4.5, 6, 1.3); cam(cp.add(hold(t, 0.01)), V(0.05, 1.3, 2.1), 38); }],
    ['map', 6.4, 8.28, t => { S.map.visible = true; look(L.MAPL, { focus: V(0, 0, 0.1), size: 4 }); lamp(0, V(-1.75, 1.0, -0.9), '#ffb060', 3.4 + 0.2 * Math.sin(t * 9), 6, 1.3); lamp(1, V(1.9, 1.0, -1.4), '#ffb060', 2.6, 6, 1.3); S.mapC.forEach((p, i) => flame(p, t, 1.7, i)); const u = easeOut(range(t, 6.2, 8.5)); cam(V(lerp(0.2, 0.04, u), lerp(4.9, 4.25, u), lerp(2.7, 2.2, u)), V(lerp(0.05, 0.04, u), 0, lerp(0.2, 0.06, u)), 42); TOWNS.forEach(([n], i) => { const g = S.slots['pin' + i], t0 = [6.62, 6.9, 7.18, 7.46][i], k = range(t, t0, t0 + 0.13), h = g.userData.home; g.visible = k > 0; g.position.set(h.x, 0.9 * (1 - k * k), h.z); g.scale.setScalar(0.85); project(n, h.clone()); }); }],
    ['law', 8.28, 10.62, t => { law(t); }],
    ['rank', 10.62, 14.78, t => { rank(t); }],
    ['cloth', 14.78, 18.66, t => { shopScene(t); }],
    ['dye', 18.66, 19.6, t => { dyeing(t); }],
    ['flor', 19.6, 22.9, t => { flor(t); }],
    ['goal', 22.9, 25.2, t => { goal(t); }],
    ['mirror', 25.2, 28.44, t => { mirror(t); }],
    ['fine', 28.44, 31.32, t => { fine(t); }],
    ['truth', 31.32, 34.72, t => { truth(t); }],
    ['end', 34.72, 38.01, t => { finale(t); }],
  ];
