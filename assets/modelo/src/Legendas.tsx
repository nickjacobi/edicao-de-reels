/** Legenda rápida logo abaixo do queixo. Cada palavra entra quando é falada, em blocos curtos de até três palavras. */
import React from 'react';
import {ID, texto} from './kit';
import ROSTO from './dados/rosto.json';
import {AJUSTES_LEGENDA, FORTES, JUNTAS, SEM_LEGENDA} from './roteiro';
import {L, W, clamp, dentro, ei, eo} from './tempo';

type Bloco = {i: number; n: number; forte: boolean};
const limpa = (s: string) => s.toLowerCase().replace(/[^\p{L}\p{N}%]/gu, '');
const fortes = new Set(FORTES.map(limpa));
/** palavras que não podem terminar um bloco: ficam com a seguinte ("100 mil", "de criar") */
const PRESA = /^(a|o|as|os|um|uma|de|do|da|dos|das|e|é|em|no|na|nos|nas|que|se|com|sem|por|pra|pro|para|eu|meu|minha|seu|sua|não|the|of|to|and|in|el|la|los|las|y|un|una|con|\p{N}+)$/u;
/** começo e fim (em índices) de cada frase que tem de ficar junta */
const juntas = JUNTAS.flatMap((f) => {
  const a = f.split(/\s+/).map(limpa), r: [number, number][] = [];
  for (let i = 0; i <= W.length - a.length; i++) if (a.every((x, k) => limpa(W[i + k].w) === x)) r.push([i, i + a.length]);
  if (!r.length) throw new Error(`JUNTAS: não achei "${f}" na fala`);
  return r;
});
/** escolhe as quebras olhando a fala inteira: até 3 palavras e 17 letras, sem deixar palavra pendurada nem sozinha */
const divide = (): Bloco[] => {
  const n = W.length, custo = Array(n + 1).fill(Infinity), de = Array(n + 1).fill(0); custo[0] = 0;
  for (let f = 1; f <= n; f++) for (let i = Math.max(0, f - 5); i < f; i++) {
    const junto = juntas.some(([a, b]) => a === i && b === f);
    if (!junto && (f - i > 3 || juntas.some(([a, b]) => a < f && b > i))) continue;
    const ps = W.slice(i, f), letras = ps.map((x) => x.w).join(' ').length, u = ps[ps.length - 1], prox = W[f];
    if (!junto && ps.length > 1 && (letras > 17 || ps.slice(0, -1).some((x, k) => /[.,!?;:]$/.test(x.w) || ps[k + 1].s - x.e > 0.3) || ps.some((x) => fortes.has(limpa(x.w))))) continue;
    const pausa = !prox || /[.,!?;:]$/.test(u.w) || prox.s - u.e > 0.3;
    const c = custo[i] + 1 + (ps.length === 1 && letras < 6 ? 0.8 : 0) + (!pausa && PRESA.test(limpa(u.w)) ? 1.1 : 0);
    if (c < custo[f]) { custo[f] = c; de[f] = i; }
  }
  const b: Bloco[] = [];
  for (let f = n; f > 0; f = de[f]) b.unshift({i: de[f], n: f - de[f], forte: f - de[f] === 1 && fortes.has(limpa(W[de[f]].w))});
  return b;
};
const B = divide();
const ini = (b: Bloco) => W[b.i].s - 0.035;
const fimBloco = (k: number) => { const b = B[k], u = W[b.i + b.n - 1].e, p = k + 1 < B.length ? ini(B[k + 1]) : 1e9; return p - u < 0.55 ? p : u + 0.32; };
/** centro da legenda. Mude se houver algo importante logo abaixo do queixo; mantenha acima de 1500 (a interface do Instagram cobre o resto) */
export const LEGENDA_Y = Math.min(1440, Math.max(...ROSTO.map((r) => r.queixo)) + 100);

export const Legendas: React.FC<{t: number}> = ({t}) => {
  if (dentro(t, SEM_LEGENDA)) return null;
  let k = -1; B.forEach((b, i) => { if (ini(b) <= t) k = i; });
  if (k < 0) return null;
  const b = B[k], f = fimBloco(k); if (t > f) return null;
  const sai = ei(clamp((t - (f - 0.075)) / 0.075)), frase = W.slice(b.i, b.i + b.n), letras = frase.map((w) => w.w).join(' ').length;
  const aj = AJUSTES_LEGENDA.find((x) => ini(b) >= x.de - 0.05 && ini(b) < x.ate), y = aj?.y ?? LEGENDA_Y;
  const tam = Math.min(b.forte ? 104 : 86, 1700 / Math.max(1, letras));
  return (
    <div style={{...texto(tam, aj?.cor ?? ID.cores.legenda), position: 'absolute', left: 0, width: L, top: y - tam / 2, lineHeight: 1, textAlign: 'center', textShadow: aj?.semSombra ? undefined : '0 2px 0 rgba(0,0,0,0.42), 0 5px 9px rgba(0,0,0,0.6), 0 14px 32px rgba(0,0,0,0.5)', opacity: 1 - sai, transform: `translateY(${(-12 * sai).toFixed(2)}px)`, filter: sai > 0.01 ? `blur(${(7 * sai).toFixed(2)}px)` : undefined}}>
      {frase.map((w, j) => {
        const p = eo(clamp((t - (w.s - 0.035)) / 0.2)), q = 1 - p;
        return <span key={j} style={{display: 'inline-block', marginLeft: j ? '0.24em' : 0, opacity: clamp(p * 1.6), transform: `translateY(${(q * 26).toFixed(2)}px) scale(${(0.84 + 0.16 * p).toFixed(4)})`, transformOrigin: '50% 80%', filter: q > 0.01 ? `blur(${(q * 9).toFixed(2)}px)` : undefined}}>{w.w.replace(/[.,;:]+$/, '')}</span>;
      })}
    </div>
  );
};
