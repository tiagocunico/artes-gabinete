---
name: arte-gabinete
description: Cria uma arte para a lateral de acrílico ou vidro de um PC, iluminada por trás pelos LEDs, e mostra como fica no gabinete. Use quando a pessoa pedir uma arte, colagem, mosaico ou imagem para o PC ou gabinete, quiser mudar uma que já fez, ver uma imagem dela na lateral, testar em papel ou cadastrar outro modelo de gabinete.
---

# Arte para a lateral do gabinete

Entregue a arte plana em 300 dpi **e** a simulação no PC. Rode tudo da raiz do repositório.

## 1. Preparar (uma vez)

Precisa de Python 3.9 ou mais novo.

```
python -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install --only-binary :all: -r ferramentas/requirements.txt
```

No Windows é `.venv\Scripts\python`. Sem atualizar o pip, a instalação do `resvg-py` pode tentar compilar e falhar. Nos comandos abaixo, `python` é o do `.venv`. Se os acentos saírem errados no terminal do Windows, defina `PYTHONIOENCODING=utf-8`.

## 2. Perguntar só o que muda o trabalho

- **Qual é o gabinete?** As medidas prontas são do Cooler Master MasterBox Q500L. Para outro, siga o `outro-gabinete.md` antes de desenhar.
- **Qual é o tema?** Se for um tema com muitas obras ou franquias, pergunte quais a pessoa conhece e gosta. Ela tem de reconhecer as figuras.

O resto, decida e diga o que escolheu.

## 3. Escolher o tipo

| Tipo | Quando | Como |
|---|---|---|
| Mosaico com faixa embaixo | Tema com muitas imagens | `blocos` e um SVG em `frente` |
| Imagem única | Um objeto ou cena marcante | `inteira`, com SVG se quiser letreiro |
| Desenho em código | Um clima ou estilo (vitral, neon, geométrico) | Só `frente`, com o SVG da folha toda |

Prefira um artista ou um estilo só por mosaico: misturar estilos costuma ficar fraco. Figura desenhada em código sai melhor traçada sobre uma obra ou foto real do que inventada.

## 4. Achar as imagens

```
python ferramentas/busca.py procura minhas-artes/<nome>/busca.jpg "commons:haeckel kunstformen|30" "met:samurai armor" "cma:marble head"
python ferramentas/busca.py baixa minhas-artes/<nome>/busca.json minhas-artes/<nome> "3=Agua-viva" "8=Coral"
```

- Abra a prancha e escolha pelo desenho: figura grande, cena marcante, cor forte. Fundo escuro acende melhor que fundo branco.
- `commons` é a busca do Wikimedia Commons, e `categoria:Nome exato` traz uma categoria inteira. `met` e `cma` são museus, só com obras livres.
- Os créditos vão sozinhos para o `creditos.json`. "Ver a página" na licença quer dizer que é preciso abrir o link e conferir.
- Imagens que a pessoa já tem entram direto em `minhas-artes/<nome>/originais`. Se forem de outro artista, diga que servem para uso pessoal, não para publicar.
- Resolução: largura em px ÷ largura em mm x 25,4. O `monta.py` avisa quando alguma fica fraca (menos de 200 ppp).

## 5. Escrever a receita

Copie o `exemplos/haeckel` como modelo. A receita é `minhas-artes/<nome>/arte.json`, e as opções estão no começo do `ferramentas/monta.py`.

- Um bloco para cada área do perfil. No Q500L são dois: o alto (5 a 7 imagens) e o meio, à esquerda dos botões (7 a 14). Um terceiro bloco ocupa o lugar da faixa.
- `recorte` tira margem, título e legenda. `foco` protege o rosto ou a figura quando é preciso cortar.
- `peso` maior deixa a imagem maior. Mudar um peso ou recorte embaralha o bloco inteiro: olhe de novo.

**A faixa de baixo** é o que mais chama atenção. Ofereça duas ou três ideias diferentes: letreiro com desenho dentro, linha do tempo, cena larga. É um SVG com `viewBox` em mm (no Q500L, `0 0 331 331`), pintado por cima do mosaico.

- Letra clara sobre fundo quase preto é o que mais acende. Preto segura a luz.
- Texto com menos de 2 mm de altura não se lê.
- A fonte sai do computador da pessoa. Indique alternativas em `font-family` e confira os acentos na prévia.
- Datas, nomes e palavras em outra língua: confira numa fonte antes de escrever na arte.

## 6. Prévia e conferência

```
python ferramentas/monta.py minhas-artes/<nome> --previa
```

Abra a `previa-guia.png`: em vermelho está o que a moldura e os botões escondem, e a cruz amarela é o centro do que aparece. Procure:

- figura principal cortada, fora do centro ou atrás do vermelho, inclusive ponta de asa, cauda e título;
- letreiro encostando em outro desenho ou na borda;
- figura sem querer nos desenhos feitos em código;
- imagem apagada ou estourada perto das vizinhas (ajuste `gama`: menor clareia).

Corrija na prévia, que leva poucos segundos, e só depois gere a final.

## 7. Final e simulação

```
python ferramentas/monta.py minhas-artes/<nome>
python ferramentas/simula.py "minhas-artes/<nome>/Arte plana.png"
```

`--cor ventoinhas=#ff8020 barra=#ff30a0` muda a cor dos LEDs, e `--apagado` mostra o PC desligado. LED branco mostra todas as cores. Luz de uma cor só apaga as outras.

Qualquer imagem com a proporção da folha pode ir direto ao `simula.py`.

Mostre a simulação primeiro e diga que o brilho é estimado.

## 8. Antes de imprimir

1. `python ferramentas/teste_papel.py "minhas-artes/<nome>/Arte plana.png"` faz uma folha A4 em tamanho real. Impressa em 100% e presa por dentro do acrílico, com os LEDs ligados no escuro, ela mostra se a luz dá conta.
2. Meça a peça de verdade. O contorno do Q500L veio de fotos, com 1 a 2 mm de erro. Teste o recorte em cartolina.
3. Na gráfica, o material é translúcido para painel de luz (backlight), em filme sem cola ou em vinil sobre PETG de 0,5 mm. Transparente mostra as peças, e branco opaco bloqueia a luz. Peça uma amostra pequena antes.
4. Não tampe a entrada de ar. E ventoinha ARGB de 5 V nunca vai no conector RGB de 12 V da placa-mãe: queima os LEDs.

Nada deste projeto foi impresso ainda, então diga que essa parte é orientação, não experiência.

## 9. Publicar (só se a pessoa pedir)

Num fork, com o GitHub Pages ligado no branch `main`:

1. Confira se todas as imagens da arte têm licença que permite. Com CC BY-SA, a arte sai com a mesma licença.
2. Troque `site` e `repo` no `artes.json`.
3. `python gerar.py nova "minhas-artes/<nome>/Arte plana.png" <id>`, complete `nome`, `desc` e `origem` no `artes.json` e ponha os créditos no `modelo.html` e a licença no `README.md`.
4. `python gerar.py`, abra o `index.html` no navegador e olhe em tamanho de computador e de celular.
