// Small shared fittings: painted boards and clocks.
import { THREE, mesh, at, M, tex, cy, grp, TXT, LT } from './g6.js';
export { board, signT } from './albany.js';
const face = () => LT.clk0 || (LT.clk0 = tex(256, 256, (g, a) => { g.fillStyle = '#f6eeda'; g.fillRect(0, 0, a, a); g.translate(128, 128); g.fillStyle = '#2a2018'; for (let i = 0; i < 12; i++) { g.save(); g.rotate(i * Math.PI / 6); g.fillRect(-5, -114, 10, i % 3 ? 14 : 28); g.restore(); } g.rotate(-0.6); g.fillRect(-6, -64, 12, 74); g.rotate(2.3); g.fillRect(-4, -94, 8, 106); }));
export const hangClock0 = (p, x, y, z, ry, r = 0.4, c = '#5a3a24') => { const g = grp(p, x, y, z, ry); cy(g, r + 0.06, r + 0.06, 0.07, c, 0, 0, 0, 26).rotation.x = Math.PI / 2; at(mesh(new THREE.CircleGeometry(r, 26), TXT(face()), { cast: false }), 0, 0, 0.038, g); void M; return g; };
