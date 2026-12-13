"""Build a rough cut of Behind the Door over the locked song, with shot IDs burned in, from clips/<shot>.mp4.

    .venv/Scripts/python films/behind_the_door/roughcut.py 01 07 [--name opening] [--clean] [--lyrics]

Slots come from SHOTS below (song seconds, from SHOTLIST.md). Each clip is trimmed from its start to its slot
length; a missing clip becomes a black card with the shot ID. The song (song/FINAL_song_v1.mp3) plays underneath.
Output: cuts/<name>.mp4 (1280x720, 24 fps) plus a phone copy under 30 MB.
--lyrics burns plain review captions (one line at a time, from song/FINAL_song_v1_words.json) at the bottom.
The styled lyrics are made separately in lyrics/ (Remotion).
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLIPS, CUTS = HERE / "clips", HERE / "cuts"
SONG = HERE / "song" / "FINAL_song_v2.wav"
WORDS = HERE / "song" / "FINAL_song_v1_words.json"


def lyric_lines():
    """Group the song's word timings into caption lines: (start, end, text)."""
    words = [w for w in json.loads(WORDS.read_text(encoding="utf-8"))["words"] if w.get("type", "word") == "word"]
    lines, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        t = w["text"].strip()
        nxt = words[i + 1] if i + 1 < len(words) else None
        gap = (nxt["start"] - w["end"]) if nxt else 99
        if t[-1:] in ".?!" or gap > 0.6 or (t.endswith(",") and len(cur) >= 6) or len(cur) >= 10:
            lines.append([cur[0]["start"], cur[-1]["end"], " ".join(x["text"].strip() for x in cur)])
            cur = []
    merged = []  # a tail of 1-2 words that runs straight on joins the line before it
    for ln in lines:
        if merged and len(ln[2].split()) <= 2 and ln[0] - merged[-1][1] < 0.3:
            merged[-1][1], merged[-1][2] = ln[1], merged[-1][2] + " " + ln[2]
        else:
            merged.append(ln)
    for ln in merged:
        for heard, sung in LYRIC_FIXES.items():
            ln[2] = ln[2].replace(heard, sung)
    for a, b in zip(merged, merged[1:]):  # hold each line a little, never over the next one
        a[1] = min(a[1] + 0.4, b[0])
    return merged


# Where speech-to-text misheard the song: heard -> the locked lyric (SONG.md).
LYRIC_FIXES = {
    "the city, same old lights": "the city's same old lights",
    "the yellows left": "the yellow's left",
    "all the colors I face is fading out": "hold the colour tight, faces fading out",
    "Often slow": "Soft and slow",
    "We're here.": "We're here, we're here.",
    "color": "colour",
    "gray": "grey",
}


# Where to start inside a clip when its best action comes late (seconds into the clip).
CLIP_START = {"19b": 1.5, "22": 1.0, "28": 0.6, "30": 0.6}

# Extra filters per shot, applied before scaling: the crash-out (25-29) has no colour at all (SONG.md), except the
# warm light under the door in 28; 21 gets a Dutch tilt (rotated, zoomed so no corners show).
SHOT_VF = {
    "21": "scale=iw*1.12:ih*1.12,crop=iw/1.12:ih/1.12:iw-ow:(ih-oh)*0.25",  # take 2 (AI ghost): a cut-in on him and the ghost at the right edge
    "25": "hue=s=0", "26": "hue=s=0", "27": "hue=s=0", "29": "hue=s=0",
}

SHOTS = {  # shot: (start, end) in song seconds
    "01": (0.0, 4.0), "02": (4.0, 8.6), "03": (8.6, 13.4), "04": (13.4, 18.0), "05": (18.0, 23.4),
    "06": (23.4, 26.0), "07": (26.0, 30.3), "08a": (30.3, 33.0), "08b": (33.0, 34.4), "09a": (34.4, 38.6),
    "09b": (38.6, 42.8), "10": (42.8, 47.0),
    "11": (47.0, 51.6), "12": (51.6, 58.0), "13": (58.0, 60.5), "14": (60.5, 64.6), "15": (64.6, 69.0),
    "16": (69.0, 72.9), "17": (72.9, 77.5), "18": (77.5, 83.6), "19a": (83.6, 86.0), "19b": (86.0, 87.3), "20": (87.3, 92.0),
    "21": (92.0, 96.0), "22": (96.0, 98.0), "23": (98.0, 100.0), "24": (100.0, 103.0), "25": (103.0, 105.9),
    "26": (105.9, 113.4), "27": (113.4, 120.0), "28": (120.0, 120.9), "29": (120.9, 125.4), "30": (125.4, 127.8),
    "31a": (127.8, 131.9), "31b": (131.9, 136.7), "32": (136.7, 141.8), "33": (141.8, 148.1), "34": (148.1, 151.1),
}


