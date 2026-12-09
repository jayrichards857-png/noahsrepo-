"""Make YouTube Shorts narration samples with Kokoro, a free voice model that runs on your own computer.

Setup (one time):
    pip install kokoro-onnx soundfile
    (ffmpeg is needed too, to turn the clips into MP3s)
The model files (~350 MB) download automatically into ./models the first time you run this.

Run:
    python3 make_voices.py          makes all 5 samples plus a demo with all of them back to back
    python3 make_voices.py 3        remakes only sample 3

To narrate your own Short, change the text of a sample below (or add a new one) and run it again.
speed: 1.0 is normal, higher is faster, lower is slower and more dramatic.
"""
import os, subprocess, sys, urllib.request

import soundfile as sf
from kokoro_onnx import Kokoro

#        file name                    Kokoro voice  speed  script
SAMPLES = [
    ("1-hype-facts",        "am_puck",   1.15,
     "Did you know octopuses have three hearts? And when they swim, one of them stops beating. That's why they'd rather crawl!"),
    ("2-calm-documentary",  "bm_george", 0.9,
     "Deep beneath the Pacific, where sunlight never reaches, creatures glow in the dark. Down here, light isn't for seeing. It's for survival."),
    ("3-spooky-story",      "af_nicole", 0.9,
     "Nobody lived in the house at the end of Maple Street. So who kept turning the porch light on... every night at three a.m.?"),
    ("4-friendly-tips",     "af_heart",  1.05,
     "Okay, here's a trick lots of people use to fall asleep. Breathe in for four seconds, hold for seven, then out for eight. Try it tonight!"),
    ("5-epic-motivation",   "am_onyx",   0.85,
     "Every champion was once a beginner who refused to quit. So when you fall... you get up. And you try again."),
]

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.environ.get("KOKORO_MODEL_DIR", os.path.join(HERE, "models"))
RELEASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILES = ["kokoro-v1.0.onnx", "voices-v1.0.bin"]


def load_model():
    os.makedirs(MODEL_DIR, exist_ok=True)
    for f in FILES:
        path = os.path.join(MODEL_DIR, f)
        if not os.path.exists(path):
            print(f"Downloading {f} (first run only)...")
            urllib.request.urlretrieve(RELEASE + f, path)
    return Kokoro(*(os.path.join(MODEL_DIR, f) for f in FILES))


def to_mp3(wav, mp3):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", mp3], check=True)
    os.remove(wav)


def make_demo(names):
    """Glue all samples into one file with a short pause between them, for quick comparing."""
    inputs, parts = [], []
    for i, n in enumerate(names):
        inputs += ["-i", os.path.join(HERE, f"{n}.mp3")]
        parts.append(f"[{i}:a]apad=pad_dur=1[a{i}]")
    concat = "".join(f"[a{i}]" for i in range(len(names))) + f"concat=n={len(names)}:v=0:a=1[out]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs,
                    "-filter_complex", ";".join(parts) + ";" + concat,
                    "-map", "[out]", "-b:a", "128k", os.path.join(HERE, "all-5-voices-demo.mp3")], check=True)
    print("saved all-5-voices-demo.mp3")


if __name__ == "__main__":
    pick = sys.argv[1:]
    kokoro = load_model()
    for i, (name, voice, speed, text) in enumerate(SAMPLES, 1):
        if pick and str(i) not in pick:
            continue
        audio, rate = kokoro.create(text, voice=voice, speed=speed, lang="en-us")
        wav = os.path.join(HERE, f"{name}.wav")
        sf.write(wav, audio, rate)
        to_mp3(wav, os.path.join(HERE, f"{name}.mp3"))
        print(f"saved {name}.mp3  ({voice}, {len(audio) / rate:.1f}s)")
    make_demo([s[0] for s in SAMPLES])
