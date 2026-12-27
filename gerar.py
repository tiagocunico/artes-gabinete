"""Monta o site a partir da lista de artes abaixo.

  python gerar.py                       refaz só o index.html e a galeria do README
  python gerar.py CAMINHO_DO_PROJETO    refaz também as imagens, a partir dos originais (que ficam em outro repositório)
  python gerar.py CAMINHO_DO_PROJETO pc refaz só as cenas no PC, que é bem mais rápido

Precisa de Pillow, numpy e opencv-python só para refazer as imagens. O modelo da página é o modelo.html.
"""
import html, json, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://tiagocunico.github.io/artes-gabinete/'
N = 'Novas artes/'
V, F, O, G, W = N + 'Vitral/', N + 'Fóssil/', N + 'Fóssil/Outros/', N + 'Grécia/', N + 'Vaporwave/'

BYSA = '<a href="https://creativecommons.org/licenses/by-sa/4.0/deed.pt-br">CC BY-SA 4.0</a>'
VASOS = 'Desenhos de vasos gregos do livro de Eduard Gerhard, 1840 a 1858, em domínio público.'
COMMONS = 'https://commons.wikimedia.org/wiki/File:'

# id, nome, descrição, origem (uma linha), arte plana, simulação, tem download
ARTES = [
 ('vitral-onda', 'Grande Onda em vitral', 'A gravura de Hokusai refeita em vidro e chumbo, com céu escuro e um sol vermelho no oco da onda.',
  'Traçada sobre “A Grande Onda de Kanagawa”, de Katsushika Hokusai, em domínio público.', V + 'Arte plana - Grande Onda.png', V + 'No teu PC - Grande Onda.png', 1),
 ('japao', 'Japão', 'Dezenove gravuras do século XIX, com a Grande Onda em destaque. Os ideogramas dizem ukiyo-e, o nome do estilo.',
  'Hokusai, Hiroshige, Kuniyoshi, Kunisada e Yoshitoshi, em domínio público.', N + 'Japão/Arte plana.png', N + 'Japão/No teu PC.png', 1),
 ('cyberpunk', 'Tarô de Night City', 'As 38 cartas do tarô de Cyberpunk 2077 em uma colagem só, com a logo do Afterlife em verde neon.',
  'Trabalho de fã, não oficial, sem aprovação nem apoio da CD PROJEKT RED. As cartas são dela.', 'Simulação Q500L/Colagem escolhida - arte plana.png', 'Simulação Q500L/Colagem escolhida - 1 Dia a dia.png', 0),
 ('archaeopteryx', 'Archaeopteryx', 'O exemplar de Berlim, um dos fósseis mais famosos do mundo, em cor de âmbar.',
  'Foto de Emily Willoughby. Esta versão também é ' + BYSA + '.', F + 'Arte plana.png', F + 'No teu PC.png', 1),
 ('vaporwave', 'Vaporwave', 'Sol listrado, grade neon, janelas de Windows 95 e uma cabeça de Alexandre, o Grande.',
  'Cena desenhada em código. A estátua é uma foto CC0 do Museu de Arte de Cleveland.', W + 'Arte plana.png', W + 'No teu PC.png', 1),
 ('grecia-azul-santorini', 'Grécia azul: Santorini', 'Cenas de vasos antigos em azul e branco. Embaixo, casas brancas, cúpulas, o mar e o nome da Grécia em grego.',
  VASOS, G + 'Arte plana - azul, Santorini.png', G + 'No teu PC - azul, Santorini.png', 1),
 ('ictiossauro', 'Ictiossauro', 'Um réptil marinho com a placa de pedra escurecida: só os ossos acendem.',
  'Foto de Daderot, CC0.', O + 'Arte plana - Ictiossauro.png', O + 'No teu PC - Ictiossauro 2.png', 1),
 ('vaporwave-brasil', 'Brasil vaporwave: entardecer', 'Cristo Redentor na frente do sol listrado, tucano, orelhão, Pão de Açúcar e o calçadão de Copacabana em neon.',
  'Cristo de Nico Kaiser e tucano de Giles Laurent; o resto é desenhado em código. Esta versão é ' + BYSA + '.', W + 'Arte plana - Brasil, entardecer.png', W + 'No teu PC - Brasil, entardecer.png', 1),
 ('grecia-trabalhos', 'Grécia: doze trabalhos', 'Cenas de vasos antigos na cor da argila, com os doze trabalhos de Hércules embaixo. O letreiro diz Héracles, em grego.',
  VASOS, G + 'Arte plana - doze trabalhos.png', G + 'No teu PC - doze trabalhos.png', 1),
 ('vitral-fenix', 'Fênix em vitral', 'Asas abertas na frente do sol, cauda com olhos de pavão e labaredas embaixo.',
  'Desenhada em código, sem imagem de fora.', V + 'Arte plana - fênix.png', V + 'No teu PC - fênix.png', 1),
 ('pterodactilo', 'Pterodáctilo', 'O esqueleto na placa de pedra, com o bico comprido no alto.',
  'Foto de Tylwyth Eldar. Esta versão também é ' + BYSA + '.', O + 'Arte plana - Pterodáctilo.png', O + 'No teu PC - Pterodáctilo 2.png', 1),
 ('vaporwave-brasil-tropical', 'Brasil vaporwave: tropical', 'A mesma cena em verde, amarelo e azul.',
  'Cristo de Nico Kaiser e tucano de Giles Laurent; o resto é desenhado em código. Esta versão é ' + BYSA + '.', W + 'Arte plana - Brasil, tropical.png', W + 'No teu PC - Brasil, tropical.png', 1),
 ('grecia-odisseia', 'Grécia: Odisseia', 'As cenas dos vasos com o nome Odisseia em grego, um navio e um friso de ondas.',
  VASOS, G + 'Arte plana - Odisseia.png', G + 'No teu PC - Odisseia.png', 1),
 ('vitral-rosacea', 'Rosácea em vitral', 'Uma janela redonda de catedral, com pétalas e flores, sobre losangos cor de vinho.',
  'Desenhada em código, sem imagem de fora.', V + 'Arte plana - rosácea.png', V + 'No teu PC - rosácea.png', 1),
 ('pterodactilo-relevo', 'Pterodáctilo em relevo', 'Outro exemplar, com os ossos saltando da pedra.',
  'Foto de Zissoudisctrucker. Esta versão também é ' + BYSA + '.', O + 'Arte plana - Pterodáctilo em relevo.png', O + 'No teu PC - Pterodáctilo em relevo 2.png', 1),
 ('vitral-carpa', 'Carpa neon em vitral', 'Uma carpa mecânica gigante entre as torres de uma cidade, com lua amarela e reflexos na água.',
  'Desenhada em código, sem imagem de fora.', V + 'Arte plana - carpa neon.png', V + 'No teu PC - carpa neon.png', 1),
 ('grecia-azul-trabalhos', 'Grécia azul: doze trabalhos', 'A versão azul e branca, com os trabalhos de Hércules embaixo.',
  VASOS, G + 'Arte plana - azul, doze trabalhos.png', G + 'No teu PC - azul, doze trabalhos.png', 1),
 ('lirio', 'Lírio-do-mar', 'Parece planta, mas é um animal, parente da estrela-do-mar.',
  'Foto de Wuselig. Esta versão também é ' + BYSA + '.', O + 'Arte plana - Lírio-do-mar.png', O + 'No teu PC - Lírio-do-mar.png', 1),
 ('grecia-azul-odisseia', 'Grécia azul: Odisseia', 'A versão azul e branca, com o navio e as ondas.',
  VASOS, G + 'Arte plana - azul, Odisseia.png', G + 'No teu PC - azul, Odisseia.png', 1),
]


