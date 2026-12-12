"""Have Muse Wonder listen to a song take (as a section-labelled video) and review it against the plan, and have
Muse Voice Transcribe write down what is actually sung.

    .venv/Scripts/python films/behind_the_door/review_song.py take_01
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from cutaway import meta  # noqa: E402

HERE = Path(__file__).resolve().parent
S = {"type": "string"}
SCHEMA = {"type": "object", "additionalProperties": False,
          "required": ["can_hear_audio", "voices_heard", "overall", "score", "sections", "top_fixes"],
          "properties": {
              "can_hear_audio": {"type": "boolean"},
              "voices_heard": {"type": "array", "items": S},
              "overall": S, "score": {"type": "integer"},
              "sections": {"type": "array", "items": {
                  "type": "object", "additionalProperties": False,
                  "required": ["section", "planned_style_achieved", "voices", "what_you_hear", "problem"],
                  "properties": {"section": S, "planned_style_achieved": {"type": "boolean"}, "voices": S,
                                 "what_you_hear": S, "problem": S}}},
              "top_fixes": {"type": "array", "items": S}}}


def main(take):
    song = HERE / "song"
    rec = json.loads((song / f"{take}.json").read_text(encoding="utf-8"))
    plan = "\n".join(
        f"- kept unchanged from an earlier take ({(c['range']['end_ms'] - c['range']['start_ms']) / 1000:.0f} s)"
        if "song_id" in c else
        f"- {c['text'].splitlines()[0]} ({c['duration_ms'] / 1000:.0f} s): lyrics = "
        f"{' / '.join(c['text'].splitlines()[1:])}; planned style = {', '.join(c['positive_styles'])}"
        for c in rec["plan"]["chunks"])
    meta.CONTEXT["film"] = "behind_the_door"
    messages = [
        {"role": "system", "content":
            "You are a music producer reviewing an AI-generated pop song for a music video competition (judged on "
            "sync, mood and polish; the song also competes for an Eleven Music award). The video shows only a title "
            "card naming the current section and its time range; judge the AUDIO. can_hear_audio: whether you truly "
            "received and heard the audio; if false, say so and leave the rest minimal. The song should have three "
            "distinct voices: HIM (young male lead), ORB (breathy, airy, auto-tuned FEMALE voice answering him and "
            "singing 'stay a little longer'), FRIENDS (warm group vocals only near the end). For each section say "
            "whether the planned style was achieved, which voices you hear, what you actually hear (instruments, "
            "texture, energy), and any problem (empty string if none). score 0-10. top_fixes: the 3-5 most "
            "important changes, each phrased as a concrete instruction for regenerating that section."},
        {"role": "user", "content": [
            {"type": "text", "text": f"Planned sections:\n{plan}\n\nLyrics are in the plan text; check whether "
                                     "they are sung clearly."},
            {"type": "video_url", "video_url": {"url": str(song / "review" / f"{take}_review.mp4"), "fps": 1}},
        ]},
    ]
    review = meta.chat("muse-wonder-1.0", messages, schema=SCHEMA, max_tokens=6000, reasoning_effort="medium")
    lyrics = meta.transcribe(song / f"{take}.mp3")
    out = song / "review" / f"{take}_review.json"
    out.write_text(json.dumps({"review": review, "transcript": lyrics}, indent=2, ensure_ascii=False),
                   encoding="utf-8")
    print(json.dumps(review, indent=2, ensure_ascii=False))
    print("\nTRANSCRIPT:\n", lyrics)
    print(f"\nMeta spent so far: ${meta.spent():.2f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "take_01")
