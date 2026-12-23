  const GLAD = ['recovered', 'back', 'modern'], GRIMS = ['steal', 'thief', 'arrest'];
  const smile = P => { P.smile.visible = true; P.open.visible = false; P.smile.scale.set(0.95, 0.6, 0.6); P.smile.rotation.z = Math.PI; };
  const SM0 = CAST.map(P => [P.smile.position.y, P.smile.rotation.z]);
  const applyShot = (sh, t) => {
    CAST.forEach((P, i) => { P.root.visible = false; P.root.scale.setScalar(1); P.root.rotation.order = 'XYZ'; P.eyes.forEach(e => e.scale.y = 1); if (P.neck) P.neck.rotation.set(0, 0, 0); if (P !== C.nar) { P.smile.position.y = SM0[i][0]; P.smile.rotation.z = SM0[i][1]; } });
    hideAll(); sh[3](t);
    CAST.forEach(P => { if (!P.root.visible) return; fitFlaps(P); if (P === C.nar) return; if (GLAD.includes(sh[0])) smile(P); else if (GRIMS.includes(sh[0]) && P === C.per || (sh[0] === 'arrest' && P === C.perS) || (sh[0] === 'gone' && [C.g0, C.g1, C.bero].includes(P)) || (sh[0] === 'nar1' && P === C.g0)) frown(P); else neutral(P); });
    if (window.CAM) cam(V(...window.CAM[0]), V(...window.CAM[1]), window.CAM[2] || 40);
    sky.position.copy(camera.position); skyMat.uniforms.ctime.value = t;
  };
  // dissolves (seconds) into each shot; the rest are straight cuts on the action
const DISS = { gone: 0.22, steal: 0.35, out: 0.3, nar1: 0.35, thief: 0.35, mug: 0.25, work: 0.35, plan: 0.3, hidden: 0.35, years: 0.35, map: 0.35, hotel: 0.35, recog: 0.2, face: 0.2, phone: 0.3, arrest: 0.3, recovered: 0.35, nar2: 0.35, fame: 0.4, back: 0.4, modern: 0.5 };
  window.renderFrame = tIn => {
    const t = Math.min(tIn, DURATION - 1 / FPS);
    const i = SHOTS.findIndex(s => t >= s[1] && t < s[2]), sh = SHOTS[Math.max(0, i)], dz = DISS[sh[0]] || 0;
    const prevShot = dz && i > 0 && t < sh[1] + dz ? SHOTS[i - 1] : null;
    if (prevShot) { applyShot(prevShot, t); composer.render(); prevCtx.clearRect(0, 0, 1080, 1920); prevCtx.drawImage(renderer.domElement, 0, 0); prevCanvas.style.opacity = 1 - ease(range(t, sh[1], sh[1] + dz)); }
    else prevCanvas.style.opacity = 0;
    applyShot(sh, t);
    composer.render();
    updateOverlay(t, PINOUT); { const k = ease(range(t, PRINT[0], PRINT[0] + 0.3)); const on = k > 0.01 && t < sh[2] && sh[0] === 'recovered'; renderer.domElement.style.filter = on ? `blur(${(6 * k).toFixed(2)}px) brightness(${(1 - 0.35 * k).toFixed(3)})` : ''; renderer.domElement.style.transform = on ? `scale(${1 + 0.03 * k})` : ''; }
  };
  // stills used as photographs inside the film (toned by prints.py): two police portraits and the homecoming
  window.renderView = (name, w, h) => { CAST.forEach(P => P.root.visible = false); hideAll(); renderer.setSize(w, h); camera.aspect = w / h; if (name === 'album') { recovered(36.6); cam(V(0.1, 1.5, 4.35), V(0, 1.42, 0), 38); } else { look(L.SHOPL, { focus: V(0, 1, 0), size: 4, top: '#b8b0a0', mid: '#b8b0a0', bottom: '#b8b0a0', fog: null, dir: V(-0.5, 0.6, 0.9), hemiC: ['#ffffff', '#8a8078', 1.2] }); const P = C.perM; stand(P, 0, 0, name === 'mug1' ? Math.PI / 2 : 0); neutral(P); cam(V(0, 1.45, 3.2), V(0, 1.38, 0), 24); } CAST.forEach(P => { if (P.root.visible) { fitFlaps(P); neutral(P); } }); sky.position.copy(camera.position); renderer.setRenderTarget(null); renderer.render(scene, camera); return renderer.domElement.toDataURL('image/png'); };
  window.overlayEvents = overlayEvents;
  window.DBG = { S, C, camera, SHOTS, PROPS, ANIMALS: {}, scene, renderer, composer };
  window.DURATION = DURATION;
  window.renderFrame(0);
  window.ready = true;
}
init().catch(e => { console.error(e); window.initError = String(e && e.stack || e); });
