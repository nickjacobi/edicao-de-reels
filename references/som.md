# Som

## Efeitos sonoros

Pergunte sempre: **se esse movimento acontecesse na minha frente, que barulho faria?** Escolha esse som. Se a resposta for "nenhum", não ponha nada.

| Movimento | Som que combina | Som que não combina |
|---|---|---|
| Folha entra, página vira | papel | pop, whoosh de cinema |
| Texto sendo grifado | marca-texto no papel | pop |
| Texto sendo digitado | teclado baixinho, contínuo | um clique por letra |
| Objeto grande cruza a tela | ar passando, curto | impacto |
| Peça encaixa, plugue conecta | clique de encaixe | sino |
| Botão tocado | clique de toque | pop |
| Mensagem chega | aviso curto de mensagem | brilho |
| Texto que só aparece, legenda, número contando | nada | qualquer um |

Os arquivos vão em `sons/efeitos/` e a lista em `src/sons.ts`.

- **Poucos.** Um a cada dois ou três segundos já é bastante. Excesso cansa e abafa a fala.
- **Baixos.** Entre -25 dB (um encaixe que precisa ser notado) e -32 dB (quase só sentido).
- **No auge.** O ponto mais forte do som cai no ponto mais rápido do movimento. `mixar.py` faz isso com `pelo: 'auge'`. Para clique e caneta, use `pelo: 'inicio'`.
- **Sem clichê:** soco em texto, riser antes de tudo, tique-taque e pop seco repetido costumam irritar. Impacto só quando algo realmente bate ou resiste.
- **Sem repetir** o mesmo arquivo em sequência. Se quatro barras esticam seguidas, alterne dois sons parecidos.

Exemplo em `src/sons.ts`:

```ts
{t: fala('encaixa') + 0.12, arquivo: 'encaixe.wav', db: -25, dura: 0.3, oque: 'o plugue entra na tomada'},
{t: fala('sublinha'), arquivo: 'marcador.wav', db: -28, pelo: 'inicio', dura: 0.4, oque: 'a caneta risca'},
```

O campo `oque` é obrigatório por um motivo: se não der para escrever que movimento causa o som, ele não deveria estar ali.

## Música

- Fica 25 dB abaixo da voz: dá clima sem disputar atenção. Mude com `--musica-abaixo`.
- Prefira trilha sem voz, com pulso leve e sem grandes viradas.
- Entra em meio segundo e some junto com a última palavra.
- Coloque o arquivo em `sons/`, com o nome `musica` (mp3, wav ou m4a). Sem arquivo, o vídeo sai só com voz e efeitos.

## De onde tirar os sons

A skill não traz nenhum arquivo de som. Pergunte se a pessoa já tem uma pasta. Se não tiver, indique bibliotecas com licença para uso comercial (por exemplo Pixabay e Mixkit) e lembre que a licença de cada arquivo precisa permitir o uso em conta comercial. Se ela for usar uma música do próprio Instagram, entregue o vídeo sem trilha.

## Conferir

O volume final fica perto de -14 LUFS, com pico abaixo de -1 dBFS. `mixar.py` já entrega assim. Ao entregar, mande a lista de efeitos com tempo e motivo (`npx tsx ferramentas/dados.ts` imprime).
