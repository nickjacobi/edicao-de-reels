# A pasta do editor

Para quem quer usar uma pasta fixa como editor de vídeos, e não um projeto solto. São três momentos: instalar, criar a identidade e editar. Cada um termina com a pessoa aprovando alguma coisa.

Conteúdo: a pasta · 1. instalar · 2. identidade a partir do print · 3. editar com storyboard · entrega

## A pasta

```text
Editor de Vídeos/
├── CLAUDE.md          regras do projeto, lidas em toda conversa
├── preferencias.md    o que a pessoa já corrigiu
├── Vídeos brutos/     o que ela gravou; nunca alterar
├── Identidade/        identidade.json, fontes, foto, logo e o print do perfil
├── Sons/              música e, em Sons/efeitos/, os efeitos que ela pode usar
├── Projetos/          uma pasta por vídeo
└── Prontos/           os vídeos finais e as capas
```

## 1. Instalar

1. Descubra o sistema, o processador, a memória, o disco livre e a placa de vídeo. Diga em uma frase se dá conta. Conte 10 GB para as ferramentas e 12 GB por minuto de vídeo.
2. Veja o que já existe: `ffmpeg`, `node`, Python 3.10 ou mais novo, `numpy`, `pillow`, `faster-whisper`, `rembg` e o RIFE. A instalação de cada um está em [voz-e-filmagem.md](voz-e-filmagem.md).
3. Mostre a lista do que falta, com o tamanho aproximado, e **espere o ok**. Use só as páginas oficiais.
4. O Remotion não é instalado no computador: ele entra em cada projeto, pelo `npm install`.
5. Crie as pastas e teste de verdade, porque programa instalado nem sempre roda: um vídeo de teste de 2 segundos feito pelo ffmpeg, uma transcrição curta, um recorte em uma imagem e um par de quadros no RIFE. Mostre a tabela com o que funcionou e o que não funcionou. Sem o RIFE ou o rembg dá para trabalhar; diga o que se perde.
6. Escreva o `CLAUDE.md` da pasta com: usar sempre a skill `edicao-de-reels`; nunca alterar `Vídeos brutos`; ler `preferencias.md` antes de editar; usar `Identidade/identidade.json`; mostrar o storyboard e esperar o ok; anotar cada correção em `preferencias.md`; onde ficou o RIFE.

## 2. Identidade a partir do print

1. Olhe o print com calma e separe **o que se vê** do **que é suposição**. Cor de print sai levemente alterada pela compressão: diga que o código é aproximado e use o oficial se a pessoa tiver.
2. Ignore as cores do próprio Instagram (o azul do botão, o degradê dos stories). Elas não são da pessoa.
3. Monte três opções: fiel ao que já existe, mais ousada e mais limpa. Cada uma é um arquivo no formato de `assets/modelo/identidade.json`, mais o campo `nome`.
4. Use fontes gratuitas com uso comercial, em `.ttf` ou `.otf` (as do Google Fonts servem). Guarde a licença junto.
5. Desenhe as três e mostre:

   ```text
   python <skill>/scripts/folha_identidade.py Identidade/opcao1.json Identidade/opcao2.json Identidade/opcao3.json --saida Identidade/opcoes
   ```

   O script avisa quando o contraste está baixo. Corrija antes de mostrar.
6. Diga em uma linha o que muda entre elas e qual você recomenda. Se ela pedir para trocar uma cor, troque só essa cor.
7. Com o ok, salve a escolhida em `Identidade/identidade.json`. Daí em diante não pergunte de novo.

## 3. Editar com storyboard

1. Pegue o vídeo mais recente de `Vídeos brutos` e crie o projeto já com a identidade:

   ```text
   python <skill>/scripts/preparar.py "Vídeos brutos/video.mp4" "Projetos/nome-do-video" --identidade "Identidade/identidade.json"
   ```

2. Faça os passos 2 a 6 do fluxo do `SKILL.md`. Se houver frase repetida, mostre as duas versões e pergunte qual fica.
3. Escreva `storyboard.json` com a fala inteira. No lugar da tabela do plano, use este arquivo: o conteúdo é o mesmo, com um desenho por quadro.

   ```json
   {"fala": "a frase como foi dita", "desenho": "<rect x='140' y='180' width='800' height='260' rx='40' fill='#ffffff'/>", "onde": "na frente", "acao": "desce, enche a barra e vira do avesso", "som": "papel virando"}
   ```

   O desenho é um rascunho em SVG, de 1080 x 1920, posto sobre o quadro real daquele instante. Formas simples bastam: ele serve para a pessoa entender onde fica e o que é. Não cubra o rosto.
4. Gere e abra a página:

   ```text
   python ferramentas/storyboard.py
   ```

   O script confere se nenhuma palavra ficou de fora.
5. **Pare e espere o ok.** Se ela pedir mudança em um quadro, mexa só nele e gere de novo.
6. Aprovado, siga do passo 8 do fluxo em diante. O que foi aprovado é o que se constrói; se algo não funcionar na prática, avise antes de trocar.

## Entrega

- O vídeo em `Prontos/`, com nome claro.
- Uma capa tirada do próprio vídeo: um quadro nítido, rosto visível e, se houver, o texto do gancho inteiro. Confira se nada importante fica fora do quadrado central, porque o perfil corta a capa.
- As correções dela em `preferencias.md`.
