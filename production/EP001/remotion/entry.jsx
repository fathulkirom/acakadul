import React from 'react';
import { Composition, registerRoot } from 'remotion';
import { Scene01Remotion } from './scene01-composition.jsx';

const Root = () => (
  <Composition
    id="ACAKADUL-SC01"
    component={Scene01Remotion}
    durationInFrames={1080}
    fps={24}
    width={1920}
    height={1080}
  />
);

registerRoot(Root);
