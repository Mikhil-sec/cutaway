// Lyric test for the opening (0:00-0:30). Each line is placed, styled and animated by hand; word timings come
// from ElevenLabs speech-to-text of the locked song (words.json, index = word number in the song).
import React from 'react';
import {AbsoluteFill, Audio, OffthreadVideo, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFont as loadMontserrat} from '@remotion/google-fonts/Montserrat';
import {loadFont as loadCaveat} from '@remotion/google-fonts/Caveat';
import words from './words.json';

export const {fontFamily: CLEAN} = loadMontserrat('normal', {weights: ['400', '800'], subsets: ['latin']});
export const {fontFamily: HAND} = loadCaveat('normal', {weights: ['500'], subsets: ['latin']});

export type W = {t: string; s: number; e: number};
export const WORDS = words as W[];

// One word that rises and fades in at its sung time and fades out with its line.
export const Word: React.FC<{
  i: number; out: number; style?: React.CSSProperties; enter?: 'rise' | 'pop' | 'whisper'; text?: string;
}> = ({i, out, style, enter = 'rise', text}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const w = WORDS[i];
  const start = w.s - 0.08;
  const p = spring({frame: frame - start * fps, fps, config: enter === 'pop' ? {damping: 9, stiffness: 160} : {damping: 200}});
  const fadeOut = interpolate(t, [out - 0.35, out], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const opacity = Math.min(p, fadeOut);
  const y = enter === 'rise' ? interpolate(p, [0, 1], [18, 0]) : enter === 'whisper' ? interpolate(p, [0, 1], [10, 0]) - (t - start) * 4 : 0;
  const scale = enter === 'pop' ? interpolate(p, [0, 1], [0.4, 1]) : 1;
  const blur = enter === 'whisper' ? interpolate(p, [0, 1], [6, 0]) : 0;
  const {transform: extra, opacity: own, ...rest} = style ?? {};  // a style's own opacity multiplies the fade
  return (
    <span style={{display: 'inline-block', marginRight: '0.28em', opacity: opacity * Number(own ?? 1),
      transform: `translateY(${y}px) scale(${scale}) ${extra ?? ''}`,
      filter: blur ? `blur(${blur}px)` : undefined, ...rest}}>
      {text ?? w.t}
    </span>
  );
};

export const Line: React.FC<{x: string; y: string; children: React.ReactNode; style?: React.CSSProperties; width?: string}> = ({x, y, children, style, width = '60%'}) => (
  <div style={{position: 'absolute', left: x, top: y, width, lineHeight: 1.15, ...style}}>{children}</div>
);

export const shadow = '0 2px 10px rgba(0,0,0,0.55)';
export const neon = (c: string) => `0 0 6px #fff, 0 0 14px ${c}, 0 0 30px ${c}, 0 0 60px ${c}`;

// "every colour swirled inside": each letter cycles through the rainbow and wobbles.
export const Rainbow: React.FC<{i: number; out: number; size: number}> = ({i, out, size}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const w = WORDS[i];
  const vis = interpolate(t, [w.s - 0.1, w.s + 0.25, out - 0.35, out], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const txt = w.t.replace(/color/i, 'colour');
  return (
    <span style={{display: 'inline-block', marginRight: '0.3em', opacity: vis}}>
      {txt.split('').map((ch, k) => (
        <span key={k} style={{display: 'inline-block', fontSize: size, color: `hsl(${(k * 40 + t * 220) % 360},95%,65%)`,
          transform: `translateY(${Math.sin(t * 5 + k) * 4}px) rotate(${Math.sin(t * 3 + k) * 6}deg)`,
          textShadow: `0 0 12px hsl(${(k * 40 + t * 220) % 360},95%,60%)`}}>{ch}</span>
      ))}
    </span>
  );
};

// Neon word that pulses with the beat (112 BPM) after it pops in.
export const Neon: React.FC<{i: number; out: number; color: string; size: number; text?: string}> = ({i, out, color, size, text}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const beat = 1 + 0.06 * Math.max(0, Math.cos(((t * 112) / 60) * Math.PI * 2));
  return (
    <Word i={i} out={out} enter="pop" text={text}
      style={{fontSize: size, fontWeight: 800, color: '#fff', textShadow: neon(color), transform: `scale(${beat})`}} />
  );
};

export const OpeningLines: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const title = interpolate(t, [0.8, 1.6, 3.4, 4.0], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const base: React.CSSProperties = {fontFamily: CLEAN, color: '#fff', textShadow: shadow};
  const r = (a: number, b: number) => Array.from({length: b - a + 1}, (_, k) => a + k);
  return (
    <AbsoluteFill>

      {/* Title over the opening rooftop */}
      <div style={{position: 'absolute', left: 60, top: 54, fontFamily: CLEAN, fontWeight: 800, fontSize: 30, letterSpacing: 14,
        color: '#fff', opacity: title, textShadow: shadow}}>BEHIND THE DOOR</div>

      {/* Shot 03 - clean, calm: bottom-left over the brick wall */}
      <Line x="6%" y="64%" width="50%" style={{...base, fontSize: 40, fontWeight: 800}}>
        {r(0, 2).map((i) => <Word key={i} i={i} out={13.2} />)}
        <br />
        {r(3, 6).map((i) => <Word key={i} i={i} out={13.2} style={{fontWeight: 400, fontSize: 30}} />)}
      </Line>

      {/* Shot 04 - "same old" in grey, nouns bold, stacked in the sky */}
      <Line x="58%" y="8%" width="40%" style={{...base, fontSize: 34}}>
        <Word i={7} out={17.9} style={{fontWeight: 400, color: '#ddd'}} /><Word i={8} out={17.9} style={{fontWeight: 400, color: '#ddd'}} />
        <Word i={9} out={17.9} style={{fontWeight: 800}} /><br />
        <Word i={10} out={17.9} style={{fontWeight: 400, color: '#ddd'}} /><Word i={11} out={17.9} style={{fontWeight: 400, color: '#ddd'}} />
        <Word i={12} out={17.9} style={{fontWeight: 800}} /><br />
        <Word i={13} out={17.9} style={{fontWeight: 400}} /><Word i={14} out={17.9} style={{fontWeight: 800}} />
        <Word i={15} out={17.9} style={{fontWeight: 400, color: '#ddd'}} /><Word i={16} out={17.9} style={{fontWeight: 400, color: '#ddd'}} />
        <Word i={17} out={17.9} style={{fontWeight: 800, color: '#ffe9a8', textShadow: '0 0 12px #ffcf6b, 0 0 26px #ffb84d'}} />
      </Line>

      {/* Shot 05 - the offer: small line top-right, the rainbow words under the marble */}
      <Line x="55%" y="12%" width="42%" style={{...base, fontSize: 30}}>
        {r(18, 22).map((i) => <Word key={i} i={i} out={21.5} style={{fontWeight: i === 22 ? 800 : 400}} />)}
      </Line>
      <Line x="14%" y="74%" width="60%" style={{...base, fontWeight: 800}}>
        {r(23, 26).map((i) => <Rainbow key={i} i={i} out={23.3} size={44} />)}
      </Line>

      {/* "Said it's only for tonight" whispered, then "so I opened up and tried" beside his face in shot 06 */}
      <Line x="30%" y="88%" width="60%" style={{fontFamily: HAND, fontSize: 36, color: '#fff', textShadow: shadow}}>
        {r(27, 31).map((i) => <Word key={i} i={i} out={23.5} enter="whisper" />)}
      </Line>
      <Line x="62%" y="30%" width="34%" style={{...base, fontSize: 38}}>
        {r(32, 36).map((i) => <Word key={i} i={i} out={26.3} />)}
        <Word i={37} out={26.3} style={{fontWeight: 800, textShadow: `${shadow}, 0 0 18px hsl(${(t * 200) % 360},90%,60%)`}} />
      </Line>

      {/* Shot 07 - neon floods in: red top-left, blue top-right, pulsing on the beat */}
      <Line x="5%" y="8%" width="46%" style={{fontFamily: CLEAN}}>
        <Word i={38} out={30.3} style={{fontSize: 28, color: '#fff', textShadow: shadow}} /><Word i={39} out={30.3} style={{fontSize: 28, color: '#fff', textShadow: shadow}} />
        <Neon i={40} out={30.3} color="#ff2d55" size={64} />
        <Word i={41} out={30.3} style={{fontSize: 28, color: '#fff', textShadow: shadow}} />
        <Neon i={42} out={30.3} color="#ff2d55" size={78} />
      </Line>
      <Line x="56%" y="20%" width="44%" style={{fontFamily: CLEAN}}>
        {r(43, 44).map((i) => <Word key={i} i={i} out={30.3} style={{fontSize: 28, color: '#fff', textShadow: shadow}} />)}
        <Neon i={45} out={30.3} color="#2d7dff" size={64} />
        {r(46, 47).map((i) => <Word key={i} i={i} out={30.3} style={{fontSize: 28, color: '#fff', textShadow: shadow}} />)}
        <Neon i={48} out={30.3} color="#2d7dff" size={84} text="blue." />
      </Line>

      {/* The Orb's whisper: tiny, pink, drifting up near the centre */}
      <Line x="40%" y="56%" width="30%" style={{fontFamily: HAND, fontSize: 34, color: '#ffd1f0', textShadow: '0 0 10px #ff5fd2, 0 0 22px #ff5fd2'}}>
        {r(49, 52).map((i) => <Word key={i} i={i} out={30.3} enter="whisper" text={WORDS[i].t.toLowerCase()} />)}
      </Line>
    </AbsoluteFill>
  );
};

export const Opening: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: 'black'}}>
    <OffthreadVideo src={staticFile('opening.mp4')} muted />
    <Audio src={staticFile('opening.mp4')} />
    <OpeningLines />
  </AbsoluteFill>
);
