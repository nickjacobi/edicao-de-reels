"""Recorta a pessoa nos trechos em que algo passa POR TRÁS dela. Demora, então passe só os trechos necessários.

    python ferramentas/recortar.py 0-214 1800-1960        (números de quadro: segundos x 60)

Saída: trabalho/recorte/00000.webp. Recorta um quadro sim, um não; o do meio é a média dos vizinhos.
"""
import os
import sys

import numpy as np
import onnxruntime
from PIL import Image, ImageFilter
from rembg import new_session, remove

os.makedirs("trabalho/recorte", exist_ok=True); s = new_session("isnet-general-use"); memo = {}
if "CUDAExecutionProvider" not in onnxruntime.get_available_providers(): print("recortando pelo processador, de 1 a 3 s por quadro. Com placa NVIDIA, pip install \"rembg[gpu]\" acelera bastante.", flush=True)


def mascara(n):
    if n not in memo:
        m = np.asarray(remove(Image.open(f"trabalho/quadros/{n:05d}.jpg").convert("RGB"), session=s, only_mask=True)).astype(np.float32) / 255
        m = np.clip((m - 0.12) / 0.76, 0, 1)                               # limpa resto de fundo e fecha o miolo
        memo[n] = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32)
        for v in [v for v in memo if v < n - 4]: del memo[v]
    return memo[n]


for trecho in sys.argv[1:]:
    a, b = map(int, trecho.split("-"))
    for n in range(a, b + 1):
        dst = f"trabalho/recorte/{n:05d}.webp"
        if os.path.exists(dst): continue
        m = mascara(n) if (n - a) % 2 == 0 or n == b else (mascara(n - 1) + mascara(n + 1)) / 2
        im = Image.open(f"trabalho/quadros/{n:05d}.jpg").convert("RGB"); im.putalpha(Image.fromarray(m.astype(np.uint8))); im.save(dst, "WEBP", quality=94, method=1)
        if (n - a) % 60 == 0: print(trecho, n, flush=True)
    print("pronto", trecho)
