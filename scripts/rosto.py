"""Desenha uma régua sobre seis quadros do vídeo, para ler a posição do rosto e preencher src/dados/rosto.json.

    python ferramentas/rosto.py        -> trabalho/rosto.jpg (os números já são os pixels de 1080 x 1920)
"""
import json

from PIL import Image, ImageDraw

N = json.load(open("src/dados/duracao.json"))["quadros"]; Q = [round(i * (N - 1) / 5) for i in range(6)]; E = 0.6
im = Image.new("RGB", (3 * 648, 2 * 780))
for i, n in enumerate(Q):
    q = Image.open(f"trabalho/quadros/{n:05d}.jpg").convert("RGB").resize((648, 1152)).crop((0, 0, 648, 780)); d = ImageDraw.Draw(q)
    for y in range(100, 1300, 100): d.line([0, y * E, 648, y * E], fill=(255, 255, 0) if y % 500 == 0 else (255, 90, 90), width=1); d.text((4, y * E + 1), str(y), fill=(255, 255, 0), font_size=17)
    for x in range(100, 1080, 100): d.line([x * E, 0, x * E, 780], fill=(90, 200, 255), width=1); d.text((x * E + 2, 760), str(x), fill=(90, 220, 255), font_size=15)
    d.rectangle([0, 0, 130, 26], fill=(0, 0, 0)); d.text((5, 3), f"t = {n / 60:.2f}", fill="white", font_size=19); im.paste(q, (i % 3 * 648, i // 3 * 780))
im.save("trabalho/rosto.jpg", quality=90); print("abra trabalho/rosto.jpg e anote t, x, topo, olhos e queixo de cada quadro em src/dados/rosto.json")
