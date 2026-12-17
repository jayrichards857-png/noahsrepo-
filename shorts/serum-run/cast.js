// The cast of "The Serum Run" (Alaska, 1925). The mushers wear fur-ruffed parkas with the hood up, mittens and pale
// skin boots; the doctor a dark suit with a high collar and round glasses; the nurse a white uniform and cap; Nome's
// townsfolk parkas and wool coats; the 1925 New York crowd overcoats with felt hats and bowlers. None of the named
// people (Welch, Shannon, Seppala, Kaasen) is a likeness: they are generic figures in period dress.
// Only the narrator (curly hair, black tee) ever lip-syncs.
import { makeBlocky } from './blocky.js';
const musher = (seed, parka, ruff, pants, extra = {}) => ({ seed, skin: '#e8b894', parka, ruff, hood: true, pants, shoes: '#c8b494', gloves: '#3a2a1e', sleeves: 'long', shirt: parka, ...extra });
export const LOOKS = {
  nar: { skin: '#f1caa6', hair: 'curly', hairColor: '#6b4124', browColor: '#4a2c18', shirt: '#231b17', sleeves: 'short', pants: '#2c3650', shoes: '#f0f0f0', seed: 11 },
  // the doctor and the nurse
  doc: { seed: 301, skin: '#efc6a4', hair: 'side', hairColor: '#4a3626', browColor: '#3a2a1e', glasses: true, suit: '#2e2c2a', tie: '#3a2a22', collar: '#f2efe6', shirt: '#f2efe6', sleeves: 'long', pants: '#2e2c2a', shoes: '#1e1a16' },
  nurse: { seed: 302, skin: '#f2cdb0', hair: 'bob', hairColor: '#5a3a22', scarf: '#f4f2ec', shirt: '#eceae4', sleeves: 'long', skirt: '#eceae4', pants: '#eceae4', shoes: '#f0ece4' },
  // a mother (parka outdoors, a dress inside) and her sick child
  mumOut: { seed: 311, skin: '#c99a74', parka: '#6a4a5a', ruff: '#d8ccb4', hood: true, skirt: '#4a3a3e', pants: '#4a3a3e', shoes: '#b8a088', gloves: '#3a2a1e', sleeves: 'long', shirt: '#6a4a5a' },
  mumIn: { seed: 311, skin: '#c99a74', hair: 'long', hairColor: '#1e1814', shirt: '#7a5a6a', jacket: '#6a4a5a', sleeves: 'long', skirt: '#4a3a3e', pants: '#4a3a3e', shoes: '#b8a088' },
  kidOut: { seed: 312, skin: '#c99a74', parka: '#8a6a3a', ruff: '#e0d4bc', hood: true, pants: '#3a3430', shoes: '#b8a088', gloves: '#3a2a1e', sleeves: 'long', shirt: '#8a6a3a' },
  kidIn: { seed: 312, skin: '#c99a74', hair: 'short', hairColor: '#1e1814', shirt: '#e8e0d0', sleeves: 'long', pants: '#e8e0d0', shoes: '#e8e0d0' },
  // the mushers: Shannon (Nenana), Seppala (with Togo), Kaasen (with Balto), and other drivers of the relay
  shannon: musher(321, '#6a6050', '#cfc2a8', '#3a3430'),
  seppala: musher(322, '#8a7a62', '#e2d6c0', '#4a4038'),
  kaasen: musher(323, '#4e4238', '#d0c4ac', '#2e2a26'),
  m4: musher(324, '#7a5a42', '#d8ccb4', '#3a3430'), m5: musher(325, '#5a5a52', '#e0d6c4', '#34302c'), m6: musher(326, '#8a6e50', '#cfc2a8', '#3e3832'),
  m7: musher(327, '#64584a', '#d8ccb4', '#2e2a26'), m8: musher(328, '#766a5a', '#e2d6c0', '#3a3430'),
  // the railway agent at Nenana
  agent: { seed: 331, skin: '#efc6a4', hat: 'flatcap', hatColor: '#2a2a2e', hair: 'short', hairColor: '#4a3a2a', mustache: 'wide', jacket: '#2a2a30', shirt: '#d8d0bc', sleeves: 'long', pants: '#2a2a30', shoes: '#1e1a16', gloves: '#2a2018' },
  // Nome's townsfolk at the arrival
  t1: { seed: 341, skin: '#e8b894', parka: '#5a4a3e', ruff: '#d8ccb4', hood: true, pants: '#3a3430', shoes: '#b8a088', gloves: '#3a2a1e', sleeves: 'long', shirt: '#5a4a3e' },
  t2: { seed: 342, skin: '#efc6a4', hat: 'felt', hatColor: '#3a3430', hair: 'short', hairColor: '#3a2a1e', mustache: 'wide', jacket: '#4a3e34', shirt: '#d8d0bc', sleeves: 'long', pants: '#3a3632', shoes: '#2a2018', gloves: '#2a2018' },
  t3: { seed: 343, skin: '#c99a74', parka: '#7a5a3a', ruff: '#e0d4bc', hood: true, skirt: '#3a3036', pants: '#3a3036', shoes: '#b8a088', gloves: '#3a2a1e', sleeves: 'long', shirt: '#7a5a3a' },
  // New York, December 1925
  p1: { seed: 351, skin: '#efc6a4', hat: 'felt', hatColor: '#2e2a28', hair: 'short', hairColor: '#3a2a1e', jacket: '#3a3434', shirt: '#e8e2d4', tie: '#5a2a2a', collar: '#f2efe6', sleeves: 'long', pants: '#2e2c2c', shoes: '#1a1612', gloves: '#2a2018' },
  p2: { seed: 352, skin: '#f2cdb0', hair: 'bob', hairColor: '#5a3a22', beanie: '#6a3a3a', jacket: '#5a4a4a', shirt: '#d8ccc0', sleeves: 'long', skirt: '#3a3030', pants: '#3a3030', shoes: '#1e1a16', scarf: '#c8b8a0' },
  p3: { seed: 353, skin: '#c48a66', hat: 'bowler', hatColor: '#1e1c1a', bandColor: '#121212', hair: 'short', hairColor: '#1e1814', mustache: 'wide', suit: '#2a2a30', collar: '#f2efe6', tie: '#2a2a3a', shirt: '#f2efe6', sleeves: 'long', pants: '#2a2a30', shoes: '#1a1612' },
  p4: { seed: 354, skin: '#e8b896', hat: 'flatcap', hatColor: '#4a4238', hair: 'short', hairColor: '#6a4a2a', jacket: '#4a3e34', shirt: '#c8c0ae', sleeves: 'long', pants: '#3a3632', shoes: '#2a2018', scarf: '#6a5a3a' },
  p5: { seed: 355, skin: '#f2cdb0', hair: 'bob', hairColor: '#2a2018', beanie: '#2a3a4a', jacket: '#3a4a5a', shirt: '#e0d8cc', sleeves: 'long', skirt: '#2a2e3a', pants: '#2a2e3a', shoes: '#1e1a16' },
  p6: { seed: 356, skin: '#f0c8a8', hat: 'felt', hatColor: '#5a4a3a', hair: 'short', hairColor: '#8a5a32', jacket: '#5a4a38', shirt: '#e0d8c8', tie: '#2a3a2a', collar: '#f2efe6', sleeves: 'long', pants: '#3e3832', shoes: '#2a2018' },
  kidNY: { seed: 357, skin: '#f4d2b6', hat: 'flatcap', hatColor: '#5a4a3a', hair: 'short', hairColor: '#8a5a32', jacket: '#4a3e34', shirt: '#c8bca8', sleeves: 'long', pants: '#3a3430', shoes: '#2a2018', scarf: '#8a2a2a' },
  handler: { seed: 358, skin: '#efc6a4', hat: 'felt', hatColor: '#3a3430', hair: 'short', hairColor: '#c8b89a', jacket: '#4a4a44', shirt: '#e8e2d4', sleeves: 'long', pants: '#34302c', shoes: '#1a1612', gloves: '#2a2018' },
};
export const make = key => makeBlocky(LOOKS[key]);
// sled dogs: coat, pale mask/legs, dark saddle, harness colour
export const DOGS = {
  togo: { coat: '#6e6458', pale: '#d8cfc0', dark: '#3e3832', harness: '#2a4a7a' },
  balto: { coat: '#2a2420', pale: '#e4ddd0', dark: '#16120e', harness: '#9a2a24' },
  grey: { coat: '#7a7874', pale: '#ece8e0', dark: '#3a3836', harness: '#9a2a24' },
  black: { coat: '#2e2c2a', pale: '#e8e4dc', dark: '#1a1918', harness: '#9a2a24' },
  red: { coat: '#9a6a44', pale: '#efe2cc', dark: '#6a4428', harness: '#2a4a7a' },
  wolf: { coat: '#8a8278', pale: '#e2dcd0', dark: '#4a4440', harness: '#3a6a3a' },
  cream: { coat: '#d4c8b4', pale: '#f2ece2', dark: '#a89880', harness: '#9a2a24' },
  dgrey: { coat: '#4e4c4a', pale: '#e0dcd4', dark: '#2a2928', harness: '#3a6a3a' },
};
