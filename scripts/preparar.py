"""Cria a pasta do projeto a partir do vídeo bruto e confere o que está instalado.

    python preparar.py "caminho/do/video.mp4" "caminho/da/pasta-do-projeto" [--velocidade 1.1] [--identidade "Identidade/identidade.json"]

O vídeo original nunca é alterado. Rode de dentro de qualquer pasta; os outros comandos rodam de dentro da pasta do projeto.
"""
import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))


def tem(modulo):
    return importlib.util.find_spec(modulo) is not None


def sonda(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", video], capture_output=True, text=True, encoding="utf-8")
    if r.returncode: sys.exit(f"não consegui ler o vídeo: {r.stderr.strip()}")
    d = json.loads(r.stdout); v = next(s for s in d["streams"] if s["codec_type"] == "video")
    if not any(s["codec_type"] == "audio" for s in d["streams"]): sys.exit("o vídeo não tem áudio: esta edição é guiada pela fala")
    n, m = map(int, v["avg_frame_rate"].split("/")); giro = 0
    for s in v.get("side_data_list", []): giro = int(s.get("rotation", giro))
    lg, al = v["width"], v["height"]
    if abs(giro) % 180 == 90: lg, al = al, lg
    return {"largura": lg, "altura": al, "fps": round(n / m, 3), "duracao": float(d["format"]["duration"]),
            "matriz": v.get("color_space", "desconhecida"), "hdr": v.get("color_transfer") in ("arib-std-b67", "smpte2084")}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("pasta"); ap.add_argument("--velocidade", type=float, default=1.1); ap.add_argument("--identidade", default="")
    o = ap.parse_args(); faltam = []
    for prog, onde in (("ffmpeg", "https://ffmpeg.org/download.html"), ("ffprobe", "vem junto com o ffmpeg"), ("node", "https://nodejs.org (versão LTS)")):
        if not shutil.which(prog): faltam.append(f"{prog}: {onde}")
    for mod, pacote in (("numpy", "numpy"), ("PIL", "pillow"), ("faster_whisper", "faster-whisper")):
        if not tem(mod): faltam.append(f"{pacote}: pip install {pacote}")
    if not tem("rembg"): print("opcional, só para texto ou objeto atrás da pessoa: pip install \"rembg[cpu]\"")
    if faltam: sys.exit("Falta instalar:\n  " + "\n  ".join(faltam))
    if not os.path.exists(o.video): sys.exit(f"não achei o vídeo: {o.video}")
    if o.identidade and not os.path.exists(o.identidade): sys.exit(f"não achei a identidade: {o.identidade}")
    if os.path.exists(os.path.join(o.pasta, "projeto.json")): sys.exit("essa pasta já tem um projeto; escolha outra para não apagar nada")
    info = sonda(o.video)
    shutil.copytree(os.path.join(AQUI, "..", "assets", "modelo"), o.pasta, dirs_exist_ok=True)
    os.makedirs(os.path.join(o.pasta, "ferramentas"), exist_ok=True); os.makedirs(os.path.join(o.pasta, "trabalho"), exist_ok=True)
    for f in os.listdir(AQUI):
        if f.endswith((".py", ".mjs", ".ts")) and f not in ("preparar.py", "folha_identidade.py"): shutil.copy(os.path.join(AQUI, f), os.path.join(o.pasta, "ferramentas", f))
    for sub in ("sons/efeitos", "public/fontes", "public/imagens"): os.makedirs(os.path.join(o.pasta, sub), exist_ok=True)
    if o.identidade:                                                         # a identidade pronta entra com as fontes e a foto
        I = json.load(open(o.identidade, encoding="utf-8")); base = os.path.dirname(os.path.abspath(o.identidade)); I.pop("nome", None)

        def leva(arq, sub):
            shutil.copy(os.path.join(base, arq), os.path.join(o.pasta, "public", sub, os.path.basename(arq)))
            return f"{sub}/{os.path.basename(arq)}"
        for k in I["fontes"].values():
            for f in k["arquivos"]: f["arquivo"] = leva(f["arquivo"], "fontes")
        if (I.get("perfil") or {}).get("foto"): I["perfil"]["foto"] = leva(I["perfil"]["foto"], "imagens")
        json.dump(I, open(os.path.join(o.pasta, "identidade.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    # a voz inteira já sai na velocidade final; atempo não deixa a voz metálica
    voz = os.path.join(o.pasta, "trabalho", "voz_inteira.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", o.video, "-vn", "-ac", "1", "-ar", "48000", "-af", f"atempo={o.velocidade}", "-c:a", "pcm_s16le", voz], check=True)
    json.dump({"video": os.path.abspath(o.video), "velocidade": o.velocidade, **info}, open(os.path.join(o.pasta, "projeto.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(info, ensure_ascii=False))
    if info["altura"] <= info["largura"]: print("AVISO: o vídeo não é vertical. Combine o enquadramento com a pessoa antes de seguir.")
    if info["hdr"]: print("Vídeo HDR (comum em iPhone): as ferramentas convertem para as cores normais do Instagram.")
    if info["duracao"] > 180: print("AVISO: vídeo longo. Edite em partes: a conversão pede uns 12 GB livres por minuto de vídeo.")
    print(f"projeto criado em {os.path.abspath(o.pasta)}\nagora: npm install (dentro da pasta), {'conferir' if o.identidade else 'preencher'} identidade.json e rodar ferramentas/transcrever.py")
