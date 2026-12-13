"""Approximate photosensitive-flash check (Harding/ITU-R BT.1702 style): a flash is a pair of opposing changes in
relative luminance of >= 0.1 where the darker state is < 0.8, over a large area (whole frame or a quarter of it).
More than 3 flashes in any 1 s window fails. Also counts saturated-red flashes."""
import subprocess, sys, numpy as np
path, t0 = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
W, H, FPS = 160, 90, 24
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={W}:{H}', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'],
                     capture_output=True, check=True).stdout
f = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32) / 255
lin = np.where(f <= 0.04045, f / 12.92, ((f + 0.055) / 1.055) ** 2.4)
Y = 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]
red = (lin[..., 0] / (lin.sum(axis=3) + 1e-6) >= 0.8) * lin[..., 0]   # saturated-red energy
regions = {'full': (slice(None), slice(None)), 'TL': (slice(0, H//2), slice(0, W//2)), 'TR': (slice(0, H//2), slice(W//2, None)),
           'BL': (slice(H//2, None), slice(0, W//2)), 'BR': (slice(H//2, None), slice(W//2, None))}
def flashes(series, thr):
    ev, lo, hi, last = [], series[0], series[0], 0   # transitions of >= thr since the last one, alternating
    for i, v in enumerate(series[1:], 1):
        lo, hi = min(lo, v), max(hi, v)
        if v - lo >= thr and lo < 0.8 and last != 1:
            ev.append(i); last = 1; lo = hi = v
        elif hi - v >= thr and v < 0.8 and last != -1:
            ev.append(i); last = -1; lo = hi = v
    return [ev[j] for j in range(1, len(ev), 2)]  # a flash = two opposing transitions
worst = (0, 'none', 0.0)
for name, (ys, xs) in regions.items():
    for kind, arr, thr in (('lum', Y, 0.1), ('red', red, 0.2)):
        s = arr[:, ys, xs].mean(axis=(1, 2))
        fl = np.array(flashes(s, thr))
        if len(fl) == 0: continue
        for i in range(len(s)):
            n = ((fl >= i) & (fl < i + FPS)).sum()
            if n > worst[0]: worst = (n, f'{name}/{kind}', t0 + i / FPS)
print(f'{path.split("/")[-1]}: worst = {worst[0]} flashes in 1 s ({worst[1]} at {worst[2]:.2f} s) -> ' + ('FAIL (>3/s)' if worst[0] > 3 else 'pass'))
