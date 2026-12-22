/** Efeitos sonoros: cada um é o som que AQUELE movimento faria de verdade. Movimento sem som próprio fica em silêncio. */
import {fala} from './tempo';

void fala;

export type Som = {
  /** instante do auge do movimento */
  t: number;
  /** arquivo em sons/efeitos */
  arquivo: string;
  /** volume no vídeo pronto, em dBFS (de -25, mais presente, a -32, quase só sentido) */
  db?: number;
  /** 'auge' (padrão): o ponto mais forte do som cai em t. 'inicio': o som começa em t (clique, caneta riscando) */
  pelo?: 'auge' | 'inicio';
  /** duração máxima, em segundos */
  dura?: number;
  /** que movimento é este */
  oque: string;
};
export const SONS: Som[] = [];