def ff(*a):
    (CUTS / "_parts").mkdir(parents=True, exist_ok=True)  # drawtext finds f.ttf relative to this folder
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True, cwd=CUTS / "_parts")


def main(first, last, name, clean=False, lyrics=False):
    CUTS.mkdir(exist_ok=True)
    tmp = CUTS / "_parts"
    tmp.mkdir(exist_ok=True)
    font = tmp / "f.ttf"
    shutil.copy("C:/Windows/Fonts/arialbd.ttf", font)
    ids = [s for s in SHOTS if int(first) <= int(s[:2]) <= int(last)]  # "08a" counts as shot 08
    t0, t1 = SHOTS[ids[0]][0], SHOTS[ids[-1]][1]
    parts = []
    for s in ids:
        a, b = SHOTS[s]
        skip = CLIP_START.get(s, 0)
        d = round(b - a, 3)
        out = tmp / f"{s}.mp4"
        label = ("null" if clean else
                 f"drawtext=fontfile=f.ttf:text='{s}':x=24:y=20:fontsize=40:fontcolor=yellow:box=1:boxcolor=black@0.6")
        src = CLIPS / f"{s}.mp4"
        if src.exists():
            ff("-ss", skip, "-i", src, "-t", d, "-vf", (SHOT_VF[s] + "," if s in SHOT_VF else "") + "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:"
               f"(ow-iw)/2:(oh-ih)/2,fps=24,{label},format=yuv420p", "-an", "-c:v", "libx264", "-crf", 20, out)
        else:
            ff("-f", "lavfi", "-i", f"color=black:s=1280x720:r=24:d={d}", "-vf", f"{label},format=yuv420p",
               "-c:v", "libx264", "-crf", 20, out)
        parts.append(out)
    (tmp / "list.txt").write_text("".join(f"file '{p.name}'\n" for p in parts))
    video = tmp / "video.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy",
                    video.name], check=True, cwd=tmp)
    out = CUTS / f"{name}.mp4"
    vcodec = ["-c:v", "copy"]
    if lyrics:  # one drawtext per line, the text in files so quotes need no escaping
        filters = []
        for k, (a, b, text) in enumerate(l for l in lyric_lines() if l[1] > t0 and l[0] < t1):
            (tmp / f"lyr{k}.txt").write_text(text, encoding="utf-8")
            filters.append(f"drawtext=fontfile=f.ttf:textfile=lyr{k}.txt:x=(w-tw)/2:y=h-90:fontsize=38:"
                           f"fontcolor=white:borderw=3:bordercolor=black@0.85:"
                           f"enable='between(t,{a - t0:.2f},{b - t0:.2f})'")
        if filters:
            vcodec = ["-vf", ",".join(filters), "-c:v", "libx264", "-crf", 20]
    ff("-i", video, "-ss", t0, "-t", round(t1 - t0, 3), "-i", SONG, "-map", "0:v", "-map", "1:a", *vcodec,
       "-c:a", "aac", "-b:a", "192k", "-shortest", out)
    phone = CUTS / f"{name}_phone.mp4"
    ff("-i", out, "-vf", "scale=960:-2", "-c:v", "libx264", "-crf", 26, "-c:a", "aac", "-b:a", "128k", phone)
    print(out, phone)


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    nm = sys.argv[sys.argv.index("--name") + 1] if "--name" in sys.argv else f"cut_{args[0]}-{args[1]}"
    main(args[0], args[1], nm, clean="--clean" in sys.argv, lyrics="--lyrics" in sys.argv)
