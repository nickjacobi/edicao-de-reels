"""Desenha as opções de identidade visual em imagens de 1080 x 1920, para a pessoa escolher vendo.

    python folha_identidade.py opcao1.json opcao2.json opcao3.json --saida "Identidade/opcoes"

Cada opção é um identidade.json completo, com um campo a mais: "nome" (ex.: "Fiel ao que já uso"). Os caminhos em fontes.*.arquivos e
perfil.foto são relativos ao próprio arquivo. As fontes precisam ser .ttf ou .otf. Também calcula o contraste e avisa quando algo não dá para ler.
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser(); ap.add_argument("opcoes", nargs="+"); ap.add_argument("--saida", default="Identidade/opcoes"); o = ap.parse_args()
L, A = 1080, 1920
rgb = lambda h: tuple(int(h.lstrip("#")[k:k + 2], 16) for k in (0, 2, 4))


def luz(c): v = [x / 255 for x in c]; v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]; return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
def contraste(a, b): x, y = sorted((luz(rgb(a)), luz(rgb(b))), reverse=True); return (x + .05) / (y + .05)


def folha(arq):
    I = json.load(open(arq, encoding="utf-8")); c, f, raio = I["cores"], I["fontes"], int(I["forma"]["raio"] or 0); base = os.path.dirname(os.path.abspath(arq))
    vazias = [k for k in ("destaque", "sobreDestaque", "fundo", "superficie", "texto", "textoFraco", "legenda") if not c.get(k)]
    if vazias or any(not f[k]["arquivos"] for k in ("legenda", "impacto")): sys.exit(f"{arq}: faltam {', '.join(vazias) or 'os arquivos das fontes'}")
    def fonte(k, tam):
        F = ImageFont.truetype(os.path.join(base, f[k]["arquivos"][-1]["arquivo"]), tam)
        try: F.set_variation_by_axes([f[k]["peso"] if e["name"] in (b"Weight", "Weight") else e["default"] for e in F.get_variation_axes()])
        except OSError: pass
        return F
    def cabe(k, txt, larg, teto):
        tam = teto
        while tam > 12 and fonte(k, tam).getlength(txt) > larg: tam -= 2
        return fonte(k, tam)
    im = Image.new("RGB", (L, A), rgb(c["fundo"])); d = ImageDraw.Draw(im); nome = I.get("nome") or os.path.splitext(os.path.basename(arq))[0]
    d.text((70, 60), nome, font=cabe("legenda", nome, 940, 58), fill=rgb(c["texto"]))
    # paleta com os códigos
    for i, k in enumerate(("destaque", "sobreDestaque", "fundo", "superficie", "texto", "textoFraco", "legenda")):
        x = 70 + i * 136; d.rounded_rectangle((x, 170, x + 120, 290), min(raio, 60), fill=rgb(c[k]), outline=rgb(c["textoFraco"]), width=2); d.text((x + 60, 316), c[k].upper(), font=cabe("legenda", "#DDDDDD", 118, 30), fill=rgb(c["texto"]), anchor="ma")
    # texto grande atrás da pessoa: a silhueta mostra a profundidade
    d.rounded_rectangle((70, 400, 1010, 1130), raio, fill=rgb(c["superficie"])); F = cabe("impacto", "TEXTO", 860, 420); d.text((540, 640), "TEXTO", font=F, fill=rgb(c["destaque"]), anchor="mm")
    pessoa = tuple(int(a * .45 + b * .55) for a, b in zip(rgb(c["textoFraco"]), rgb(c["fundo"]))); d.ellipse((430, 600, 650, 870), fill=pessoa); d.rounded_rectangle((290, 850, 790, 1130), 130, fill=pessoa); d.rectangle((290, 1000, 790, 1130), fill=pessoa)
    d.text((540, 960), "a sua legenda", font=cabe("legenda", "a sua legenda", 640, 78), fill=rgb(c["legenda"]), anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0) if luz(rgb(c["legenda"])) > .3 else (255, 255, 255))
    # as duas fontes
    d.text((70, 1190), f["impacto"]["familia"], font=cabe("impacto", f["impacto"]["familia"], 940, 110), fill=rgb(c["texto"])); d.text((70, 1325), f["legenda"]["familia"], font=cabe("legenda", f["legenda"]["familia"], 940, 70), fill=rgb(c["texto"]))
    d.text((70, 1420), "ABCDEFGHI abcdefghi áéíõç 0123456789", font=cabe("legenda", "ABCDEFGHI abcdefghi áéíõç 0123456789", 940, 50), fill=rgb(c["textoFraco"]))
    # cartão com o perfil e o botão
    P = I.get("perfil") or {}; d.rounded_rectangle((70, 1540, 1010, 1800), raio, fill=rgb(c["superficie"])); foto = P.get("foto") and os.path.join(base, P["foto"]); m = Image.new("L", (180, 180)); ImageDraw.Draw(m).ellipse((0, 0, 179, 179), fill=255)
    if foto and os.path.exists(foto): g = Image.open(foto).convert("RGB"); q = min(g.size); im.paste(g.crop(((g.width - q) // 2, (g.height - q) // 2, (g.width + q) // 2, (g.height + q) // 2)).resize((180, 180)), (110, 1580), m)
    else: im.paste(Image.new("RGB", (180, 180), rgb(c["textoFraco"])), (110, 1580), m)
    d.text((320, 1610), P.get("nome") or "Seu nome", font=cabe("legenda", P.get("nome") or "Seu nome", 380, 48), fill=rgb(c["texto"])); d.text((320, 1680), P.get("arroba") or "@seuperfil", font=cabe("legenda", P.get("arroba") or "@seuperfil", 380, 38), fill=rgb(c["textoFraco"]))
    d.rounded_rectangle((720, 1625, 970, 1715), min(raio, 45), fill=rgb(c["destaque"])); d.text((845, 1670), "Seguir", font=cabe("legenda", "Seguir", 200, 44), fill=rgb(c["sobreDestaque"]), anchor="mm")
    for a, b, minimo, oque in (("sobreDestaque", "destaque", 4.5, "texto em cima do destaque"), ("texto", "superficie", 4.5, "texto nos cartões"), ("texto", "fundo", 4.5, "texto no fundo"), ("textoFraco", "superficie", 3, "texto secundário")):
        if contraste(c[a], c[b]) < minimo: print(f"  AVISO em {nome}: {oque} com contraste {contraste(c[a], c[b]):.1f}, o mínimo é {minimo}. Ajuste a cor.")
    return im, nome


os.makedirs(o.saida, exist_ok=True); F = [folha(a) for a in o.opcoes]
for n, (im, nome) in enumerate(F, 1): im.save(os.path.join(o.saida, f"opcao{n}.png")); print(f"opcao{n}.png: {nome}")
j = Image.new("RGB", (560 * len(F) - 20, 960), (128, 128, 128))
for n, (im, _) in enumerate(F): j.paste(im.resize((540, 960)), (560 * n, 0))
j.save(os.path.join(o.saida, "lado_a_lado.png")); print("lado_a_lado.png")
