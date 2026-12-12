#!/bin/bash
# two-pass loudness master: gentle compression, sub-rumble high-pass, -14 LUFS, -1.5 dBTP
set -e; cd "$(dirname "$0")"
PRE="highpass=f=35:poles=2,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=150:makeup=2"
read II TP LRA TH OFF <<< $(ffmpeg -hide_banner -i mix_raw.wav -af "$PRE,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p' | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['input_i'], d['input_tp'], d['input_lra'], d['input_thresh'], d['target_offset'])")
ffmpeg -y -hide_banner -loglevel error -i mix_raw.wav -af "$PRE,loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$II:measured_TP=$TP:measured_LRA=$LRA:measured_thresh=$TH:offset=$OFF:linear=true,aresample=44100" -c:a pcm_s16le mix.wav
ffmpeg -hide_banner -nostats -i mix.wav -af ebur128=peak=true -f null - 2>&1 | sed -n '/Summary/,$p' | grep -E "I:|Peak:"
