"""Monta o site a partir do artes.json (lista e textos) e do modelo.html (página).

  python gerar.py                        refaz o index.html e a galeria do README
  python gerar.py nova <arte.png> <id>   gera as imagens de uma arte nova e a põe no artes.json, para completar os textos
  python gerar.py apagado                refaz a cena com os LEDs apagados, se o gabinete do artes.json mudar
  python gerar.py capa <id> <id> <id>    refaz a imagem que aparece quando alguém manda o link

O primeiro só precisa do Python. Os outros usam os pacotes de ferramentas/requirements.txt.
Não edite o index.html direto: ele é refeito.
"""
import html, json, os, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, 'ferramentas'))
CC = 'https://creativecommons.org/licenses/'
TAM = (1496, 1400)                                   # cena no PC


def lugar(*p):
    return os.path.join(AQUI, *p)


def le():
    return json.load(open(lugar('artes.json'), encoding='utf8'))


def grava(D):
    with open(lugar('artes.json'), 'w', encoding='utf8', newline='\n') as f:
        f.write(json.dumps(D, ensure_ascii=False, indent=1) + '\n')


def cena(D, arte, nome, apagado=False):
    import perfil, simula
    from PIL import Image
    im = simula.cena(arte, perfil.carrega(D['gabinete']), apagado=apagado)
    im.thumbnail(TAM, Image.LANCZOS)
    f = Image.new('RGBA', TAM, (0, 0, 0, 0))
    f.paste(im, ((TAM[0] - im.width) // 2, (TAM[1] - im.height) // 2))
    f.save(lugar('img', nome + '.webp'), quality=82, method=6)


def cor_da_luz(im):
    """Média das partes claras e saturadas, levada a um brilho em que texto escuro se lê por cima."""
    import numpy as np
    from PIL import Image
    q = np.asarray(im.resize((160, 160), Image.BOX), np.float32) / 255
    mx, mn = q.max(-1), q.min(-1)
    c = (q * (mx * (mx - mn) + .02)[..., None]).sum((0, 1))
    c = c / c.max()
    while float(((c ** 2.2) * (.2126, .7152, .0722)).sum()) < .42:
        c = c + (1 - c) * .04
    return '#%02x%02x%02x' % tuple(int(round(v * 255)) for v in c)


def nova(arq, i):
    from PIL import Image, ImageOps
    Image.MAX_IMAGE_PIXELS = None
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', i):
        raise SystemExit('O id vai no endereço: use só letras minúsculas sem acento, números e hífen.')
    D = le()
    if any(a['id'] == i for a in D['artes']):
        raise SystemExit('Já existe uma arte com o id "%s". Escolha outro.' % i)
    im = Image.open(arq).convert('RGB')
    cena(D, im, i + '-pc')
    im.save(lugar('arte', i + '.jpg'), quality=90, dpi=(300, 300), optimize=True)
    p = im.copy()
    p.thumbnail((1400, 1400), Image.LANCZOS)
    p.save(lugar('img', i + '-arte.webp'), quality=82, method=6)
    ImageOps.fit(im, (480, 480), Image.LANCZOS).save(lugar('img', i + '-mini.webp'), quality=80, method=6)
    D['artes'].append(dict(id=i, nome=i, desc='', origem='', luz=cor_da_luz(im), baixa=True))
    grava(D)
    print('Imagens prontas. Falta completar nome, desc e origem da arte no artes.json, pôr o crédito no modelo.html e rodar: python gerar.py')


def capa(ids):
    from PIL import Image
    c = Image.new('RGB', (1200, 630), '#121116')
    for k, i in enumerate(ids):
        im = Image.open(lugar('img', i + '-pc.webp')).resize((598, 560), Image.LANCZOS)
        c.paste(im, (-60 + k * 372, 35), im)
    c.save(lugar('img', 'capa.jpg'), quality=88)


def monta():
    D, e = le(), html.escape
    dados, tiles = [], []
    for a in D['artes']:
        if not (a['nome'] and a['desc'] and a['origem']):
            raise SystemExit('Falta nome, desc ou origem na arte "%s", no artes.json.' % a['id'])
        mb = os.path.getsize(lugar('arte', a['id'] + '.jpg')) / 1e6 if a['baixa'] else 0
        dados.append(dict(id=a['id'], nome=a['nome'], desc=a['desc'], origem=a['origem'], luz=a['luz'], mb=max(1, round(mb)) if a['baixa'] else 0))
        tiles.append(f'<li><a href="#{a["id"]}" style="--luz:{a["luz"]}"><img src="img/{a["id"]}-mini.webp" width="480" height="480" alt="" loading="lazy"><span>{e(a["nome"])}</span></a></li>')
    s = open(lugar('modelo.html'), encoding='utf8').read()
    p = dados[0]
    for k, v in {'SITE': D['site'], 'REPO': D['repo'], 'PASTA': D['repo'].rstrip('/').split('/')[-1], 'TILES': '\n'.join(tiles), 'TOTAL': str(len(dados)),
                 'ID': p['id'], 'NOME': e(p['nome']), 'DESC': e(p['desc']), 'ORIGEM': p['origem'], 'LUZ': p['luz'], 'MB': str(p['mb']),
                 'BYSA': '<a href="%sby-sa/4.0/deed.pt-br">CC BY-SA 4.0</a>' % CC, 'COMMONS': 'https://commons.wikimedia.org/wiki/File:',
                 'DADOS': json.dumps(dados, ensure_ascii=False).replace('</', '<\\/')}.items():
        s = s.replace('@@' + k + '@@', v)
    assert '@@' not in s, re.findall('@@.{0,20}', s)
    open(lugar('index.html'), 'w', encoding='utf8', newline='\n').write(s)

    s = open(lugar('README.md'), encoding='utf8').read()
    a, b = '<!-- galeria -->', '<!-- fim da galeria -->'
    cel = [f'<a href="{D["site"]}#{x["id"]}"><img src="img/{x["id"]}-mini.webp" width="200" alt="{e(x["nome"])}"></a><br>{e(x["nome"])}' for x in dados]
    linhas = ['<tr>' + ''.join(f'<td align="center" valign="top">{c}</td>' for c in cel[k:k + 4]) + '</tr>' for k in range(0, len(cel), 4)]
    s = s[:s.index(a) + len(a)] + '\n<table>\n' + '\n'.join(linhas) + '\n</table>\n' + s[s.index(b):]
    open(lugar('README.md'), 'w', encoding='utf8', newline='\n').write(s)
    print(len(dados), 'artes no index.html e no README.md')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        monta()
    elif a[0] == 'nova' and len(a) == 3:
        nova(a[1], a[2])
    elif a == ['apagado']:
        import perfil
        from PIL import Image
        D = le()
        L, A = perfil.carrega(D['gabinete'])['folha']
        cena(D, Image.new('RGB', (400, round(400 * A / L))), 'apagado', apagado=True)
    elif a[0] == 'capa' and len(a) == 4:
        capa(a[1:])
    else:
        raise SystemExit(__doc__)
