# Movimento

Conteúdo: curvas e tempos · borrão · a vida de um elemento · câmera · profundidade · transições · tela cheia · composição · legendas · texto de impacto · receitas

## Curvas e tempos

Tudo na tela é função só do tempo `t`. Não use animação CSS, `setTimeout` nem número aleatório: o render desenha os quadros fora de ordem, e qualquer uma dessas coisas pisca.

| Movimento | Curva | Duração |
|---|---|---|
| Entrar | `eo`: rápida no começo, pouso longo | 0,35 a 0,5 s |
| Ir de um estado a outro, câmera | `eio`: acelera e freia | 0,3 a 0,6 s |
| Sair | `ei`: vai embora acelerando | 0,25 a 0,3 s |
| Aproximação lenta | `suave` | 0,8 s ou mais |
| Palavra da legenda | `eo` | 0,2 s |

- Sair é mais curto que entrar. Quem sai já não interessa.
- Movimento linear só em coisa contínua: linha do tempo, fita correndo, relógio.
- Nada de mola quicando. Um único balanço que se apaga (`exp(-k t) * sin`) serve para peso: a folha que cede quando algo encaixa.
- Comece esse balanço do zero, sem tranco no primeiro quadro, senão parece defeito no vídeo.

## Borrão de movimento

`MB` e `Cena` desenham vários instantes dentro do mesmo quadro e tiram a média, como uma câmera real. É o que separa "fluido" de "PowerPoint".

- `n = 6` para quase tudo, `n = 9` para coisa grande e rápida. Acima de uns 12, o branco escurece.
- **Fundo liso e coisa parada ficam fora do `MB`.** Dentro dele, um fundo opaco vira levemente transparente e a pessoa aparece como um fantasma atrás.
- **Foto ou filmagem que ocupa a tela usa `MBOpaco`.** O `MB` soma fatias finas e mancha imagem cheia, principalmente nos tons escuros.
- Não ponha um borrão dentro do outro: multiplica o tempo de render e suja a imagem.
- Painel de vidro precisa estar dentro de `Cena`, que desenha o desfoque do fundo à parte. `Frente` e `Atras` já estão.

## A vida de um elemento

Todo elemento tem três momentos:

1. **Chega** na palavra que o justifica, no máximo 0,1 s antes dela.
2. **Vive**: flutua com `boia`, avança, conta, muda de estado. Quanto mais tempo fica, mais fases precisa ter. Três segundos na tela pedem pelo menos duas mudanças.
3. **Sai ou vira outra coisa** quando a frase acaba. Não acumule restos.

No máximo três elementos novos ao mesmo tempo, com 0,05 a 0,1 s entre um e outro.

## Câmera

- O enquadramento base é o do vídeo original, sem zoom.
- Aproximações em `ZOOMS` são pontuais, de 1,04 a 1,10, e voltam para 1. Use para dar peso a uma frase.
- Aproximação lenta dá tensão; rápida dá ênfase. Não faça as duas seguidas.
- A câmera leva junto o que está em `Atras` e `Frente`, então nada desliza em relação à pessoa.

## Profundidade

Algo que passa por trás da cabeça dá a sensação de que a animação está no mesmo lugar que a pessoa. Use para:

- texto de impacto;
- linhas, setas e trajetos em curva;
- cenário (rede, corredor de imagens).

Não esconda ilustração ou personagem atrás da cabeça: o que precisa ser visto fica inteiro à vista. Cada segundo com recorte custa tempo de processamento, então use nos trechos que valem.

## Transições

Fuja do corte seco e do esmaecer simples. Em ordem de preferência:

1. **O objeto vira a próxima cena**: a folha pequena ao lado da pessoa cresce até tomar a tela e depois encolhe de volta.
2. **A câmera atravessa algo**: uma lente, uma moldura, a tela de um celular.
3. **A própria imagem fecha e abre**: uma cortina, uma página, um recorte que cresce a partir do rosto.
4. **Empurrão**: a cena nova desloca a filmagem inteira, com borrão. Use `FILME`, em `roteiro.ts`, e desenhe em `cenas/Fundo.tsx` o que aparece atrás.

Entre a saída de uma e a entrada da outra, algo precisa estar em movimento.

## Tela cheia

- Fundo com a cor da identidade, fora do `MB`, e a cena por cima, dentro.
- Coloque em `COBERTO` só o miolo, quando a filmagem está 100% tapada.
- Ajuste a legenda em `AJUSTES_LEGENDA`: cor escura sem sombra em fundo claro, e altura fora da cena.
- A cena enche a tela com margem: pelo menos 40 pixels de cada lado, contando a aproximação da câmera no fim.
- Mesmo com a cena pronta, uma aproximação de 3 a 5% mantém o quadro vivo. `conferir.py` acusa quadros repetidos quando falta isso.

## Composição

