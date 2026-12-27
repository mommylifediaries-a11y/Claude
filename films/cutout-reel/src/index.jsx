import React from 'react';import {registerRoot,Composition} from 'remotion';import {Reel} from './Reel.jsx';
registerRoot(()=><Composition id="reel" component={Reel} width={1080} height={1920} fps={30} durationInFrames={3010}/>);
