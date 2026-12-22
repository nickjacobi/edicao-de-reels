/** Câmera. O enquadramento base é o vídeo original (zoom 1); as aproximações são pontuais, seguem o rosto e voltam para 1. */
import ROSTO from './dados/rosto.json';
import {ZOOMS} from './roteiro';
import {A, L, chaves, clamp, suave} from './tempo';

type Ponto = {t: number; x: number; topo: number; olhos: number; queixo: number};
const R = ROSTO as Ponto[];
const segue = (c: keyof Ponto, t: number) => chaves(t, R.map((r) => [r.t, r[c]] as [number, number]), suave);
/** posição do rosto na filmagem, em pixels */
export const rosto = (t: number) => ({x: segue('x', t), topo: segue('topo', t), olhos: segue('olhos', t), queixo: segue('queixo', t)});
const Z: [number, number][] = [[-1, 1]];
[...ZOOMS].sort((a, b) => a[0][0] - b[0][0]).forEach((z, i, todos) => {
  if (z[0][1] !== 1 || z[z.length - 1][1] !== 1) throw new Error('cada zoom precisa começar e terminar em 1');
  if (i && z[0][0] < todos[i - 1][todos[i - 1].length - 1][0]) throw new Error(`zooms sobrepostos em ${z[0][0].toFixed(2)} s`);
  Z.push([z[0][0] - 1e-3, 1], ...z);
});
export type Cam = {z: number; x: number; y: number};
export const cam = (t: number): Cam => {
  const z = Math.max(1, chaves(t, Z, suave));
  if (z < 1.0001) return {z: 1, x: 0, y: 0};
  const r = rosto(t);
  return {z, x: clamp(L / 2 - r.x * z, L - L * z, 0), y: clamp(r.olhos - r.olhos * z, A - A * z, 0)};
};
export const camCss = (c: Cam) => `translate(${c.x.toFixed(3)}px, ${c.y.toFixed(3)}px) scale(${c.z.toFixed(6)})`;
