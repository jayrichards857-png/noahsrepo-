  const GLAD = ['end', 'goal', 'dye'], GRIMS = ['law', 'fine'];
  const smile = P => { P.smile.visible = true; P.open.visible = false; P.smile.scale.set(0.95, 0.6, 0.6); P.smile.rotation.z = Math.PI; };
  const SM0 = CAST.map(P => [P.smile.position.y, P.smile.rotation.z]);
  const applyShot = (sh, t) => {
    CAST.forEach((P, i) => { P.root.visible = false; P.root.scale.setScalar(1); P.root.rotation.order = 'XYZ'; P.eyes.forEach(e => e.scale.y = 1); if (P.neck) P.neck.rotation.set(0, 0, 0); if (P !== C.nar) { P.smile.position.y = SM0[i][0]; P.smile.rotation.z = SM0[i][1]; } });
    hideAll(); sh[3](t);
    CAST.forEach(P => { if (!P.root.visible || P === C.nar) return; const k = sh[0], sour = { hook: [C.con, C.con2], poor: [C.con2], cloth: [C.drap, C.maid], flor: [C.offi, C.flad, C.fg1], mirror: t < 26.95 ? [C.mast] : [C.mast, C.app2], fine: [C.magi, C.app2, C.mast, C.con, C.g2], truth: [C.con, C.con2, C.walw], law: [C.con] }[k] || [], glad = { poor: [C.earl, C.lady1], truth: [C.b0, C.a4, C.c0, C.b6], mirror: t < 26.95 ? [C.app2] : [], cloth: [C.gent, C.gentw].concat(t < 16.6 ? [C.maid] : []), rank: [C.queen, C.earl, C.gent, C.lady1, C.gentw] }[k] || []; if (glad.includes(P)) smile(P); else if (sour.includes(P)) frown(P); else if (GLAD.includes(k)) { if (k === 'goal' && ['g0', 'g1', 'con', 'con2'].some(n => C[n] === P)) frown(P); else smile(P); } else if (GRIMS.includes(k) && P !== C.cry) frown(P); else neutral(P); });
    if (window.CAM) cam(V(...window.CAM[0]), V(...window.CAM[1]), window.CAM[2] || 40);
    sky.position.copy(camera.position); skyMat.uniforms.ctime.value = t;
  };
  // dissolves (seconds) into each shot; the rest are straight cuts on the action
  const DISS = { who: 0.35, map: 0.3, law: 0.3, rank: 0.4, cloth: 0.35, dye: 0.2, flor: 0.3, goal: 0.35, mirror: 0.35, fine: 0.3, truth: 0.35, end: 0.45 };
  window.renderFrame = tIn => {
    const t = Math.min(tIn, DURATION - 1 / FPS);
    const i = SHOTS.findIndex(s => t >= s[1] && t < s[2]), sh = SHOTS[Math.max(0, i)], dz = DISS[sh[0]] || 0;
    const prevShot = dz && i > 0 && t < sh[1] + dz ? SHOTS[i - 1] : null;
    if (prevShot) { applyShot(prevShot, t); composer.render(); prevCtx.clearRect(0, 0, 1080, 1920); prevCtx.drawImage(renderer.domElement, 0, 0); prevCanvas.style.opacity = 1 - ease(range(t, sh[1], sh[1] + dz)); }
    else prevCanvas.style.opacity = 0;
    applyShot(sh, t);
    composer.render();
    updateOverlay(t, PINOUT);
  };
  window.overlayEvents = overlayEvents;
  window.DBG = { S, C, camera, SHOTS, PROPS, ANIMALS: {}, scene, renderer, composer };
  window.DURATION = DURATION;
  window.renderFrame(0);
  window.ready = true;
}
init().catch(e => { console.error(e); window.initError = String(e && e.stack || e); });
