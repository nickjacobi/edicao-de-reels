import React from 'react';
import {Composition} from 'remotion';
import DUR from './dados/duracao.json';
import {Reel} from './Reel';
import {FPS} from './tempo';

export const Raiz: React.FC = () => <Composition id="Reel" component={Reel} width={1080} height={1920} fps={FPS} durationInFrames={DUR.quadros} defaultProps={{fonte: ''}} />;
