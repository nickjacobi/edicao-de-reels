/** Tempo, curvas e fala. Tudo na tela é função só do tempo `t` (segundos): nada de animação CSS, timer ou número aleatório. */
import {Easing} from 'remotion';
import PALAVRAS from './dados/palavras.json';

export const FPS = 60, L = 1080, A = 1920;

/* ---------- curvas ---------- */
/** entrada: rápida no começo, pouso longo e macio */
export const eo = Easing.bezier(0.16, 1, 0.3, 1);
/** de um estado para outro (câmera, objeto que muda de lugar) */
export const eio = Easing.bezier(0.72, 0, 0.18, 1);
/** saída: acelera indo embora */
export const ei = Easing.bezier(0.6, 0, 0.84, 0.2);
/** movimento lento e contínuo (câmera respirando) */
export const suave = (x: number) => x * x * (3 - 2 * x);

export const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const mix = (p: number, a: number, b: number) => a + (b - a) * p;
/** 0 a 1 entre os instantes a e b */
export const prog = (t: number, a: number, b: number, curva: (x: number) => number = eo) => curva(clamp((t - a) / Math.max(1e-4, b - a)));
/** visibilidade: entra em `a`, termina de sair em `b` */
export const vis = (t: number, a: number, b = 1e9, entra = 0.5, sai = 0.3) => eo(clamp((t - a) / entra)) * (1 - ei(clamp((t - (b - sai)) / sai)));
/** segue uma lista de [instante, valor] */
export const chaves = (t: number, k: [number, number][], curva: (x: number) => number = eio) => {
  if (!k.length) return 0;
  if (t <= k[0][0]) return k[0][1];
  for (let i = 0; i < k.length - 1; i++) if (t <= k[i + 1][0]) return mix(curva((t - k[i][0]) / Math.max(1e-4, k[i + 1][0] - k[i][0])), k[i][1], k[i + 1][1]);
  return k[k.length - 1][1];
};
/** objeto parado nunca fica morto: flutua alguns pixels. Use uma semente diferente em cada um */
export const boia = (t: number, semente: number, amp = 4) => `translate(${(Math.sin(t * 0.9 + semente) * amp).toFixed(2)}px, ${(Math.sin(t * 1.13 + semente * 1.7) * amp).toFixed(2)}px)`;
export const dentro = (t: number, janelas: [number, number][]) => janelas.some(([a, b]) => t >= a && t < b);

/* ---------- fala ---------- */
export type Palavra = {w: string; s: number; e: number};
export const W = PALAVRAS as Palavra[];
const limpa = (s: string) => s.toLowerCase().normalize('NFC').replace(/[^\p{L}\p{N}%]/gu, '');
const acha = (frase: string, n: number) => {
  const alvo = frase.split(/\s+/).map(limpa).filter(Boolean);
  let vez = 0;
  for (let i = 0; i <= W.length - alvo.length; i++) if (alvo.every((a, j) => limpa(W[i + j].w) === a) && vez++ === n) return [i, i + alvo.length - 1];
  throw new Error(`fala não encontrada: "${frase}" (ocorrência ${n}). Confira src/dados/palavras.json`);
};
/** instante em que a frase começa a ser dita (n = qual ocorrência, a partir de 0) */
export const fala = (frase: string, n = 0) => W[acha(frase, n)[0]].s;
/** instante em que a última palavra da frase termina */
export const fim = (frase: string, n = 0) => W[acha(frase, n)[1]].e;
