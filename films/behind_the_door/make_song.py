"""Generate "Behind the Door" (song v3.1) with Eleven Music v2.5 from a section-by-section plan.

    .venv/Scripts/python films/behind_the_door/make_song.py [take_name]

Reads the ElevenLabs credit usage before and after, so the real cost is known (Starter: hard cap of 40k credits a
month, no overage). Saves the MP3, the plan and a record next to this file.
"""
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
KEY = os.environ["ELEVENLABS_API_KEY"]

HIM = "sweet cheerful young male lead vocal, ironic happy delivery"
ORB = "{airy breathy female vocal, lightly auto-tuned, tempting whisper}"

PLAN = {"chunks": [
    {"text": "[Intro]\n{relaxed male humming the hook melody}", "duration_ms": 6000,
     "positive_styles": ["clean bright indie-pop", "male humming", "plucked clean guitar", "soft handclaps",
                         "sunny major chords", "112 BPM", "warm polished production", "expressive vocal performance"],
     "negative_styles": ["dark", "heavy distortion"], "context_adherence": "high"},
    {"text": "[Verse 1]\nLife was ordinary, sneakers, rooftops, Friday nights\nSame old jokes, same old songs, the city's "
             "same old lights\nThen somebody held a marble, every colour swirled inside\nSaid \"it's only for tonight\", "
             "so I opened up and tried", "duration_ms": 20000,
     "positive_styles": ["clean bright indie-pop", "young male lead, relaxed laid-back conversational delivery",
                         "easy smile in the voice, slightly behind the beat", "bouncy bass", "light drums",
                         "plucked guitar", "112 BPM"],
     "negative_styles": ["female lead vocal", "belting", "aggressive"], "context_adherence": "high"},
    {"text": "[Pre-Chorus]\nAnd the red got redder, and the blue got so blue\n{breathy whispered female answer} mm, it's "
             "all for you\nEvery face a firework, every song brand new\n{breathy whispered female answer} it's all for you",
     "duration_ms": 8000,
     "positive_styles": ["building", "male voice rising in pitch and excitement, breathless with wonder",
                         "clearly separate breathy airy female answer vocals", "sparkling synth arpeggios creeping in"],
     "negative_styles": ["flat delivery"], "context_adherence": "high"},
    {"text": "[Chorus]\nI'm fine, I'm fine, never felt this bright\nEvery colour turned up, every sound just right\n"
             "Close the door, close the door when it fades from sight\nThen I'm fine, I'm fine, one more for tonight",
     "duration_ms": 16000,
     "positive_styles": ["maximal glossy hyperpop", "pitched-up stacked male vocals, euphoric and belted",
                         "bouncy syncopated vocal rhythm", "glittery synth arpeggios", "vocal chops",
                         "side-chained pumping beat", "bright saturated mix", "catchy hook"],
     "negative_styles": ["rock guitars", "pop-rock", "plain unprocessed vocals"], "context_adherence": "medium"},
    {"text": "[Post-Chorus]\n{airy auto-tuned female vocal} Stay a little longer... stay a little longer",
     "duration_ms": 6000,
     "positive_styles": ["airy breathy auto-tuned female vocal chant", "glittery hyperpop synths",
                         "tempting and hypnotic", "echoing vocal chops"],
     "negative_styles": ["male lead vocal"], "context_adherence": "high"},
    {"text": "[Verse 2]\nWoke up in a washed-out room, the yellow's left my hoodie\nThe coffee's grey, my best friend's "
             "voice is muffled like a movie\nJust one more shade to get me through, I swallow it down quick\n"
             "{sudden snap back to bright full hyperpop} And the world comes flooding back to life, but faster now, it slips",
     "duration_ms": 20000,
     "positive_styles": ["heavy lo-fi", "tape-warped wobbling detuned instruments", "strong low-pass filter, muffled",
                         "slowed and dragging", "tired, flat, mumbled half-sung male vocal, almost spoken, behind the beat",
                         "dull grey sound", "only the last line snaps back to bright loud hyperpop with energetic vocal"],
     "negative_styles": ["bright clean mix in the first three lines", "cheerful energetic vocal in the first three lines",
                         "same production as verse 1"], "context_adherence": "low"},
    {"text": "[Pre-Chorus 2]\nThis time the blue was gone by noon\n{clear breathy female answer} I'll be back soon\n"
             "And the red out of your laugh by two\n{clear breathy female answer} I'll be back soon", "duration_ms": 8000,
     "positive_styles": ["thin filtered hyperpop", "synths filtering away", "anxious male vocal, quicker clipped "
                         "phrasing, rushing slightly", "clearly audible breathy female answers in between", "uneasy"],
     "negative_styles": ["full euphoric drop", "relaxed vocal"], "context_adherence": "medium"},
    {"text": "[Chorus 2]\nI'm fine, I'm fine, never felt this... bright\nSmile wide, smile wide, hold the colour tight\n"
             "Faces fading out, I'm grinning through the white\nI'm fine, I'm fine, gotta run, gotta hide",
     "duration_ms": 14000,
     "positive_styles": ["hyperpop falling apart", "stuttering glitching beat with skips", "instruments dropping out "
                         "one by one", "strained male vocal, voice cracking, breathless, forced smile, rushing ahead of "
                         "the beat", "nervous and frantic"],
     "negative_styles": ["clean stable groove", "confident vocal", "rock guitars"], "context_adherence": "medium"},
    {"text": "[Post-Chorus 2]\n{airy female vocal, cut off} Stay a little longer... stay a little long-",
     "duration_ms": 4000,
     "positive_styles": ["airy female vocal cut off abruptly", "tape stop", "sudden silence"],
     "negative_styles": ["smooth ending"], "context_adherence": "high"},
    {"text": "[Bridge]\n{fragile male falsetto, slow and free, every word clear}\nLa-la-la, the walls are dripping down\n"
             "La-la-la, I'm singing so I don't drown\nSwallowed every colour and there's nothing left to find\n"
             "La-la-la, it's grey behind my eyes\n{faint broken female whisper} stay... a lit-", "duration_ms": 16000,
     "positive_styles": ["half-time, slow and floating", "fragile sweet male falsetto up front and fully intelligible",
                         "rubato, dreamy", "sparse broken beat low in the mix", "soft bitcrushed textures in the "
                         "background", "detuned dreamy synth pads", "haunting and tender"],
     "negative_styles": ["loud noise wall", "screaming", "harsh distortion over vocals", "buried vocals", "fast"],
     "context_adherence": "low"},
    {"text": "[Final Chorus]\n{intimate solo male voice, raw and close, almost whispered}\nI'm not fine, I'm not fine\n"
             "{warm group vocals enter softly} we know, we know\nDidn't need to be the sun... not the neon, not the rush\n"
             "{warm group vocals} we're here, we're here\nJust the colour of your hands in mine\n{everyone together, "
             "gentle swell} Soft and slow and real this time", "duration_ms": 20000,
     "positive_styles": ["stripped acoustic guitar and piano only", "raw intimate male vocal with a slight crack, "
                         "slower and vulnerable", "group choir enters after the first line and swells gradually",
                         "hopeful and tender", "organic and real"],
     "negative_styles": ["synths", "glitch", "hyperpop", "auto-tune", "choir from the very start"],
     "context_adherence": "low"},
    {"text": "[Outro]\n{warm group vocals} Stay a little longer... stay a little longer\n{soft male voice, smiling} ...I'll stay.",
     "duration_ms": 10000,
     "positive_styles": ["warm acoustic outro", "group humming", "soft piano", "gentle peaceful ending"],
     "negative_styles": ["auto-tune", "abrupt ending", "electronic"], "context_adherence": "high"},
]}


