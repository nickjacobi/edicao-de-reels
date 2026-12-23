"""Gera o storyboard em uma página só: a fala inteira, frase por frase, com o quadro de cada uma.

    python ferramentas/storyboard.py [--saida storyboard.html]

Entrada: storyboard.json, na pasta do projeto, uma lista na ordem da fala:
    {"fala": "frase exatamente como foi dita", "desenho": "<circle .../>", "onde": "atrás | na frente | tela cheia | só a pessoa",
     "acao": "como entra, o que faz e como sai", "som": "o som, ou vazio"}

`desenho` é SVG em coordenadas de 1080 x 1920, posto por cima do quadro real da filmagem daquele instante. Com "onde": "tela cheia",
o quadro da filmagem fica escuro. Os tempos saem da fala; ninguém digita. Se alguma palavra da fala ficar de fora, o script para e mostra qual.
"""
import argparse
import base64
import html
import io
import json
import os
import re
import sys

from PIL import Image

ap = argparse.ArgumentParser(); ap.add_argument("--saida", default="storyboard.html"); o = ap.parse_args()
limpa = lambda s: re.sub(r"[\W_]", "", s.lower())
if not os.path.exists("storyboard.json"): sys.exit("escreva storyboard.json primeiro (o formato está no começo deste arquivo)")
W, S = json.load(open("src/dados/palavras.json", encoding="utf-8")), json.load(open("storyboard.json", encoding="utf-8"))
ID = json.load(open("identidade.json", encoding="utf-8")); cor = ID["cores"].get("destaque") or "#888888"
W = [w for w in W if limpa(w["w"])]; i = 0
for n, q in enumerate(S, 1):
    p = [limpa(x) for x in q["fala"].split() if limpa(x)]; real = [limpa(w["w"]) for w in W[i:i + len(p)]]
    if not p: sys.exit(f"quadro {n}: falta a fala")
    if p != real:
        k = next((k for k, (a, b) in enumerate(zip(p, real)) if a != b), len(real))
        sys.exit(f"quadro {n}: a fala não bate com o vídeo.\n  no storyboard: {' '.join(p[k:k + 5])}\n  no vídeo:      {' '.join(real[k:k + 5]) or '(a fala já acabou)'}")
    q["s"], q["e"] = W[i]["s"], W[i + len(p) - 1]["e"]; i += len(p)
if i < len(W): sys.exit(f"faltam palavras no fim do storyboard, a partir de {W[i]['s']:.1f} s: {' '.join(w['w'] for w in W[i:i + 8])}")


def foto(t):
    nomes = sorted(f for f in os.listdir("trabalho/quadros") if f.endswith(".jpg")) if os.path.isdir("trabalho/quadros") else []
    if not nomes: return ""
    im = Image.open(os.path.join("trabalho/quadros", nomes[min(len(nomes) - 1, int(t * 60))])).convert("RGB").resize((360, 640)); b = io.BytesIO(); im.save(b, "JPEG", quality=82)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def limpo(svg):  # o desenho é só desenho: sem script, evento nem endereço externo
    svg = re.sub(r"<\s*(script|foreignObject|iframe)\b.*?(</\s*\1\s*>|/>)", "", svg, flags=re.I | re.S); svg = re.sub(r"\son\w+\s*=\s*(\"[^\"]*\"|'[^']*')", "", svg, flags=re.I)
    return re.sub(r"(href|src)\s*=\s*([\"'])\s*(https?:|javascript:)[^\"']*\2", "", svg, flags=re.I)


e = html.escape; tempo = lambda t: f"{int(t // 60)}:{t % 60:04.1f}".replace(".", ",")
C = []
for n, q in enumerate(S, 1):
    cheia = q.get("onde", "").strip().lower() == "tela cheia"
    C.append(f"""<article><div class="q{' cheia' if cheia else ''}"><img alt="" src="{foto((q['s'] + q['e']) / 2)}"><svg viewBox="0 0 1080 1920">{limpo(q.get('desenho', ''))}</svg></div>
<div class="t"><p class="n"><b>{n}</b> {tempo(q['s'])} a {tempo(q['e'])}</p><h2>{e(q['fala'])}</h2><dl><dt>Onde</dt><dd>{e(q.get('onde') or 'só a pessoa')}</dd><dt>Animação</dt><dd>{e(q.get('acao') or 'nenhuma, de propósito')}</dd><dt>Som</dt><dd>{e(q.get('som') or 'sem efeito')}</dd></dl></div></article>""")
open(o.saida, "w", encoding="utf-8").write(f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Storyboard</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f4f4f2;color:#161616;font:16px/1.5 system-ui,sans-serif}}header{{max-width:1240px;margin:auto;padding:40px 24px 16px}}h1{{margin:0 0 6px;font-size:32px;line-height:1.15}}header p{{margin:0;max-width:62ch}}
main{{max-width:1240px;margin:auto;padding:16px 24px 64px;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,380px),1fr));gap:20px}}article{{background:#fff;border-radius:14px;padding:16px;display:grid;grid-template-columns:150px 1fr;gap:18px}}
.q{{position:relative;aspect-ratio:9/16;border-radius:8px;overflow:hidden;background:#161616;align-self:start}}.q img,.q svg{{position:absolute;inset:0;width:100%;height:100%}}.q img[src=""]{{display:none}}.cheia img{{opacity:.12}}
.n{{margin:0;font-variant-numeric:tabular-nums;color:#555;font-size:14px}}.n b{{display:inline-grid;place-items:center;min-width:28px;height:28px;margin-right:6px;border-radius:8px;background:{e(cor)};color:{e(ID["cores"].get("sobreDestaque") or "#fff")}}}h2{{margin:8px 0 10px;font-size:18px;line-height:1.3}}dl{{margin:0;font-size:14px}}dt{{color:#666}}dd{{margin:0 0 6px}}
</style><header><h1>Storyboard</h1><p>{len(S)} quadros, {tempo(W[-1]['e'])} de vídeo. Para mudar alguma coisa, diga o número do quadro e o que trocar. A edição só começa depois do seu ok.</p></header><main>{''.join(C)}</main></html>""")
print(f"{o.saida}: {len(S)} quadros, a fala inteira coberta. Mostre para a pessoa e espere o ok antes de editar.")
