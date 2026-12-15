// The cast. Karl Bushby ages from the young photo (1998, aged 29) to the older photo (2026, aged 57); the in-between
// looks are interpolated (hair from shaggy blond to swept back, the beard from ginger-blond to grey-white, more lines).
// Everyone else is a generic composite. Only the narrator ever lip-syncs.
import { makeBlocky } from './blocky.js';
const SKIN_K = '#e9b48f';
const wet = (o = {}) => ({ shirt: '#2a2f36', sleeves: 'long', pants: '#2a2f36', shoes: '#22262c', hair: 'none', swimcap: '#f07f22', goggles: 'down', ...o });
export const LOOKS = {
  nar: { skin: '#f1caa6', hair: 'curly', hairColor: '#6b4124', browColor: '#4a2c18', shirt: '#231b17', sleeves: 'short', pants: '#2c3650', shoes: '#f0f0f0', seed: 11 },
  // 1998-2002: the young photo — long shaggy blond hair, a scruffy ginger-blond beard, navy long-sleeved top, a pale pendant
  k98: { seed: 101, skin: SKIN_K, hair: 'shaggy', hairColor: '#d4ab5f', highlight: '#ecd28f', browColor: '#a8783c', beard: '#d0a06a', shirt: '#22304f', sleeves: 'long', pants: '#857559', shoes: '#5a4430', pendant: '#efe9dc' },
  // 2006 on the walk (fleece), and on the Bering Strait ice (parka, hood up, goggles pushed up, frost in the beard)
  k06w: { seed: 102, skin: SKIN_K, hair: 'shaggy', hairLen: 0.55, hairColor: '#d1ab64', highlight: '#e6cc8c', browColor: '#a8783c', beard: '#c9a06c', shirt: '#59626b', sleeves: 'long', pants: '#3e4a3c', shoes: '#4a3c2c', wrinkles: 0.2 },
  k06: { seed: 103, skin: SKIN_K, hair: 'none', parka: '#c23a2b', goggles: 'up', gloves: '#1e1e1e', sleeves: 'long', shirt: '#c23a2b', pants: '#262626', shoes: '#3a3a3a', beard: '#d6c2a0', browColor: '#a8783c', wrinkles: 0.2 },
  // 2013 and 2019: hair shorter and combed back, beard greying
  k13: { seed: 104, skin: SKIN_K, hair: 'swept', hairLen: 0.6, hairColor: '#cfab69', highlight: '#e2c68a', browColor: '#a8803e', beard: '#b9a17b', hoodie: '#4f5a3c', shirt: '#d9d4c8', sleeves: 'long', pants: '#3a3a36', shoes: '#4a3c2c', wrinkles: 0.45 },
  k19: { seed: 105, skin: SKIN_K, hair: 'swept', hairLen: 0.8, hairColor: '#d2b274', highlight: '#e6cc93', browColor: '#ae8a4c', beard: '#c3b69e', hoodie: '#2f4f5c', shirt: '#9a9a98', sleeves: 'long', pants: '#2e3238', shoes: '#4a3c2c', wrinkles: 0.65 },
  // 2024: swimming the Caspian (wetsuit, orange cap, goggles), beard grey-blond
  k24: wet({ seed: 106, skin: SKIN_K, beard: '#c8bea9', browColor: '#b08e52', wrinkles: 0.85 }),
  // 2026: the older photo — blond hair swept back, grey-white beard, black zip hoodie with orange trim over a grey T-shirt
  k26: { seed: 107, skin: '#e8b294', hair: 'swept', hairColor: '#d6ba7e', highlight: '#ead49f', browColor: '#b89a62', beard: '#d4d0c7', hoodie: '#1a1a1c', trim: '#e8742a', shirt: '#4a4a4d', sleeves: 'long', pants: '#2a2c30', shoes: '#3a3026', wrinkles: 1 },
  k26s: wet({ seed: 108, skin: '#e8b294', beard: '#d4d0c7', browColor: '#b89a62', wrinkles: 1 }),
  // companions (generic): a walker on the ice with goggles down, a fellow swimmer in a yellow cap
  ice2: { seed: 110, skin: '#e6b89a', hair: 'none', parka: '#2d5f8c', goggles: 'down', gloves: '#1e1e1e', sleeves: 'long', shirt: '#2d5f8c', pants: '#262626', shoes: '#3a3a3a', beard: '#6a5240', browColor: '#5a4030' },
  swim2: wet({ seed: 111, skin: '#eec3a2', swimcap: '#f2d23c', browColor: '#8a6a44' }),
  // his mum (generic): short white hair, glasses, cardigan
  mum: { seed: 120, skin: '#f0caae', hair: 'grey', hairColor: '#e8e4de', browColor: '#c8c2ba', glasses: true, shirt: '#efe6da', jacket: '#8e6a8a', sleeves: 'long', skirt: '#4a4a5c', pants: '#4a4a5c', shoes: '#3a2e2a', wrinkles: 1 },
  driver: { seed: 130, skin: '#c99272', hair: 'short', hairColor: '#2a2220', mustache: 'wide', shirt: '#6a4a3a', sleeves: 'short', pants: '#3a3a40' },
};
export const make = key => makeBlocky(LOOKS[key]);
// the Hull crowd at the homecoming (generic neighbours and well-wishers in autumn coats); seeds keep them stable
const CSKIN = ['#f1caa6', '#e8b896', '#d9a27e', '#c48a66', '#a86c4c', '#8a5a3c', '#f4d2b4', '#e0ae88'];
const CHAIR = [['short', '#3a2a1e'], ['short', '#6a4a2a'], ['grey', '#cfcac2'], ['bob', '#5a3a22'], ['long', '#2a1e16'], ['curly', '#2a1e16'], ['side', '#8a6a3a'], ['bald', '#4a3a2e'], ['long', '#c8a060'], ['bob', '#d8d2c8'], ['afro', '#1e1612'], ['short', '#1e1814']];
const COATS = ['#2c3a52', '#6a2a2a', '#3a4a3a', '#1e1e22', '#8a6a4a', '#4a5a6a', '#7a5a7a', '#c8b89a', '#2a4a5a', '#9a3a2a'];
export function crowd(i) {
  const r = (k) => { const h = Math.sin(i * 91.7 + k * 13.3) * 43758.5453; return h - Math.floor(h); };
  const [hair, hairColor] = CHAIR[Math.floor(r(1) * CHAIR.length)];
  const o = { seed: 300 + i, skin: CSKIN[Math.floor(r(2) * CSKIN.length)], hair, hairColor, shirt: ['#e8e4dc', '#9aa4b0', '#d8c8a8', '#3a3a3a'][Math.floor(r(3) * 4)], jacket: COATS[Math.floor(r(4) * COATS.length)], sleeves: 'long',
    pants: ['#2a3040', '#3a3a3e', '#4a4038', '#1e2028'][Math.floor(r(5) * 4)], shoes: ['#2a2420', '#e8e8e8', '#4a3a2c'][Math.floor(r(6) * 3)] };
  if (r(7) < 0.25 && hair !== 'afro' && hair !== 'long') { o.beanie = ['#c8102e', '#2a2a2a', '#3a5a8a', '#e8c040'][Math.floor(r(8) * 4)]; }
  if (r(9) < 0.25 && hair !== 'long' && hair !== 'bob') o.beard = shadeHair(hairColor);
  if (r(10) < 0.2) o.glasses = true;
  return makeBlocky(o);
}
const shadeHair = c => (c === '#000' ? '#6a5a4a' : c);
