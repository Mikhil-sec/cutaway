// 1:27 to the end: chorus 2 (ghost falls, kinetic lyrics, intrusive thoughts), the Orb's cut-off, the ink bridge,
// the knock, the final chorus with the friends, and the title on the open door. Times are song seconds.
import React from 'react';
import {Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {CLEAN, HAND, Line, WORDS, Word, shadow} from './Opening';
import ghost from './ghost.json';
import track from './ghost_track.json';

const useT = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return frame / fps;
};
const r = (a: number, b: number) => Array.from({length: b - a + 1}, (_, k) => a + k);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const warm = '#ffcf70';
const warmGlow = '0 2px 3px rgba(70,35,0,0.95), 0 0 10px rgba(90,45,0,0.8), 0 0 26px rgba(255,150,50,0.7)';

type Ev = {t: number; level: number; fall?: boolean};
const EVENTS = (ghost as {events: Ev[]}).events;

// Shot 21 (92.0-96.0): the camera pushes in (about 1.2x to 2.1x) and is tilted in the edit. track_ghost.py measured
// the keyframe-to-frame transform on every frame; average 5 frames to take out jitter.
const TRACK = track as {fps: number; first: number; m: number[][]};
const SHOT21 = [Math.round(92.0 * TRACK.fps), Math.round(96.0 * TRACK.fps) - 1];
const trackAt = (frame: number) => {
  const f = Math.min(Math.max(frame, SHOT21[0]), SHOT21[1]);
  const rows = [-2, -1, 0, 1, 2].map((d) => Math.min(Math.max(f + d, SHOT21[0]), SHOT21[1]))
    .map((g) => TRACK.m[g - TRACK.first]);
  return rows[0].map((_, k) => rows.reduce((s, row) => s + row[k], 0) / rows.length);
};

// The grey sketch ghost (white lines on black, composited with "screen") tipping out of his body on each event
// and snapping back like a rewind; the last one falls and stays until the cut to shot 22 (96.0).
// false = shots 20-21 use the AI ghost in their Kling clips. true = the drawn ghost in shot 20 (needs clips/20_take1.mp4
// as 20.mp4 and ghost.json's shot20_drawn_events_v2 as its events).
const DRAWN_GHOST = false;

export const GhostFalls: React.FC = () => {
  const t = useT();
  // Shot 21 (from 92.0) has the ghost in the Kling clip itself (take 2); the tracked composite below is the fallback.
  if (!DRAWN_GHOST || t < 87.3 || t >= 92.0) return null;
  let angle = 0, dx = 0, dy = 0, op = 0;
  // In shot 21 he fills the frame, so smaller tips keep the ghost's head in shot.
  const tip = t >= 92.0 ? 0.6 : 1;
  for (const e of EVENTS) {
    const d = t - e.t;
    if (d < 0) continue;
    const A = (e.level >= 3 ? 38 : e.level >= 2 ? 26 : e.level >= 1.5 ? 20 : 14) * tip;
    if (e.fall) {
      if (d > 1.2) continue;
      angle = interpolate(d, [0, 0.45], [0, 82], clamp);
      dy = interpolate(d, [0.2, 0.55], [0, 12], clamp);
      dx = interpolate(d, [0, 0.45], [0, 6], clamp);
      op = interpolate(d, [0, 0.08, 0.7, 0.88], [0, 0.95, 0.95, 0.5], clamp);
    } else {
      if (d > 0.42) continue;
      const jitter = Math.sin(t * 90) * 1.5;
      angle = d < 0.12 ? interpolate(d, [0, 0.12], [0, A]) : d < 0.3 ? A + jitter : interpolate(d, [0.3, 0.4], [A, 0], clamp);
      dx = (angle / A) * e.level * 2.2;
      op = interpolate(d, [0, 0.05, 0.3, 0.42], [0, 0.95, 0.95, 0], clamp);
    }
  }
  if (op <= 0.01) return null;
  // Shot 21 is tilted and zoomed in the edit and pushes in: follow the measured track.
  const in21 = tip < 1;
  const frameT = in21 ? `matrix(${trackAt(Math.round(t * TRACK.fps)).join(',')})` : '';
  const layer = (a: number, o: number, k: number) => (
    <Img key={k} src={staticFile('ghost20.png')} style={{position: 'absolute', inset: 0, width: '100%', height: '100%',
      opacity: o, transformOrigin: '72% 88%',
      transform: `translate(${dx * (k ? 0.6 : 1)}%, ${dy}%) rotate(${a}deg)`}} />
  );
  return (
    <div style={{position: 'absolute', inset: 0, transform: frameT, transformOrigin: '0 0', mixBlendMode: 'screen'}}>
      {layer(angle * 0.55, op * 0.35, 1)}
      {layer(angle, op, 0)}
    </div>
  );
};

