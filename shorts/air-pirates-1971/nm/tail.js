  const SOUR = ['board', 'exhibit'];
  const smile = P => { P.smile.visible = true; P.open.visible = false; P.smile.scale.set(0.95, 0.6, 0.6); P.smile.rotation.z = Math.PI; };
  const SM0 = CAST.map(P => [P.smile.position.y, P.smile.rotation.z]);
  const JUDGES = [C.judge, C.u0, C.u1, C.u2], HAPPY = ['hook', 'studio', 'press', 'rack', 'street', 'parody', 'film'];
  const applyShot = (sh, t) => {
    CAST.forEach((P, i) => { P.root.visible = false; P.root.scale.setScalar(1); P.root.rotation.order = 'XYZ'; P.eyes.forEach(e => e.scale.y = 1); if (P.neck) P.neck.rotation.set(0, 0, 0); if (P !== C.nar) { P.smile.position.y = SM0[i][0]; P.smile.rotation.z = SM0[i][1]; } });
    hideAll(); sh[3](t);
    CAST.forEach(P => { if (!P.root.visible || P === C.nar) return; if (SOUR.includes(sh[0]) || JUDGES.includes(P)) frown(P); else if (HAPPY.includes(sh[0])) smile(P); else neutral(P); });
    if (window.CAM) cam(V(...window.CAM[0]), V(...window.CAM[1]), window.CAM[2] || 40);
    { const fw = V(0, 0, 0), d = V(0, 0, 0); camera.getWorldDirection(fw); for (const s of [...NRM, ...GLOW]) if (s.visible && s.scale.x > 0.4) { const z = d.copy(s.position).sub(camera.position).dot(fw), k = clamp((z - 0.6) / 1.6); s.material.opacity *= k * k * (3 - 2 * k); if (k <= 0) s.visible = false; } }   // mist thins out near the lens, so nothing pops
    sky.position.copy(camera.position); skyMat.uniforms.ctime.value = t;
  };
  // dissolves (seconds) into each shot; the rest are straight cuts on the action
  const DISS = { studio: 0.25, press: 0.2, street: 0.25, board: 0.3, file: 0.25, doors: 0.25, exhibit: 0.2, nar2: 0.3, cths: 0.35, bench: 0.3, opinion: 0.2, trace: 0.25, news: 0.2, nar3: 0.35, last: 0.4, film: 0.4 };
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
