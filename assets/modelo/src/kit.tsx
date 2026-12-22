/** Peças de movimento. Nenhuma cor, fonte ou forma mora aqui: tudo vem de identidade.json. */
import {loadFont} from '@remotion/fonts';
import {fitText} from '@remotion/layout-utils';
import React, {createContext, useContext, useEffect, useState} from 'react';
import {continueRender, delayRender, staticFile} from 'remotion';
import ID_JSON from '../identidade.json';
import {rosto} from './cam';
import {A, FPS, L, clamp, ei, eo} from './tempo';

/* ---------- identidade ---------- */
type Fonte = {familia: string; peso: number; espacamento: string; arquivos: {arquivo: string; peso: number}[]};
type Identidade = {
  cores: Record<'destaque' | 'sobreDestaque' | 'fundo' | 'superficie' | 'texto' | 'textoFraco' | 'legenda', string>;
  fontes: {legenda: Fonte; impacto: Fonte};
  forma: {raio: number; superficie: 'vidro' | 'solida'};
  perfil: {nome: string | null; arroba: string | null; foto: string | null};
};
export const ID = ID_JSON as unknown as Identidade;
const vazios = [
  ...Object.entries(ID.cores).filter(([, v]) => !v).map(([k]) => `cores.${k}`),
  ...(['legenda', 'impacto'] as const).flatMap((k) => [!ID.fontes[k].familia && `fontes.${k}.familia`, !ID.fontes[k].peso && `fontes.${k}.peso`].filter(Boolean)),
  ...(ID.forma.raio === null ? ['forma.raio'] : []), ...(!ID.forma.superficie ? ['forma.superficie'] : []),
];
if (vazios.length) throw new Error(`identidade.json incompleta: ${vazios.join(', ')}. Pergunte à pessoa qual é a identidade visual dela; não invente.`);

