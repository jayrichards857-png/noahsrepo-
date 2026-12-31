  const SOUR = ['duel', 'aim', 'cops', 'cell', 'stamp'];
  const SM0 = CAST.map(P => [P.smile.position.y, P.smile.rotation.z]);
  const NSAD = [];
  const HAPPY = ['barS', 'out', 'news', 'clerkS', 'stepsS'];
  const applyShot = (sh, t) => {
    CAST.forEach((P, i) => { P.root.visible = false; P.root.scale.setScalar(1); P.root.rotation.order = 'XYZ'; P.eyes.forEach(e => e.scale.y = 1); if (P.neck) P.neck.rotation.set(0, 0, 0); if (P !== C.nar) { P.smile.position.y = SM0[i][0]; P.smile.rotation.z = SM0[i][1]; } });
    hideAll(); sky.rotation.set(0, 0, 0); sh[3](t);
    CAST.forEach(P => { if (!P.root.visible || P === C.nar) return; if (SOUR.includes(sh[0])) { frown(P); P.smile.scale.y *= 0.4; } else if (HAPPY.includes(sh[0])) smile(P); else neutral(P); });
    { const glum = (P, k) => { frown(P); P.smile.scale.y *= k; }; if (sh[0] === 'judge' || sh[0] === 'bench') glum(C.jg, sh[0] === 'bench' || t > 36.95 ? 0.3 : 0.18); if (sh[0] === 'pockets' && t > 28.2) glum(C.bk, 0.4); if (sh[0] === 'mail' && t > 42.25) glum(C.bk, 0.5); if (sh[0] === 'state' && t > 25.5) glum(C.st, 0.35); if (sh[0] === 'both') { glum(C.bk, 0.4); glum(C.bk2, 0.4); } }
    C.nar.sad.visible = false; if (NSAD.includes(sh[0]) && C.nar.open.visible) { C.nar.open.visible = false; C.nar.sad.visible = true; C.nar.sad.scale.copy(C.nar.open.scale); }
    if (C.nar.root.visible && C.nar.smile.visible) { const g = NSAD.includes(sh[0]); C.nar.smile.rotation.z = g ? 0 : Math.PI; C.nar.smile.position.y = g ? 0.118 : SM0[CAST.indexOf(C.nar)][0]; C.nar.smile.scale.set(0.7, g ? 0.34 : 0.4, 0.6); }   
    if (window.CAM) cam(V(...window.CAM[0]), V(...window.CAM[1]), window.CAM[2] || 40);
    { const fw = V(0, 0, 0), d = V(0, 0, 0); camera.getWorldDirection(fw); for (const s of [...NRM, ...GLOW]) if (s.visible && s.scale.x > 0.4) { const z = d.copy(s.position).sub(camera.position).dot(fw), k = clamp((z - 0.6) / 1.6); s.material.opacity *= k * k * (3 - 2 * k); if (k <= 0) s.visible = false; } }   // mist thins out near the lens, so nothing pops
    sky.position.copy(camera.position); skyMat.uniforms.ctime.value = t;
  };
  // dissolves (seconds) into each shot; the rest are straight cuts on the action
  const DISS = { out: 0.34 };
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
  S.slots = S.slots || {}; window.DBG = { S, THREE, C, camera, SHOTS, PROPS, ANIMALS: {}, scene, renderer, composer };
  window.DURATION = DURATION;
  window.ready = true;
}
init().catch(e => { console.error(e); window.initError = String(e && e.stack || e); });
