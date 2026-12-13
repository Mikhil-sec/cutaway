"""Upscale the clean background (lyrics/public/full.mp4, 1280x720) to 1920x1080 with Real-ESRGAN's anime video model.

Free, on the local GPU (~3 s a frame). Works in chunks so a stop loses at most one chunk; re-running skips finished
chunks. Output: lyrics/public/full_1080.mp4 (keyframe every 24 frames so Remotion can seek), used by Root.tsx and
Glitch.tsx. Re-run after any change to the clean cut (delete upscale_work/ first).

    ../../.venv/Scripts/python upscale_bg.py [--chunk 400]
"""
import argparse
import shutil
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ESRGAN = HERE.parents[1] / "tools" / "realesrgan" / "realesrgan-ncnn-vulkan.exe"
SRC = HERE / "lyrics" / "public" / "full.mp4"
OUT = HERE / "lyrics" / "public" / "full_1080.mp4"
WORK = HERE / "upscale_work"
FPS = 24


def frames(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_frames", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return int(r.stdout.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chunk", type=int, default=400)
    a = ap.parse_args()
    n = frames(SRC)
    WORK.mkdir(exist_ok=True)
    parts, t0 = [], time.time()
    for c, start in enumerate(range(0, n, a.chunk)):
        part = WORK / f"part_{c:03d}.mp4"
        parts.append(part)
        if part.exists():
            continue
        count = min(a.chunk, n - start)
        tmp = WORK / "tmp"
        shutil.rmtree(tmp, ignore_errors=True)
        (tmp / "in").mkdir(parents=True)
        (tmp / "out").mkdir()
        subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start / FPS:.5f}", "-i", str(SRC), "-frames:v", str(count),
                        str(tmp / "in" / "%05d.png")], check=True)
        subprocess.run([str(ESRGAN), "-i", str(tmp / "in"), "-o", str(tmp / "out"), "-n", "realesr-animevideov3",
                        "-s", "2", "-f", "png"], check=True, capture_output=True)
        got = len(list((tmp / "out").glob("*.png")))
        if got != count:
            raise SystemExit(f"chunk {c}: {got} of {count} frames came back")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", str(tmp / "out" / "%05d.png"),
                        "-vf", "scale=1920:1080:flags=lanczos", "-c:v", "libx264", "-crf", "14", "-preset", "slow",
                        "-pix_fmt", "yuv420p", "-g", str(FPS), str(part.with_suffix(".tmp.mp4"))], check=True)
        part.with_suffix(".tmp.mp4").rename(part)
        shutil.rmtree(tmp)
        el = time.time() - t0
        print(f"chunk {c} ({start}-{start + count - 1} of {n}) done, {el / 60:.0f} min so far", flush=True)
    lst = WORK / "parts.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    "-movflags", "+faststart", str(OUT)], check=True)
    print(f"wrote {OUT} ({frames(OUT)} frames; source {n})")


if __name__ == "__main__":
    main()
