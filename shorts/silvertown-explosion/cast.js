// The cast of "The Silvertown Explosion" (19 January 1917). Everyone except the narrator is a generic composite in
// period working-class and uniform dress (flat caps, waistcoats, collarless shirts, shawls and long skirts; firemen in
// brass helmets; a police constable in a custodian helmet; a Red Cross nurse). No likenesses of real people.
// Only the narrator ever lip-syncs.
import { makeBlocky } from './blocky.js';
export const LOOKS = {
  nar: { skin: '#f1caa6', hair: 'curly', hairColor: '#6b4124', browColor: '#4a2c18', shirt: '#231b17', sleeves: 'short', pants: '#2c3650', shoes: '#f0f0f0', seed: 11 },
  // the works: a chemist in a three-piece suit, and process workers in caps, waistcoats and rolled sleeves
  chem: { seed: 201, skin: '#efc6a4', hair: 'side', hairColor: '#2a2018', browColor: '#2a2018', mustache: 'wide', suit: '#3a3a40', tie: '#5a1e22', collar: '#f2efe6', shirt: '#f2efe6', sleeves: 'long', pants: '#3a3a40', shoes: '#1e1a16' },
  w1: { seed: 211, skin: '#f0c8a8', hat: 'flatcap', hatColor: '#4a4238', hair: 'short', hairColor: '#3a2a1e', shirt: '#d8d0bc', vest: '#3a3430', sleeves: 'long', pants: '#3e3a36', shoes: '#2a2018', braces: null },
  w2: { seed: 212, skin: '#e2b08c', hat: 'flatcap', hatColor: '#5a5248', hair: 'short', hairColor: '#1e1814', mustache: 'wide', shirt: '#c8c0ae', vest: '#2a2a2e', sleeves: 'short', pants: '#4a4238', shoes: '#2a2018' },
  w3: { seed: 213, skin: '#f2d0b4', hat: 'flatcap', hatColor: '#3a3a3c', hair: 'short', hairColor: '#6a4a2a', shirt: '#e0d8c4', braces: '#3a2a20', sleeves: 'short', pants: '#3a3a40', shoes: '#2a2018' },
  w4: { seed: 214, skin: '#d9a27e', hat: 'flatcap', hatColor: '#6a5a48', hair: 'short', hairColor: '#2a2018', shirt: '#b8b0a0', vest: '#4a3a30', sleeves: 'long', pants: '#2e2c2a', shoes: '#2a2018' },
  // the street: neighbours in 1917 working-class dress
  r1: { seed: 221, skin: '#f0c8a8', hat: 'flatcap', hatColor: '#3e3832', hair: 'short', hairColor: '#4a3020', mustache: 'wide', shirt: '#d8d0bc', jacket: '#3a3430', sleeves: 'long', pants: '#3a3632', shoes: '#2a2018' },
  r2: { seed: 222, skin: '#f2cdb0', hair: 'grey', hairColor: '#6a4a32', browColor: '#4a3020', scarf: '#5a3a3a', shirt: '#6a5a6a', sleeves: 'long', skirt: '#2e2a30', pants: '#2e2a30', shoes: '#1e1a16' },
  r3: { seed: 223, skin: '#e8b896', hat: 'bowler', hatColor: '#1e1c1a', bandColor: '#121212', hair: 'short', hairColor: '#2a2018', mustache: 'wide', suit: '#2a2a30', collar: '#f2efe6', tie: '#2a2a3a', shirt: '#f2efe6', sleeves: 'long', pants: '#2a2a30', shoes: '#1a1612' },
  r4: { seed: 224, skin: '#d9a888', hair: 'grey', hairColor: '#d8d2c8', browColor: '#b8b0a6', scarf: '#3a4a5a', shirt: '#4a4048', sleeves: 'long', skirt: '#3a3036', pants: '#3a3036', shoes: '#1e1a16', wrinkles: 0.8 },
  r5: { seed: 225, skin: '#f0c8a8', hair: 'bob', hairColor: '#5a3a22', shirt: '#e8e0d0', jacket: '#4a5a4a', sleeves: 'long', skirt: '#2a2e3a', pants: '#2a2e3a', shoes: '#1e1a16' },
  kid: { seed: 226, skin: '#f2cdb0', hat: 'flatcap', hatColor: '#5a4a3a', hair: 'short', hairColor: '#8a5a32', shirt: '#c8bca8', jacket: '#4a3e34', sleeves: 'long', pants: '#3a3430', shoes: '#2a2018' },
  r6: { seed: 227, skin: '#c48a66', hat: 'flatcap', hatColor: '#2e2a26', hair: 'short', hairColor: '#1e1814', shirt: '#c8c0ae', vest: '#2a2a2e', sleeves: 'long', pants: '#34302c', shoes: '#2a2018' },
  // the parlour: a mother and her daughter at tea
  mum: { seed: 231, skin: '#f2cdb0', hair: 'bob', hairColor: '#4a3020', shirt: '#d8ccd8', jacket: '#6a4a5a', sleeves: 'long', skirt: '#2e2a36', pants: '#2e2a36', shoes: '#1e1a16' },
  girl: { seed: 232, skin: '#f4d2b6', hair: 'long', hairColor: '#7a4a2a', shirt: '#e8dcc8', jacket: '#8a3a3a', sleeves: 'long', skirt: '#3a2e2a', pants: '#3a2e2a', shoes: '#1e1a16' },
  // the rescue: firemen in brass helmets, a police constable, a Red Cross nurse
  f1: { seed: 241, skin: '#f0c8a8', hat: 'brass', hair: 'short', hairColor: '#3a2a1e', mustache: 'wide', tunic: true, shirt: '#1e2434', buttons: '#c9a640', belt: '#1a1612', buckle: '#c9a640', sleeves: 'long', pants: '#1e2434', shoes: '#141210' },
  f2: { seed: 242, skin: '#e2b08c', hat: 'brass', hair: 'short', hairColor: '#1e1814', tunic: true, shirt: '#1e2434', buttons: '#c9a640', belt: '#1a1612', buckle: '#c9a640', sleeves: 'long', pants: '#1e2434', shoes: '#141210' },
  f3: { seed: 243, skin: '#f2d0b4', hat: 'brass', hair: 'short', hairColor: '#6a4a2a', tunic: true, shirt: '#1e2434', buttons: '#c9a640', belt: '#1a1612', buckle: '#c9a640', sleeves: 'long', pants: '#1e2434', shoes: '#141210' },
  pc: { seed: 251, skin: '#efc6a4', hat: 'custodian', hatColor: '#151a28', hair: 'short', hairColor: '#3a2a1e', mustache: 'wide', tunic: true, shirt: '#151a28', buttons: '#c8c4b8', belt: '#151a28', buckle: '#c8c4b8', collar: '#151a28', sleeves: 'long', pants: '#151a28', shoes: '#121010' },
  nurse: { seed: 261, skin: '#f2cdb0', hair: 'bob', hairColor: '#4a3020', scarf: '#f2f0ea', redcross: true, shirt: '#3a4a6a', sleeves: 'long', skirt: '#3a4a6a', pants: '#3a4a6a', shoes: '#1e1a16' },
  // the injured neighbour helped by the nurse (sitting, head bandaged)
  hurt: { seed: 271, skin: '#e8b896', hair: 'short', hairColor: '#3a2a1e', mustache: 'wide', scarf: '#f2f0ea', shirt: '#d8d0bc', vest: '#3a3430', sleeves: 'long', pants: '#3a3632', shoes: '#2a2018' },
};
export const make = key => makeBlocky(LOOKS[key]);
