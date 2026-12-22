# Voz e filmagem

Conteúdo: instalação · RIFE · transcrição · corte da voz · filmagem · rosto · recorte · problemas comuns

## Instalação

Confira o que falta e peça autorização antes de instalar qualquer coisa no computador da pessoa.

- **ffmpeg** e **Node.js** (versão LTS).
- **Python 3.10 ou mais novo** com `numpy`, `pillow` e `faster-whisper`.
- **rembg** só para efeitos atrás da pessoa: `pip install "rembg[cpu]"`, ou `"rembg[gpu]"` com placa NVIDIA.
- **Remotion** entra com `npm install` na pasta do projeto. É gratuito para pessoas e para empresas de até três funcionários; acima disso, precisa de licença (remotion.dev/license).

No primeiro render, o Remotion baixa sozinho um navegador próprio, de uns 110 MB.

Um computador sem placa de vídeo consegue fazer tudo, só que mais devagar.

## RIFE (recomendado)

Filmagem de celular tem 24 a 30 quadros por segundo. Pôr isso em um vídeo de 60 repetindo quadros deixa a pessoa travada ao lado de animações fluidas. O RIFE cria os quadros do meio.

1. Baixe o pacote do sistema da pessoa em `github.com/nihui/rife-ncnn-vulkan/releases` (programa gratuito e de código aberto).
2. Extraia em uma pasta própria, fora do projeto.
3. Passe a pasta em `--rife`. O modelo usado é o `rife-v4.6`, que vem no pacote.

Sem ele, `filmagem.py` usa o ffmpeg. Funciona, mas leva cerca de meia hora por minuto de vídeo e pode deformar mãos em movimento rápido. Avise a pessoa.

## Transcrição

`transcrever.py` passa duas vezes: lê o texto todo e depois ouve cada trecho entre pausas em separado, porque a transcrição direta cola a pausa na palavra seguinte. Em seguida:

- corrija nomes, marcas e termos em `trabalho/palavras_inteiras.json`, só no campo `w`;
- se a pessoa mandou o roteiro, compare com ele;
- se achar um erro depois do corte, corrija nesse mesmo arquivo e rode `cortar_voz.py --grava` de novo: `src/dados/palavras.json` é gerado e seria sobrescrito. Se os cortes não mudaram, a filmagem continua valendo;
- confira os tempos das palavras que o programa listar como duvidosas.

## Corte da voz

Duas coisas estragam um corte: comer um pedaço da palavra e mudar a velocidade da fala. As duas são percebidas na hora.

- **Volume baixo não é silêncio.** O S final, o F inicial, o "te" sussurrado de "gente" são baixos. Um corte por volume os apaga. `cortar_voz.py` só tira o miolo da pausa entre duas palavras, depois que o som da primeira acabou e antes de a segunda nascer.
- **Pausa dentro de palavra é parte dela.** O instante fechado antes de P, T e K não é cortado.
- **Fica um respiro curto,** de uns 0,1 s. Sem nenhum, as frases se atropelam e a pessoa parece acelerada.

Abra sempre `trabalho/espectros.png`. Cada quadro mostra uma pausa, com o tempo na horizontal e os sons agudos em cima. Dentro da caixa vermelha só pode haver granulado escuro ou uma névoa que vai sumindo, que é o eco da sala. O programa mostra quantos dB abaixo da fala está o que sai: 24 ou mais é seguro, e o que passar disso ele marca com CONFIRA. Se houver mancha clara, listra ou risco vertical, ali tem fala: rode com `--pular <instante>`.

Para mais ou menos respiro, use `--respiro 0.14` ou `--respiro 0.08`. O programa confere cada palavra contra a gravação inteira e precisa terminar em "alteradas: nenhuma".

Se a pessoa errou e repetiu uma frase, tire a tentativa ruim do vídeo bruto com o ffmpeg, com corte entre frases, e comece o projeto com o arquivo novo.

## Filmagem

`filmagem.py` faz quatro coisas:

- leva tudo a 60 quadros por segundo na velocidade da voz, **sempre a 1x em relação a ela**. Acelerar a imagem para alcançar o áudio faz a boca correr;
- emenda a imagem só dentro do respiro, com a pessoa calada;
- converte a cor com a matriz certa, inclusive vídeo HDR de iPhone;
- grava cada quadro como imagem. A composição lê imagens, nunca um mp4: tocar vídeo dentro do render repete quadros e o resultado trava sem acusar erro.

A conversão precisa de uns 12 GB livres por minuto de vídeo; no fim ficam 2 GB. Rodar de novo depois de mudar o corte é rápido, porque a parte pesada é reaproveitada. Quadros, recortes e render antigos são apagados, já que os tempos mudaram.

## Rosto

`python ferramentas/rosto.py` desenha uma régua sobre seis quadros, em `trabalho/rosto.jpg`. Leia os valores e anote em `src/dados/rosto.json`:

```json
[{"t": 0, "x": 540, "topo": 480, "olhos": 700, "queixo": 900}, {"t": 12.5, "x": 520, "topo": 490, "olhos": 705, "queixo": 905}]
```

`x` é o centro do rosto e `topo` é o alto do cabelo. A legenda e a câmera usam esses valores. Quem se mexe muito precisa de mais pontos.

## Recorte

`npx tsx ferramentas/dados.ts` mostra os trechos que precisam de recorte. Leva de um a três segundos por quadro calculado, então restrinja às cenas que usam. Olhe um quadro ampliado: cabelo e ombro são onde aparecem defeitos.

## Problemas comuns

| Sintoma | Causa | Solução |
|---|---|---|
| Vídeo "travando" | quadro repetido | nunca use `<Video>` nem `<OffthreadVideo>`; rode `conferir.py` |
| "Acelerou do nada" | corte dentro da fala | olhe o espectro e use `--pular` |
| Rosto alaranjado, luz estourada | cor convertida com a matriz errada | confira `matriz` e `hdr` em `projeto.json` |
| Voz metálica | programa que muda o tom | a skill usa `atempo`; não troque por `rubberband` |
| Branco acinzentado em cena rápida | `n` alto demais no `MB` | use 6 ou 9 |
| Pessoa aparece como fantasma na tela cheia | fundo dentro do `MB` | tire o fundo de lá |
| Efeito sonoro atrasado | o som bate no meio do arquivo | use `pelo: 'auge'` |
| "ARQUIVOS QUE FALTARAM ... recorte" | trecho sem recorte | rode o comando que `dados.ts` mostra |
| "fala não encontrada" | palavra diferente no JSON | copie a grafia de `src/dados/palavras.json` |
| O navegador fecha no meio do render | memória cheia | use `--junto=3` |
| Tempo das cenas errado depois de novo corte | instante digitado à mão | troque por `fala()` ou `fim()` |
