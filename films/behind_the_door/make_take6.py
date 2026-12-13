"""Take 6: re-sing pre-chorus 1 (26.05-34.2 s) of take 4 to remove the voice crack on "Every face" (30.6-30.9 s).

Everything else is kept from take 4, which is identical to the final song (take 3b) in this section. Only the
pre-chorus of the result is meant to be spliced into the final song (see SHOTLIST.md, polish round 4).

    ../../.venv/Scripts/python make_take6.py [take_06]
"""
import sys

import make_take4 as t4
from make_song import HERE  # noqa: F401
import json

BASE = json.loads((HERE / "song" / "take_04.json").read_text(encoding="utf-8"))["song_id"]


def keep(a, b):
    return {"song_id": BASE, "range": {"start_ms": int(a * 1000), "end_ms": int(b * 1000)}}


PLAN = {"chunks": [
    keep(0, 26.05),
    {"text": "[Pre-Chorus]\nAnd the red got redder, and the blue got so blue (mm, it's all for you)\n"
             "Every face a firework, every song brand new (it's all for you)", "duration_ms": 8150,
     "positive_styles": ["building", "young male lead sings the main lines, rising and breathless with wonder",
                         "clean steady vocal, smooth and in tune on every word, especially 'Every face'", t4.ORB,
                         "sparkling synth arpeggios creeping in", "same key and tempo"],
     "negative_styles": ["voice crack", "voice break", "pitch wobble", "male singing the words in parentheses",
                         "female singing the main lines"],
     "context_adherence": "high"},
    keep(34.2, 151.7),
]}

if __name__ == "__main__":
    t4.BASE, t4.PLAN = BASE, PLAN
    sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else "take_06"]
    t4.main()
