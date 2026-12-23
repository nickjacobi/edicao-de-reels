"""Tira as pausas da fala sem encostar em nenhuma palavra e sem mudar a velocidade.

    python ferramentas/cortar_voz.py            mostra os cortes e desenha o espectro de cada um (trabalho/espectros.png)
    python ferramentas/cortar_voz.py --grava    grava a voz cortada e os tempos novos das palavras
    --justo            corte mais seco entre as frases (respiro de uns 0,07 s); olhe o espectro com mais cuidado
    --respiro 0.10     quanto de respiro fica entre as frases, em segundos
    --pular 12.4,30.1  não corta as pausas que contêm esses instantes (tempo da voz inteira)

Como decide: "silêncio" não é "volume baixo". Final de palavra, S, F e T também são baixos.
Só vira corte o miolo de uma pausa ENTRE duas palavras, depois que a anterior terminou de soar e antes de a próxima começar.
Cada corte tem um número inteiro de quadros, então a imagem acompanha a voz sempre a 1x.
"""
import argparse
import json
import unicodedata
import wave

import numpy as np

SR, MS, FPS = 48000, 48, 60
Q = SR // FPS                      # amostras em um quadro
CAUDA, ANTES = 0.065, 0.030        # o que sempre fica: fim da palavra anterior e ataque da próxima (s)


def le_wav(arq):
    w = wave.open(arq)
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768