// A glitching word: RGB split and a horizontal stutter on the beat.
const Glitch: React.FC<{i: number; out: number; size: number; text?: string; stretch?: number}> = ({i, out, size, text, stretch}) => {
  const t = useT();
  const k = Math.sin(t * 47 + i * 3) > 0.6 ? 1 : 0;
  const sx = stretch ? interpolate(t, [WORDS[i].s, WORDS[i].s + 0.4], [1, stretch], clamp) : 1;
  return (
    <Word i={i} out={out} enter="pop" text={text}
      style={{fontSize: size, fontWeight: 800, color: '#fff',
        textShadow: `${-3 - 6 * k}px 0 #ff2d6f, ${3 + 6 * k}px 0 #2de1ff, 0 2px 10px rgba(0,0,0,0.6)`,
        transform: `translateX(${k * 8}px)`, letterSpacing: `${(sx - 1) * 0.25}em`}} />
  );
};

// A timed span not tied to one sung word (intrusive thoughts, the knock line, the title).
const Timed: React.FC<{a: number; b: number; x: string; y: string; style: React.CSSProperties; children: React.ReactNode; rot?: number}> = ({a, b, x, y, style, children, rot = 0}) => {
  const t = useT();
  if (t < a - 0.1 || t > b + 0.3) return null;
  const op = interpolate(t, [a, a + 0.12, b - 0.2, b], [0, 1, 1, 0], clamp);
  const sc = interpolate(t, [a, a + 0.15], [1.4, 1], clamp);
  return <div style={{position: 'absolute', left: x, top: y, opacity: op, transform: `scale(${sc}) rotate(${rot}deg)`, whiteSpace: 'nowrap', ...style}}>{children}</div>;
};

// A word that drips: its letters run down like ink after it appears.
const Drip: React.FC<{i: number; out: number; size: number; text?: string}> = ({i, out, size, text}) => {
  const t = useT();
  const w = WORDS[i];
  const vis = interpolate(t, [w.s - 0.1, w.s + 0.2, out - 0.4, out], [0, 1, 1, 0], clamp);
  return (
    <span style={{display: 'inline-block', marginRight: '0.3em', opacity: vis}}>
      {(text ?? w.t).split('').map((ch, k) => {
        const run = Math.max(0, t - w.s - 0.3 - (k % 4) * 0.25) * (8 + (k * 7) % 11);
        return <span key={k} style={{display: 'inline-block', fontSize: size, color: '#e9e9e9', fontFamily: HAND,
          transform: `translateY(${run}px) scaleY(${1 + run / 120})`, filter: `blur(${Math.min(run / 40, 2)}px)`,
          textShadow: '0 2px 8px rgba(0,0,0,0.9)'}}>{ch}</span>;
      })}
    </span>
  );
};

const THOUGHTS: [number, number, string, string, string, number][] = [
  // start, end, x, y, text, rotation
  [90.3, 96.0, '8%', '14%', 'smile', -6], [91.0, 96.0, '62%', '10%', 'they know', 5],
  [91.7, 96.0, '40%', '60%', "don't look", -3], [92.4, 96.0, '12%', '48%', 'one more', 7],
  [92.9, 96.0, '70%', '42%', 'SMILE', -8], [93.4, 96.0, '30%', '24%', 'they know', 4],
  [93.9, 96.0, '52%', '74%', 'one more', -5], [94.3, 96.0, '4%', '72%', "don't look", 6],
  [94.7, 96.0, '78%', '66%', 'they KNOW', -4], [95.1, 96.0, '44%', '36%', 'one more', 3],
];

