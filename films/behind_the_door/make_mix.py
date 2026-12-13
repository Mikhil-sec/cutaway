"""Mix the locked song with the ElevenLabs sound effects and the best friend's line.

    .venv/Scripts/python films/behind_the_door/make_mix.py

Writes song/mix_v1.wav (48 kHz stereo) and copies it to lyrics/public/mix.wav for the Remotion render.
Cue times are song seconds; the ghost whooshes follow lyrics/src/ghost.json. The song is ducked under the line.
"""
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SR = 48000
SONG = HERE / "song" / "FINAL_song_v2.wav"  # v1 + "Every face a firework" (29.99-31.68) from take 6, no crack
SFX = HERE / "sfx"
OUT = HERE / "song" / "mix_v1.wav"

# (song seconds, file, gain dB)
CUES = [
    (46.8, "door_click", -6),       # 10: the bedroom door clicks shut
    (51.7, "orb_hum", -11),         # 12: the orb hums under "stay a little longer"
    (71.3, "orb_gulp", -5),         # 16: he swallows the orb
    (100.05, "door_slam", -3),      # 24: the door slams
    (102.5, "light_dies", -6),      # 24: the orb's light dies with the Orb's cut-off
    (104.0, "ink_drips", -9),       # 25-26: ink drips in the dark
    (118.9, "knock", -2),           # 27-28: two knocks, carried over the cut to the door
    # 28: "Hey... you in there?" (take 2) split in two so it ends before "I'm not fine" (I'm = 120.92)
    (119.57, "friend_line_2", 0, (0.12, 0.62)),   # "Hey..." over the held "eyes"
    (120.21, "friend_line_2", 0, (1.00, 1.70)),   # "you in there?"
]
DUCK = (119.5, 120.9, -5)           # song dips under the line, back up for "I'm not fine"


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def main():
    song = load(SONG)
    a, b, db = DUCK
    env = np.ones(len(song), dtype=np.float32)
    i0, i1, ramp = int(a * SR), int(b * SR), int(0.15 * SR)
    g = 10 ** (db / 20)
    env[i0:i1] = g
    env[i0 - ramp:i0] = np.linspace(1, g, ramp)
    env[i1:i1 + ramp] = np.linspace(g, 1, ramp)
    mix = song * env[:, None]

    cues = list(CUES)
    for e in json.loads((HERE / "lyrics" / "src" / "ghost.json").read_text())["events"]:
        if e.get("fall"):
            cues.append((e["t"], "ghost_fall", -5))
        else:
            cues.append((e["t"] - 0.02, "ghost_whoosh", -11 + e["level"] * 1.5))
            cues.append((e["t"] + 0.3, "ghost_snap", -13 + e["level"] * 1.5))
    cache = {}
    for t, name, gain, *trim in cues:
        clip = cache.setdefault(name, load(SFX / f"{name}.mp3"))
        if trim:
            a, b = trim[0]
            clip = clip[int(a * SR):int(b * SR)]
        s = int(t * SR)
        n = min(len(clip), len(mix) - s)
        mix[s:s + n] += clip[:n] * 10 ** (gain / 20)

    peak = float(np.abs(mix).max())
    # A local limiter: turn down only the moments that would clip (10 ms attack, 200 ms release), so the song keeps
    # its level everywhere else.
    level = np.abs(mix).max(axis=1)
    need = np.minimum(1.0, 0.97 / np.maximum(level, 1e-9))
    win = int(0.01 * SR)
    need = np.minimum.reduce([np.roll(need, -k) for k in range(0, win, 8)])  # look ahead
    gain = np.empty_like(need)
    g, rel = 1.0, 1 - np.exp(-1 / (0.2 * SR))
    for k in range(len(need)):  # instant attack, smooth release
        g = need[k] if need[k] < g else g + (need[k] - g) * rel
        gain[k] = g
    mix *= gain[:, None]
    pcm = (np.clip(mix, -1, 1) * 32767).astype("<i2")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", str(OUT)],
                   input=pcm.tobytes(), check=True)
    shutil.copy(OUT, HERE / "lyrics" / "public" / "mix.wav")
    print(f"{OUT} ({len(mix) / SR:.1f} s, peak before limit {peak:.2f}, {len(cues)} cues)")


if __name__ == "__main__":
    main()
