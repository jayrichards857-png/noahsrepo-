# Why can't boats drive on land?

A 55-second vertical (1080×1920) low-poly 3D comedy Short. A guy in a ski mask rants on a suburban sidewalk, his friend and the neighbors react, and it ends with a yacht on wheels honking down the street.

- `scene.js`: the neighborhood set, the cast, the gesture keyframes, the cameras and the captions. Every frame is a pure function of time.
- `engine.js`: the shared low-poly character and renderer kit (Three.js, with a ski-mask option added).
- `tts.py`: generates the voice lines. `mix.py` mixes them with synthesized street ambience and SFX into `mix.wav`, and writes the per-frame mouth data to `audio.json`.
- `captions.json`: the word-timed captions.

## Build

```bash
npm install
npm run frames
npm run video
```

Voices: Groq-hosted Orpheus TTS (troy, daniel and diana). The SFX (whooshes, engine rumble, horn and the freeze-frame boom) and the ambience are synthesized in `mix.py`.
