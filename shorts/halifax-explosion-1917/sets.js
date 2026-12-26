// All the sets, built once and switched on and off per shot.
import { THREE, makeTextures } from './kit.js';
import { bitTextures } from './bits.js';
import { landTextures } from './land.js';
import { buildHarbour } from './halifax.js';
import { desk, station, storm, highway, common, modern } from './boston.js';
import { room, family, telegraph, hold, chart, town } from './places.js';
export const S = {};
export const SETS = ['harb', 'fam', 'hold', 'chart', 'town', 'desk', 'station', 'storm', 'hwy', 'common'];
export async function buildSets(scene) { S.root = new THREE.Group(); scene.add(S.root); makeTextures(); bitTextures(); landTextures(); buildHarbour(S); room(S); telegraph(S); family(S); hold(S); chart(S); town(S); desk(S); station(S); storm(S); highway(S); common(S); modern(S); for (const k of SETS) S[k].visible = false; }
