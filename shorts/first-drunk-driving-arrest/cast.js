// The cast of the George Smith Short. George Smith, PC Russell and the magistrate are generic stand-ins (no portraits
// were consulted), dressed for September 1897. Only the narrator ever lip-syncs.
import { makeBlocky } from './blocky.js';
const LADY = (seed, skin, hc, top, skirt, hat, band, o = {}) => ({ seed, skin, hair: 'bob', hairColor: hc, hat: 'lady', hatColor: hat, bandColor: band, shirt: top, sleeves: 'long', puff: true, collar: '#f4ecdc', skirt, pants: skirt, shoes: '#1a1614', ...o });
const GENT = (seed, skin, hc, suit, pants, hat, o = {}) => ({ seed, skin, hair: 'short', hairColor: hc, hat, hatColor: '#1a1816', bandColor: '#0e0d0c', suit, collar: '#f4efe4', tie: '#2a2a3a', shirt: '#f2efe6', sleeves: 'long', pants, shoes: '#141210', ...o });
const WORK = (seed, skin, hc, coat, shirt, pants, o = {}) => ({ seed, skin, hair: 'short', hairColor: hc, hat: 'flatcap', hatColor: '#4a4238', shirt, jacket: coat, sleeves: 'long', pants, shoes: '#2a2018', ...o });
export const LOOKS = {
  nar: { skin: '#f1caa6', hair: 'curly', hairColor: '#6b4124', browColor: '#4a2c18', shirt: '#231b17', sleeves: 'short', pants: '#2c3650', shoes: '#f0f0f0', seed: 11 },
  // George Smith, 25, cab driver: brown bowler, a drab driving coat over a waistcoat, a red neckerchief
  smith: { seed: 901, skin: '#efc3a0', hair: 'short', hairColor: '#7a4a26', mustache: 'thin', hat: 'bowler', hatColor: '#5a3c26', bandColor: '#2e1e14', jacket: '#8a6c48', shirt: '#4a5a44', muffler: '#b0342a', sleeves: 'long', pants: '#5c5148', shoes: '#1e1612' },
  smithN: { seed: 901, flush: '#e0866e', skin: '#efc3a0', hair: 'short', hairColor: '#7a4a26', mustache: 'thin', hat: 'bowler', hatColor: '#5a3c26', bandColor: '#2e1e14', jacket: '#8a6c48', shirt: '#4a5a44', muffler: '#b0342a', sleeves: 'long', pants: '#5c5148', shoes: '#1e1612' },   // the same man, the worse for drink
  smithC: { seed: 901, skin: '#efc3a0', hair: 'short', hairColor: '#7a4a26', mustache: 'thin', jacket: '#8a6c48', shirt: '#4a5a44', muffler: '#b0342a', sleeves: 'long', pants: '#5c5148', shoes: '#1e1612' },
  // PC Russell and a second constable: custodian helmet, dark blue tunic with silver buttons, belt, the striped duty armband
  pc: { seed: 911, skin: '#eec0a0', hair: 'short', hairColor: '#3a2a1e', mustache: 'wide', hat: 'custodian', hatColor: '#1c2438', shirt: '#222c46', sleeves: 'long', single: '#d4d6da', facings: '#1a2238', belt: '#14141a', armband: '#dfe4ee', pants: '#1e2740', shoes: '#101012' },
  pc2: { seed: 912, skin: '#e6b28e', hair: 'short', hairColor: '#8a5a30', hat: 'custodian', hatColor: '#1c2438', shirt: '#222c46', sleeves: 'long', single: '#d4d6da', facings: '#1a2238', armband: '#dfe4ee', pants: '#1e2740', shoes: '#101012' },
  // the court: a magistrate in a frock coat (police-court magistrates sat without wigs in ordinary dress), his clerk, the public
  mag: { seed: 921, skin: '#f0c8ac', hair: 'grey', hairColor: '#d4cec2', browColor: '#a8a094', whiskers: '#d4cec2', glasses: true, wrinkles: 0.8, suit: '#1c1c20', collar: '#f6f2e8', tie: '#17171c', shirt: '#f2efe6', sleeves: 'long', pants: '#2a2a2e', shoes: '#101010' },
  clerk: { seed: 922, skin: '#efc4a4', hair: 'side', hairColor: '#4a3424', suit: '#34302e', collar: '#f6f2e8', tie: '#3a1a1e', shirt: '#f2efe6', sleeves: 'long', pants: '#34302e', shoes: '#141210' },
  // drivers
  d1: { seed: 931, skin: '#e8b48e', hair: 'grey', hairColor: '#b8aea0', whiskers: '#b8aea0', hat: 'bowler', hatColor: '#26221e', bandColor: '#121010', jacket: '#4a4238', shirt: '#7a6a58', muffler: '#3a4a6a', sleeves: 'long', pants: '#4a443c', shoes: '#1a1512' },
  d2: { seed: 932, skin: '#efc09c', hair: 'short', hairColor: '#3a281a', mustache: 'wide', hat: 'tophat', hatColor: '#3a322a', bandColor: '#1a1612', jacket: '#6a5038', shirt: '#8a7a5e', muffler: '#8a2a2a', sleeves: 'long', pants: '#5a5248', shoes: '#1a1512' },
  d3: { seed: 933, skin: '#dca680', hair: 'short', hairColor: '#5a3a22', hat: 'bowler', hatColor: '#4a3a2a', bandColor: '#241a12', jacket: '#3e4a44', shirt: '#9a8a6e', muffler: '#c8a040', sleeves: 'long', pants: '#463e36', shoes: '#1a1512' },
  d4: { seed: 934, skin: '#eec2a0', hair: 'short', hairColor: '#2a1e16', mustache: 'wide', hat: 'bowler', hatColor: '#1e1c1c', bandColor: '#0e0d0c', jacket: '#7a4a2e', shirt: '#c8bca0', sleeves: 'long', pants: '#4e463c', shoes: '#1a1512' },
  d5: WORK(935, '#e2ae88', '#6a4428', '#6a5a42', '#c4b496', '#5a4a3a'),
  e2: { seed: 936, skin: '#ecc09e', hair: 'short', hairColor: '#4a3020', hat: 'bowler', hatColor: '#1e1a18', bandColor: '#0c0b0a', jacket: '#5a4a3a', shirt: '#a89a7a', muffler: '#4a6a5a', sleeves: 'long', pants: '#4a4238', shoes: '#1a1512' },
  e3: { seed: 937, skin: '#d8a27a', hair: 'short', hairColor: '#1e1612', mustache: 'thin', hat: 'bowler', hatColor: '#3a2e24', bandColor: '#1a1410', jacket: '#6a4a34', shirt: '#b8a888', muffler: '#2a3a5a', sleeves: 'long', pants: '#544a3e', shoes: '#1a1512' },
  // people of the street
  p0: LADY(941, '#f4d2ba', '#6a4224', '#8a3a4a', '#5a2a36', '#3a1e26', '#d8a0a8'), p1: GENT(942, '#efc6a6', '#4a3222', '#24242a', '#6a6662', 'tophat', { mustache: 'wide' }),
  p2: LADY(943, '#f0cab0', '#2e2018', '#e8dcc4', '#3a5a5a', '#e2d2a6', '#2a4a5a', { hat: 'boater' }), p3: GENT(944, '#e6b896', '#8a5a34', '#5a4a38', '#5a4a38', 'bowler', { hatColor: '#4a3626' }),
  p4: WORK(945, '#e8b894', '#5a3a22', '#4e4436', '#b8a888', '#4a4034'), p5: LADY(946, '#f2ceb4', '#a06a34', '#4a6a4a', '#34503a', '#2a3a2c', '#c8b878'),
  p6: GENT(947, '#f0c8aa', '#c8c0b4', '#1e1e22', '#38363a', 'tophat', { hair: 'grey', whiskers: '#c8c0b4', wrinkles: 0.6 }), p7: LADY(948, '#c89272', '#1a1410', '#c8a050', '#6a4a2a', '#4a3420', '#e8d090'),
  p8: GENT(949, '#d2a07c', '#1c1612', '#3a4250', '#3a4250', 'boater', { hatColor: '#e2d2a2', bandColor: '#7a1e1e' }), p9: WORK(950, '#efc4a2', '#7a4a28', '#6a4a34', '#8a8a78', '#3e382e', { hatColor: '#6a5a44' }),
  p10: LADY(951, '#f4d4be', '#3a2618', '#6a5a8a', '#3e3654', '#2a2438', '#b0a0d0'), p11: GENT(952, '#eabc9a', '#2a1c14', '#4a4a46', '#6e6a62', 'bowler', { mustache: 'thin', hatColor: '#1c1a1a' }),
  p12: LADY(953, '#efc8ae', '#8a4a24', '#f0e6d2', '#2e3a5a', '#e2d2a6', '#8a2a2a', { hat: 'boater' }), p13: GENT(954, '#f2ccb0', '#6a4a2e', '#2e2a3a', '#4a4650', 'tophat'),
  p14: WORK(955, '#dba682', '#2a1c12', '#3e4238', '#c8bca4', '#54483a', { hatColor: '#3a3a34' }), p15: LADY(956, '#f0cdb4', '#5a3a26', '#b8685a', '#6e3a34', '#4a2824', '#f0c8b0'),
  p16: GENT(957, '#8a5c40', '#14100e', '#4a3a2a', '#4a3a2a', 'bowler', { hatColor: '#2a201a', tie: '#8a2a2a' }), p17: LADY(958, '#f2d0b8', '#c89a5a', '#5a8a9a', '#2e5260', '#e2d2a6', '#2e5260', { hat: 'boater' }),
  p18: GENT(971, '#eec4a4', '#3a2618', '#4a4436', '#4a4436', 'bowler', { mustache: 'wide', hatColor: '#3a3024' }), p19: LADY(972, '#f2cfb6', '#4a2e1c', '#a8b0c0', '#4a5468', '#38404e', '#e0c0c8'), p20: WORK(973, '#dfaa84', '#6a4a30', '#7a6448', '#c0b494', '#4c4438', { hatColor: '#7a6a50' }), p21: GENT(974, '#f1c9ae', '#7a5a3a', '#22222a', '#585450', 'tophat', { mustache: 'thin' }),
  p22: LADY(975, '#eec2a4', '#241812', '#d8a878', '#5a3a4a', '#3e2834', '#f0d8a8'), p23: GENT(976, '#d49e78', '#221812', '#5e5648', '#5e5648', 'boater', { hatColor: '#e2d2a2', bandColor: '#23386a' }), p24: LADY(977, '#f4d6c0', '#b07a44', '#7a9a6a', '#46583e', '#e2d2a6', '#46583e', { hat: 'boater' }), p25: WORK(978, '#e9ba96', '#3a281a', '#46443c', '#a8a08c', '#3c3830'),
  flora: LADY(979, '#efc6a6', '#5a3a24', '#b84a4a', '#4a4038', '#3a3026', '#e8c050'),
  // a newspaper boy, a crossing sweeper
  boy: WORK(961, '#f2cbaa', '#9a5a2a', '#5a4a3a', '#d8ccb0', '#4a4038', { hatColor: '#6a5a4a', muffler: '#8a3a2a' }), sweep: WORK(962, '#e0ac86', '#4a3422', '#5a5244', '#a89c84', '#4a443a'),
};
export const make = key => makeBlocky(LOOKS[key]);
