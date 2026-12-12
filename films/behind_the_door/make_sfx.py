"""Sound effects and the best friend's line for Behind the Door (ElevenLabs, the user's Starter plan).

    .venv/Scripts/python films/behind_the_door/make_sfx.py [name ...]

Writes sfx/<name>.mp3 (skips files that exist unless named). Prints the subscription usage before and after so the
spend can be checked against the plan's hard monthly cap. Every prompt is logged to generation_log.jsonl.
"""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from elevenlabs import ElevenLabs

from cutaway import meta

HERE = Path(__file__).resolve().parent
OUT = HERE / "sfx"
load_dotenv(HERE.parent.parent / ".env")
client = ElevenLabs(api_key=os.environ["ELEVENLABS_API_KEY"])

VOICE_BEST_FRIEND = "cgSgspJ2msm6clMCkdW9"  # Jessica: young, warm (premade)

# name: (prompt, seconds)
SFX = {
    "door_click": ("A bedroom door being pushed shut, a soft wooden thud and a metal latch click, close and dry", 1.5),
    "orb_hum": ("A soft shimmering magical hum, glassy and sweet, slowly pulsing, like a glowing crystal marble", 6.0),
    "orb_gulp": ("A single quick swallow gulp, close-up, followed by a soft magical shimmer whoosh going down", 1.5),
    "door_slam": ("A wooden bedroom door slammed hard from inside, loud bang with a rattle of the frame, indoor", 1.5),
    "light_dies": ("A magical glow fizzling out, a descending glassy shimmer that sputters and dies into silence", 2.0),
    "ink_drips": ("Slow thick heavy liquid drips falling into a dark puddle, echoing in an empty room, eerie", 10.0),
    "knock": ("Two gentle hesitant knocks on a wooden bedroom door from the other side", 1.2),
    "ghost_whoosh": ("A short airy ghostly whoosh with a soft reversed swell, like a spirit slipping out of a body", 1.0),
    "ghost_snap": ("A quick reversed rewind zip, a tape-rewind snap back, short", 0.6),
    "ghost_fall": ("A soft ghostly body collapse, airy whoosh ending in a muffled thud on a floor", 1.5),
}

# name: (text, seed)
LINES = {
    "friend_line_1": ("[softly, worried] Hey... you in there?", 7),
    "friend_line_2": ("[gently, close to the door] Hey... you in there?", 21),
}


def usage():
    s = client.user.subscription.get()
    return s.character_count, s.character_limit


def main(only):
    OUT.mkdir(exist_ok=True)
    before = usage()
    print(f"ElevenLabs before: {before[0]} of {before[1]}")
    for name, (prompt, secs) in SFX.items():
        out = OUT / f"{name}.mp3"
        if (only and name not in only) or (not only and out.exists()):
            continue
        audio = client.text_to_sound_effects.convert(text=prompt, duration_seconds=secs, prompt_influence=0.6)
        out.write_bytes(b"".join(audio))
        meta._log(kind="sfx", provider="elevenlabs", model="text_to_sound_effects", prompt=prompt, seconds=secs, out=str(out))
        print("  ", out.name)
    for name, (text, seed) in LINES.items():
        out = OUT / f"{name}.mp3"
        if (only and name not in only) or (not only and out.exists()):
            continue
        audio = client.text_to_speech.convert(voice_id=VOICE_BEST_FRIEND, text=text, model_id="eleven_v3",
                                              output_format="mp3_44100_128", seed=seed)
        out.write_bytes(b"".join(audio))
        meta._log(kind="voice", provider="elevenlabs", model="eleven_v3", prompt=text, voice=VOICE_BEST_FRIEND, out=str(out))
        print("  ", out.name)
    after = usage()
    print(f"ElevenLabs after: {after[0]} of {after[1]} (this run: {after[0] - before[0]})")


if __name__ == "__main__":
    main(set(sys.argv[1:]))
