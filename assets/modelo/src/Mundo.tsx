/** Filmagem > o que passa atrás da pessoa > pessoa recortada > o que fica na frente. Tudo sob a mesma câmera. */
import React, {createContext, useContext} from 'react';
import {Img, useCurrentFrame} from 'remotion';
import {Atras} from './cenas/Atras';
import {Frente} from './cenas/Frente';
import {Fundo} from './cenas/Fundo';
import {cam, camCss} from './cam';
import {Cena, ID, MBOpaco, TELA} from './kit';
import {ATRAS, COBERTO, FILME} from './roteiro';
import {dentro} from './tempo';

/** endereço dos quadros da filmagem (servidor local de ferramentas/renderizar.mjs) */
export const Fonte = createContext('');
export const useQuadro = () => `${useContext(Fonte)}/quadros/${String(useCurrentFrame()).padStart(5, '0')}.jpg`;
const Camada: React.FC<{t: number; children: React.ReactNode}> = ({t, children}) => <div style={{...TELA, transformOrigin: '0 0', transform: camCss(cam(t))}}>{children}</div>;

/** A filmagem para usar dentro de uma cena: na tela de um celular, em uma lente, em um recorte. Preenche o elemento em que estiver. */
export const Filmagem: React.FC<{style?: React.CSSProperties}> = ({style}) => <Img src={useQuadro()} style={{width: '100%', height: '100%', objectFit: 'cover', display: 'block', ...style}} />;

export const Mundo: React.FC<{t: number}> = ({t}) => {
  const f = FILME.find((x) => t >= x.de && t < x.ate);
  return f ? <MBOpaco t={t}>{(tt) => <div style={{...TELA, background: ID.cores.fundo}}><Fundo t={tt} /><div style={{...TELA, overflow: 'hidden', ...f.estilo(tt)}}><Camadas t={tt} n={1} /></div></div>}</MBOpaco> : <Camadas t={t} />;
};
const Camadas: React.FC<{t: number; n?: number}> = ({t, n = 6}) => {
  const src = useQuadro(), recorte = src.replace('/quadros/', '/recorte/').replace('.jpg', '.webp'), atras = dentro(t, ATRAS);
  if (dentro(t, COBERTO)) return null;
  return (
    <>
      <Camada t={t}><Img src={src} style={TELA} /></Camada>
      {atras && <Cena t={t} n={n}>{(tt) => <Camada t={tt}><Atras t={tt} /></Camada>}</Cena>}
      {atras && <Camada t={t}><Img src={recorte} style={TELA} /></Camada>}
      <Cena t={t} n={n}>{(tt) => <Camada t={tt}><Frente t={tt} /></Camada>}</Cena>
    </>
  );
};
