// The cast of "The Great Molasses Flood" (Boston, 15 January 1919). Everyone except the narrator is a generic figure in
// 1919 working-class, business and uniform dress (overcoats, flat caps, bowlers, long skirts; Boston firemen in black
// leather helmets; US Navy sailors in blues). No likenesses of real people. Only the narrator ever lip-syncs.
import { makeBlocky } from './blocky.js';
const worker = (seed, skin, hairColor, extra = {}) => ({ seed, skin, hat: 'flatcap', hatColor: '#4a4238', hair: 'short', hairColor, shirt: '#d8d0bc', vest: '#3a3430', sleeves: 'long', pants: '#3e3a36', shoes: '#2a2018', ...extra });
const sailor = (seed, skin, hairColor, extra = {}) => ({ seed, skin, hair: 'short', hairColor, hat: 'sailor', hatColor: '#f2f0ea', bandColor: '#1a2238', shirt: '#1a2238', collar: '#2a3a6a', scarf: '#121212', sleeves: 'long', pants: '#1a2238', shoes: '#121010', ...extra });
const fireman = (seed, skin, hairColor, extra = {}) => ({ seed, skin, hat: 'leather', hair: 'short', hairColor, tunic: true, shirt: '#1a1e28', buttons: '#c9a640', belt: '#1a1612', buckle: '#c9a640', sleeves: 'long', pants: '#1a1e28', shoes: '#141210', ...extra });
export const LOOKS = {
  nar: { skin: '#f1caa6', hair: 'curly', hairColor: '#6b4124', browColor: '#4a2c18', shirt: '#231b17', sleeves: 'short', pants: '#2c3650', shoes: '#f0f0f0', seed: 11 },
  // the man walking down Commercial Street: a long dark overcoat, a scarf and a flat cap
  walker: { seed: 501, skin: '#efc6a4', hat: 'flatcap', hatColor: '#3a3632', hair: 'short', hairColor: '#4a3020', mustache: 'wide', shirt: '#d8d0bc', jacket: '#2e2a28', collar: '#d8d0bc', sleeves: 'long', pants: '#34302c', shoes: '#1e1a16' },
  // street life at lunchtime
  w1: worker(511, '#f0c8a8', '#3a2a1e'), w2: worker(512, '#e2b08c', '#1e1814', { mustache: 'wide', vest: '#2a2a2e', hatColor: '#5a5248' }),
  w3: worker(513, '#f2d0b4', '#6a4a2a', { braces: '#3a2a20', vest: null, hatColor: '#3a3a3c' }), w4: worker(514, '#c48a66', '#1e1814', { vest: '#4a3a30', hatColor: '#2e2a26' }),
  w5: worker(515, '#d9a27e', '#2a2018', { jacket: '#3a3430', vest: null, hatColor: '#6a5a48' }),
  wom1: { seed: 521, skin: '#f2cdb0', hair: 'bun', hairColor: '#4a3020', scarf: '#5a3a3a', shirt: '#4a3a4a', jacket: '#3a2e3a', sleeves: 'long', skirt: '#2e2a30', pants: '#2e2a30', shoes: '#1e1a16' },
  wom2: { seed: 522, skin: '#e8b896', hair: 'bob', hairColor: '#2a2018', shirt: '#e8e0d0', jacket: '#4a5a4a', sleeves: 'long', skirt: '#2a2e3a', pants: '#2a2e3a', shoes: '#1e1a16' },
  gent: { seed: 531, skin: '#e8b896', hat: 'bowler', hatColor: '#1e1c1a', bandColor: '#121212', hair: 'short', hairColor: '#2a2018', mustache: 'wide', suit: '#2a2a30', collar: '#f2efe6', tie: '#2a2a3a', shirt: '#f2efe6', sleeves: 'long', pants: '#2a2a30', shoes: '#1a1612' },
  teamster: worker(541, '#eabf9a', '#5a3a22', { jacket: '#4a3a2a', vest: null, mustache: 'wide', hatColor: '#3a3028' }),
  // the trapped man in the molasses
  trap: worker(551, '#efc6a4', '#3a2a1e', { hat: null, hair: 'short', vest: '#3a3430' }),
  // the rescue: sailors from a Navy training ship at the pier, Boston firemen
  s1: sailor(561, '#f0c8a8', '#3a2a1e'), s2: sailor(562, '#e2b08c', '#1e1814'), s3: sailor(563, '#f2d0b4', '#8a5a32'),
  f1: fireman(571, '#f0c8a8', '#3a2a1e', { mustache: 'wide' }), f2: fireman(572, '#e2b08c', '#1e1814'),
  // the flashback: a neighbour with a pail, painters on the tank, a worker raising the alarm and a manager who waves it off
  pail: { seed: 581, skin: '#f2cdb0', hair: 'bun', hairColor: '#6a4a2a', scarf: '#3a4a5a', shirt: '#6a5a6a', sleeves: 'long', skirt: '#3a3036', pants: '#3a3036', shoes: '#1e1a16' },
  kidp: { seed: 582, skin: '#e8b896', hat: 'flatcap', hatColor: '#5a4a3a', hair: 'short', hairColor: '#2a2018', shirt: '#c8bca8', jacket: '#4a3e34', sleeves: 'long', pants: '#3a3430', shoes: '#2a2018' },
  p1: worker(591, '#f0c8a8', '#4a3020', { hat: 'softcap', hatColor: '#e8e2d4', shirt: '#e8e2d4', vest: null, pants: '#e2dccc', shoes: '#3a3028' }),
  p2: worker(592, '#d9a27e', '#1e1814', { hat: 'softcap', hatColor: '#e8e2d4', shirt: '#e8e2d4', vest: null, pants: '#e2dccc', shoes: '#3a3028' }),
  alarm: worker(593, '#eabf9a', '#6a4a2a', { vest: '#4a3a30', mustache: 'wide' }),
  boss: { seed: 594, skin: '#f0c8a8', hat: 'bowler', hatColor: '#26221e', bandColor: '#121212', hair: 'side', hairColor: '#5a4a3a', mustache: 'wide', suit: '#3a3a40', collar: '#f2efe6', tie: '#5a1e22', shirt: '#f2efe6', sleeves: 'long', pants: '#3a3a40', shoes: '#1a1612' },
  // the cleanup crew
  c1: worker(601, '#f0c8a8', '#3a2a1e', { pants: '#3a2a1e' }), c2: worker(602, '#c48a66', '#1e1814', { hatColor: '#2e2a26', pants: '#3a2a1e' }), c3: worker(603, '#e2b08c', '#5a3a22', { braces: '#3a2a20', vest: null, pants: '#3a2a1e' }),
};
export const make = key => makeBlocky(LOOKS[key]);