def grava_wav(arq, x):
    w = wave.open(arq, "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).round().astype(np.int16).tobytes()); w.close()


def nivel(a, lo, hi, jan=10):
    """nível em dB, a cada 1 ms, só entre as frequências lo e hi"""
    X = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    b = np.fft.irfft(X, len(a)); n = jan * MS
    return 10 * np.log10(np.convolve(b * b, np.ones(n) / n, "same")[::MS] + 1e-14)


def acha_pausas(a, W):
    geral = nivel(a, 60, 14000)
    faixas = [nivel(a, *f) for f in ((90, 1000), (1000, 3500), (3500, 12000))]   # vogal, consoante, chiado
    ref, piso = np.percentile(geral, 90), np.percentile(geral, 2)
    lim = max(ref - 21, piso + 5)
    print(f"fala {ref:.0f} dB, ruído da sala {piso:.0f} dB, limite de pausa {lim:.0f} dB")
    if ref - piso < 28:
        print("AVISO: o ruído de fundo está alto. Confira cada corte no espectro com mais cuidado ou limpe o áudio antes.")
    baixo, N, i, saida = geral < lim, len(geral), 0, []
    while i < N:
        if not baixo[i]:
            i += 1; continue
        j = i
        while j < N and (baixo[j] or baixo[j:j + 5].any()):
            j += 1
        x, y = i, min(j, N)
        i = j
        if y - x < 100 or x < 5:
            continue
        # começo da próxima palavra: volta enquanto alguma faixa ainda está subindo (pega o F, o S e a vogal que nasce baixinha)
        fundo = [np.percentile(d[x + (y - x) // 3:y], 20) for d in faixas]
        while y > x + 40 and any(d[y - 1] > f + 9 for d, f in zip(faixas, fundo)):
            y -= 1
        m = (x + y) / 2000
        k = max([n for n, q in enumerate(W) if q["s"] <= m], default=0)
        prox = W[k + 1]["s"] if k + 1 < len(W) else 1e9
        dentro = W[k]["s"] + 0.05 < m < W[k]["e"] - 0.05 and prox - m > 0.06    # fechamento de P, T, K no meio da palavra
        saida.append({"x": x / 1000, "y": y / 1000, "k": k, "dentro": bool(dentro)})
    return saida


def desenha(a, pausas, arq):
    from PIL import Image, ImageDraw
    n, LG, AL, COL = 512, 440, 220, 5
    jan = np.hanning(n)
    im = Image.new("RGB", (COL * (LG + 8), max(1, -(-len(pausas) // COL)) * (AL + 32)), "white"); d = ImageDraw.Draw(im)
    for q, p in enumerate(pausas):
        m = (p["x"] + p["y"]) / 2; t0 = m - 0.35; ox, oy = q % COL * (LG + 8), q // COL * (AL + 32)
        cols = []
        for c in np.linspace(t0 * SR, (t0 + 0.7) * SR, LG).astype(int):
            s = np.zeros(n); lo = max(0, c - n // 2); tr = a[lo:lo + n]; s[:len(tr)] = tr
            cols.append(20 * np.log10(np.abs(np.fft.rfft(s * jan))[:96] + 1e-7))
        S = np.clip((np.array(cols).T[::-1] + 62) / 62, 0, 1)
        im.paste(Image.fromarray((S * 255).astype(np.uint8)).resize((LG, AL)).convert("RGB"), (ox, oy + 26))
        px = lambda t: ox + (t - t0) / 0.7 * LG
        if p["corte"]:
            d.rectangle([px(p["corte"][0]), oy + 26, px(p["corte"][1]), oy + 25 + AL], outline=(255, 40, 40), width=3)
        limpo = lambda w: unicodedata.normalize("NFD", w).encode("ascii", "ignore").decode()
        d.text((ox + 3, oy + 5), f"{m:.2f}s {limpo(p['antes'])} > {limpo(p['depois'])} | corta {p['q'] * 1000 / FPS:.0f} ms", fill="black", font_size=15)
    im.save(arq)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--grava", action="store_true"); ap.add_argument("--respiro", type=float, default=0.10); ap.add_argument("--pular", default=""); ap.add_argument("--justo", action="store_true", help="corte mais seco: quase sem respiro, para um ritmo mais rápido")
    o = ap.parse_args()
    if o.justo: CAUDA, ANTES = 0.045, 0.022; o.respiro = min(o.respiro, 0.067)
    a = le_wav("trabalho/voz_inteira.wav"); W = json.load(open("trabalho/palavras_inteiras.json", encoding="utf-8"))
    pular = [float(v) for v in o.pular.split(",") if v]
    cauda = max(CAUDA, o.respiro - ANTES)
    pausas = acha_pausas(a, W)
    for p in pausas:
        p["antes"], p["depois"] = W[p["k"]]["w"], W[p["k"] + 1]["w"] if p["k"] + 1 < len(W) else "FIM"
        q = int((p["y"] - ANTES - p["x"] - cauda) * FPS + 1e-6)
        if p["dentro"] or q < 2 or p["k"] + 1 >= len(W) or any(p["x"] <= v <= p["y"] for v in pular):
            q = 0
        ini = round((p["x"] + cauda) * SR)
        p["q"], p["corte"] = q, [ini / SR, (ini + q * Q) / SR] if q else None
    cortes = [p for p in pausas if p["q"]]
    fim = int(np.ceil(min(len(a) / SR, W[-1]["e"] + 0.10) * FPS)) * Q      # o vídeo acaba junto com a última palavra
    ini0 = max(0, int((W[0]["s"] - 0.03) * FPS)) * Q                       # e começa na primeira
    a = np.pad(a, (0, max(0, fim - len(a)))); geral = nivel(a, 60, 14000); fala_db, piso = np.percentile(geral, 90), np.percentile(geral, 2)
    for p in pausas:
        print(f"{p['x']:7.2f}-{p['y']:7.2f}s  corta {p['q'] * 1000 / FPS:4.0f} ms, fica {(p['y'] - p['x']) * 1000 - p['q'] * 1000 / FPS:4.0f} ms  {'(dentro da palavra)' if p['dentro'] else ''} {p['antes']} > {p['depois']}", end="")
        if p["q"]:                                                     # o que sai tem de estar muito abaixo da fala
            forte = geral[int(p["corte"][0] * 1000):int(p["corte"][1] * 1000)].max() - fala_db; print(f"  | sai som {-forte:.0f} dB abaixo da fala{'  <- CONFIRA NO ESPECTRO' if forte > -24 else ''}", end="")
        print()
    print(f"{len(cortes)} cortes, saem {sum(p['q'] for p in cortes) / FPS:.2f} s")
    desenha(a, pausas, "trabalho/espectros.png")
    if not o.grava:
        print("Olhe trabalho/espectros.png: dentro da caixa vermelha só pode haver ruído de sala. Se estiver certo, rode com --grava.")
        raise SystemExit
    lim = [ini0] + [round(v * SR) for p in cortes for v in p["corte"]] + [fim]
    seg, X = list(zip(lim[::2], lim[1::2])), 10 * MS                       # emenda de 10 ms, sempre dentro do ruído da sala
    g = np.sin(np.linspace(0, np.pi / 2, X)); out = np.zeros(sum(y - x for x, y in seg)); pos, mapa = 0, []
    for i, (x, y) in enumerate(seg):
        x0, y1 = x - (X // 2 if i else 0), y + (X // 2 if i < len(seg) - 1 else 0); b = a[x0:y1].copy()
        if i: b[:X] *= g
        if i < len(seg) - 1: b[-X:] *= g[::-1]
        else: b[-40 * MS:] *= np.linspace(1, 0, 40 * MS)
        c = pos - (X // 2 if i else 0); out[c:c + len(b)] += b
        mapa.append([pos / SR, x / SR, (y - x) / SR]); pos += y - x
    grava_wav("trabalho/voz.wav", out)

    def novo(t):
        for n0, x, d in mapa:
            if t < x + d: return n0 + min(max(t - x, 0), d)
        return mapa[-1][0] + mapa[-1][2]
    N = [{"w": z["w"], "s": round(novo(z["s"]), 3), "e": round(novo(z["e"]), 3)} for z in W]
    emendas = [[mapa[i + 1][0] - (p["corte"][0] - p["x"]), mapa[i + 1][0], mapa[i + 1][0] + p["y"] - p["corte"][1], p["q"]] for i, p in enumerate(cortes)]
    json.dump({"mapa": mapa, "emendas": emendas, "quadros": len(out) // Q}, open("trabalho/cortes.json", "w"))
    json.dump(N, open("src/dados/palavras.json", "w", encoding="utf-8"), ensure_ascii=False)
    json.dump({"quadros": len(out) // Q}, open("src/dados/duracao.json", "w"))
    # prova: cada palavra é igual, amostra por amostra, à da voz inteira
    v, ruins = le_wav("trabalho/voz.wav"), []
    for z, n in zip(W, N):
        i, j, t = round(z["s"] * SR), round(n["s"] * SR), int((z["e"] - z["s"]) * SR)
        t = min(t, len(v) - 40 * MS - j)                                    # os últimos 40 ms do arquivo são a saída suave
        dif = min((np.abs(v[j + e:j + e + t] - a[i:i + t]).max() for e in range(-60, 61) if j + e >= 0 and j + e + t <= len(v)), default=0) if t > 0 else 0
        if dif > 2e-3 or abs((n["e"] - n["s"]) - (z["e"] - z["s"])) > 0.003: ruins.append(f"{z['w']} ({z['s']:.2f}s)")
    print(f"voz: {len(out) / SR:.2f} s, {len(out) // Q} quadros. Palavras conferidas: {len(W)}, alteradas: {ruins or 'nenhuma'}")