def imagens(base, so_pc=False):
    import cv2
    import numpy as np
    from concurrent.futures import ThreadPoolExecutor
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    for p in ('img', 'arte'):
        os.makedirs(os.path.join(AQUI, p), exist_ok=True)
    # recorte do gabinete: some aos poucos em volta dele, para a foto se misturar ao fundo da página
    m = np.zeros((1600, 2000), np.uint8)
    cv2.fillPoly(m, [np.int32([(200, 22), (1385, 12), (1700, 95), (1612, 1292), (1258, 1562), (212, 1236)])], 255)
    d = cv2.distanceTransform(255 - m, cv2.DIST_L2, 5)
    t = np.clip(1 - d / 34, 0, 1)
    t = cv2.GaussianBlur(t * t * (3 - 2 * t), (0, 0), 5)
    y, x = np.mgrid[0:1600, 0:2000]
    for borda in (x - 105, 1815 - x, y, 1599 - y):                    # zera antes de cada borda do corte
        t = t * np.clip(borda / 40, 0, 1)
    alfa = Image.fromarray((t * 255).astype(np.uint8))
    corte = (105, 0, 1815, 1600)

    def cena(p, nome):
        im = Image.open(p).convert('RGB')
        im.putalpha(alfa)
        im = im.crop(corte).resize((1496, 1400), Image.LANCZOS)
        im.save(os.path.join(AQUI, 'img', nome + '.webp'), quality=82, method=6)

    def faz(a):
        i, _, _, _, arte, pc, baixa = a
        cena(os.path.join(base, pc), i + '-pc')
        if so_pc:
            return i, None
        im = Image.open(os.path.join(base, arte)).convert('RGB')
        if baixa:
            im.save(os.path.join(AQUI, 'arte', i + '.jpg'), quality=90, dpi=(300, 300), optimize=True)
        im.resize((1400, 1400), Image.LANCZOS).save(os.path.join(AQUI, 'img', i + '-arte.webp'), quality=82, method=6)
        im.resize((480, 480), Image.LANCZOS).save(os.path.join(AQUI, 'img', i + '-mini.webp'), quality=80, method=6)
        # cor da luz: média das partes claras e saturadas, levada a um brilho em que texto escuro se lê por cima
        q = np.asarray(im.resize((160, 160), Image.BOX), np.float32) / 255
        mx, mn = q.max(-1), q.min(-1)
        c = (q * (mx * (mx - mn) + .02)[..., None]).sum((0, 1))
        c = c / c.max()
        lum = lambda c: float(((c ** 2.2) * (.2126, .7152, .0722)).sum())
        while lum(c) < .42:
            c = c + (1 - c) * .04
        return i, '#%02x%02x%02x' % tuple(int(round(v * 255)) for v in c)

    with ThreadPoolExecutor(4) as ex:
        cores = dict(ex.map(faz, ARTES))
    cena(os.path.join(base, 'scripts/dados/pc/site_apagado.png'), 'apagado')   # meupc.py, cena "apagado"
    if not so_pc:
        json.dump(cores, open(os.path.join(AQUI, 'cores.json'), 'w'), indent=1)

    # imagem que aparece quando alguém manda o link
    capa = Image.new('RGB', (1200, 630), '#121116')
    for k, i in enumerate(('japao', 'vitral-onda', 'vaporwave-brasil')):
        im = Image.open(os.path.join(AQUI, 'img', i + '-pc.webp')).resize((598, 560), Image.LANCZOS)
        capa.paste(im, (-60 + k * 372, 35), im)
    capa.save(os.path.join(AQUI, 'img', 'capa.jpg'), quality=88)


