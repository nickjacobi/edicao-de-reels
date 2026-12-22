"""Junta imagens em uma folha só, para revisar de uma vez.

    python ferramentas/folha.py                 as fotos de trabalho/fotos (renderizar.mjs fotos)
    python ferramentas/folha.py 480-504         um trecho do render, quadro a quadro (transições, saltos)
    opções: --colunas=8 --largura=240           -> trabalho/folha.jpg
"""
import glob
import os
import sys

from PIL import Image, ImageDraw

op = dict(a[2:].split("=") for a in sys.argv[1:] if a.startswith("--")); tr = [a for a in sys.argv[1:] if not a.startswith("--")]
COL, LG = int(op.get("colunas", 8)), int(op.get("largura", 240)); AL = LG * 16 // 9
if tr:
    a, b = map(int, tr[0].split("-")); F = [(f"trabalho/seq/q_{n:05d}.jpeg", str(n)) for n in range(a, b + 1)]
else: F = [(f, os.path.basename(f)[:-4] + " s") for f in sorted(glob.glob("trabalho/fotos/*.jpg"), key=lambda f: float(os.path.basename(f)[:-4]))]
im = Image.new("RGB", (COL * LG, max(1, -(-len(F) // COL)) * AL)); d = ImageDraw.Draw(im)
for i, (f, nome) in enumerate(F):
    im.paste(Image.open(f).resize((LG, AL)), (i % COL * LG, i // COL * AL)); d.text((i % COL * LG + 5, i // COL * AL + 4), nome, fill=(255, 70, 70), font_size=20)
im.save("trabalho/folha.jpg", quality=90); print(len(F), "imagens em trabalho/folha.jpg")
