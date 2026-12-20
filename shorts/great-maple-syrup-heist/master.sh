#!/bin/bash
# static loudness master: gentle compression and a sub-rumble high-pass, then ONE fixed gain to -14 LUFS and a peak limiter
# (loudnorm's own "linear" mode falls back to riding the level up and down when the peaks don't allow a fixed gain; this
# keeps the mix balance exactly as built). Two measuring passes, so the limiter's small loudness loss is made up.
set -e; cd "$(dirname "$0")"
PRE="highpass=f=35:poles=2,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=150:makeup=2"
LIM="alimiter=limit=0.79:attack=3:release=60:level=disabled"
meas() { ffmpeg -hide_banner -nostats -i mix_raw.wav -af "$1,ebur128" -f null - 2>&1 | sed -n '/Summary/,$p' | awk '/I:/ {print $2; exit}'; }
I1=$(meas "$PRE"); G=$(python3 -c "print(-14 - ($I1))")
I2=$(meas "$PRE,volume=${G}dB,$LIM"); G=$(python3 -c "print($G + (-14 - ($I2)))")
ffmpeg -y -hide_banner -loglevel error -i mix_raw.wav -af "$PRE,volume=${G}dB,$LIM,aresample=44100" -c:a pcm_s16le mix.wav
echo "gain ${G} dB"
ffmpeg -hide_banner -nostats -i mix.wav -af ebur128=peak=true -f null - 2>&1 | sed -n '/Summary/,$p' | grep -E "I:|Peak:"
