<p align="center">
  <img src=".github/imagens/capa.svg" alt="Edição de Reels: três vídeos verticais com o mesmo movimento, cada um com cores, fontes e formas diferentes" width="100%">
</p>

<p align="center">
  <b>Uma skill para o Claude Code que edita o seu vídeo falando para a câmera, do arquivo bruto ao Reel pronto para postar.</b>
</p>

<p align="center">
  Criada por <a href="https://www.instagram.com/nicolasjacobi_/"><b>@nicolasjacobi_</b></a> no Instagram
</p>

<p align="center">
  <a href="#o-que-ela-faz">O que ela faz</a> ·
  <a href="#instalação">Instalação</a> ·
  <a href="#como-usar">Como usar</a> ·
  <a href="#como-funciona">Como funciona</a> ·
  <a href="#perguntas-frequentes">Perguntas</a>
</p>

---

Você grava, manda o vídeo e diz o que quer. O Claude corta as pausas, cria animações para o que você fala, põe legenda, som e música, e entrega o arquivo final.

A skill não traz nenhuma cor nem fonte. Ela pergunta quais são as suas e não gera o vídeo antes de você responder. Ela define como o vídeo se move, corta e soa; a cara do vídeo é sua.

## O que ela faz

| Recurso | Como fica no seu vídeo |
|---|---|
| **Cria a sua identidade** | A partir de um print do seu perfil, monta três opções de cores e fontes em imagem para você escolher |
| **Mostra o storyboard** | Uma página com a sua fala frase por frase e um quadro do que vai aparecer. A edição só começa depois do seu ok |
| **Corta as pausas** | Tira só o meio do silêncio, sem comer palavra e sem mudar a velocidade no meio da fala |
| **Deixa fluido** | Cria os quadros que faltam para o vídeo ter 60 quadros por segundo de verdade |
| **Anima as ideias** | Transforma o que você diz em imagem, em vez de repetir a palavra na tela |
| **Usa a profundidade** | Texto e objetos passam atrás e na frente de você |
| **Põe a legenda** | Aparece palavra por palavra, junto com a sua voz |
| **Cuida do som** | Poucos efeitos, cada um com um movimento que o causa, e a música bem abaixo da voz |
| **Confere o resultado** | Procura quadros travados, repetidos e piscadas antes de entregar |

Funciona para Reels, TikTok e Shorts. O vídeo sai em 1080 x 1920, a 60 quadros por segundo.

## O que você precisa

| Item | Detalhe |
|---|---|
| **Claude Code** | Instalado no computador. No celular e no site não funciona, porque a edição roda na sua máquina |
| **Sistema** | Testada no Windows. Foi escrita para funcionar também no Mac e no Linux, mas ainda não foi testada neles |
| **Espaço livre** | Uns 12 GB por minuto de vídeo durante a edição |
| **Placa de vídeo** | Não é obrigatória, mas deixa tudo bem mais rápido |
| **Programas** | ffmpeg, Node.js e Python 3.10 ou mais novo. O Claude confere o que falta e pede sua autorização antes de instalar |

## Instalação

### Jeito mais fácil: peça para o Claude

Abra o Claude Code e cole:

```text
Instala para mim a skill deste repositório: https://github.com/nickjacobi/edicao-de-reels
```

Depois feche e abra o Claude Code.

### Pelo terminal

**Windows (PowerShell)**

```powershell
git clone https://github.com/nickjacobi/edicao-de-reels "$env:USERPROFILE\.claude\skills\edicao-de-reels"
```

**Mac e Linux**

```bash
git clone https://github.com/nickjacobi/edicao-de-reels ~/.claude/skills/edicao-de-reels
```

### Sem terminal

