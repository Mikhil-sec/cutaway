"""Check a song take: ElevenLabs word transcript, loudness and brightness per chunk, and a Muse Wonder review.

    .venv/Scripts/python films/behind_the_door/check_take.py take_04
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import httpx
from dotenv import load_dotenv
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
load_dotenv(ROOT / ".env")
S = HERE / "song"
R = S / "review"


def words(take):
    with open(S / f"{take}.mp3", "rb") as f:
        d = httpx.post("https://api.elevenlabs.io/v1/speech-to-text",
                       headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"]},
                       data={"model_id": "scribe_v1", "timestamps_granularity": "word"},
                       files={"file": ("t.mp3", f, "audio/mpeg")}, timeout=600).json()
    (R / f"{take}_words.json").write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")
    ws = [w for w in d["words"] if w["type"] == "word"]
    lines, cur, last = [], [], None
    for w in ws:
        if last is not None and w["start"] - last > 0.6:
            lines.append(f"{cur[0][0]:6.2f}-{last:6.2f} {' '.join(x[1] for x in cur)}")
            cur = []
        cur.append((w["start"], w["text"]))
        last = w["end"]
    if cur:
        lines.append(f"{cur[0][0]:6.2f}-{last:6.2f} {' '.join(x[1] for x in cur)}")
    return "\n".join(lines)


def chunks(take):
    plan = json.loads((S / f"{take}.json").read_text(encoding="utf-8"))["plan"]["chunks"]
    out, t = [], 0.0
    for c in plan:
        if "song_id" in c:
            d = (c["range"]["end_ms"] - c["range"]["start_ms"]) / 1000
            name = "(kept from earlier take)"
        else:
            d = c["duration_ms"] / 1000
            name = c["text"].split("]")[0][1:]
        out.append((name, t, d))
        t += d
    return out


def rms(take, t, d, hp=False):
    af = ("highpass=f=5000," if hp else "") + "astats=metadata=0"
    e = subprocess.run(["ffmpeg", "-v", "info", "-ss", str(t), "-t", str(d), "-i", str(S / f"{take}.mp3"), "-af", af,
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"RMS level dB: (-?[\d.]+|-inf)", e)
    return float(m[-1]) if m and m[-1] != "-inf" else -99


def review_video(take, parts):
    f1, f2 = ImageFont.truetype("arialbd.ttf", 34), ImageFont.truetype("arial.ttf", 24)
    lst = []
    for i, (n, t, d) in enumerate(parts):
        im = Image.new("RGB", (640, 360), (15, 15, 20))
        dr = ImageDraw.Draw(im)
        dr.text((20, 120), n, font=f1, fill=(255, 230, 80))
        dr.text((20, 180), f"{t:.0f}s - {t + d:.0f}s", font=f2, fill=(220, 220, 220))
        im.save(R / f"{take}_c{i}.png")
        lst.append(f"file '{take}_c{i}.png'\nduration {d}")
    lst.append(f"file '{take}_c{len(parts) - 1}.png'")
    (R / f"{take}_cards.txt").write_text("\n".join(lst))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(R / f"{take}_cards.txt"),
                    "-i", str(S / f"{take}.mp3"), "-vf", "fps=1,format=yuv420p", "-c:v", "libx264", "-crf", "35",
                    "-c:a", "aac", "-b:a", "128k", "-shortest", str(R / f"{take}_review.mp4")], check=True)


def main(take):
    parts = chunks(take)
    print("WORDS:\n" + words(take))
    print("\nCHUNK            start   loud   bright(>5kHz)")
    for n, t, d in parts:
        print(f"{n[:22]:22s} {t:6.1f} {rms(take, t, d):6.1f} {rms(take, t, d, True):7.1f}")
    review_video(take, parts)
    subprocess.run([sys.executable, str(HERE / "review_song.py"), take], capture_output=True)
    r = json.loads((R / f"{take}_review.json").read_text(encoding="utf-8"))["review"]
    print(f"\nMUSE WONDER: heard audio {r['can_hear_audio']}, score {r['score']}, voices {r['voices_heard']}")
    print(r["overall"])
    for s in r["sections"]:
        print("-", s["section"][:30], "OK" if s["planned_style_achieved"] else "NO", "|", s["voices"], "|",
              s["problem"] or s["what_you_hear"][:150])
    print("FIXES:", *r["top_fixes"], sep="\n * ")


if __name__ == "__main__":
    main(sys.argv[1])
