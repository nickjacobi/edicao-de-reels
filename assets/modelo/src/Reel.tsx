/** O vídeo. Só imagem: o som é montado em ferramentas/mixar.py a partir de src/sons.ts. */
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Cheia} from './cenas/Cheia';
import {Legendas} from './Legendas';
import {Fonte, Mundo} from './Mundo';
import {ID, MB, useFontes} from './kit';
import {FPS} from './tempo';

export const Reel: React.FC<{fonte: string}> = ({fonte}) => {
  const t = useCurrentFrame() / FPS, prontas = useFontes();
  if (!prontas) return null;
  return (
    <Fonte.Provider value={fonte}>
      <AbsoluteFill style={{background: ID.cores.fundo}}>
        <Mundo t={t} />
        <Cheia t={t} />
        <MB t={t}>{(tt) => <Legendas t={tt} />}</MB>
      </AbsoluteFill>
    </Fonte.Provider>
  );
};
