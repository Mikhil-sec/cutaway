"""Blind Chroma-style judging of music videos by Muse Wonder (it hears the audio; see SHOTLIST.md, audio test).

Each run shows the films in a rotated order, labelled only by position (Film A, B, C...), and scores them on the
four official Chroma Season 2 criteria (CHROMA_CRITERIA.md), with the Pop & Asia Pop guidelines as context.
Results go to judging/run_<n>.json (the label->file mapping is stored there, never shown to the model).

    ../../.venv/Scripts/python judge_chroma.py <name>=<video.mp4> [<name>=<video.mp4> ...] [--runs 3] [--fps 2]
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from cutaway import meta  # noqa: E402

CRITERIA = """Official Chroma Awards Season 2 judging (Music Video division, category "Pop & Asia Pop"):
Score each film from 1 to 10 on four equally weighted criteria (25% each):
1. Theme & Division Purpose - does it fit a pop music video: "Hooks & Spectacle: Celebrate pop, K-pop, J-pop, C-pop,
   and other Asian pop with bold color, performance, and memorable visuals."
2. Creativity & AI Innovation - originality of the idea and of how AI tools are used.
3. Craft & Technical Polish - "Judged on visual storytelling, sync with the music, art direction, editing, and overall
   polish." Also: consistency of characters, artefacts, glitches, readability of any on-screen text.
4. Sound & Emotional Impact - is the song catchy, does it sound good, does the film move you.
Category guideline: "Music & Visual Sync: Visuals should respond to the rhythm, mood, and lyrics of the track."
"""

SCORE = {"type": "integer", "minimum": 1, "maximum": 10}


def schema(labels):
    film = {"type": "object", "properties": {
        "can_hear_audio": {"type": "boolean"},
        "summary": {"type": "string", "description": "two sentences: what the film is and how it plays"},
        "theme_division_purpose": SCORE, "creativity_ai_innovation": SCORE,
        "craft_technical_polish": SCORE, "sound_emotional_impact": SCORE,
        "strengths": {"type": "array", "items": {"type": "string"}, "minItems": 3, "maxItems": 3},
        "weaknesses": {"type": "array", "items": {"type": "string"},
                       "description": "the 3 biggest, each with a timestamp", "minItems": 3, "maxItems": 3},
        "music_visual_sync": {"type": "string"}},
        "required": ["can_hear_audio", "summary", "theme_division_purpose", "creativity_ai_innovation",
                     "craft_technical_polish", "sound_emotional_impact", "strengths", "weaknesses",
                     "music_visual_sync"], "additionalProperties": False}
    return {"type": "object", "properties": {
        "films": {"type": "object", "properties": {l: film for l in labels}, "required": labels,
                  "additionalProperties": False},
        "ranking": {"type": "array", "items": {"type": "string", "enum": labels}},
        "ranking_reason": {"type": "string"}},
        "required": ["films", "ranking", "ranking_reason"], "additionalProperties": False}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("films", nargs="+", help="name=path.mp4")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--fps", type=float, default=2)
    ap.add_argument("--first-run", type=int, default=1)
    a = ap.parse_args()
    films = [f.split("=", 1) for f in a.films]
    out = HERE / "judging"
    out.mkdir(exist_ok=True)
    for run in range(a.first_run, a.first_run + a.runs):
        k = (run - 1) % len(films)
        order = films[k:] + films[:k]                    # rotate so each film is shown first once
        labels = [f"Film {chr(65 + i)}" for i in range(len(order))]
        content = [{"type": "text", "text": (
            f"You are a judge for the Chroma Awards. Watch AND listen to these {len(order)} music videos, which "
            f"follow in order as {', '.join(labels)}. You know nothing about who made them. " + CRITERIA +
            "Judge each film on its own merits, with the audio as well as the picture, then rank them. Be "
            "specific and honest; give timestamps for weaknesses.")}]
        for lab, (_, path) in zip(labels, order):
            content += [{"type": "text", "text": f"{lab}:"},
                        {"type": "video_url", "video_url": {"url": path, "fps": a.fps}}]
        spent0 = meta.spent()
        r = meta.chat("muse-wonder-1.0", [{"role": "user", "content": content}], schema=schema(labels),
                      max_tokens=14000, reasoning_effort="high", timeout=900)
        rec = {"run": run, "fps": a.fps, "mapping": {lab: name for lab, (name, _) in zip(labels, order)},
               "cost_usd": round(meta.spent() - spent0, 4), "result": r}
        (out / f"run_{run}.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False), encoding="utf-8")
        m = rec["mapping"]
        print(f"run {run}: ${rec['cost_usd']}  ranking: {[m[x] for x in r['ranking']]}")
        for lab, f in r["films"].items():
            tot = (f["theme_division_purpose"] + f["creativity_ai_innovation"] + f["craft_technical_polish"]
                   + f["sound_emotional_impact"]) / 4
            print(f"  {m[lab]:>8}: theme {f['theme_division_purpose']} creat {f['creativity_ai_innovation']} "
                  f"craft {f['craft_technical_polish']} sound {f['sound_emotional_impact']} = {tot:.2f}"
                  f"  hears audio: {f['can_hear_audio']}")


if __name__ == "__main__":
    main()
