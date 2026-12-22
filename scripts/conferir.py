"""Confere o vídeo pronto e desenha uma folha com um quadro a cada segundo. Rode sempre antes de entregar.

    python ferramentas/conferir.py [final.mp4]

Mede: quadro repetido, filmagem congelada, salto, piscada, trecho parado, volume. Saída: trabalho/folha_final.jpg
"""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

F = sys.argv[1] if len(sys.argv) > 1 else "final.mp4"; w, h = 270, 480
bruto = subprocess.run(["ffmpeg", "-v", "error", "-i", F, "-vf", f"scale={w}:{h}:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
v = np.frombuffer(bruto, np.uint8).reshape(-1, h, w).astype(np.float32); N = len(v); t = lambda n: round(float(n) / 60, 2)
print(f"{N} quadros, {N / 60:.2f} s (esperado {json.load(open('src/dados/duracao.json'))['quadros']})")


def base(n):
    im = Image.open(f"trabalho/quadros/{n:05d}.jpg"); im.draft("L", (540, 960)); return np.asarray(im.convert("L").resize((w, h), Image.BOX)).astype(np.float32)


with ThreadPoolExecutor(8) as ex: B = np.stack(list(ex.map(base, range(N))))
# só a filmagem: gráfico se mexendo por cima esconde o congelamento, então compara a faixa de baixo, onde ela aparece limpa
R = slice(int(h * 0.74), h); limpo = np.array([np.abs(v[n][R] - B[n][R]).mean() < 3 for n in range(N)]); cong = []
for n in range(1, N):
    if limpo[n] and limpo[n - 1]:
        m, q = np.abs(B[n][R] - B[n - 1][R]).mean(), np.abs(v[n][R] - v[n - 1][R]).mean()
        if m > 0.15 and q < 0.3 * m: cong.append(t(n))
print(f"filmagem congelada: {len(cong)} em {int(limpo.sum())} quadros conferidos {cong[:15]}")
d = np.abs(np.diff(v, axis=0)).mean((1, 2)); rep = np.flatnonzero(d < 0.03)
print(f"quadros repetidos (só os últimos é normal, se o vídeo bruto acaba junto com a fala): {len(rep)} {[t(i + 1) for i in rep[:15]]}")
med = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(d, 4, "edge"), 9), axis=1); s = np.flatnonzero((d > 3 * med) & (d > 1.5))
print(f"saltos (veja cada um; início de movimento é normal, corte seco não. python ferramentas/folha.py 480-504 mostra o trecho quadro a quadro): {[t(i + 1) for i in s[:20]]}")
b = np.diff(v.mean((1, 2))); p = np.flatnonzero((b[:-1] * b[1:] < 0) & (np.minimum(np.abs(b[:-1]), np.abs(b[1:])) > 1.5))    # clareia e volta (ou o contrário) em um quadro só
print(f"piscadas de brilho (o certo é nenhuma): {[t(i + 1) for i in p[:20]]}")
print(f"segundos quase parados: {[i // 60 for i in range(0, N - 60, 60) if d[i:i + 60].mean() < 0.25]}")
r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", F, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print("volume:", re.findall(r"I:\s+(-?[\d.]+ LUFS)", r)[-1], "| pico:", re.findall(r"Peak:\s+(-?[\d.]+ dBFS)", r)[-1])
M = list(range(30, N, 60)); COL = 10; im = Image.new("RGB", (COL * 200, -(-len(M) // COL) * 356)); dr = ImageDraw.Draw(im)
for i, n in enumerate(M):
    arq = f"trabalho/seq/q_{n:05d}.jpeg"; q = Image.open(arq) if os.path.exists(arq) else Image.fromarray(v[n].astype(np.uint8))
    im.paste(q.convert("RGB").resize((200, 356)), (i % COL * 200, i // COL * 356)); dr.text((i % COL * 200 + 5, i // COL * 356 + 4), str(t(n)), fill=(255, 70, 70), font_size=20)
im.save("trabalho/folha_final.jpg", quality=90); print("folha: trabalho/folha_final.jpg")