- **Nada sobre o rosto** e nada colado na lateral da cabeça. Deixe uns 40 pixels de ar.
- **Interface do Instagram:** evite texto nos 220 pixels de cima, nos 400 de baixo e nos 120 da direita, na metade inferior.
- **Cartão do tamanho do conteúdo.** Com uma linha, ele é pequeno; se chega a segunda, ele cresce. Texto com folga dos lados, nunca espremido.
- **Ilustração solta na cena,** sem caixa em volta. Cartão é para texto e medidor.
- **Mockup de celular ou tela:** grande, flutuando em perspectiva. Se alguém olha para a tela, a tela fica virada para quem olha.
- **Rótulo de gráfico pequeno.** O desenho é o assunto, não a etiqueta.
- **Exemplo de texto sendo lido** (roteiro, mensagem): letras de tamanho normal, digitadas no ritmo da fala, não letras gigantes.

## Legendas

`Legendas.tsx` monta os blocos sozinho: até três palavras, sem deixar "de" ou "que" pendurado no fim. Cada palavra aparece quando é falada.

- `FORTES` aumenta poucas palavras, as que carregam a frase.
- `JUNTAS` conserta uma quebra ruim: `['jeito certo', 'vai ser']` mantém cada frase no mesmo bloco.
- Uma altura só no vídeo todo, abaixo do ponto mais baixo do queixo em `rosto.json`. Exceções em `AJUSTES_LEGENDA`.
- `SEM_LEGENDA` esconde a legenda quando o texto falado já está sendo escrito na tela.
- Sombra definida, sem caixa atrás. Se o fundo atrapalhar, mude a altura antes de pensar em caixa.

## Texto de impacto

`Impacto` monta um bloco justificado: cada linha ganha o tamanho que alinha as duas laterais, então a palavra curta fica enorme e a longa fica menor. Duas linhas funcionam melhor que três.

- Sem `y`, o bloco se encaixa sozinho entre o topo da tela e a cabeça. Por durar pouco, é o único texto que pode subir até 110 pixels do topo.
- A cabeça cobre só um pedaço da última linha. Leia a palavra na foto: um L sem o pé vira I. Se atrapalhar, diminua `cobre` ou troque a ordem das linhas.
- Se a cabeça estiver muito perto do topo, o bloco sai pequeno demais. Nesse caso, use uma linha só.
- Uma linha com a cor do texto e a palavra que importa com a cor de destaque.
- As palavras precisam fazer sentido sozinhas: "VÍDEOS CHATOS" diz algo, "CHATOS" não.

```tsx
// src/roteiro.ts
export const ATRAS: [number, number][] = [[fala('palavra um') - 0.05, fim('palavra dois') + 0.5]];

// src/cenas/Atras.tsx
<Impacto t={t} sai={fim('palavra dois') + 0.45}
  linhas={[{texto: 'PALAVRA UM', entra: fala('palavra um')}, {texto: 'PALAVRA DOIS', entra: fala('palavra dois'), cor: ID.cores.destaque}]} />
```

## Receitas

Elemento que entra, flutua e sai:

```tsx
<Entra p={vis(t, fala('ideia') - 0.05, fim('frase') + 0.2)} x={-60} y={0} style={{position: 'absolute', left: 90, top: 320}}>
  <div style={{transform: boia(t, 1)}}>...</div>
</Entra>
```

Linha que se desenha e objeto que corre por ela (calcule a posição do objeto com a mesma curva usada no traço):

```tsx
const p = prog(t, fala('envia'), fala('amigo') + 0.1, eio);
const x = mix(p, 180, 860), y = 420 - Math.sin(Math.PI * p) * 190;
```

Cena que nasce pequena ao lado da pessoa e toma a tela:

```tsx
const g = prog(t, A, A + 0.45, eio);                   // 0 = ao lado, 1 = tela cheia
const escala = mix(g, 0.28, 1), x = mix(g, 300, 0), y = mix(g, -420, 0), giro = mix(g, -14, 0);
// transform: translate(x, y) scale(escala) rotateY(giro)
```

A filmagem inteira empurrada para cima, voltando em seguida:

```tsx
// src/roteiro.ts
export const FILME = [{de: A, ate: B, estilo: (t: number) => ({transform: `translateY(${chaves(t, [[A, 0], [A + 0.35, -900], [B - 0.4, -900], [B, 0]])}px)`})}];
```

A filmagem dentro de um objeto (tela de celular, lente, moldura):

```tsx
import {Filmagem} from '../Mundo';
<div style={{width: 420, height: 746, borderRadius: 48, overflow: 'hidden'}}><Filmagem /></div>
```

Balanço que se apaga, começando do zero:

```tsx
const q = t - encaixou, tranco = q > 0 ? 7 * clamp(q / 0.09) * Math.sin(q * 15) * Math.exp(-q * 8) : 0;
```

Espera viva (três itens aguardando a vez):

```tsx
transform: `scale(${1 + 0.08 * Math.sin(t * 7.5 - i * 1.1)})`
```
