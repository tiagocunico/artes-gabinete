# Artes do gabinete

[![Três artes simuladas na lateral do gabinete, com os LEDs acesos](img/capa.jpg)](https://tiagocunico.github.io/artes-gabinete/)

Artes para a lateral de acrílico de um PC, acesas por trás pelos LEDs das ventoinhas.

**Ver o site: [tiagocunico.github.io/artes-gabinete](https://tiagocunico.github.io/artes-gabinete/)**

Lá dá para passar de uma arte para outra, apagar e acender os LEDs, ver a arte plana e baixar. As artes têm 331 x 331 mm em 300 dpi, a medida da lateral do Cooler Master MasterBox Q500L, e estão na pasta [`arte`](arte). A do tarô de Cyberpunk 2077 aparece só no site, em tamanho reduzido.

Ainda é simulação: nada foi impresso. O brilho é estimado, e o contorno não foi conferido na peça. Antes de mandar para a gráfica, imprima um teste em papel.

## Faça a sua com o Claude

O repositório já traz as medidas do Q500L, as ferramentas e uma skill que ensina o [Claude Code](https://code.claude.com/docs/en/setup) a criar outras artes. Com o Claude Code, o Git e o Python 3.9 ou mais novo instalados:

```
git clone --depth 1 https://github.com/tiagocunico/artes-gabinete.git
cd artes-gabinete
claude
```

Depois, peça com as suas palavras:

- "Faz uma arte com os bichos do Haeckel para a lateral do meu PC."
- "Usa as fotos da pasta tal e monta um mosaico, com o nome da minha banda embaixo."
- "Mostra esta imagem acesa no meu gabinete, com os LEDs em roxo."
- "Meu gabinete é outro. Vou te mandar a foto e as medidas."

[![Exemplo: pranchas de Ernst Haeckel acesas no gabinete](exemplos/haeckel/no-pc.webp)](exemplos/haeckel)

O exemplo acima foi feito só com essas ferramentas, e a receita está em [`exemplos/haeckel`](exemplos/haeckel). As imagens vêm de acervos livres, como o Wikimedia Commons, e os créditos são anotados sozinhos. O que você criar fica na pasta `minhas-artes`, que o git ignora.

Sem o Claude, dá para usar os scripts de `ferramentas` direto. O passo a passo é o mesmo, em [`SKILL.md`](.claude/skills/arte-gabinete/SKILL.md).

## As artes

<!-- galeria -->
<table>
<tr><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#vitral-onda"><img src="img/vitral-onda-mini.webp" width="200" alt="Grande Onda em vitral"></a><br>Grande Onda em vitral</td><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#japao"><img src="img/japao-mini.webp" width="200" alt="Japão"></a><br>Japão</td><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#cyberpunk"><img src="img/cyberpunk-mini.webp" width="200" alt="Tarô de Night City"></a><br>Tarô de Night City</td><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#archaeopteryx"><img src="img/archaeopteryx-mini.webp" width="200" alt="Archaeopteryx"></a><br>Archaeopteryx</td></tr>
<tr><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#vaporwave"><img src="img/vaporwave-mini.webp" width="200" alt="Vaporwave"></a><br>Vaporwave</td><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#grecia-azul-santorini"><img src="img/grecia-azul-santorini-mini.webp" width="200" alt="Grécia azul: Santorini"></a><br>Grécia azul: Santorini</td><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#ictiossauro"><img src="img/ictiossauro-mini.webp" width="200" alt="Ictiossauro"></a><br>Ictiossauro</td><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#vaporwave-brasil"><img src="img/vaporwave-brasil-mini.webp" width="200" alt="Brasil vaporwave: entardecer"></a><br>Brasil vaporwave: entardecer</td></tr>
<tr><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#grecia-trabalhos"><img src="img/grecia-trabalhos-mini.webp" width="200" alt="Grécia: doze trabalhos"></a><br>Grécia: doze trabalhos</td><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#vitral-fenix"><img src="img/vitral-fenix-mini.webp" width="200" alt="Fênix em vitral"></a><br>Fênix em vitral</td><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#pterodactilo"><img src="img/pterodactilo-mini.webp" width="200" alt="Pterodáctilo"></a><br>Pterodáctilo</td><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#vaporwave-brasil-tropical"><img src="img/vaporwave-brasil-tropical-mini.webp" width="200" alt="Brasil vaporwave: tropical"></a><br>Brasil vaporwave: tropical</td></tr>
<tr><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#grecia-odisseia"><img src="img/grecia-odisseia-mini.webp" width="200" alt="Grécia: Odisseia"></a><br>Grécia: Odisseia</td><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#vitral-rosacea"><img src="img/vitral-rosacea-mini.webp" width="200" alt="Rosácea em vitral"></a><br>Rosácea em vitral</td><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#pterodactilo-relevo"><img src="img/pterodactilo-relevo-mini.webp" width="200" alt="Pterodáctilo em relevo"></a><br>Pterodáctilo em relevo</td><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#vitral-carpa"><img src="img/vitral-carpa-mini.webp" width="200" alt="Carpa neon em vitral"></a><br>Carpa neon em vitral</td></tr>
<tr><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#grecia-azul-trabalhos"><img src="img/grecia-azul-trabalhos-mini.webp" width="200" alt="Grécia azul: doze trabalhos"></a><br>Grécia azul: doze trabalhos</td><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#lirio"><img src="img/lirio-mini.webp" width="200" alt="Lírio-do-mar"></a><br>Lírio-do-mar</td><td align="center" valign="top"><a href="https://tiagocunico.github.io/artes-gabinete/#grecia-azul-odisseia"><img src="img/grecia-azul-odisseia-mini.webp" width="200" alt="Grécia azul: Odisseia"></a><br>Grécia azul: Odisseia</td></tr>
</table>
<!-- fim da galeria -->

## Licenças

O código e as instruções têm licença [MIT](LICENSE). As imagens, não.

Cada arte tem uma origem, e a lista completa, com autores e links, está nos [créditos do site](https://tiagocunico.github.io/artes-gabinete/#creditos).

- **CC BY-SA 4.0:** Archaeopteryx, os dois pterodáctilos, lírio-do-mar e os dois Brasil vaporwave. Pode usar e modificar, com crédito e a mesma licença.
- **Feitas com obras em domínio público ou CC0:** Japão, Grande Onda em vitral, as cinco da Grécia, ictiossauro e vaporwave. As da Grécia têm ícones do [game-icons.net](https://game-icons.net), CC BY 3.0.
- **Tarô de Night City:** this is an unofficial fan work and is not approved/endorsed by CD PROJEKT RED. As cartas são da CD PROJEKT RED, e a arte não pode ser vendida.

## Mexer no site

É HTML, CSS e JavaScript, sem etapa de compilação. A lista de artes fica no `artes.json`, e a página, no `modelo.html`:

```
python gerar.py
```

Isso refaz o `index.html` e a galeria acima. Não edite o `index.html` direto. Para pôr uma arte nova, use `python gerar.py nova <arte.png> <id>`.
