// The cast of "The Republic of Molossia". The president is a generic stand-in in a self-styled dress uniform
// (a peaked cap, gold buttons and epaulettes, a sash), not a likeness of the real man. Only the narrator ever lip-syncs.
import { makeBlocky } from './blocky.js';
export const LOOKS = {
  nar: { skin: '#f1caa6', hair: 'curly', hairColor: '#6b4124', browColor: '#4a2c18', shirt: '#231b17', sleeves: 'short', pants: '#2c3650', shoes: '#f0f0f0', seed: 11 },
  // the president, today: dark dress uniform, peaked cap with a gold band, gold buttons and epaulettes, a blue sash, black trousers
  kevin: { seed: 801, skin: '#efc6a4', hair: 'short', hairColor: '#8a7a6a', mustache: 'wide', hat: 'peaked', hatColor: '#1a1e2a', bandColor: '#c9a640', shirt: '#1c2436', uniform: '#1c2436', sleeves: 'long', dbl: '#c9a640', epaulettes: '#c9a640', sash: '#2a5aa8', pants: '#14161c', shoes: '#121212' },
  // the same man as a young US Army soldier in West Germany, 1983: olive field uniform, M1 helmet
  kevin83: { seed: 802, skin: '#efc6a4', hair: 'short', hairColor: '#5a4030', hat: 'm1', hatColor: '#4a5236', shirt: '#4e5638', sleeves: 'long', tunic: true, buttons: '#3a3e2a', belt: '#3a3e2a', buckle: '#6a6a5a', pouches: '#454c32', pants: '#4e5638', shoes: '#1a1a1a' },
  sol2: { seed: 803, skin: '#8a5a3c', hair: 'short', hairColor: '#1a1410', hat: 'm1', hatColor: '#4a5236', shirt: '#4e5638', sleeves: 'long', tunic: true, buttons: '#3a3e2a', belt: '#3a3e2a', buckle: '#6a6a5a', pouches: '#454c32', pants: '#4e5638', shoes: '#1a1a1a' },
  // two honour guards of Molossia's little military: khaki uniforms, blue berets
  g1: { seed: 811, skin: '#e8bc98', hair: 'short', hairColor: '#4a3020', hat: 'beret', hatColor: '#2a5aa8', shirt: '#8a7a56', uniform: '#8a7a56', sleeves: 'long', single: '#c9a640', pants: '#6e6248', shoes: '#121212' },
  g2: { seed: 812, skin: '#c89070', hair: 'short', hairColor: '#1e1814', hat: 'beret', hatColor: '#2a5aa8', shirt: '#8a7a56', uniform: '#8a7a56', sleeves: 'long', single: '#c9a640', pants: '#6e6248', shoes: '#121212' },
  // visitors on a tour
  v1: { seed: 821, skin: '#f2d0b4', hair: 'bob', hairColor: '#8a5a2a', shirt: '#c8463a', sleeves: 'short', pants: '#3a4a6a', shoes: '#e8e8e8' },
  v2: { seed: 822, skin: '#d8a880', hair: 'short', hairColor: '#2a2018', hat: 'softcap', hatColor: '#c8b890', visor: '#b8a880', glasses: true, shirt: '#4a7a5a', sleeves: 'short', pants: '#b8a888', shoes: '#5a4a3a' },
  v3: { seed: 823, skin: '#9a6a4a', hair: 'afro', hairColor: '#1a1410', shirt: '#e8c040', sleeves: 'short', pants: '#2a2a30', shoes: '#f0f0f0' },
  // East Berliners on the night of reunification, in autumn coats
  b1: { seed: 831, skin: '#f0cdb0', hair: 'side', hairColor: '#7a5a3a', shirt: '#6a6a72', jacket: '#4a3a2e', sleeves: 'long', pants: '#3a3a40', shoes: '#2a2018' },
  b2: { seed: 832, skin: '#f2d4bc', hair: 'long', hairColor: '#c8a060', shirt: '#7a2a32', jacket: '#3a4a5a', sleeves: 'long', pants: '#2a2a34', shoes: '#2a2018' },
  // the driver of the car on the county road
  drv: { seed: 841, skin: '#e6b894', hair: 'short', hairColor: '#3a2a1e', shirt: '#5a7aa0', sleeves: 'short', pants: '#8a7a60', shoes: '#4a3a2a' },
};
export const make = key => makeBlocky(LOOKS[key]);