1. Clique em **Code** e em **Download ZIP**, no alto desta página.
2. Descompacte e mude o nome da pasta de `edicao-de-reels-main` para `edicao-de-reels`.
3. Mova a pasta para `C:\Users\SEU-USUARIO\.claude\skills\` no Windows, ou `~/.claude/skills/` no Mac e no Linux. Se a pasta `skills` não existir, crie.
4. Abra a pasta e confira se o arquivo `SKILL.md` aparece logo de cara, sem outra pasta no meio.

Para atualizar depois, peça ao Claude: "atualiza a skill edicao-de-reels".

## Como usar

**1. Grave.** Na vertical, com luz boa e som limpo.

**2. Separe o que é seu:**

- as cores, em código ou em um print do seu perfil;
- as fontes, em arquivo ou pelo nome no Google Fonts;
- música e efeitos sonoros que você possa usar, se quiser. A skill não traz nenhum, por causa dos direitos autorais.

**3. Peça.** Abra o Claude Code na pasta do vídeo e escreva:

```text
Edita o vídeo meu-video.mp4 com a skill edicao-de-reels
```

**4. Leia o plano.** Antes de editar, o Claude mostra frase por frase o que vai aparecer na tela. Se quiser ver desenhado, peça o storyboard. É a melhor hora de mudar alguma coisa.

**5. Peça os ajustes.** Diga o instante e o que mudar:

| Em vez de | Diga |
|---|---|
| "não gostei do começo" | "de 0 a 3 segundos, troca o texto por um desenho" |
| "tem som demais" | "me manda a lista dos efeitos com o tempo de cada um" |
| "ficou acelerado" | "aos 12 segundos parece que cortou o fim da palavra" |

Ele mexe só naquele ponto e anota as suas preferências para o próximo vídeo.

> **Antes de postar**
>
> Assista ao vídeo inteiro, com som. O Claude confere por medição e por quadros parados. Ele não ouve nem assiste.

## Como funciona

### O corte não come palavra

O fim de um S ou o começo de um F são quase tão baixos quanto o silêncio, e um corte feito só pelo volume apaga os dois. Aqui o corte acontece apenas no meio da pausa, depois que a primeira palavra terminou e antes de a próxima começar. No final, cada palavra é comparada com a gravação original.

<img src=".github/imagens/corte.svg" alt="Antes: duas frases com uma pausa longa. Depois: só o meio da pausa saiu e ficou um respiro de 0,1 segundo" width="100%">

### Cada quadro tem camadas

A pessoa é recortada da filmagem. Por isso um texto grande consegue ficar atrás dela enquanto um objeto passa na frente.

<img src=".github/imagens/camadas.svg" alt="Filmagem, mais o que passa atrás, mais a pessoa recortada, mais o que fica na frente, formam o resultado" width="100%">

### A imagem mostra a ideia

A legenda já escreve o que você disse. A animação serve para fazer entender. Alguns exemplos do raciocínio:

| Você diz | Em vez de escrever de novo | Ela pensa em |
|---|---|---|
| "vídeos chatos" | CHATOS | letras que vão tombando e adormecem |
| "conecte uma coisa na outra" | CONEXÃO | um plugue que procura a tomada e encaixa |
| "não tem ritmo" | RITMO | um metrônomo que atrasa, engasga e desaba |

Ela também não põe na tela exemplo, frase ou número que você não falou.

### Do bruto ao pronto

| Etapa | O que acontece |
|---|---|
| 1. Preparar | Cria uma pasta de projeto. O vídeo original nunca é alterado |
| 2. Transcrever | Marca o instante de cada palavra |
| 3. Cortar | Tira as pausas e confere palavra por palavra |
| 4. Filmagem | Leva para 60 quadros por segundo, com as cores do original |
| 5. Planejar | Mostra o plano e espera o seu ok |
| 6. Animar | Cria as cenas com a sua identidade e revisa em fotos |
| 7. Som | Mistura voz, efeitos e música |
| 8. Conferir | Gera o vídeo, procura defeitos e entrega |

## O que dá para mudar

Tudo isto é só ponto de partida. Basta pedir.

| Item | Padrão |
|---|---|
| Velocidade da fala | 1,1x, igual do começo ao fim |
| Respiro entre as frases | cerca de 0,1 segundo, ou ainda menos se você pedir cortes mais secos |
| Legenda | até 3 palavras por vez, logo abaixo do queixo |
| Efeitos sonoros | no máximo um a cada 2 ou 3 segundos |
| Música | 25 dB abaixo da voz |

## Perguntas frequentes

<details>
<summary><b>Preciso saber editar ou programar?</b></summary>
<br>

Não. Você conversa em português e o Claude faz o resto. Ajuda saber dizer o que você gosta: um vídeo de referência já resolve muita coisa.

</details>

<details>
<summary><b>Não sei quais são as minhas cores e fontes. E agora?</b></summary>
<br>

Mande o seu site, o seu logo ou um print do seu perfil. O Claude tira uma proposta dali e espera a sua aprovação.

</details>

<details>
<summary><b>É grátis?</b></summary>
<br>

A skill e os programas de edição não custam nada para uso pessoal. O Remotion, que gera as animações, é gratuito para pessoas e para empresas de até três funcionários; acima disso, precisa de [licença](https://remotion.dev/license). O uso do Claude Code depende do seu plano.

</details>

<details>
<summary><b>Meu computador não tem placa de vídeo. Funciona?</b></summary>
<br>

Funciona, só que bem mais devagar. Comece com um vídeo de até 30 segundos para sentir o tempo.

</details>

<details>
<summary><b>Serve para vídeo deitado, sem fala ou muito longo?</b></summary>
<br>

A edição é guiada pela fala, então o vídeo precisa ter alguém falando. Se ele for deitado, o Claude combina o enquadramento com você antes. Passando de três minutos, é melhor editar em partes.

</details>

<details>
<summary><b>Meu vídeo é enviado para algum lugar?</b></summary>
<br>

As ferramentas da skill rodam no seu computador e não enviam o vídeo para outro serviço. Para trabalhar, o Claude lê a transcrição e olha alguns quadros, e isso passa pela Anthropic, como em qualquer conversa com ele.

</details>

<details>
<summary><b>Deu erro. O que eu faço?</b></summary>
<br>

Copie a mensagem e mande para o Claude na mesma conversa. Os problemas mais comuns já estão no [guia de voz e filmagem](references/voz-e-filmagem.md#problemas-comuns), que ele consulta sozinho.

</details>

## O que tem em cada pasta

```text
edicao-de-reels/
├── SKILL.md         as instruções principais que o Claude segue
├── references/      os guias de criatividade, movimento, som, voz, filmagem e da pasta do editor
├── scripts/         as ferramentas de identidade, storyboard, corte, transcrição, recorte, som e conferência
└── assets/modelo/   o projeto em branco que vira o seu vídeo
```

Quer entender o estilo a fundo? Comece por [criatividade](references/criatividade.md) e [movimento](references/movimento.md).

## Programas usados

[Remotion](https://remotion.dev) · [ffmpeg](https://ffmpeg.org) · [faster-whisper](https://github.com/SYSTRAN/faster-whisper) · [RIFE](https://github.com/nihui/rife-ncnn-vulkan) · [rembg](https://github.com/danielgatis/rembg)

## Licença

[MIT](LICENSE). Você pode usar, modificar e compartilhar, inclusive em trabalhos pagos, desde que mantenha o aviso de autoria do arquivo de licença. Os programas usados pela skill têm as próprias licenças.

---

<p align="center">
  Editou um vídeo com a skill? Me marca no Instagram: <a href="https://www.instagram.com/nicolasjacobi_/"><b>@nicolasjacobi_</b></a>
</p>
