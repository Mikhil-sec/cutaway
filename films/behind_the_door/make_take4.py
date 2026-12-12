"""Take 4: repair take 3 by section editing. Kept from take 3: intro and verse 1 (0-26.05 s), the chorus, its end and
the Orb post-chorus (34.2-58.6 s), chorus 2, the cut-off and the bridge (87.2-120.6 s), and the outro (141.0 s-end).
Regenerated: pre-chorus 1 (the Orb sings both echoes), verse 2 split into a lo-fi part and a snap-back line,
pre-chorus 2 (both echoes, a gap before chorus 2), and the final chorus split so the choir joins on the last line.
Timings from ElevenLabs speech-to-text of take 3 (song/review/take_03_words.json).

    .venv/Scripts/python films/behind_the_door/make_take4.py take_04
"""
import json
import sys
import time
from datetime import datetime

import httpx

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from make_song import HERE, KEY, used  # noqa: E402

BASE = json.loads((HERE / "song" / "take_03.json").read_text(encoding="utf-8"))["song_id"]
ORB = "a breathy, seductive, tempting FEMALE voice sings ONLY the words in parentheses, as a soft echo"


def keep(a, b):
    return {"song_id": BASE, "range": {"start_ms": int(a * 1000), "end_ms": int(b * 1000)}}


PLAN = {"chunks": [
    keep(0, 26.05),
    {"text": "[Pre-Chorus]\nAnd the red got redder, and the blue got so blue (mm, it's all for you)\n"
             "Every face a firework, every song brand new (it's all for you)", "duration_ms": 8150,
     "positive_styles": ["building", "young male lead sings the main lines, rising and breathless with wonder", ORB,
                         "sparkling synth arpeggios creeping in", "same key and tempo"],
     "negative_styles": ["male singing the words in parentheses", "female singing the main lines"],
     "context_adherence": "high"},
    keep(34.2, 58.6),
    {"text": "[Verse 2, lo-fi]\nWoke up in a washed-out room, the yellow's left my hoodie\nThe coffee's grey, my best "
             "friend's voice is muffled like a movie\nJust one more shade to get me through, I swallow it down quick",
     "duration_ms": 15000,
     "positive_styles": ["starts with an audible tape slowdown, pitch dropping like a cassette running out",
                         "heavy lo-fi bedroom recording", "muffled, strong low-pass filter, no high frequencies",
                         "wobbly warped detuned tape", "slower dragging half-time feel", "vinyl crackle",
                         "the same young male singer at his natural pitch, tired, sleepy and flat, every word clear"],
     "negative_styles": ["bright mix", "full-frequency drums", "hyperpop", "deep pitched-down monster voice",
                         "female vocal"], "context_adherence": "low"},
    {"text": "[Verse 2, snap back]\nAnd the world comes flooding back to life, but faster now, it slips",
     "duration_ms": 5000,
     "positive_styles": ["sudden snap back to bright full-frequency glossy hyperpop", "energetic clear male vocal",
                         "glittery synths burst in", "big beat"],
     "negative_styles": ["lo-fi", "muffled"], "context_adherence": "low"},
    {"text": "[Pre-Chorus 2]\nThis time the blue was gone by noon (I'll be back soon)\n"
             "And the red out of your laugh by two (I'll be back soon)", "duration_ms": 9000,
     "positive_styles": ["thin filtered hyperpop", "male lead anxious and clipped, in front, on the main lines", ORB,
                         "both echoes sung in full", "a short breath of silence at the end before the next chorus"],
     "negative_styles": ["female singing the main lines", "cutting off the last echo"], "context_adherence": "medium"},
    keep(87.2, 120.6),
    {"text": "[Final Chorus]\nI'm not fine, I'm not fine\n(we know, we know)\nNot the neon, not the rush\n"
             "(we're here, we're here)\nJust the colour of your hands in mine", "duration_ms": 14000,
     "positive_styles": ["stripped acoustic guitar and piano only", "raw intimate young male lead with a slight crack",
                         "a warm mixed group choir of friends sings the words in parentheses",
                         "sing exactly these lyrics, no extra words", "hopeful and tender"],
     "negative_styles": ["synths", "drums", "auto-tune", "improvised lyrics"], "context_adherence": "medium"},
    {"text": "[Final line, everyone]\nSoft and slow and real this time", "duration_ms": 6500,
     "positive_styles": ["the full warm group choir and the male lead sing this line TOGETHER in harmony",
                         "gentle swell", "acoustic guitar and piano", "tender and hopeful"],
     "negative_styles": ["solo voice", "synths", "drums"], "context_adherence": "high"},
    keep(141.0, 151.2),
]}


def main():
    take = sys.argv[1] if len(sys.argv) > 1 else "take_04"
    out = HERE / "song" / f"{take}.mp3"
    before, limit = used()
    print(f"ElevenLabs credits used before: {before} of {limit}", flush=True)
    t0 = time.time()
    with httpx.stream("POST", "https://api.elevenlabs.io/v1/music", headers={"xi-api-key": KEY},
                      json={"composition_plan": PLAN, "model_id": "music_v2_5", "store_for_inpainting": True},
                      timeout=900) as r:
        if r.status_code != 200:
            raise SystemExit(f"Eleven Music refused: HTTP {r.status_code}: {r.read()[:800]}")
        song_id = r.headers.get("song-id")
        with out.open("wb") as f:
            for chunk in r.iter_bytes():
                f.write(chunk)
    time.sleep(30)
    after, _ = used()
    rec = {"take": take, "file": str(out), "model": "music_v2_5", "song_id": song_id, "based_on": BASE,
           "credits_before": before, "credits_after": after, "elapsed_s": round(time.time() - t0),
           "time": datetime.now().isoformat(), "plan": PLAN}
    out.with_suffix(".json").write_text(json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {out}. Credits now {after} of {limit} (usage can lag a minute).")


if __name__ == "__main__":
    main()
