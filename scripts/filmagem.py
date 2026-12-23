"""Prepara a filmagem: 60 quadros por segundo de verdade, sempre a 1x junto com a voz, com a cor do original.

    python ferramentas/filmagem.py [--rife "caminho/do/rife-ncnn-vulkan"] [--seco]

Entrada: projeto.json e trabalho/cortes.json. Saída: trabalho/quadros/00000.jpg ...
Em cada pausa cortada, a imagem emenda só dentro do respiro, nunca com a pessoa falando.
Com o RIFE a interpolação fica muito melhor. Sem ele, usa o ffmpeg (mais lento e com mais defeito em mão rápida).
"""
import argparse
import glob
import json
import math
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

L, A, FPS = 1080, 1920, 60
ap = argparse.ArgumentParser(); ap.add_argument("--rife", default=os.environ.get("RIFE", "")); ap.add_argument("--seco", action="store_true", help="corte seco: a imagem salta no corte, sem quadros criados no meio"); o = ap.parse_args()
P, C = json.load(open("projeto.json", encoding="utf-8")), json.load(open("trabalho/cortes.json"))
rife = os.path.abspath(o.rife) if o.rife else shutil.which("rife-ncnn-vulkan")
if rife and os.path.isdir(rife): rife = next(iter(glob.glob(os.path.join(rife, "rife-ncnn-vulkan*"))), None)
if o.rife and not (rife and os.path.exists(rife)): sys.exit("não achei o programa do RIFE nesse caminho")
modelo = os.path.join(os.path.dirname(rife), "rife-v4.6") if rife else ""

bruto, fonte, base, saida = "trabalho/bruto60", "trabalho/fonte", "trabalho/base60", "trabalho/quadros"
for d in (base, saida): os.makedirs(d, exist_ok=True)
fps_f = min(FPS, round(P["fps"], 3))                                   # quadros por segundo na fonte
fps_v = fps_f * P["velocidade"]                                          # e já na velocidade final
# cor: converte com a matriz certa. Sem isso o rosto fica alaranjado e a luz estoura
if P["hdr"]: cor = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius,zscale=t=bt709:m=bt709:r=pc,format=rgb24"
else:
    mat = {"bt470bg": "bt601", "smpte170m": "bt601", "bt2020nc": "bt2020"}.get(P["matriz"], "bt709")
    cor = f"scale=in_color_matrix={mat}:out_range=pc:flags=lanczos+accurate_rnd+full_chroma_int,format=rgb24"
quadro = f"scale={L}:{A}:force_original_aspect_ratio=increase:flags=lanczos,crop={L}:{A}"
if not os.path.exists(f"{base}/pronto.txt"):                              # só refaz se o vídeo ainda não foi convertido
    dur, livre = P["duracao"] / P["velocidade"], shutil.disk_usage(".").free / 1e9
    if livre < dur * 0.2 + 2: sys.exit(f"falta espaço em disco: precisa de uns {dur * 0.2 + 2:.0f} GB livres durante a conversão (depois sobra só {dur * 0.035:.0f} GB) e há {livre:.0f} GB")
    for d in (fonte, bruto): shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    subprocess.run(["ffmpeg", "-v", "error", "-i", P["video"], "-map", "0:v:0", "-vf", f"fps={fps_f},{cor},{quadro}", "-start_number", "0", f"{fonte}/%08d.png"], check=True)
    nf = len(os.listdir(fonte)); total = int(nf / fps_v * FPS); print(f"{nf} quadros na fonte -> {total} a 60 fps na velocidade {P['velocidade']}x", flush=True)
    if rife:
        r = subprocess.run([rife, "-i", fonte, "-o", bruto, "-m", modelo, "-n", str(total), "-f", "%08d.png"], capture_output=True, text=True)
        if len(os.listdir(bruto)) < total - 2: sys.exit("o RIFE falhou: " + r.stderr[-400:])
    else:
        print("sem RIFE: interpolando com o ffmpeg", flush=True)
        subprocess.run(["ffmpeg", "-v", "error", "-framerate", f"{fps_v:.6f}", "-i", f"{fonte}/%08d.png", "-vf", f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none", "-start_number", "1", f"{bruto}/%08d.png"], check=True)

    def leve(f): Image.open(f"{bruto}/{f}").convert("RGB").save(f"{base}/{f[:-4]}.jpg", quality=97, subsampling=0); os.remove(f"{bruto}/{f}")
    with ThreadPoolExecutor(min(8, os.cpu_count() or 4)) as ex: list(ex.map(leve, sorted(os.listdir(bruto))))
    for d in (fonte, bruto): shutil.rmtree(d, ignore_errors=True)
    open(f"{base}/pronto.txt", "w").write(f"{len(os.listdir(base))} quadros")
B = sorted(f for f in os.listdir(base) if f.endswith('.jpg')); nb = len(B)

NQ, ini = C["quadros"], round(C["mapa"][0][1] * FPS)
k = [float(n + ini) for n in range(NQ)]; mistura = {}
for c, corte, y, q in C["emendas"]:
    for n in range(math.ceil(corte * FPS - 1e-6), NQ): k[n] += q
if rife and not o.seco:
    for c, corte, y, q in C["emendas"]:
        a, b = math.ceil(c * FPS), math.floor(y * FPS)
        for n in range(a + 1, b): mistura[n] = (int(k[a]), int(k[b]), (n - a) / (b - a))
    for n, (x, y, s) in mistura.items(): k[n] = x + (y - x) * s
k = [min(v, nb - 1) for v in k]
json.dump({"k": k, "mistura": sorted(mistura)}, open("trabalho/tempo.json", "w"))
arq = lambda i: os.path.join(base, B[min(int(i), nb - 1)])


def um(n):
    dst = f"{saida}/{n:05d}.jpg"
    if n in mistura:
        x, y, s = mistura[n]; png = f"trabalho/emenda_{n:05d}.png"
        for v in (f"{s:.4f}", f"{s:.4f}".replace(".", ",")):            # no Windows em português o RIFE lê o número com vírgula
            subprocess.run([rife, "-m", modelo, "-0", arq(x), "-1", arq(y), "-s", v, "-o", png], capture_output=True)
            if os.path.exists(png): break
        if os.path.exists(png): Image.open(png).convert("RGB").save(dst, quality=97, subsampling=0); os.remove(png); return
    try: os.link(arq(k[n]), dst)                                         # mesmo arquivo com dois nomes: não ocupa espaço a mais
    except OSError: shutil.copy(arq(k[n]), dst)


# o corte mudou: quadros, recortes e render antigos não valem mais
for d in (saida, "trabalho/recorte", "trabalho/seq"):
    for f in glob.glob(f"{d}/*.jpg") + glob.glob(f"{d}/*.webp") + glob.glob(f"{d}/*.jpeg"): os.remove(f)
with ThreadPoolExecutor(min(8, os.cpu_count() or 4)) as ex: list(ex.map(um, range(NQ)))
print(f"pronto: {len(os.listdir(saida))} quadros, {len(C['emendas'])} emendas, todas dentro do respiro.")
