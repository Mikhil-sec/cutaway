// Lyrics for 0:30-1:27 (pre-chorus 1 to the end of pre-chorus 2). Key lines only, placed by hand against the
// approved keyframes of shots 08-19. Times are song seconds; word numbers index words.json.
// The user's notes on the opening test: harder neon, a louder Orb whisper, not every line, readable over bright skies.
import React from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {CLEAN, HAND, Line, Rainbow, WORDS, Word, shadow} from './Opening';

const useT = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return frame / fps;
};
const r = (a: number, b: number) => Array.from({length: b - a + 1}, (_, k) => a + k);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// Harder neon than the opening: a white core and a wide coloured bloom.
const hardNeon = (c: string, k = 1) =>
  `0 0 ${3 * k}px #fff, 0 0 ${8 * k}px #fff, 0 0 ${18 * k}px ${c}, 0 0 ${36 * k}px ${c}, 0 0 ${70 * k}px ${c}, 0 0 ${110 * k}px ${c}`;

// A neon word that pops in and pulses on the beat (112 BPM); `flicker` makes it stutter like a failing tube.
const Glow: React.FC<{i: number; out: number; color: string; size: number; text?: string; flicker?: boolean}> = ({i, out, color, size, text, flicker}) => {
  const t = useT();
  const beat = 1 + 0.07 * Math.max(0, Math.cos(((t * 112) / 60) * Math.PI * 2));
  const fl = flicker ? (Math.sin(t * 37) > 0.75 || Math.sin(t * 13 + i) > 0.92 ? 0.25 : 1) : 1;
  return (
    <Word i={i} out={out} enter="pop" text={text}
      style={{fontSize: size, fontWeight: 800, color: '#fff', textShadow: hardNeon(color, beat), transform: `scale(${beat})`, opacity: fl}} />
  );
};

// The Orb: handwritten, pink, glowing; louder than in the opening test.
const Orb: React.FC<{words: number[]; out: number; size: number}> = ({words, out, size}) => (
  <span style={{fontFamily: HAND, fontSize: size, color: '#ffe3f6', textShadow: hardNeon('#ff4fcf', 0.8)}}>
    {words.map((i) => <Word key={i} i={i} out={out} enter="whisper" text={WORDS[i].t.toLowerCase()} />)}
  </span>
);

// A neon word whose colour drains to grey between `from` and `to` (song seconds).
const Drain: React.FC<{i: number; out: number; color: string; size: number; from: number; to: number; text?: string}> = ({i, out, color, size, from, to, text}) => {
  const t = useT();
  const k = interpolate(t, [from, to], [1, 0], clamp);
  const c = `color-mix(in srgb, ${color} ${Math.round(k * 100)}%, #9a9a9a)`;
  return (
    <Word i={i} out={out} enter="pop" text={text}
      style={{fontSize: size, fontWeight: 800, color: k > 0.05 ? '#fff' : '#bdbdbd', textShadow: k > 0.05 ? hardNeon(c, 0.4 + 0.6 * k) : shadow}} />
  );
};

// Withdrawal (verse 2): dark graphite handwriting on the sketch paper.
const graphite: React.CSSProperties = {fontFamily: HAND, color: '#2b2b2b', textShadow: '0 0 1px #2b2b2b, 0 1px 0 rgba(255,255,255,0.6)'};

