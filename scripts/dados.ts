/** npx tsx ferramentas/dados.ts  -> trabalho/sons.json, e mostra os quadros que precisam de recorte */
import fs from 'fs';
import DUR from '../src/dados/duracao.json';
import {ATRAS, COBERTO} from '../src/roteiro';
import {SONS} from '../src/sons';
import {dentro} from '../src/tempo';

fs.writeFileSync('trabalho/sons.json', JSON.stringify(SONS));
for (const s of [...SONS].sort((a, b) => a.t - b.t)) console.log(`${s.t.toFixed(2)} s  ${s.arquivo}  ${s.db ?? -28} dB  ${s.oque}`);
console.log(`${SONS.length} efeitos em ${(DUR.quadros / 60).toFixed(0)} s`);
const faixas: string[] = []; let ini = -1;
for (let n = 0; n <= DUR.quadros; n++) {
  const v = n < DUR.quadros && !fs.existsSync(`trabalho/recorte/${String(n).padStart(5, '0')}.webp`) && dentro(n / 60, ATRAS) && !dentro(n / 60, COBERTO);
  if (v && ini < 0) ini = n;
  if (!v && ini >= 0) { faixas.push(`${ini}-${n - 1}`); ini = -1; }
}
console.log(faixas.length ? `recorte: python ferramentas/recortar.py ${faixas.join(' ')}` : 'nenhum recorte pendente');
