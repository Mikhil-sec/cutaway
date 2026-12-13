import React from 'react';
import {AbsoluteFill, Audio, Composition, OffthreadVideo, staticFile} from 'remotion';
import {Opening, OpeningLines} from './Opening';
import {Verse2Lines} from './Verse2';
import {Act2Lines, GhostFalls} from './Act2';
import {BG, ChorusGlitch} from './Glitch';

export const FPS = 24;

// 0:00-1:27 (shots 01-19): the clean rough cut with the styled lyrics so far.
const Act1: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: 'black'}}>
    <OffthreadVideo src={staticFile('act1.mp4')} muted />
    <Audio src={staticFile('act1.mp4')} />
    <OpeningLines />
    <Verse2Lines />
  </AbsoluteFill>
);

// The whole film: clean cut (public/full.mp4), the ghost falls, all lyrics, and the final mix (song + effects).
const Full: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: 'black'}}>
    <OffthreadVideo src={staticFile(BG)} muted />
    <ChorusGlitch />
    <GhostFalls />
    <Audio src={staticFile('mix.wav')} />
    <OpeningLines />
    <Verse2Lines />
    <Act2Lines />
  </AbsoluteFill>
);

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Opening" component={Opening} durationInFrames={Math.round(30.3 * FPS)} fps={FPS} width={1280} height={720} />
    <Composition id="Act1" component={Act1} durationInFrames={Math.round(87.3 * FPS)} fps={FPS} width={1280} height={720} />
    <Composition id="Full" component={Full} durationInFrames={Math.round(151.1 * FPS)} fps={FPS} width={1280} height={720} />
  </>
);
