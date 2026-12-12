"""Take 3: repair take 2 by section editing (Eleven Music inpainting). Kept from take 2 unchanged: intro to
"fades from sight" (0-47.0 s), and chorus 2, the cut-off and the bridge (84.0-118.2 s). Regenerated: the last
chorus line and the post-chorus, verse 2, pre-chorus 2, the final chorus and the outro.
Word timings come from ElevenLabs speech-to-text of take 2 (song/review/take_02_words.json).

    .venv/Scripts/python films/behind_the_door/make_take3.py take_03
"""
import json
import sys
import time
from datetime import datetime

import httpx

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from make_song import HERE, KEY, used  # noqa: E402

TAKE2 = json.loads((HERE / "song" / "take_02.json").read_text(encoding="utf-8"))["song_id"]
HYPER = ["glossy hyperpop", "pitched-up stacked male vocals, euphoric", "glittery synth arpeggios",
         "side-chained pumping beat", "same key and tempo as before"]

PLAN = {"chunks": [
    {"song_id": TAKE2, "range": {"start_ms": 0, "end_ms": 47000}},
    {"text": "[Chorus end]\nThen I'm fine, I'm fine, one more for tonight", "duration_ms": 5000,
     "positive_styles": HYPER + ["male lead sings the whole line clearly to the end, including 'for tonight'"],
     "negative_styles": ["female vocal", "cutting the line short"], "context_adherence": "high"},
    {"text": "[Post-Chorus]\nStay a little longer... stay a little longer\nStay a little longer...", "duration_ms": 7000,
     "positive_styles": ["female lead vocal ONLY", "seductive tempting breathy female voice, close to the mic",
                         "airy and auto-tuned", "hypnotic chant", "glittery hyperpop synths", "echoing vocal chops"],
     "negative_styles": ["male vocal", "male lead", "instrumental only"], "context_adherence": "medium"},
    {"text": "[Verse 2]\n{the beat slows down like a tape running out}\nWoke up in a washed-out room, the yellow's left "
             "my hoodie\nThe coffee's grey, my best friend's voice is muffled like a movie\nJust one more shade to get me "
             "through, I swallow it down quick\n{snap back to bright hyperpop} And the world comes flooding back to life, "
             "but faster now, it slips", "duration_ms": 20000,
     "positive_styles": ["lo-fi", "tape-warped detuned instruments", "low-pass muffled mix", "slower dragging feel",
                         "same young male singer at his NORMAL natural pitch, tired, flat and sleepy but every word clear",
                         "gentle tape-slowdown transition at the start", "last line snaps back to bright hyperpop"],
     "negative_styles": ["pitched-down vocal", "deep monster voice", "demonic", "unintelligible lyrics",
                         "female vocal"], "context_adherence": "medium"},
    {"text": "[Pre-Chorus 2]\nThis time the blue was gone by noon (I'll be back soon)\n"
             "And the red out of your laugh by two (I'll be back soon)", "duration_ms": 8000,
     "positive_styles": ["thin filtered hyperpop", "MALE lead sings every main line, anxious and clipped, clearly in front",
                         "a breathy tempting female voice sings ONLY the words in parentheses, as a soft echo",
                         "uneasy"],
     "negative_styles": ["female singing the main lines", "male singing the parentheses"], "context_adherence": "medium"},
    {"song_id": TAKE2, "range": {"start_ms": 84000, "end_ms": 118200}},
    {"text": "[Final Chorus]\nI'm not fine, I'm not fine\n(we know, we know)\nNot the neon, not the rush\n"
             "(we're here, we're here)\nJust the colour of your hands in mine\nSoft and slow and real this time",
     "duration_ms": 20000,
     "positive_styles": ["stripped acoustic guitar and piano only", "raw intimate young male lead, slight crack",
                         "a warm mixed group choir of friends sings the words in parentheses, then joins the last line",
                         "choir swells gradually", "sing exactly these lyrics, no extra words", "hopeful and tender"],
     "negative_styles": ["synths", "drums", "auto-tune", "improvised lyrics", "solo voice only"],
     "context_adherence": "medium"},
    {"text": "[Outro]\n(Stay a little longer... stay a little longer)\n...I'll stay.", "duration_ms": 10000,
     "positive_styles": ["warm group of friends humming and singing the words in parentheses together",
                         "soft piano", "the young male answers softly 'I'll stay' at the very end",
                         "gentle peaceful ending"],
     "negative_styles": ["auto-tune", "solo humming only", "electronic", "abrupt ending"], "context_adherence": "high"},
]}


def main():
    take = sys.argv[1] if len(sys.argv) > 1 else "take_03"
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
    time.sleep(20)
    after, _ = used()
    rec = {"take": take, "file": str(out), "model": "music_v2_5", "song_id": song_id, "based_on": TAKE2,
           "credits_before": before, "credits_after": after, "elapsed_s": round(time.time() - t0),
           "time": datetime.now().isoformat(), "plan": PLAN}
    out.with_suffix(".json").write_text(json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {out}. Credits now {after} of {limit} (usage can lag a minute).")


if __name__ == "__main__":
    main()
