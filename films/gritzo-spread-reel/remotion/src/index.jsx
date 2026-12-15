// Remotion's own transition presentations, applied to the reel's scene changes.
// render.py dumps the last frames of each outgoing shot (a_###.jpg) and the first
// frames of the next (b_###.jpg); this plays each pair through the presentation.
import React from 'react';
import {registerRoot, Composition, Sequence, AbsoluteFill, Img, staticFile,
        useCurrentFrame, interpolate, Easing} from 'remotion';
import {TransitionSeries, linearTiming} from '@remotion/transitions';
import {wipe} from '@remotion/transitions/wipe';
import {slide} from '@remotion/transitions/slide';
import {flip} from '@remotion/transitions/flip';
import {cube} from '@remotion/transitions/cube';
import {clockWipe} from '@remotion/transitions/clock-wipe';
import {iris} from '@remotion/transitions/iris';
import {fade} from '@remotion/transitions/fade';
import {zoomBlur} from '@remotion/transitions/zoom-blur';
import {crossZoom} from '@remotion/transitions/cross-zoom';
import {dreamyZoom} from '@remotion/transitions/dreamy-zoom';
import {linearBlur} from '@remotion/transitions/linear-blur';
import {blurSlide} from '@remotion/transitions/blur-slide';
import {swap} from '@remotion/transitions/swap';
import {bookFlip} from '@remotion/transitions/book-flip';
import {crosswarp} from '@remotion/transitions/crosswarp';
import {dissolve} from '@remotion/transitions/dissolve';
import {pushCut} from '@remotion/transitions/push-cut';
import {zoomInOut} from '@remotion/transitions/zoom-in-out';

const make = (name, o, W, H) => {
  const d = o.direction;
  switch (name) {
    case 'wipe': return wipe({direction: d || 'from-left'});
    case 'slide': return slide({direction: d || 'from-right'});
    case 'flip': return flip({direction: d || 'from-right', perspective: 2400});
    case 'cube': return cube({direction: d || 'from-right', perspective: 2400});
    case 'clockWipe': return clockWipe({width: W, height: H});
    case 'iris': return iris({width: W, height: H});
    case 'fade': return fade();
    case 'zoomBlur': return zoomBlur({});
    case 'crossZoom': return crossZoom({});
    case 'dreamyZoom': return dreamyZoom({});
    case 'linearBlur': return linearBlur({});
    case 'blurSlide': return blurSlide({direction: d || 'from-right'});
    case 'swap': return swap({});
    case 'bookFlip': return bookFlip({direction: d || 'from-right'});
    case 'crosswarp': return crosswarp({});
    case 'dissolve': return dissolve({});
    case 'pushCut': return pushCut({});
    case 'zoomInOut': return zoomInOut({});
  }
  throw new Error('unknown transition ' + name);
};

const Frames = ({dir, side, n}) => {
  const f = useCurrentFrame();
  const i = String(Math.max(0, Math.min(f, n - 1))).padStart(3, '0');
  return <AbsoluteFill><Img src={staticFile(`${dir}/${side}_${i}.jpg`)}
            style={{width: '100%', height: '100%'}}/></AbsoluteFill>;
};

// One scene change = a TransitionSeries whose whole length is the transition:
// shot A, Remotion's transition over all n frames, shot B.
// Behind 3D turns (cube, flip, swap) a soft blurred copy of the two shots, never black corners.
const Backdrop = ({dir, n}) => {
  const f = useCurrentFrame();
  const i = String(Math.max(0, Math.min(f, n - 1))).padStart(3, '0');
  const st = {width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(28px) brightness(0.82)', transform: 'scale(1.15)'};
  return <AbsoluteFill>
    <Img src={staticFile(`${dir}/b_${i}.jpg`)} style={{...st, position: 'absolute'}}/>
    <Img src={staticFile(`${dir}/a_${i}.jpg`)} style={{...st, position: 'absolute', opacity: 1 - f / (n - 1)}}/>
  </AbsoluteFill>;
};

const One = ({t, W, H}) => {
  const n = t.n;
  return <AbsoluteFill><Backdrop dir={t.dir} n={n}/><TransitionSeries>
    <TransitionSeries.Sequence durationInFrames={n}><Frames dir={t.dir} side="a" n={n}/></TransitionSeries.Sequence>
    <TransitionSeries.Transition presentation={make(t.name, t.opts || {}, W, H)}
       timing={linearTiming({durationInFrames: n, easing: Easing.inOut(Easing.cubic)})}/>
    <TransitionSeries.Sequence durationInFrames={n}><Frames dir={t.dir} side="b" n={n}/></TransitionSeries.Sequence>
  </TransitionSeries></AbsoluteFill>;
};

const All = ({list, W, H}) => {
  let off = 0;
  return <AbsoluteFill style={{backgroundColor: 'black'}}>
    {list.map((t, i) => { const s = <Sequence key={i} from={off} durationInFrames={t.n}>
                            <One t={t} W={W} H={H}/></Sequence>; off += t.n; return s; })}
  </AbsoluteFill>;
};

const Root = () => <Composition id="Transitions" component={All} fps={30} width={540} height={960}
  durationInFrames={1} defaultProps={{list: [], W: 540, H: 960}}
  calculateMetadata={({props}) => ({durationInFrames: Math.max(1, props.list.reduce((a, t) => a + t.n, 0)),
                                    width: props.W, height: props.H})}/>;
registerRoot(Root);
