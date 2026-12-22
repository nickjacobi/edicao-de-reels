/**
 * O plano da edição em números. Os instantes vêm sempre da fala (fala('...') e fim('...')), nunca digitados à mão:
 * se o corte da voz mudar, tudo se reposiciona sozinho.
 */
import type {CSSProperties} from 'react';
import {fala, fim} from './tempo';

void fala; void fim;

/** Trechos em que algo passa por trás da pessoa. Precisam de recorte: rode ferramentas/recortar.py com os quadros que "npx tsx ferramentas/dados.ts" mostrar. */
export const ATRAS: [number, number][] = [];
/** Trechos em que uma cena cobre a tela toda (a filmagem nem é desenhada). Só conte o miolo: na entrada e na saída ela ainda aparece. */
export const COBERTO: [number, number][] = [];
/** Trechos sem legenda (quando o próprio texto falado já está sendo escrito na tela). */
export const SEM_LEGENDA: [number, number][] = [];
/** Legenda em cenas de tela cheia: outra altura, ou cor escura sem sombra quando o fundo é claro. */
export const AJUSTES_LEGENDA: {de: number; ate: number; y?: number; cor?: string; semSombra?: boolean}[] = [];
/** Aproximações pontuais: cada lista começa e termina em 1, que é o enquadramento original. Ex.: [[fala('motivo') - 0.1, 1], [fala('motivo') + 0.4, 1.08], [fim('simples'), 1]] */
export const ZOOMS: [number, number][][] = [];
/** Trechos em que a filmagem inteira se move na tela (empurrada, encolhida, inclinada). O estilo se aplica ao quadro todo; o que aparece atrás fica em cenas/Fundo.tsx. */
export const FILME: {de: number; ate: number; estilo: (t: number) => CSSProperties}[] = [];
/** Frases que precisam aparecer juntas na legenda, quando a quebra automática não ficar boa. Ex.: ['jeito certo', 'vai ser'] */
export const JUNTAS: string[] = [];
/** Palavras da legenda que ficam maiores. Poucas: só as que carregam a frase. */
export const FORTES: string[] = [];