export const Verse2Lines: React.FC = () => {
  const t = useT();
  const plain: React.CSSProperties = {fontFamily: CLEAN, color: '#fff', textShadow: shadow};
  // "yellow's" fades from yellow to graphite as he watches the hoodie drain (shot 14).
  const yellow = interpolate(t, [62.9, 64.2], [1, 0], clamp);
  // "slips": the word falls out of the frame (shot 17).
  const slip = interpolate(t, [76.6, 77.6], [0, 260], clamp);
  return (
    <>
      {/* 08a: "every face a firework" bursts among the fireworks */}
      <Line x="8%" y="5%" width="84%" style={{...plain, textAlign: 'center'}}>
        <Glow i={53} out={33.0} color="#ff3fa4" size={58} />
        <Glow i={54} out={33.0} color="#ffb63f" size={58} />
        <Glow i={55} out={33.0} color="#3fe0ff" size={40} />
        <Rainbow i={56} out={33.0} size={74} />
      </Line>

      {/* 08b: the Orb, by the glowing pocket */}
      <Line x="55%" y="40%" width="42%"><Orb words={r(61, 64)} out={34.4} size={58} /></Line>

      {/* 09a: chorus, top of the sky */}
      <Line x="4%" y="4%" width="92%" style={{...plain}}>
        <Glow i={65} out={38.6} color="#ff2d95" size={56} text="I'm" />
        <Glow i={66} out={38.6} color="#ff2d95" size={56} />
        <Glow i={67} out={38.6} color="#2dc8ff" size={56} text="I'm" />
        <Glow i={68} out={38.6} color="#2dc8ff" size={56} />
        <br />
        {r(69, 71).map((i) => <Word key={i} i={i} out={38.6} style={{fontSize: 34, fontWeight: 800}} />)}
        <Glow i={72} out={38.6} color="#ffe23f" size={92} text="BRIGHT" />
      </Line>

      {/* 09b: "every colour turned up" */}
      <Line x="6%" y="5%" width="88%" style={{...plain, textAlign: 'center'}}>
        <Word i={73} out={42.7} style={{fontSize: 40, fontWeight: 800}} />
        <Rainbow i={74} out={42.7} size={80} />
        <Glow i={75} out={42.7} color="#ff2d95" size={64} />
        <Glow i={76} out={42.7} color="#ff2d95" size={64} text="UP" />
      </Line>

      {/* 10: "close the door" over the door, the neon failing */}
      <Line x="4%" y="30%" width="44%" style={{...plain}}>
        {r(81, 83).map((i) => <Glow key={i} i={i} out={46.9} color="#c23dff" size={54} flicker />)}
        <br />
        {r(84, 86).map((i) => <Glow key={i} i={i} out={46.9} color="#c23dff" size={38} flicker />)}
      </Line>

      {/* 11: "one more for tonight" above his head, by the door */}
      <Line x="6%" y="6%" width="60%" style={{...plain}}>
        {r(97, 100).map((i) => <Glow key={i} i={i} out={51.9} color="#ff3fa4" size={i === 98 ? 70 : 48} flicker={i === 100} />)}
      </Line>

      {/* 12: the Orb's "stay a little longer" x3, each one bigger, closing in on the marble */}
      <Line x="4%" y="10%" width="50%"><Orb words={r(101, 104)} out={58.0} size={46} /></Line>
      <Line x="6%" y="74%" width="56%"><Orb words={r(105, 108)} out={58.0} size={58} /></Line>
      <Line x="26%" y="30%" width="60%"><Orb words={r(109, 112)} out={58.0} size={74} /></Line>

      {/* 14: graphite handwriting; "yellow's" drains to grey */}
      <Line x="5%" y="80%" width="80%" style={{...graphite, fontSize: 62}}>
        <Word i={119} out={64.5} enter="whisper" />
        <Word i={120} out={64.5} enter="whisper" text="yellow's"
          style={{color: `color-mix(in srgb, #ffd000 ${Math.round(yellow * 100)}%, #2b2b2b)`,
            textShadow: yellow > 0.05 ? `0 0 ${10 * yellow}px #ffd000` : graphite.textShadow}} />
        {r(121, 123).map((i) => <Word key={i} i={i} out={64.5} enter="whisper" />)}
      </Line>

      {/* 15: "my best friend's voice is muffled": the last word blurred */}
      <Line x="54%" y="6%" width="44%" style={{...graphite, fontSize: 58}}>
        {r(127, 131).map((i) => <Word key={i} i={i} out={68.5} enter="whisper" />)}
        <Word i={132} out={68.5} enter="whisper" style={{filter: 'blur(3px)', opacity: 0.7}} />
      </Line>

      {/* 16: "just one more shade": "shade" is the only colour, like the orb */}
      <Line x="5%" y="78%" width="70%" style={{...graphite, fontSize: 62}}>
        {r(136, 138).map((i) => <Word key={i} i={i} out={71.0} enter="whisper" />)}
        <Rainbow i={139} out={71.0} size={64} />
      </Line>

      {/* 17: "flooding" floods with colour; "slips" falls out of the frame */}
      <Line x="6%" y="5%" width="88%" style={{...plain, textAlign: 'center'}}>
        {r(151, 152).map((i) => <Word key={i} i={i} out={75.3} style={{fontSize: 38, fontWeight: 800}} />)}
        <Rainbow i={153} out={75.3} size={86} />
        <Word i={154} out={75.3} style={{fontSize: 38, fontWeight: 800}} />
      </Line>
      <Line x="52%" y="74%" width="46%" style={{...plain, fontSize: 40, fontWeight: 800}}>
        {r(158, 160).map((i) => <Word key={i} i={i} out={77.6} />)}
        <Word i={161} out={77.6} style={{fontSize: 52, transform: `translateY(${slip}px) rotate(${slip / 6}deg)`}} />
      </Line>

      {/* 18: "the blue was gone by noon": "blue" drains with the sky; the Orb answers */}
      <Line x="40%" y="5%" width="58%" style={{...plain}}>
        {r(164, 164).map((i) => <Word key={i} i={i} out={82.2} style={{fontSize: 36, fontWeight: 800}} />)}
        <Drain i={165} out={82.2} color="#2d7dff" size={80} from={80.9} to={81.9} />
        {r(166, 169).map((i) => <Word key={i} i={i} out={82.2} style={{fontSize: 36, fontWeight: 800}} />)}
      </Line>
      <Line x="30%" y="58%" width="50%"><Orb words={r(170, 173)} out={83.6} size={58} /></Line>

      {/* 19a: "the red out of your laugh": "red" drains like her jacket */}
      <Line x="5%" y="5%" width="60%" style={{...plain}}>
        <Drain i={176} out={85.7} color="#ff2a2a" size={86} from={84.3} to={85.5} />
        {r(177, 180).map((i) => <Word key={i} i={i} out={85.7} style={{fontSize: 38, fontWeight: 800}} />)}
      </Line>

      {/* 19b: "by two": the phone's time, as a lock-screen clock */}
      <Line x="6%" y="22%" width="40%" style={{fontFamily: CLEAN, color: '#fff', textShadow: '0 2px 18px rgba(0,0,0,0.6)'}}>
        <Word i={181} out={87.3} enter="pop" text="14:00" style={{fontSize: 120, fontWeight: 400, letterSpacing: 2}} />
      </Line>
    </>
  );
};
