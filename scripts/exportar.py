"""Junta os quadros renderizados e o som. Saída: final.mp4 (H.264, 60 fps, cor BT.709 etiquetada, pronto para o Instagram).

    python ferramentas/exportar.py [saida.mp4]
"""
import json
import os
import subprocess
import sys

N = json.load(open("src/dados/duracao.json"))["quadros"]
falta = [n for n in range(N) if not os.path.exists(f"trabalho/seq/q_{n:05d}.jpeg")]
if falta: sys.exit(f"faltam {len(falta)} quadros, a partir do {falta[0]}: rode node ferramentas/renderizar.mjs quadros {falta[0]} {falta[-1]}")
saida = sys.argv[1] if len(sys.argv) > 1 else "final.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "60", "-i", "trabalho/seq/q_%05d.jpeg", "-i", "trabalho/mix.wav", "-frames:v", str(N),
                "-vf", "scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p",
                "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-maxrate", "30M", "-bufsize", "30M", "-g", "60",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", saida], check=True)
print(f"{saida}: {N / 60:.2f} s, {os.path.getsize(saida) / 1e6:.0f} MB")
