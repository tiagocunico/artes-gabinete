# Artes do gabinete

Artes para a lateral de acrílico de um PC, acesas por trás pelos LEDs das ventoinhas. O repositório tem o site (GitHub Pages) e as ferramentas para criar artes novas.

- Responda no idioma da pessoa.
- Pedido de arte nova, de mudança em uma arte ou de "ver isso no meu PC": siga a skill `arte-gabinete`, em `.claude/skills/arte-gabinete/SKILL.md`.
- Outro gabinete que não seja o Cooler Master MasterBox Q500L: comece por `.claude/skills/arte-gabinete/outro-gabinete.md`.

## Onde fica cada coisa

| Pasta ou arquivo | O que é |
|---|---|
| `ferramentas/` | `busca.py` (imagens livres com crédito), `monta.py` (arte plana), `simula.py` (cena no PC), `perfil.py` (confere as medidas), `teste_papel.py` (folha A4) |
| `gabinetes/<nome>/` | Medidas e foto de cada gabinete |
| `exemplos/haeckel/` | Receita completa que funciona, para copiar |
| `minhas-artes/` | Trabalho da pessoa. O git ignora |
| `artes.json`, `modelo.html`, `estilo.css`, `app.js` | O site. O `index.html` e a galeria do `README.md` são gerados por `python gerar.py`: não edite direto |
| `arte/`, `img/` | Artes em 300 dpi e imagens do site |

## Regras

- Olhe cada imagem gerada antes de dizer que ficou pronta.
- Diga o que é medido e o que é estimado. O brilho da simulação é sempre estimado, e o contorno do Q500L não foi conferido na peça.
- Não sobrescreva uma arte pronta: versão nova, arquivo novo.
- Commit, push e publicação só quando a pessoa pedir. Imagem de outro artista serve para uso pessoal, mas não vai para um repositório ou site público sem licença que permita.
