"""Track HIM's body through shots 20-21 so the ghost sits on him.

The ghost (lyrics/public/ghost20.png) is keyframe s20_A redrawn as lines, so it lines up with the keyframe. Shots 20
and 21 are Kling clips from that keyframe (21 also tilted and zoomed in the edit, and the camera pushes in). For each
frame of the clean background (lyrics/public/full.mp4) this finds the similarity transform (scale, rotation, shift)
that best maps the keyframe's body region onto the frame, by edge correlation, and writes it as a CSS matrix per
frame to lyrics/src/ghost_track.json (composition pixels, 1280x720). Needs only numpy and Pillow.

    ../../.venv/Scripts/python track_ghost.py [--check]
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
FPS, W, H = 24, 1280, 720
SW, SH = 320, 180                      # working resolution
K = W / SW                             # working px -> composition px
F0, F1 = int(87.3 * FPS), int(96.0 * FPS) + 1   # shots 20 and 21
CUT21 = int(92.0 * FPS)
OUT = HERE / "lyrics" / "src" / "ghost_track.json"


def edges(g):
    g = np.asarray(Image.fromarray(g).filter(ImageFilter.GaussianBlur(0.8)), dtype=np.float32)
    gx = np.zeros_like(g); gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]
    gy[1:-1, :] = g[2:, :] - g[:-2, :]
    return np.hypot(gx, gy)


def frames():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{F0 / FPS:.4f}", "-i", str(HERE / "lyrics" / "public" / "full.mp4"),
                          "-frames:v", str(F1 - F0), "-vf", f"scale={SW}:{SH}", "-pix_fmt", "gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, SH, SW)


def fwd(p, c):
    """Similarity map keyframe -> frame (working px): x' = s R (x - c) + c + t. Returns 2x3."""
    s, th, tx, ty = p
    a, b = s * np.cos(th), s * np.sin(th)
    m = np.array([[a, -b], [b, a]])
    t = c + np.array([tx, ty]) - m @ c
    return np.hstack([m, t[:, None]])


def warp(img, m):
    """Warp a keyframe-space float image into frame space with forward map m (2x3)."""
    inv = np.linalg.inv(np.vstack([m, [0, 0, 1]]))[:2]
    return np.asarray(Image.fromarray(img).transform((SW, SH), Image.AFFINE, inv.flatten().tolist(),
                                                     resample=Image.BILINEAR), dtype=np.float32)


def score(p, kedge, kmask, fedge, c):
    m = fwd(p, c)
    e, w = warp(kedge, m), warp(kmask, m)
    if w.sum() < 200:
        return -1
    a = (e - (e * w).sum() / w.sum()) * w
    b = (fedge - (fedge * w).sum() / w.sum()) * w
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum() + 1e-9))


def refine(p, args, steps=(0.02, np.radians(0.6), 2.0, 2.0), rounds=6):
    p, best = np.array(p, float), score(p, *args)
    st = np.array(steps, float)
    for _ in range(rounds):
        moved = True
        while moved:
            moved = False
            for i in range(4):
                for sgn in (1, -1):
                    q = p.copy(); q[i] += sgn * st[i]
                    v = score(q, *args)
                    if v > best:
                        p, best, moved = q, v, True
        st /= 2
    return p, best


def main():
    key = Image.open(HERE / "keyframes" / "s20_A.png").convert("L").resize((SW, SH), Image.LANCZOS)
    kedge = edges(np.asarray(key))
    ghost = Image.open(HERE / "lyrics" / "public" / "ghost20.png").convert("L").resize((SW, SH), Image.LANCZOS)
    kmask = np.asarray(ghost.point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(9))
                       .filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
    ys, xs = np.nonzero(kmask > 0.5)
    c = np.array([xs.mean(), ys.mean()])
    fr = frames()
    out, p, log = [], None, []
    for k, f in enumerate(fr):
        n = F0 + k
        fedge = edges(f)
        args = (kedge, kmask, fedge, c)
        if p is None or n == CUT21:     # fresh start: a coarse search over scale and angle
            cands = []
            for s in np.arange(0.9, 1.6, 0.05):
                for th in np.radians(np.arange(-12, 12.1, 2)):
                    for tx in range(-60, 61, 10):
                        for ty in range(-40, 41, 10):
                            cands.append(((s, th, tx, ty), None))
            # cheap pre-pass on a subset of shifts, then refine the best few
            sc = sorted(((score(q, *args), q) for q, _ in cands[::3]), reverse=True)[:6]
            p, best = max((refine(q, args) for _, q in sc), key=lambda r: r[1])
        else:
            p, best = refine(p, args, steps=(0.01, np.radians(0.3), 1.0, 1.0), rounds=4)
        m = fwd(p, c)
        # composition px: scale the translation column (working px -> comp px); the linear part is unchanged
        out.append([round(float(v), 5) for v in (m[0, 0], m[1, 0], m[0, 1], m[1, 1], m[0, 2] * K, m[1, 2] * K)])
        log.append(f"{n / FPS:7.3f}s  s={p[0]:.3f} rot={np.degrees(p[1]):+.2f}  t=({p[2]:+.1f},{p[3]:+.1f})  ncc={best:.3f}")
        print(log[-1], flush=True)
    OUT.write_text(json.dumps({"_": "Per-frame CSS matrix(a,b,c,d,e,f) mapping the ghost (keyframe s20_A space, stretched "
                                    "to 1280x720) onto HIM in shots 20-21. Made by track_ghost.py.",
                               "fps": FPS, "first": F0, "m": out}))
    print(f"wrote {OUT} ({len(out)} frames)")


if __name__ == "__main__":
    main()
