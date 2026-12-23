---
name: edicao-de-reels
description: Edita vídeos verticais de pessoa falando para a câmera (Reels, TikTok, Shorts) com motion design fluido e criativo, do vídeo bruto ao arquivo pronto para postar. Corta as pausas sem comer palavra, leva a filmagem para 60 quadros por segundo reais, cria animações que representam o que é dito, põe legenda sincronizada, texto de impacto atrás da pessoa, efeitos sonoros com sentido e música, sempre com a identidade visual de quem está usando. Use sempre que a pessoa pedir para editar um vídeo dela, "edita esse vídeo", "faz a edição do meu Reel", "corta os silêncios", "coloca legenda e animação", "deixa mais dinâmico", "faz um motion", mandar um vídeo bruto falando para a câmera, pedir para montar um editor de vídeos numa pasta, criar a identidade visual das edições a partir de um print do perfil, fazer um storyboard, ou pedir correções em um vídeo editado com esta skill.
---

# Edição de Reels

Transforma um vídeo bruto de alguém falando para a câmera em um Reel pronto para postar. O estilo em uma frase: **a pessoa no centro, a fala mandando em tudo, e animações fluidas ao redor dela que mostram a ideia em vez de repetir a palavra.**

A skill define **como** o vídeo se move, corta e soa. Ela não define **a cara** do vídeo: cores, fontes e formas são de quem está usando.

## 1. A identidade visual vem primeiro

Não há cor nem fonte padrão aqui, de propósito. O modelo se recusa a renderizar enquanto `identidade.json` estiver vazio, porque uma identidade inventada deixa todo mundo com a mesma cara.

Antes de começar, pergunte tudo de uma vez:

- **Cores:** a de destaque, a de fundo, a dos cartões, a dos textos e a da legenda.
- **Fontes:** uma para legendas e uma para textos grandes. A dos textos grandes precisa ser bem pesada; uma fonte fina atrás da pessoa não chama atenção.
- **Forma:** cantos retos ou arredondados, cartões de vidro fosco ou sólidos.
- **Perfil:** nome, @ e foto, só se for para aparecer na tela. O lugar natural é quando a pessoa diz o próprio nome ou pede para seguir; fora disso, não ponha o @.
- **Som:** a música e a pasta de efeitos que ela pode usar.
- **Gosto:** um vídeo que serve de referência e o que a pessoa não suporta ver numa edição.

Os campos de `identidade.json`:

| Campo | O que é |
|---|---|
| `cores.destaque` e `cores.sobreDestaque` | a cor da marca e a do texto escrito em cima dela |
| `cores.fundo` e `cores.superficie` | o fundo das cenas de tela cheia e a cor dos cartões |
| `cores.texto`, `cores.textoFraco`, `cores.legenda` | texto normal, texto secundário e legenda |
| `fontes.*.espacamento` | espaço entre letras, como `"-0.02em"` |
| `forma.raio` | arredondamento dos cantos, em pixels (0 a 60) |
| `forma.superficie` | `"vidro"` ou `"solida"` |
| `perfil` e `evitar` | anotações para você consultar ao criar as cenas |

Se faltar uma cor que dá para deduzir (o tom dos cartões a partir do fundo, por exemplo), escolha e avise. Se faltar a de destaque ou uma fonte, pergunte.

Se ela não souber responder, peça o site, o logo ou um print do perfil. Tire as cores e o estilo das fontes dali, mostre a proposta e espere o ok. Para comparar fontes, renderize a mesma frase do vídeo com três ou quatro opções lado a lado: é mais fácil escolher vendo.

### Pasta fixa de edição

Se a pessoa pediu para transformar uma pasta em editor de vídeos, mandou o print do perfil para criar a identidade, ou pediu o storyboard, siga [references/editor-de-videos.md](references/editor-de-videos.md). Ele traz as pastas, a instalação com permissão, as três opções de identidade em imagem e o storyboard com um quadro por frase. Se já existe `Identidade/identidade.json`, use e não pergunte de novo.

## 2. Princípios

1. **A fala manda.** Cada coisa entra na palavra que a justifica e sai quando o assunto muda. Os instantes vêm sempre de `fala('...')` e `fim('...')`, nunca digitados à mão.
2. **Só o que a pessoa falou.** Não ponha na tela exemplos, frases, números ou conselhos que não estão na fala. Quem assiste atribui aquilo a ela. Ilustrar pode (um gráfico, um objeto, um símbolo); inventar conteúdo não.
3. **Mostre, não repita.** A legenda já escreve a palavra. A animação existe para fazer ver a ideia. Texto grande funciona no gancho e em um ou outro momento; no resto, vira muleta.
4. **Movimento com peso.** Tudo acelera e freia como coisa de verdade, com borrão de movimento. Nada linear, nada quicando.
5. **Nada morto na tela.** Um elemento que fica mais de um segundo respira, avança ou muda de estado. Cartão parado parece amador.
6. **Fidelidade ao original.** Cor, voz e enquadramento são os do vídeo bruto. Sem filtro, sem voz metálica, sem zoom permanente.
7. **Todo som tem causa.** O efeito é o barulho que aquele movimento faria. Sem causa, silêncio.
8. **Uma ideia por vez.** Criatividade é achar a imagem certa, não empilhar efeitos.

## 3. Fluxo

`<skill>` é a pasta desta skill. A partir do passo 2, rode tudo de dentro da pasta do projeto. Se `python` não existir, use `python3`.

