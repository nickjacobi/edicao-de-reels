"""Monta o som: voz + efeitos + música. Saída: trabalho/mix.wav

    python ferramentas/mixar.py [--musica-abaixo 25]

Efeitos: trabalho/sons.json, gerado por "npx tsx ferramentas/dados.ts" a partir de src/sons.ts. Arquivos em sons/efeitos/.
O ponto mais forte de cada som cai no instante do movimento: muitos arquivos só "batem" 0,3 a 0,6 s depois do começo.
Música: sons/musica.(mp3|wav|m4a), opcional.
"""
import argparse
import glob
import json
import re
import subprocess
import wave

import numpy as np

SR = 48000
ap = argparse.ArgumentParser(); ap.add_argument("--musica-abaixo", type=float, default=25); o = ap.parse_args()


def le(arq):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    if r.returncode: raise SystemExit(f"não consegui ler {arq}: {r.stderr.decode(errors='ignore')[-200:]}")
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()


def grava(arq, x):
    w = wave.open(arq, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()


def lufs(x):
    grava("trabalho/_medida.wav", x)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", "trabalho/_medida.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[\d.inf]+) dBFS", r)[-1])


N = json.load(open("trabalho/cortes.json"))["quadros"] * SR // 60
cabe = lambda x: np.pad(x[:N], ((0, max(0, N - len(x))), (0, 0)))
voz = cabe(le("trabalho/voz.wav")); lv = lufs(voz)[0]; ganho = -14.4 - lv; t = np.arange(N) / SR
mus, fx = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32)
arqs = [f for f in glob.glob("sons/musica.*") if not f.endswith(".txt")]
if arqs:
    m = le(arqs[0]); F = 3 * SR
    while len(m) < N:                                                    # trilha curta: emenda com 3 s de transição
        c = min(F, len(m) // 2); r = np.linspace(0, 1, c)[:, None]; m = np.concatenate([m[:-c], m[-c:] * np.sqrt(1 - r) + m[:c] * np.sqrt(r), m[c:]]).astype(np.float32)
    mus = cabe(m); mus *= 10 ** ((lv - o.musica_abaixo - lufs(mus)[0]) / 20); mus *= (np.minimum(1, t / 0.5) * np.clip((N / SR - 0.03 - t) / 1.2, 0, 1))[:, None]
sons, memo = json.load(open("trabalho/sons.json", encoding="utf-8")), {}
for s in sons:
    if s["arquivo"] not in memo:
        x = le(f"sons/efeitos/{s['arquivo']}"); e = np.sqrt(np.convolve((x.mean(1)) ** 2, np.ones(960) / 960, "same") + 1e-12)
        memo[s["arquivo"]] = (x, int(e.argmax()), int(np.flatnonzero(e > e.max() * 0.06)[0]), float(e.max()))
    x, auge, com, forte = memo[s["arquivo"]]
    x = x[com:com + int(s.get("dura", 1.0) * SR)] * (10 ** ((s.get("db", -28) - ganho) / 20) / forte)       # db = volume no vídeo pronto
    f, g = max(1, min(len(x) // 3, int(0.07 * SR))), min(96, len(x)); x[-f:] *= np.linspace(1, 0, f)[:, None]; x[:g] *= np.linspace(0, 1, g)[:, None]
    i = int(s["t"] * SR) - (0 if s.get("pelo") == "inicio" else auge - com)
    if i < 0: x, i = x[-i:], 0
    x = x[:max(0, N - i)]; fx[i:i + len(x)] += x
grava("trabalho/_pre.wav", (voz + fx + mus) * 0.5)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "trabalho/_pre.wav", "-af", f"volume={ganho + 6.02:.2f}dB,alimiter=limit=0.8:attack=3:release=60:level=false,aresample={SR}", "trabalho/mix.wav"], check=True)
fim = lufs(le("trabalho/mix.wav"))
print(f"{len(sons)} efeitos | música {'%.0f dB abaixo da voz' % o.musica_abaixo if arqs else 'nenhuma'} | final {fim[0]:.1f} LUFS, pico {fim[1]:.1f} dBFS")