def monta():
    e = html.escape
    cores = json.load(open(os.path.join(AQUI, 'cores.json')))
    dados, tiles = [], []
    for i, nome, desc, origem, _, _, baixa in ARTES:
        mb = os.path.getsize(os.path.join(AQUI, 'arte', i + '.jpg')) / 1e6 if baixa else 0
        dados.append(dict(id=i, nome=nome, desc=desc, origem=origem, luz=cores[i], mb=round(mb)))
        tiles.append(f'<li><a href="#{i}" style="--luz:{cores[i]}"><img src="img/{i}-mini.webp" width="480" height="480" alt="" loading="lazy"><span>{e(nome)}</span></a></li>')
    s = open(os.path.join(AQUI, 'modelo.html'), encoding='utf8').read()
    p = dados[0]
    for k, v in {'SITE': SITE, 'TILES': '\n'.join(tiles), 'TOTAL': str(len(ARTES)), 'ID': p['id'], 'NOME': e(p['nome']), 'DESC': e(p['desc']),
                 'ORIGEM': p['origem'], 'LUZ': p['luz'], 'MB': str(p['mb']), 'BYSA': BYSA, 'COMMONS': COMMONS,
                 'DADOS': json.dumps(dados, ensure_ascii=False).replace('</', '<\\/')}.items():
        s = s.replace('@@' + k + '@@', v)
    assert '@@' not in s
    open(os.path.join(AQUI, 'index.html'), 'w', encoding='utf8', newline='\n').write(s)

    r = os.path.join(AQUI, 'README.md')
    s = open(r, encoding='utf8').read()
    a, b = '<!-- galeria -->', '<!-- fim da galeria -->'
    cel = [f'<a href="{SITE}#{i}"><img src="img/{i}-mini.webp" width="200" alt="{e(n)}"></a><br>{e(n)}' for i, n, *_ in ARTES]
    linhas = ['<tr>' + ''.join(f'<td align="center" valign="top">{c}</td>' for c in cel[k:k + 4]) + '</tr>' for k in range(0, len(cel), 4)]
    s = s[:s.index(a) + len(a)] + '\n<table>\n' + '\n'.join(linhas) + '\n</table>\n' + s[s.index(b):]
    open(r, 'w', encoding='utf8', newline='\n').write(s)


if len(sys.argv) > 1:
    imagens(sys.argv[1], sys.argv[2:] == ['pc'])
monta()
