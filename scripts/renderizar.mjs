// Renderiza a composição. A filmagem é entregue quadro a quadro por um servidor local: ler um mp4 dentro da composição
// repete quadros e o vídeo "trava", mesmo que nenhum erro apareça.
//
//   node ferramentas/renderizar.mjs fotos 0.5 2.3 7.1      -> trabalho/fotos/0.5.jpg ... (revisão; apaga as fotos anteriores)
//   node ferramentas/renderizar.mjs quadros 0 599          -> trabalho/seq/q_00000.jpeg ...
//   node ferramentas/renderizar.mjs tudo                   -> o vídeo inteiro, em blocos
//   opções: --escala=0.4 (fotos)  --junto=6 (quadros ao mesmo tempo)
import {bundle} from '@remotion/bundler';
import {openBrowser, renderFrames, renderStill, selectComposition} from '@remotion/renderer';
import fs from 'fs';
import http from 'http';
import os from 'os';
import path from 'path';

const args = process.argv.slice(2), opc = (n, v) => (args.find((a) => a.startsWith(`--${n}=`)) || `=${v}`).split('=')[1];
const [modo, ...r] = args.filter((a) => !a.startsWith('--'));
const junto = Number(opc('junto', Math.max(2, Math.floor(os.cpus().length / 2))));
const falta = new Set();
const srv = http.createServer((q, s) => {
  const m = /^\/(quadros|recorte)\/(\d{5}\.(?:jpg|webp))$/.exec(q.url || ''), arq = m && path.resolve('trabalho', m[1], m[2]);
  if (!arq || !fs.existsSync(arq)) { falta.add(q.url); s.writeHead(404); return s.end(); }
  s.writeHead(200, {'Content-Type': arq.endsWith('jpg') ? 'image/jpeg' : 'image/webp', 'Cache-Control': 'max-age=3600', 'Access-Control-Allow-Origin': '*'});
  fs.createReadStream(arq).pipe(s);
});
await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
const inputProps = {fonte: `http://127.0.0.1:${srv.address().port}`}, chromiumOptions = {gl: process.platform === 'linux' ? 'swangle' : 'angle'};
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), publicDir: path.resolve('public')});
const comum = {serveUrl, inputProps, chromiumOptions, timeoutInMilliseconds: 120000};

async function quadros(ini, fim) {
  const composition = await selectComposition({...comum, id: 'Reel'}); fim = Math.min(fim, composition.durationInFrames - 1);
  fs.mkdirSync('trabalho/seq', {recursive: true}); const t0 = Date.now();
  for (let a = ini; a <= fim; a += 600) {
    const b = Math.min(fim, a + 599);
    for (let vez = 1; ; vez++) {
      try {
        await renderFrames({...comum, composition, outputDir: path.resolve('trabalho/seq'), imageFormat: 'jpeg', jpegQuality: 97, frameRange: [a, b], concurrency: junto, muted: true, imageSequencePattern: 'q_[frame].[ext]', onStart: () => undefined, onFrameUpdate: () => undefined});
        break;
      } catch (e) { if (vez === 3 || falta.size) throw e; console.log('o navegador caiu, tentando de novo este bloco'); }
    }
    // o Remotion muda o número de zeros do nome conforme o trecho: padroniza em cinco
    for (const n of fs.readdirSync('trabalho/seq')) { const m = /^q_(\d+)\.jpeg$/.exec(n); if (m && m[1].length !== 5) fs.renameSync(`trabalho/seq/${n}`, `trabalho/seq/q_${String(Number(m[1])).padStart(5, '0')}.jpeg`); }
    console.log(`quadros ${a} a ${b} prontos, ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  }
}
try {
  if (modo === 'fotos') {
    fs.rmSync('trabalho/fotos', {recursive: true, force: true}); fs.mkdirSync('trabalho/fotos', {recursive: true});
    const puppeteerInstance = await openBrowser('chrome', {chromiumOptions}), composition = await selectComposition({...comum, id: 'Reel', puppeteerInstance});
    const fila = r.map(Number), um = async () => {
      while (fila.length) {
        const t = fila.shift(), frame = Math.min(composition.durationInFrames - 1, Math.round(t * 60));
        await renderStill({...comum, composition, puppeteerInstance, frame, output: `trabalho/fotos/${t}.jpg`, imageFormat: 'jpeg', jpegQuality: 88, scale: Number(opc('escala', 0.4))}).catch((e) => console.log('FALHOU em', t, 's:', String(e).slice(0, 500)));
      }
    };
    await Promise.all(Array.from({length: Math.min(5, junto)}, um)); await puppeteerInstance.close({silent: true});
    console.log('fotos em trabalho/fotos');
  } else if (modo === 'quadros') await quadros(Number(r[0]), Number(r[1]));
  else if (modo === 'tudo') await quadros(0, 1e9);
  else console.log('use: fotos | quadros | tudo');
} finally {
  if (falta.size) console.log('ARQUIVOS QUE FALTARAM:', [...falta].slice(0, 8).join(' '), '(recorte faltando? rode ferramentas/recortar.py com o trecho)');
  srv.close(); srv.closeAllConnections?.(); fs.rmSync(serveUrl, {recursive: true, force: true});
}
