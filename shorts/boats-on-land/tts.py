import json, subprocess, sys, time, os
M, F, P = "troy", "daniel", "diana"
LINES = [
 ("01", M, "[excited] Yo, I got a question! Why the fuck can't boats drive on land?!"),
 ("02", M, "[excited] Like bro, you're telling me this thing can cross the entire fucking Atlantic Ocean, but it can't cross a parking lot?!"),
 ("03", F, "Bro... because boats need water?"),
 ("04", M, "[excited] And cars need roads! We built the roads! So build the fucking boat roads!"),
 ("05", F, "That doesn't even make sense."),
 ("06", M, "[excited] Neither does paying three dollars for water in a plastic bottle!"),
 ("07", M, "[excited] Imagine pulling up to school in a yacht! Everybody else in a Honda Civic, and I'm pulling up in a fucking Carnival cruise ship!"),
 ("08", P, "Where are you even gonna park that?"),
 ("09", M, "[excited] Boat parking! Next question!"),
 ("10", M, "[excited] We have parking lots, we have boat ramps, we have driveways! Connect the fucking dots!"),
 ("11", M, "[excited] Listen! We put some wheels on the bottom of the boat. Boom! Problem solved!"),
 ("12", F, "That's literally a car."),
 ("13", M, "[excited] No! It's a land yacht!"),
 ("14", M, "[excited] On geez, we'll figure that shit out!"),
 ("15", M, "[excited] See? Innovation!"),
]
for name, voice, text in LINES:
    out = f"vo/{name}.wav"
    if os.path.exists(out) and os.path.getsize(out) > 1000: continue
    body = json.dumps({"model": "canopylabs/orpheus-v1-english", "voice": voice, "input": text, "response_format": "wav"})
    for attempt in range(4):
        code = subprocess.run(["curl", "-s", "-o", out, "-w", "%{http_code}", "https://api.groq.com/openai/v1/audio/speech",
            "-H", "Authorization: Bearer dummy", "-H", "Content-Type: application/json", "-d", body], capture_output=True, text=True).stdout
        if code == "200": print(name, "ok"); break
        msg = open(out, errors="ignore").read()[:300]; os.remove(out)
        print(name, code, msg)
        if "per day" in msg or "TPD" in msg or "daily" in msg.lower(): sys.exit(2)
        time.sleep(15)
    else: sys.exit(1)
    time.sleep(2)
