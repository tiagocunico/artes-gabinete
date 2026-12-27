# Cadastrar outro gabinete

O perfil é uma pasta em `gabinetes/<nome>/`, com a foto e o `perfil.json`. Copie o do `q500l` e troque os valores. Tudo em mm, com a origem no canto de cima, à esquerda, olhando a lateral por fora: x para a direita, y para baixo.

## O que pedir à pessoa

1. **Uma foto da lateral,** com o PC desligado, a lateral inteira no quadro e os quatro cantos dela visíveis. De frente ou um pouco de lado, sem a grande angular.
2. **Medidas com trena ou régua:**
   - largura e altura da chapa de acrílico ou vidro;
   - quanto a moldura de metal esconde em cada lado, por dentro;
   - posição e tamanho do que tampa a arte: painel de botões, fonte, coluna.
3. **Onde ficam os LEDs:** embaixo, em cima, atrás ou na frente, e se são ventoinhas ou fita.

Se faltar alguma medida, use a melhor estimativa, anote em `conferido` e diga qual é. Se a pessoa for publicar o repositório, avise que a foto vai junto: etiqueta com número de série, tela e objetos da mesa devem ser cobertos antes.

## Campos do perfil

| Campo | O que é |
|---|---|
| `folha` | Largura e altura da chapa. A arte tem essa proporção |
| `visivel` | `[x0, y0, x1, y1]` da parte que aparece, sem a moldura |
| `tampado` | Lista de polígonos que cobrem a arte. `[]` se não houver |
| `areas` | Retângulos do mosaico, desviando do que está tampado |
| `faixa` | Retângulo do letreiro, embaixo |
| `furos` | Centro dos parafusos que aparecem por fora. `[]` se não houver |
| `foto` | Nome do arquivo da foto, na mesma pasta |
| `cantos_mm`, `cantos_px` | Quatro pontos da chapa, em mm, e onde eles estão na foto, em pixels. Na mesma ordem: cima esquerda, cima direita, baixo direita, baixo esquerda |
| `transmissao` | Quanto de luz a chapa deixa passar. 0,33 é um chute para fumê. Vidro claro fica perto de 0,8 |
| `noite` | Claridade do quarto na simulação |
| `luzes` | Cada fonte: `lado` (`baixo`, `cima`, `esquerda`, `direita`), `forca`, `alcance` (fração da folha), `grupo` (nome que o `--cor` usa) e `difusa`. `centro` e `largura` concentram a luz num ponto do lado, e `trecho` limita onde ela começa e termina |
| `sombras` | Peças que cortam a luz, como a placa de vídeo: `poligono`, `forca` de 0 a 1, `borda` em mm e `luz` (o nome da fonte cortada, ou nada para todas) |

Para achar os `cantos_px`, abra a foto e estime. A imagem que você vê pode estar reduzida: converta para o tamanho real do arquivo.

## Conferir

```
python ferramentas/perfil.py <nome>
```

Abra o `gabinetes/<nome>/conferir.png`. A linha branca tem de cair na borda da chapa, a verde na borda da moldura e a vermelha em volta do que tampa. Se não bater, corrija os cantos primeiro, porque eles movem todo o resto. Mostre essa imagem à pessoa antes de fazer a arte.

Depois rode o `simula.py` com `--gabinete <nome>` em qualquer imagem na proporção certa, e use `"gabinete": "<nome>"` no `arte.json`.