def used():
    r = httpx.get("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": KEY}, timeout=30)
    r.raise_for_status()
    d = r.json()
    return d["character_count"], d["character_limit"]


def main():
    take = sys.argv[1] if len(sys.argv) > 1 else datetime.now().strftime("take_%Y%m%d_%H%M")
    out = HERE / "song" / f"{take}.mp3"
    out.parent.mkdir(parents=True, exist_ok=True)
    before, limit = used()
    print(f"ElevenLabs credits used before: {before} of {limit}", flush=True)
    t0 = time.time()
    # Raw call so the song-id header is kept: with store_for_inpainting, single sections can be redone later.
    with httpx.stream("POST", "https://api.elevenlabs.io/v1/music", headers={"xi-api-key": KEY},
                      json={"composition_plan": PLAN, "model_id": "music_v2_5", "store_for_inpainting": True},
                      timeout=900) as r:
        if r.status_code != 200:
            raise SystemExit(f"Eleven Music refused: HTTP {r.status_code}: {r.read()[:600]}")
        song_id = r.headers.get("song-id")
        with out.open("wb") as f:
            for chunk in r.iter_bytes():
                f.write(chunk)
    time.sleep(5)
    after, _ = used()
    rec = {"take": take, "file": str(out), "model": "music_v2_5", "seconds_planned": sum(c["duration_ms"] for c in
           PLAN["chunks"]) / 1000, "credits_before": before, "credits_after": after, "credits_used": after - before,
           "elapsed_s": round(time.time() - t0), "song_id": song_id, "time": datetime.now().isoformat(), "plan": PLAN}
    (out.with_suffix(".json")).write_text(json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {out} ({out.stat().st_size // 1024} KB). Credits used: {after - before}; now {after} of {limit}.")


if __name__ == "__main__":
    main()
