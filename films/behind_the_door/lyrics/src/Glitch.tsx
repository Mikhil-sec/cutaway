// Picture glitches on the hits of chorus 2 (87.3-98.0 s), so the picture cuts as hard as the distorted vocal.
// The hits are the song's measured onsets (spectral flux on song/FINAL_song_v2.wav, z-score >= 3) with their
// strength; each hit gives a few frames of RGB split, slice tear, zoom punch and a short freeze (a stutter), and the
// hardest ones a flash. Only the background glitches: the lyrics and intrusive words above it stay as they are.
import React from 'react';
import {AbsoluteFill, Freeze, OffthreadVideo, random, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

// [song seconds, onset strength]
const HITS: [number, number][] = [
  [87.21, 3.9], [88.10, 5.4], [88.71, 4.4], [89.01, 3.5], [89.31, 3.8], [90.50, 4.4], [91.11, 4.7], [91.85, 3.0],
  [92.31, 4.0], [93.51, 3.6], [93.81, 3.3], [94.40, 3.2], [94.54, 3.0], [94.71, 3.3], [95.31, 3.6], [95.91, 3.5],
  [96.06, 4.1], [96.51, 3.5], [97.11, 3.7], [97.78, 3.4], [98.04, 3.4],
];
const LEN = 0.17;  // seconds a glitch lasts (4 frames)
// The background: the clean cut upscaled to 1080p by upscale_bg.py ('full.mp4' is the 720p original).
export const BG = 'full_1080.mp4';

const Video: React.FC<{style?: React.CSSProperties}> = ({style}) => (
  <OffthreadVideo src={staticFile(BG)} muted style={{position: 'absolute', inset: 0, width: '100%', height: '100%', ...style}} />
);

export const ChorusGlitch: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const t = frame / fps;
  if (t < 87.0 || t > 98.4) return null;
  const k = HITS.findIndex(([h]) => t >= h && t < h + LEN);
  if (k < 0) return null;
  const [h, s] = HITS[k];
  const amt = Math.min(1, (s - 2.5) / 2.5) * (1 - (t - h) / LEN);   // 0..1, decays over the glitch
  const hitFrame = Math.round(h * fps);
  const split = Math.round(6 + 22 * amt);
  const punch = 1 + 0.07 * amt;
  const jx = (random(`jx${k}${frame}`) - 0.5) * 30 * amt;
  const slices = [0, 1, 2].map((i) => {
    const y = Math.round(random(`y${k}${i}`) * 80);
    const hgt = 4 + Math.round(random(`h${k}${i}`) * 12);
    const dx = (random(`dx${k}${i}${frame}`) - 0.5) * width * 0.12 * amt;
    return {y, hgt, dx};
  });
  // a stutter: the first two frames of each hit hold on the hit frame
  const freeze = frame - hitFrame < 2;
  const body = (
    <AbsoluteFill style={{backgroundColor: 'black', transform: `translateX(${jx}px) scale(${punch})`}}>
      <svg width="0" height="0" style={{position: 'absolute'}}>
        <filter id="onlyR"><feColorMatrix type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" /></filter>
        <filter id="onlyGB"><feColorMatrix type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 1 0" /></filter>
      </svg>
      <Video style={{filter: 'url(#onlyR)', transform: `translateX(${-split}px)`}} />
      <Video style={{filter: 'url(#onlyGB)', transform: `translateX(${split}px)`, mixBlendMode: 'screen'}} />
      {slices.map(({y, hgt, dx}, i) => (
        <div key={i} style={{position: 'absolute', inset: 0, clipPath: `inset(${y}% 0 ${Math.max(0, 100 - y - hgt)}% 0)`,
          transform: `translateX(${dx}px)`}}>
          <Video style={{filter: `hue-rotate(${Math.round(random(`hue${k}${i}`) * 180)}deg) saturate(1.6)`}} />
        </div>
      ))}
      {s >= 4.4 && t - h < 1 / fps ? <AbsoluteFill style={{backgroundColor: 'white', opacity: 0.28}} /> : null}
    </AbsoluteFill>
  );
  return freeze ? <Freeze frame={hitFrame}>{body}</Freeze> : body;
};
