"""Make YouTube Shorts narration samples with the Orpheus voice model on Groq.

Run:  python3 make_voices.py            (makes any samples that don't exist yet)
      python3 make_voices.py 3          (remakes only sample 3)

Free-tier limit: about 3,600 characters of speech per day, so keep scripts short.
Words in [brackets] like [excited] or [whisper] are directions for the voice, not spoken.
"""
import json, os, subprocess, sys

SAMPLES = [
    ("1-hype-facts-troy", "troy",
     "[excited] Did you know octopuses have three hearts? And when they swim, one of them stops beating. That's why they'd rather crawl!"),
    ("2-calm-documentary-daniel", "daniel",
     "Deep beneath the Pacific, where sunlight never reaches, creatures glow in the dark. Down here, light isn't for seeing. It's for survival."),
    ("3-spooky-story-diana", "diana",
     "[whisper] Nobody lived in the house at the end of Maple Street. So who kept turning the porch light on... every night at three a.m.?"),
    ("4-friendly-tips-autumn", "autumn",
     "[cheerful] Okay, here's a trick lots of people use to fall asleep. Breathe in for four seconds, hold for seven, then out for eight. Try it tonight!"),
    ("5-epic-motivation-austin", "austin",
     "[serious] Every champion was once a beginner who refused to quit. So when you fall... you get up. And you try again."),
]

API_KEY = os.environ.get("GROQ_API_KEY", "dummy")  # replaced by the proxy in Claude's cloud session

def make(name, voice, text):
    out = f"{name}.wav"
    body = json.dumps({"model": "canopylabs/orpheus-v1-english", "voice": voice,
                       "input": text, "response_format": "wav"})
    code = subprocess.run(
        ["curl", "-s", "-o", out, "-w", "%{http_code}",
         "https://api.groq.com/openai/v1/audio/speech",
         "-H", f"Authorization: Bearer {API_KEY}", "-H", "Content-Type: application/json",
         "-d", body], capture_output=True, text=True).stdout
    if code != "200":
        msg = open(out).read()
        os.remove(out)
        print(f"{name}: failed (HTTP {code}) {msg}")
        return False
    print(f"{name}: saved {out}")
    return True

if __name__ == "__main__":
    pick = sys.argv[1:]
    for i, (name, voice, text) in enumerate(SAMPLES, 1):
        if pick and str(i) not in pick:
            continue
        if not pick and os.path.exists(f"{name}.wav"):
            continue
        if not make(name, voice, text):
            break  # stop at the first error so we don't waste the daily limit