export const Act2Lines: React.FC = () => {
  const t = useT();
  const plain: React.CSSProperties = {fontFamily: CLEAN, color: '#fff', textShadow: shadow};
  const handWarm: React.CSSProperties = {fontFamily: HAND, color: warm, textShadow: warmGlow};
  // the Orb's last "stay a little long-": breaks up and is cut off at the slam of the light (103.0)
  const cut = t > 102.95 ? 0 : 1;
  const orbShake = t > 102.4 ? Math.sin(t * 80) * 6 : 0;
  return (
    <>
      {/* 20: "I'm fine, I'm fine, never felt this... felt this" glitching */}
      <Line x="4%" y="6%" width="70%" style={plain}>
        {r(183, 186).map((i) => <Glitch key={i} i={i} out={90.1} size={i % 2 ? 46 : 58} />)}
        <br />
        {r(187, 191).map((i) => <Glitch key={i} i={i} out={90.1} size={i >= 190 ? 40 : 34} />)}
      </Line>
      {/* "smile wide, smile wide" stretched */}
      <Line x="6%" y="76%" width="90%" style={plain}>
        <Glitch i={192} out={92.0} size={64} stretch={1.5} text="SMILE" />
        <Glitch i={193} out={92.0} size={64} stretch={1.5} text="WIDE," />
        <Glitch i={194} out={92.0} size={44} text="smile" />
        <Glitch i={195} out={92.0} size={44} text="wide," />
      </Line>
      {/* 21: "hold the colour tight, faces fading out" (misheard in the word data; sung words placed by time) */}
      <Line x="6%" y="6%" width="80%" style={plain}>
        <Glitch i={196} out={93.9} size={38} text="hold the" />
        <Glitch i={198} out={93.9} size={52} text="colour" />
        <Glitch i={199} out={93.9} size={38} text="tight," />
        <br />
        <Word i={200} out={93.9} enter="pop" text="faces" style={{fontSize: 48, fontWeight: 800}} />
        <Word i={202} out={93.9} enter="pop" text="fading" style={{fontSize: 48, fontWeight: 800, opacity: interpolate(t, [93.0, 93.8], [1, 0.25], clamp)}} />
        <Word i={203} out={93.9} enter="pop" text="out." style={{fontSize: 48, fontWeight: 800, opacity: interpolate(t, [93.6, 93.9], [1, 0.1], clamp)}} />
      </Line>
      <Line x="8%" y="80%" width="84%" style={plain}>
        {r(204, 208).map((i) => <Glitch key={i} i={i} out={95.9} size={i === 205 ? 62 : 40} />)}
      </Line>
      {/* intrusive thoughts multiplying around him */}
      {THOUGHTS.map(([a, b, x, y, text, rot], k) => (
        <Timed key={k} a={a} b={b} x={x} y={y} rot={rot}
          style={{fontFamily: HAND, fontSize: 34 + (k % 3) * 8, color: '#d9d9d9', textShadow: '0 0 6px #000, 0 0 2px #000', opacity: 0.85}}>
          {text}
        </Timed>
      ))}
      {/* 23: "gotta run, gotta hide" shatters */}
      <Line x="54%" y="70%" width="44%" style={plain}>
        {r(217, 220).map((i) => {
          const fly = interpolate(t, [99.9, 100.3], [0, 1], clamp);
          return <Word key={i} i={i} out={100.3} enter="pop"
            style={{fontSize: 46, fontWeight: 800, transform: `translate(${(i - 218.5) * 90 * fly}px, ${-60 * fly}px) rotate(${(i - 218) * 25 * fly}deg)`}} />;
        })}
      </Line>
      {/* 24: the Orb's cut-off */}
      <Line x="34%" y="40%" width="60%" style={{opacity: cut}}>
        <span style={{fontFamily: HAND, fontSize: 60, color: '#ffe3f6', textShadow: '0 0 6px #fff, 0 0 20px #ff4fcf, 0 0 50px #ff4fcf', display: 'inline-block', transform: `translateX(${orbShake}px)`}}>
          {r(221, 224).map((i) => <Word key={i} i={i} out={103.0} enter="whisper" text={i === 224 ? 'long—' : WORDS[i].t.toLowerCase()} />)}
        </span>
      </Line>
      {/* bridge: dripping ink words */}
      <Line x="8%" y="10%" width="84%"><Drip i={227} out={109.5} size={62} /><Drip i={229} out={109.5} size={62} /><Drip i={230} out={109.5} size={62} /></Line>
      <Line x="10%" y="70%" width="84%">
        <Drip i={233} out={113.3} size={54} text="singing" /><Drip i={234} out={113.3} size={54} /><Drip i={235} out={113.3} size={54} />
        <Drip i={236} out={113.3} size={54} /><Drip i={237} out={113.3} size={70} />
      </Line>
      <Line x="6%" y="8%" width="80%" style={{fontFamily: CLEAN, color: '#e0e0e0', textShadow: '0 2px 10px #000, 0 0 4px #000'}}>
        <Word i={238} out={117.1} style={{fontSize: 46, fontWeight: 800}} />
        <Word i={239} out={117.1} style={{fontSize: 34}} />
        <Word i={240} out={117.1} text="colour" style={{fontSize: 52, fontWeight: 800, color: '#9a9a9a'}} />
      </Line>
      <Line x="8%" y="12%" width="70%" style={{fontFamily: HAND, color: '#cfcfcf', textShadow: shadow}}>
        <Word i={249} out={120.3} enter="whisper" text="grey" style={{fontSize: 64}} />
        {r(250, 252).map((i) => <Word key={i} i={i} out={120.3} enter="whisper" style={{fontSize: 46, opacity: interpolate(t, [119.4, 120.3], [1, 0.2], clamp)}} />)}
      </Line>
      {/* 28: the best friend through the door */}
      <Timed a={119.6} b={121.8} x="28%" y="26%" style={{...handWarm, fontSize: 58}}>hey…</Timed>
      <Timed a={120.25} b={121.8} x="40%" y="26%" style={{...handWarm, fontSize: 58}}>you in there?</Timed>
      {/* final chorus */}
      <Line x="8%" y="76%" width="84%" style={{fontFamily: CLEAN, color: '#fff', textShadow: shadow, textAlign: 'center'}}>
        {r(253, 258).map((i) => <Word key={i} i={i} out={125.2} style={{fontSize: 44, fontWeight: 400, transform: `translateY(${Math.sin(t * 30 + i) * 1.5}px)`}} />)}
      </Line>
      <Line x="10%" y="10%" width="80%" style={{...handWarm, textAlign: 'center'}}>
        {r(259, 262).map((i) => <Word key={i} i={i} out={127.7} enter="whisper" style={{fontSize: 56}} text={WORDS[i].t.toLowerCase()} />)}
      </Line>
      <Line x="6%" y="8%" width="88%" style={{fontFamily: CLEAN, color: '#fff', textShadow: shadow}}>
        <Word i={263} out={131.8} style={{fontSize: 38}} /><Word i={264} out={131.8} style={{fontSize: 38}} />
        <Word i={265} out={131.8} style={{fontSize: 44, color: '#ff9ad5', textDecoration: 'line-through', opacity: interpolate(t, [129, 131], [1, 0.45], clamp)}} />
        <Word i={266} out={131.8} style={{fontSize: 38}} /><Word i={267} out={131.8} style={{fontSize: 38}} />
        <Word i={268} out={131.8} style={{fontSize: 44, textDecoration: 'line-through', opacity: interpolate(t, [130.5, 131.5], [1, 0.45], clamp)}} />
      </Line>
      <Line x="58%" y="22%" width="40%" style={handWarm}>
        <Word i={269} out={131.8} enter="whisper" text="we're here," style={{fontSize: 50}} />
        <Word i={270} out={131.8} enter="whisper" text="we're here." style={{fontSize: 50}} />
      </Line>
      <Line x="8%" y="78%" width="84%" style={{fontFamily: HAND, textAlign: 'center', color: '#fff', textShadow: warmGlow}}>
        {r(271, 272).map((i) => <Word key={i} i={i} out={136.4} style={{fontSize: 48}} />)}
        <Word i={273} out={136.4} text="colour" style={{fontSize: 70, color: '#ffb38a', textShadow: warmGlow}} />
        {r(274, 278).map((i) => <Word key={i} i={i} out={136.4} style={{fontSize: 48}} />)}
      </Line>
      <Line x="8%" y="78%" width="84%" style={{fontFamily: HAND, textAlign: 'center', color: '#fff', textShadow: warmGlow}}>
        <Word i={279} out={141.6} text="Soft and" style={{fontSize: 52}} />
        {r(280, 284).map((i) => <Word key={i} i={i} out={141.6} style={{fontSize: 52}} />)}
      </Line>
      {/* outro: the friends sing the Orb's hook back to him, in warm gold */}
      <Line x="6%" y="36%" width="70%" style={{...handWarm}}>
        {r(285, 288).map((i) => <Word key={i} i={i} out={146.5} enter="whisper" text={WORDS[i].t.toLowerCase()} style={{fontSize: 66}} />)}
      </Line>
      <Line x="30%" y="50%" width="68%" style={{...handWarm}}>
        {r(289, 292).map((i) => <Word key={i} i={i} out={146.5} enter="whisper" text={WORDS[i].t.toLowerCase()} style={{fontSize: 66}} />)}
      </Line>
      <Line x="30%" y="70%" width="40%" style={{fontFamily: CLEAN, color: '#fff', textShadow: shadow, textAlign: 'center'}}>
        {r(293, 294).map((i) => <Word key={i} i={i} out={148.2} enter="whisper" style={{fontSize: 56, fontWeight: 800, textShadow: '0 2px 4px rgba(60,30,0,0.9), 0 0 16px rgba(60,30,0,0.7)'}} />)}
      </Line>
      {/* the title on the open door */}
      <Timed a={148.6} b={151.0} x="0%" y="44%" style={{width: '100%', textAlign: 'center', fontFamily: CLEAN, fontWeight: 800, fontSize: 40, letterSpacing: 18, color: '#fff7e6', textShadow: warmGlow}}>
        BEHIND THE DOOR
      </Timed>
    </>
  );
};
