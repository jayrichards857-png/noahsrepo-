// The letter posted in Bath in February 1916 that dropped through a London letterbox in 2021. A vertical low-poly documentary Short.
// Every frame is a pure function of time. Only the narrator's mouth follows the narration; nobody else opens their mouth.
import { THREE, clamp, lerp, range, ease, easeOut, easeInOut, rng, V, mesh, box, cyl, ico, at, rbox, mat, shade, createRenderer, mergeGeometries as mergeG } from './engine.js';
import { rest, arm, talk, blink, brows, walk, run, resetLegs, groundSnap, sit, crouch, neutral, frown, kneel, HIP_H, seatRobe, fitFlaps } from './blocky.js';
import { make, fig, LOOKS } from './cast.js';
import { STY, jig, dfig, blend } from './dance.js';
import { buildSets, S, SETS } from './sets.js';
import { M, F, TX, TM, TC, hsh, tex, bake, scatter, speck as speck0, speck } from './kit.js';
import { G3, bx, rb, cy, pl, LT, boardT, rm, newCover, cover } from './land.js';
import { makePuffs } from './tambora.js';
import { rod } from './ships.js';
import { horsePose } from './horse.js';
import { grp, TXT, DS, BR, SER, lathe, papers, chairW } from './g5.js';
import { bigTree, roll as rollW } from './land.js';
import * as LD from './land.js';
import { PB, pillarBox, tram as tramM } from './bath.js';
import { PR, BT, YR, SO as SOF, mailbag, envStack } from './rooms.js';
import { DR, HL, mp, LINE, CP } from './modern.js';
import * as PO from './post.js';
import * as E from './era.js';
import { initOverlay, updateOverlay, setCaptions, overlayEvents } from './overlay.js';

const FPS = 30, DURATION = 53.6, DISSOLVE = 0.35;
const q = new URLSearchParams(location.search);
const { renderer, scene, camera, composer, camSet } = createRenderer({ ao: q.get('ao') !== '0', fov: 40 });
document.getElementById('stage').prepend(renderer.domElement);
const prevCanvas = document.getElementById('prev'), prevCtx = prevCanvas.getContext('2d');
let AMP = [];
const amp = t => AMP[Math.min(AMP.length - 1, Math.max(0, Math.round(t * FPS)))] || 0;
const mod = (a, n) => ((a % n) + n) % n;

