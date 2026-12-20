// The cast of "The Great Maple Syrup Heist" (Quebec, 2011-2012). Generic figures in present-day winter and summer
// clothes; no likenesses of real people (the thieves, the inspector and the police are unnamed stand-ins).
// Only the narrator ever lip-syncs.
import { makeBlocky } from './blocky.js';
export const LOOKS = {
  nar: { skin: '#f1caa6', hair: 'curly', hairColor: '#6b4124', browColor: '#4a2c18', shirt: '#231b17', sleeves: 'short', pants: '#2c3650', shoes: '#f0f0f0', seed: 11 },
  // the thieves: dark parkas and work jackets, knit tuques, work gloves, jeans and boots
  t1: { seed: 701, skin: '#efc6a4', hair: 'short', hairColor: '#3a2a1e', beanie: '#1c1c20', beard: '#3a2a1e', parka: '#20283a', shirt: '#20283a', sleeves: 'long', gloves: '#2a2a2a', pants: '#34405a', shoes: '#3a2c20' },
  t2: { seed: 702, skin: '#e2b08c', hair: 'short', hairColor: '#1e1814', beanie: '#3a4a3a', jacket: '#6a4a2a', shirt: '#4a4a50', sleeves: 'long', gloves: '#8a6a40', pants: '#2e3a50', shoes: '#2a2018' },
  t3: { seed: 703, skin: '#f2d0b4', hair: 'short', hairColor: '#5a3a22', hat: 'softcap', hatColor: '#2a2a2e', visor: '#1e1e22', parka: '#3a3a3e', shirt: '#3a3a3e', sleeves: 'long', gloves: '#2a2a2a', pants: '#3a3a44', shoes: '#2a2018', mustache: 'wide' },
  // the federation's inspector, doing the yearly count in July: polo shirt, khakis, a high-visibility vest, glasses
  insp: { seed: 711, skin: '#f0c8a8', hair: 'side', hairColor: '#6a5a4a', glasses: true, shirt: '#7a9ab8', sleeves: 'short', hivis: '#e8f020', pants: '#b8a888', shoes: '#4a3a2a' },
  // police officers (generic dark uniforms and peaked caps)
  cop1: { seed: 721, skin: '#e2b08c', hair: 'short', hairColor: '#1e1814', hat: 'peaked', hatColor: '#1a2030', bandColor: '#121212', shirt: '#1e2638', uniform: '#1e2638', sleeves: 'short', pants: '#1a2030', shoes: '#121212' },
  cop2: { seed: 722, skin: '#f2d0b4', hair: 'bob', hairColor: '#4a3020', hat: 'peaked', hatColor: '#1a2030', bandColor: '#121212', shirt: '#1e2638', uniform: '#1e2638', sleeves: 'short', pants: '#1a2030', shoes: '#121212' },
};
export const make = key => makeBlocky(LOOKS[key]);
