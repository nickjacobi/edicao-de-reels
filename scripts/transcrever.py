"""Transcreve a fala com o tempo exato de cada palavra. Saída: trabalho/palavras_inteiras.json

    python ferramentas/transcrever.py [--idioma pt] [--modelo large-v3] [--termos "nomes, marcas e termos do vídeo"]

A transcrição direta costuma colar a pausa no começo da palavra seguinte (erra até 0,5 s). Por isso são duas passadas:
a primeira lê o texto inteiro; a segunda ouve cada trecho entre pausas em separado e acerta os tempos.
Depois, corrija no JSON as palavras erradas (nomes, marcas), sem mexer nos tempos.
Sem placa de vídeo fica lento; nesse caso, --modelo medium resolve bem.
"""
import argparse
import difflib
import glob
import json
import os
import re
import site

import numpy as np

for base in [*site.getsitepackages(), site.getusersitepackages()]:      # no Windows, o CUDA instalado pelo pip precisa ser apontado
    for d in glob.glob(os.path.join(base, "nvidia", "*", "bin")):
        if hasattr(os, "add_dll_directory"): os.add_dll_directory(d)
        os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]
from faster_whisper import WhisperModel

from cortar_voz import SR, le_wav, nivel

ap = argparse.ArgumentParser(); ap.add_argument("--idioma", default="pt"); ap.add_argument("--modelo", default="large-v3"); ap.add_argument("--termos", default="")
o = ap.parse_args(); a = le_wav("trabalho/voz_inteira.wav"); a16 = a[:len(a) // 3 * 3].reshape(-1, 3).mean(1).astype(np.float32); DUR = len(a) / SR

# trechos de fala entre pausas
g = nivel(a, 60, 14000); lim = max(np.percentile(g, 90) - 21, np.percentile(g, 2) + 5); q = g < lim; vaos = []; i = 0
while i < len(q):
    if q[i]:
        j = i
        while j < len(q) and q[j:j + 5].any(): j += 1
        if j - i >= 100: vaos.append((i / 1000, min(j, len(q)) / 1000))
        i = j
    else: i += 1
trechos, ini = [], 0.0
for x, y in vaos + [(DUR, DUR)]:
    if x - ini > 0.12: trechos.append((ini, x))
    ini = y


def ouve(m, x, **k):
    segs, _ = m.transcribe(x, language=o.idioma, word_timestamps=True, beam_size=5, condition_on_previous_text=False, initial_prompt=o.termos or None, **k)
    return [w for s in segs for w in s.words if w.word.strip()]


def roda(disp, tipo):
    m = WhisperModel(o.modelo, device=disp, compute_type=tipo)
    W = [{"w": w.word.strip(), "s": w.start, "e": w.end} for w in ouve(m, a16)]; N = []
    for z, (c, f) in enumerate(trechos):
        s0 = max(0, c - 0.06); ws = ouve(m, a16[int(s0 * 16000):int((f + 0.08) * 16000)], vad_filter=False)
        N += [{"w": w.word.strip(), "s": c if n == 0 else min(f, max(c, s0 + w.start)), "e": f if n == len(ws) - 1 else min(f, s0 + w.end), "z": z} for n, w in enumerate(ws)]
    return W, N


try: W, N = roda("cuda", "float16")
except Exception as e:
    print("sem placa de vídeo compatível, usando o processador (mais lento):", str(e)[:90]); W, N = roda("cpu", "int8")

limpa = lambda s: re.sub(r"[^\w%]", "", s.lower()); certas = set()
for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [limpa(w["w"]) for w in W], [limpa(w["w"]) for w in N], autojunk=False).get_opcodes():
    if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):       # mesma palavra, ou grafia diferente no mesmo lugar
        for i, j in zip(range(i1, i2), range(j1, j2)): W[i].update(s=N[j]["s"], e=N[j]["e"], z=N[j]["z"]); certas.add(i)
for z in range(1, len(trechos)):                                          # trecho com voz e sem palavra: a palavra foi ouvida duas vezes e ficou no trecho de antes
    h = [n for n in N if n["z"] == z]
    if h and not any(w.get("z") == z for w in W):
        ant = [i for i in range(len(W)) if i in certas and W[i]["z"] < z][-len(h):]
        if [limpa(W[i]["w"]) for i in ant] == [limpa(n["w"]) for n in h] and ant[0] > 0 and W[ant[0] - 1].get("z") == z - 1:
            for i, n in zip(ant, h): W[i].update(s=n["s"], e=n["e"], z=z)
            W[ant[0] - 1]["e"] = trechos[z - 1][1]
for i in range(len(W)):                                                   # sobrou sem par: encaixa entre as vizinhas e fora das pausas
    if i not in certas:
        W[i]["s"] = max(W[i]["s"], W[i - 1]["e"] if i else 0)
        prox = next((W[k]["s"] for k in range(i + 1, len(W)) if k in certas), DUR); W[i]["s"] = min(W[i]["s"], prox); W[i]["e"] = min(max(W[i]["e"], W[i]["s"]), prox)
    for x, y in vaos:
        if x <= W[i]["s"] < y and W[i]["e"] > y: W[i]["s"] = y
        if x < W[i]["e"] <= y and W[i]["s"] < x: W[i]["e"] = x
for p, n in zip(W, W[1:]): n["s"] = max(n["s"], p["s"] + 0.02); p["e"] = max(p["s"] + 0.02, min(p["e"], n["s"]))
W = [{"w": w["w"], "s": round(float(w["s"]), 3), "e": round(float(max(w["e"], w["s"] + 0.03)), 3)} for w in W]
if __name__ == "__main__":
    json.dump(W, open("trabalho/palavras_inteiras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    duvida = [f"{w['w']} ({w['s']:.2f}s)" for i, w in enumerate(W) if i not in certas]
    print(f"{len(W)} palavras, {len(trechos)} trechos entre pausas; tempo acertado em {len(certas)}. Confira o tempo destas: {duvida or 'nenhuma'}\n"); print(" ".join(w["w"] for w in W))