async function init() {
  for (const f of ['400 40px "La Belle Aurore"', '500 40px Rubik', '700 40px Rubik', '800 40px Rubik', 'italic 600 40px "Playfair Display"', '600 40px "Playfair Display"', '700 40px "Playfair Display"', '800 40px "Playfair Display"', 'italic 600 40px "Playfair Display"', 'italic 700 40px "Playfair Display"']) await document.fonts.load(f);
  await document.fonts.ready;
  AMP = await (await fetch('amp.json')).json();
  setCaptions(await (await fetch('captions.json')).json());
  initOverlay();

  // ================= LIGHT, SKY, FOG =================
  const hemi = new THREE.HemisphereLight('#ffffff', '#444444', 1); scene.add(hemi);
  const key = new THREE.DirectionalLight('#ffffff', 2); key.castShadow = true;
  key.shadow.mapSize.set(4096, 4096); key.shadow.bias = -0.0003; key.shadow.normalBias = 0.03; key.shadow.radius = 3;
  scene.add(key, key.target);
  const skyMat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: new THREE.Color('#000') }, mid: { value: new THREE.Color('#000') }, bottom: { value: new THREE.Color('#000') }, glowDir: { value: V(0, 0, -1) }, glowC: { value: new THREE.Color('#000') }, clouds: { value: 0 }, cloudC: { value: new THREE.Color('#fff') }, cloudS: { value: new THREE.Color('#999') }, ctime: { value: 0 } },
    vertexShader: 'varying vec3 vp; void main(){ vp = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: `uniform vec3 top; uniform vec3 mid; uniform vec3 bottom; uniform vec3 glowDir; uniform vec3 glowC; uniform float clouds; uniform vec3 cloudC; uniform vec3 cloudS; uniform float ctime; varying vec3 vp;
      float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y); }
      float fbm(vec2 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++) { s += a * n2(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; } return s; }
      void main(){ float y = vp.y; vec3 c = y > 0.0 ? mix(mid, top, smoothstep(0.0, 0.55, y)) : mix(mid, bottom, smoothstep(0.0, -0.3, y));
        float s = max(0.0, dot(normalize(vp), normalize(glowDir))); c += glowC * (pow(s, 3.0) * 0.9 + pow(s, 14.0) * 0.6) * smoothstep(-0.1, 0.25, y + 0.15);
        if (clouds > 0.0 && y > 0.0) { vec2 uv = vp.xz / (y + 0.08) * 0.75 + vec2(ctime * 0.004, ctime * 0.0015); float d = fbm(uv) * 0.8 + fbm(uv * 0.35 + 3.1) * 0.35;
          float th = 0.86 - 0.4 * clouds, cov = smoothstep(th, th + 0.07, d) * smoothstep(0.0, 0.1, y);
          vec2 sd = normalize(glowDir.xz + vec2(1e-4)); float lit = clamp(0.62 + (fbm(uv - sd * 0.1) - fbm(uv + sd * 0.1)) * 3.5 + (d - th) * 1.6, 0.0, 1.0);
          vec3 cc = mix(cloudS, cloudC, lit); cc = mix(cc, mid, smoothstep(0.2, 0.0, y) * 0.45); c = mix(c, cc, cov); }
        gl_FragColor = vec4(c, 1.0); }` });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(3000, 32, 16), skyMat); sky.renderOrder = -10; sky.frustumCulled = false; sky.userData.noAO = true; sky.userData.noClip = true; scene.add(sky);
  const env = ({ top = '#000', mid = '#000', bottom = '#000', fog = null, hemiC = ['#ffffff', '#444444', 0.5], keyC = ['#ffffff', 2], dir = V(0.4, 1, 0.3), focus = V(0, 0, 0), size = 30, exposure = 1, ao = true, near = 0.28, far = 3000, glowC = '#000', glowDir = V(0, 0.1, -1), clouds = 0, cloudC = '#ffffff', cloudS = '#a0aab8', nbias = 0.03 }) => {
    camera.near = near; camera.far = far; camera.updateProjectionMatrix(); sky.scale.setScalar((far * 0.8) / 3000);
    skyMat.uniforms.top.value.set(top); skyMat.uniforms.mid.value.set(mid); skyMat.uniforms.bottom.value.set(bottom); skyMat.uniforms.glowDir.value.copy(glowDir).normalize(); skyMat.uniforms.glowC.value.set(glowC); skyMat.uniforms.clouds.value = clouds; skyMat.uniforms.cloudC.value.set(cloudC); skyMat.uniforms.cloudS.value.set(cloudS);
    if (fog) { if (!scene.fog) scene.fog = new THREE.Fog('#000', 1, 2); scene.fog.color.set(fog[0]); scene.fog.near = fog[1]; scene.fog.far = fog[2]; } else scene.fog = null;
    hemi.color.set(hemiC[0]); hemi.groundColor.set(hemiC[1]); hemi.intensity = hemiC[2];
    key.shadow.normalBias = nbias; key.color.set(keyC[0]); key.intensity = keyC[1]; key.visible = keyC[1] > 0;
    key.target.position.copy(focus); key.position.copy(focus).addScaledVector(dir.clone().normalize(), 400);
    const c = key.shadow.camera; c.left = -size; c.right = size; c.top = size; c.bottom = -size; c.near = 1; c.far = 900; c.updateProjectionMatrix();
    renderer.toneMappingExposure = exposure;
    if (composer.aoPass) composer.aoPass.enabled = ao;
  };