const carga = Promise.all((['legenda', 'impacto'] as const).flatMap((k) => ID.fontes[k].arquivos.map((f) => loadFont({family: ID.fontes[k].familia, url: staticFile(f.arquivo), weight: String(f.peso)}))));
/** só desenha depois que as fontes carregam: medir texto com a fonte errada estraga o alinhamento */
export const useFontes = () => {
  const [ok, setOk] = useState(false), [trava] = useState(() => delayRender('fontes'));
  useEffect(() => { carga.then(() => document.fonts.ready).then(() => { setOk(true); continueRender(trava); }); }, [trava]);
  return ok;
};
export const rgba = (hex: string, a: number) => {
  const h = hex.replace('#', ''), c = h.length === 3 ? [...h].map((x) => x + x).join('') : h, n = parseInt(c.slice(0, 6), 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
};
export const texto = (tam: number, cor = ID.cores.texto, qual: 'legenda' | 'impacto' = 'legenda', peso = ID.fontes[qual].peso): React.CSSProperties => ({
  fontFamily: ID.fontes[qual].familia, fontWeight: peso, letterSpacing: ID.fontes[qual].espacamento, fontSize: tam, color: cor, lineHeight: 1.12, fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap',
});

/* ---------- borrão de movimento ---------- */
type Passe = {fundo: boolean; op: number};
const PasseCtx = createContext<Passe>({fundo: false, op: 1});
/**
 * Borrão de movimento de verdade: desenha `n` instantes dentro do mesmo quadro e tira a média.
 * n = 6 para quase tudo, 9 para coisa grande e rápida. Acima de uns 12 o branco começa a escurecer.
 * Fundo liso e coisa parada ficam FORA dele: não ganham nada e podem manchar.
 * Serve para elementos soltos (com transparência). Para foto ou filmagem que ocupa a tela, use MBOpaco.
 */
export const MB: React.FC<{t: number; n?: number; obturador?: number; children: (t: number) => React.ReactNode}> = ({t, n = 6, obturador = 0.9 / FPS, children}) =>
  n <= 1 ? <>{children(t)}</> : (
    <div style={{position: 'absolute', inset: 0, isolation: 'isolate'}}>
      {Array.from({length: n}, (_, i) => <div key={i} style={{position: 'absolute', inset: 0, opacity: 1 / n, mixBlendMode: 'plus-lighter'}}>{children(t - (obturador * i) / (n - 1))}</div>)}
    </div>
  );
/** Borrão para camada OPACA que cobre a área toda (a filmagem sendo empurrada, uma foto grande): somar fatias finas mancharia a imagem. */
export const MBOpaco: React.FC<{t: number; n?: number; obturador?: number; children: (t: number) => React.ReactNode}> = ({t, n = 18, obturador = 0.9 / FPS, children}) => (
  <div style={{position: 'absolute', inset: 0, isolation: 'isolate'}}>
    {Array.from({length: n}, (_, i) => <div key={i} style={{position: 'absolute', inset: 0, opacity: 1 / (i + 1)}}>{children(t - (obturador * i) / Math.max(1, n - 1))}</div>)}
  </div>
);
/** Igual ao MB, mas para cenas com Painel de vidro: o desfoque do fundo é desenhado antes, uma vez só. */
export const Cena: React.FC<{t: number; n?: number; children: (t: number) => React.ReactNode}> = ({t, n = 6, children}) => (
  <>
    <PasseCtx.Provider value={{fundo: true, op: 1}}><div style={{position: 'absolute', inset: 0, visibility: 'hidden'}}>{children(t)}</div></PasseCtx.Provider>
    <MB t={t} n={n}>{children}</MB>
  </>
);

/* ---------- entrada e saída padrão ---------- */
/** desliza, cresce e o desfoque some. `p` vai de 0 a 1: use vis(t, entra, sai) */
export const Entra: React.FC<{p: number; x?: number; y?: number; escala?: number; desfoque?: number; origem?: string; style?: React.CSSProperties; children?: React.ReactNode}> = ({p, x = 0, y = 34, escala = 0.07, desfoque = 10, origem, style, children}) => {
  const passe = useContext(PasseCtx);
  if (p <= 0.002) return null;
  const q = 1 - p, op = clamp(p * 1.35), transform = `translate(${(q * x).toFixed(2)}px, ${(q * y).toFixed(2)}px) scale(${(1 - q * escala).toFixed(4)})`;
  if (passe.fundo) return <PasseCtx.Provider value={{fundo: true, op: passe.op * op}}><div style={{...style, transform, transformOrigin: origem}}>{children}</div></PasseCtx.Provider>;
  return <div style={{...style, opacity: op, transform, transformOrigin: origem, filter: q > 0.01 ? `blur(${(q * desfoque).toFixed(2)}px)` : undefined}}>{children}</div>;
};

/* ---------- superfície ---------- */
/** cartão do tamanho do conteúdo: não passe largura fixa se o texto for curto */
export const Painel: React.FC<{raio?: number; style?: React.CSSProperties; children?: React.ReactNode}> = ({raio = ID.forma.raio, style, children}) => {
  const passe = useContext(PasseCtx), vidro = ID.forma.superficie === 'vidro';
  if (passe.fundo) return !vidro ? <div style={{...style, borderRadius: raio}}>{children}</div> : (
    <div style={{...style, borderRadius: raio, visibility: 'visible', opacity: passe.op, backdropFilter: 'blur(34px) saturate(1.5)', background: 'none', boxShadow: 'none'}}><div style={{display: 'contents', visibility: 'hidden'}}>{children}</div></div>
  );
  return <div style={{borderRadius: raio, background: vidro ? rgba(ID.cores.superficie, 0.46) : ID.cores.superficie, boxShadow: `inset 0 0 0 1.5px ${rgba(ID.cores.texto, 0.12)}, 0 28px 70px rgba(0,0,0,0.34), 0 6px 18px rgba(0,0,0,0.18)`, ...style}}>{children}</div>;
};

/* ---------- texto de impacto ---------- */
/**
 * Bloco justificado: cada linha ganha o tamanho que faz as duas laterais se alinharem.
 * Sem `y`, ele se encaixa sozinho entre o topo da tela e a cabeça, cobrindo só um pedaço da última linha (`cobre`).
 * `linhas[i].entra` é o instante em que aquela linha é falada. Coloque em cenas/Atras.tsx para ficar atrás da pessoa.
 */
export const Impacto: React.FC<{t: number; linhas: {texto: string; entra: number; cor?: string}[]; sai: number; x?: number; y?: number; largura?: number; cobre?: number}> = ({t, linhas, sai, x, y, largura = 860, cobre = 0.16}) => {
  const f = ID.fontes.impacto, ALT = 0.86, TOPO = 110;
  const medir = (w: number) => linhas.map((l) => fitText({text: l.texto, withinWidth: w, fontFamily: f.familia, fontWeight: String(f.peso), letterSpacing: f.espacamento}).fontSize);
  const cheio = medir(largura), soma = cheio.reduce((a, b) => a + b, 0) * ALT, escondido = cheio[cheio.length - 1] * ALT * cobre;
  const cabeca = rosto(linhas[0].entra).topo, cabe = y === undefined ? Math.min(1, (cabeca - TOPO) / (soma - escondido)) : 1;
  const tam = cheio.map((v) => v * cabe), larg = largura * cabe, y0 = y ?? cabeca - (soma - escondido) * cabe, x0 = x ?? (L - larg) / 2;
  let topo = 0;
  return (
    <div style={{position: 'absolute', left: x0, top: y0, width: larg}}>
      {linhas.map((l, k) => {
        const alt = tam[k] * ALT, meu = topo; topo += alt;
        const s = ei(clamp((t - (sai - 0.28)) / 0.28)), ps = l.texto.split(' ');
        return (
          <div key={k} style={{...texto(tam[k], l.cor ?? ID.cores.texto, 'impacto'), position: 'absolute', left: 0, top: meu, width: larg, height: alt, lineHeight: `${alt}px`, textAlign: 'center', opacity: 1 - s, transform: `translateY(${(-46 * s).toFixed(2)}px)`, filter: s > 0.01 ? `blur(${(14 * s).toFixed(1)}px)` : undefined}}>
            {ps.map((w, i) => { const p = eo(clamp((t - l.entra - i * 0.05) / 0.42)), q = 1 - p; return <span key={i} style={{display: 'inline-block', whiteSpace: 'pre', opacity: clamp(p * 1.6), transform: `translateY(${(q * tam[k] * 0.55).toFixed(2)}px) scale(${(1 - 0.12 * q).toFixed(4)})`, filter: q > 0.01 ? `blur(${(q * 16).toFixed(1)}px)` : undefined}}>{w}{i < ps.length - 1 ? ' ' : ''}</span>; })}
          </div>
        );
      })}
    </div>
  );
};

/* ---------- peças pequenas ---------- */
/** linha que se desenha; `p` de 0 a 1. Use dentro de um <svg> */
export const Traco: React.FC<{d: string; p: number; largura?: number; cor?: string}> = ({d, p, largura = 5, cor = ID.cores.destaque}) =>
  p <= 0.001 ? null : <path d={d} pathLength={1} fill="none" stroke={cor} strokeWidth={largura} strokeLinecap="round" strokeLinejoin="round" strokeDasharray="1 1" strokeDashoffset={1 - clamp(p)} />;
/** texto sendo digitado enquanto é falado: `ate` = quantas letras já apareceram */
export const Digitado: React.FC<{t: number; texto: string; ate: number; cursor?: boolean}> = ({t, texto: s, ate, cursor = true}) => (
  <>{s.slice(0, Math.floor(ate))}{cursor && <i style={{display: 'inline-block', width: '0.08em', height: '1em', marginLeft: '0.04em', verticalAlign: '-0.14em', background: 'currentColor', opacity: ate < s.length || Math.floor(t * 2.4) % 2 === 0 ? 1 : 0}} />}</>
);
export const TELA: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width: L, height: A};