| # | O que fazer | Comando |
|---|---|---|
| 1 | Criar o projeto (o vídeo original nunca é alterado) | `python <skill>/scripts/preparar.py "video.mp4" "pasta-do-projeto"` |
| 2 | Instalar e preencher `identidade.json`; fontes em `public/fontes/`, com o caminho em `arquivos` (ex.: `{"arquivo": "fontes/Nome.woff2", "peso": 700}`) | `npm install` |
| 3 | Transcrever e corrigir nomes no JSON | `python ferramentas/transcrever.py --termos "nomes e marcas"` |
| 4 | Ver os cortes, **olhar `trabalho/espectros.png`**, gravar | `python ferramentas/cortar_voz.py`, depois com `--grava` |
| 5 | Filmagem a 60 fps | `python ferramentas/filmagem.py --rife "pasta do RIFE"` |
| 6 | Marcar o rosto em `src/dados/rosto.json` | `python ferramentas/rosto.py` desenha a régua |
| 7 | **Planejar** (seção 4) | |
| 8 | Construir as cenas em `src/roteiro.ts` e `src/cenas/` | `npx tsc --noEmit` |
| 9 | Recortar a pessoa, se algo passa atrás dela | `npx tsx ferramentas/dados.ts` mostra o comando |
| 10 | Revisar em fotos | `node ferramentas/renderizar.mjs fotos 0.5 2.1 ...` e `python ferramentas/folha.py` |
| 11 | Som: música em `sons/`, efeitos em `sons/efeitos/`, lista em `src/sons.ts` | `npx tsx ferramentas/dados.ts` e `python ferramentas/mixar.py` |
| 12 | Render completo e exportação | `node ferramentas/renderizar.mjs tudo` e `python ferramentas/exportar.py` |
| 13 | Conferir | `python ferramentas/conferir.py` |

Leia antes de cada etapa:

- **Passos 1 a 6:** [references/voz-e-filmagem.md](references/voz-e-filmagem.md) (instalação, corte, 60 fps, cor, erros comuns).
- **Passo 7:** [references/criatividade.md](references/criatividade.md) (como transformar fala em imagem).
- **Passos 8 a 10:** [references/movimento.md](references/movimento.md) (curvas, câmera, transições, profundidade, legendas, receitas de código).
- **Passo 11:** [references/som.md](references/som.md).

## 4. O plano

Escreva o plano antes de programar. É barato mudar uma linha de tabela e caro refazer uma cena. Cubra a fala inteira, frase por frase:

| Trecho da fala | O que aparece | Onde (atrás, na frente, tela cheia) | Como entra, vive e sai | Som |
|---|---|---|---|---|

Depois releia a tabela de uma vez só e procure:

- duas cenas seguidas com o mesmo truque;
- texto que só repete a legenda;
- qualquer coisa que a pessoa não disse;
- trechos longos sem nada, ou três coisas ao mesmo tempo.

**Se o vídeo bruto termina no meio de uma frase ou tem fala repetida, avise e pergunte.** Tirar palavra da pessoa é decisão dela.

Mostre o plano e espere o ok, a não ser que a pessoa tenha pedido para fazer direto. Se ela pediu storyboard, o plano vira uma página com um quadro por frase: escreva `storyboard.json` e rode `python ferramentas/storyboard.py` ([formato](references/editor-de-videos.md#3-editar-com-storyboard)).

## 5. Pontos de partida

São os valores que funcionaram bem. A preferência da pessoa vale mais.

| Item | Valor |
|---|---|
| Velocidade da fala | 1,1x, igual do começo ao fim (`--velocidade` no passo 1) |
| Respiro entre frases | cerca de 0,1 s; para um ritmo mais seco, `cortar_voz.py --justo` (uns 0,07 s) com `filmagem.py --seco` |
| Começo e fim | na primeira palavra e logo depois da última |
| Saída | 1080 x 1920, 60 quadros por segundo |
| Legenda | até 3 palavras, logo abaixo do queixo |
| Zoom | pontual, de 1,04 a 1,10, voltando sempre a 1 |
| Mensagem ou aviso para ler | pelo menos 1,5 s na tela |
| Efeitos sonoros | um a cada 2 ou 3 s, no máximo, entre -25 e -32 dB |
| Música | 25 dB abaixo da voz |

## 6. Antes de entregar

- [ ] `cortar_voz.py` terminou com "alteradas: nenhuma", e as caixas vermelhas do espectro só têm ruído de sala.
- [ ] `conferir.py` não achou filmagem congelada nem quadro repetido, e cada salto listado foi olhado.
- [ ] A folha final foi vista inteira: nada sobre o rosto, nada saindo da tela, nada sob a interface do Instagram.
- [ ] Todo texto na tela foi dito pela pessoa ou é rótulo de uma ilustração.
- [ ] Legenda legível em todos os fundos, com nomes e marcas escritos certo.
- [ ] Cada efeito sonoro tem um movimento que o causa.
- [ ] Pele e fundo com a mesma cor do vídeo original.

Entregue dizendo onde está o arquivo, a duração, o que foi conferido e o que não foi. Você confere por medição e por quadros parados, sem ouvir nem assistir: diga isso e peça que a pessoa assista uma vez antes de postar.

## 7. Correções

- **Mude só o que foi pedido.** Se a pessoa pediu para trocar três palavras por símbolos, troque essas três, não as vizinhas. Coerência não é motivo para mexer no que ela aprovou.
- **Ache a causa antes de mexer.** "Travou" costuma ser quadro repetido. "Acelerou" costuma ser corte dentro da fala ou imagem correndo para alcançar a voz.
- **Se ela não gostou de um som ou de um efeito,** mande a lista com o tempo e o motivo de cada um. Assim ela aponta exatamente o que tirar.
- **Refaça só o trecho afetado** com `renderizar.mjs quadros <início> <fim>`, exporte e confira de novo.
- **Guarde a versão anterior** antes de substituir.
- **Anote as preferências** em `preferencias.md`, na pasta do projeto, e leia esse arquivo no próximo vídeo. Se houver memória entre conversas, guarde lá também.
