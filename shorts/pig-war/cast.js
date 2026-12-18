// The cast of "The Pig War" (San Juan Island, 1859). Lyman Cutlar, the American settler, in a work shirt, braces and a felt
// hat; Charles Griffin of the Hudson's Bay Company in a frock coat and top hat; US Army infantry (9th Infantry) in dark-blue
// sack coats, sky-blue trousers and 1858 forage caps, their captain in a frock coat with a crimson sash; Royal Marines in
// red tunics, white cross belts and shakos; Royal Navy seamen and an officer in a cocked hat; Kaiser Wilhelm I in a Prussian
// general's tunic. Nobody is a portrait: they are generic figures in period dress. Only the narrator (curly hair, black tee)
// ever lip-syncs.
import { makeBlocky } from './blocky.js';
const usSoldier = (seed, skin, hairColor, extra = {}) => ({ seed, skin, hair: 'short', hairColor, hat: 'forage', hatColor: '#1e2640', shirt: '#1e2a48', tunic: true, belt: '#18140f', buckle: '#b8963c', buttons: '#b8963c', sleeves: 'long', pants: '#7e9aba', shoes: '#141210', ...extra });
const marine = (seed, skin, hairColor, extra = {}) => ({ seed, skin, hair: 'short', hairColor, hat: 'shako', hatColor: '#16161a', bandColor: '#0e0e10', shirt: '#a8261e', sleeves: 'long', facings: '#22306a', single: '#c9a640', crossbelts: '#f2eee4', pants: '#1c2030', shoes: '#141210', ...extra });
const seaman = (seed, skin, hairColor, extra = {}) => ({ seed, skin, hair: 'short', hairColor, hat: 'sailor', hatColor: '#16161a', bandColor: '#0e0e10', shirt: '#1e2a44', collar: '#2a3a6a', sleeves: 'long', pants: '#e2ddd0', shoes: '#141210', ...extra });
export const LOOKS = {
  nar: { skin: '#f1caa6', hair: 'curly', hairColor: '#6b4124', browColor: '#4a2c18', shirt: '#231b17', sleeves: 'short', pants: '#2c3650', shoes: '#f0f0f0', seed: 11 },
  cutlar: { seed: 401, skin: '#eabf9a', hair: 'short', hairColor: '#6a4a2a', hat: 'felt', hatColor: '#5a4632', bandColor: '#3a2a1e', mustache: 'wide', shirt: '#ddd2b8', sleeves: 'rolled', braces: '#4a3222', pants: '#5a4a36', shoes: '#2a2018' },
  griffin: { seed: 402, skin: '#f0c8a8', hair: 'side', hairColor: '#8a7a6a', whiskers: '#8a7a6a', hat: 'tophat', hatColor: '#1a1816', bandColor: '#0e0d0c', suit: '#26282a', frock: '#26282a', collar: '#f2efe6', tie: '#1a1a1a', shirt: '#f2efe6', sleeves: 'long', pants: '#4a4440', shoes: '#141210' },
  // Captain Pickett wore his hair long; a generic officer, not a likeness
  pickett: { seed: 403, skin: '#f0c8a8', hair: 'long', hairColor: '#4a3020', mustache: 'wide', hat: 'forage', hatColor: '#1e2640', shirt: '#1e2a48', sleeves: 'long', suit: '#1e2a48', frock: '#1e2a48', dbl: '#c9a640', sash: '#9a1e2a', epaulettes: '#c9a640', pants: '#1e2640', shoes: '#141210', gloves: '#e8e2d4' },
  us1: usSoldier(411, '#eabf9a', '#5a3a22'), us2: usSoldier(412, '#f2cdb0', '#a8743a'), us3: usSoldier(413, '#d8a886', '#2a2018'), us4: usSoldier(414, '#efc6a4', '#3a2a1e'),
  us5: usSoldier(415, '#e8b894', '#6a4a2a'), us6: usSoldier(416, '#f0c8a8', '#2a2018'), us7: usSoldier(417, '#e2b28e', '#8a5a32'), us8: usSoldier(418, '#f2cdb0', '#4a3020'),
  // the US officer who calls at English Camp (the camps exchanged visits during the joint occupation)
  usOff: { seed: 419, skin: '#eabf9a', hair: 'short', hairColor: '#5a3a22', mustache: 'wide', hat: 'forage', hatColor: '#1e2640', shirt: '#1e2a48', suit: '#1e2a48', frock: '#1e2a48', dbl: '#c9a640', sash: '#9a1e2a', epaulettes: '#c9a640', sleeves: 'long', pants: '#1e2640', shoes: '#141210', gloves: '#e8e2d4' },
  rm1: marine(421, '#f0c8a8', '#6a4a2a'), rm2: marine(422, '#e8b894', '#2a2018'), rm3: marine(423, '#f2cdb0', '#a8743a'), rm4: marine(424, '#efc6a4', '#3a2a1e'),
  rmOff: { seed: 425, skin: '#f0c8a8', hair: 'side', hairColor: '#7a5a3a', whiskers: '#7a5a3a', hat: 'shako', hatColor: '#16161a', bandColor: '#c9a640', shirt: '#a8261e', suit: '#a8261e', frock: '#a8261e', facings: '#22306a', single: '#c9a640', sash: '#9a1e2a', epaulettes: '#c9a640', sleeves: 'long', pants: '#1c2030', shoes: '#141210', gloves: '#e8e2d4' },
  sea1: seaman(431, '#e8b894', '#3a2a1e'), sea2: seaman(432, '#f0c8a8', '#8a5a32'), sea3: seaman(433, '#d8a886', '#2a2018'),
  rnOff: { seed: 434, skin: '#f0c8a8', hair: 'grey', hairColor: '#b8b2a8', whiskers: '#b8b2a8', hat: 'bicorne', hatColor: '#141416', shirt: '#1a2036', suit: '#1a2036', frock: '#1a2036', dbl: '#c9a640', epaulettes: '#c9a640', collar: '#f2efe6', sleeves: 'long', pants: '#1a2036', shoes: '#141210' },
  // Wilhelm I (aged 75 in 1872): white side whiskers and moustache, a dark-blue Prussian general's tunic with a red collar
  kaiser: { seed: 441, skin: '#f2cdb4', hair: 'bald', hairColor: '#e8e6e0', browColor: '#d8d4cc', whiskers: '#eceae4', wrinkles: 1, shirt: '#1e2638', suit: '#1e2638', facings: '#a81e26', single: '#c9a640', epaulettes: '#c9a640', sleeves: 'long', pants: '#1e2638', shoes: '#141210' },
};
export const make = key => makeBlocky(LOOKS[key]);
