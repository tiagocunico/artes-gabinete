"""Monta a arte plana a partir de uma receita: <pasta>/arte.json.

  python ferramentas/monta.py minhas-artes/<nome> --previa     rápido: grava previa.png e previa-guia.png (sobrescreve as prévias)
  python ferramentas/monta.py minhas-artes/<nome>              grava "Arte plana.png" em 300 dpi, sem sobrescrever

A receita aceita, nesta ordem de desenho:
  "gabinete"  nome da pasta em gabinetes/. Padrão: q500l
  "fundo"     cor de base. Padrão: #060404
  "inteira"   uma imagem que cobre a folha toda
  "blocos"    mosaico: uma lista de imagens para cada área do perfil. Um bloco a mais ocupa o lugar da faixa
  "frente"    um ou mais SVGs por cima de tudo, com viewBox em mm (no Q500L: "0 0 331 331")
  "gama"      clareia as imagens (não o SVG) para a luz passar. 1 não muda, .6 clareia. Padrão: .6
Cada imagem: {"img": "originais/x.jpg", "peso": 1.5, "recorte": [x0, y0, x1, y1], "foco": [.5, .3]}
  recorte e foco são frações da imagem. O foco diz que parte fica quando é preciso cortar.
"""
import argparse, io, json, math, os, random
import numpy as np
from PIL import Image
import perfil

Image.MAX_IMAGE_PIXELS = None
VAO, SOBRA = 1.1, 4.                                 # vão entre imagens e sobra atrás da moldura, em mm


def abre(pasta, d):
    im = Image.open(os.path.join(pasta, d['img'])).convert('RGB')
    x0, y0, x1, y1 = d.get('recorte', (0, 0, 1, 1))
    im = im.crop((round(x0 * im.width), round(y0 * im.height), round(x1 * im.width), round(y1 * im.height)))
    im.foco, im.nome, im.peso = d.get('foco', (.5, .35)), d['img'], d.get('peso', 1)
    return im


def cobre(im, w, h):
    e = max(w / im.width, h / im.height)
    a, b = min(im.width, w / e), min(im.height, h / e)
    x = min(max(im.foco[0] * im.width - a / 2, 0), im.width - a)
    y = min(max(im.foco[1] * im.height - b / 2, 0), im.height - b)
    return im.resize((w, h), Image.LANCZOS, (x, y, x + a, y + b))


def arvore(ids, R, asp):
    """Divide a lista em pedaços até sobrar uma imagem em cada. Devolve (proporção, nó)."""
    if len(ids) == 1:
        return asp[ids[0]], ids[0]
    k = R.randint(1, len(ids) - 1) if len(ids) < 4 else round(len(ids) * R.uniform(.25, .75))
    a, b = arvore(ids[:k], R, asp), arvore(ids[k:], R, asp)
    if R.random() < .5:
        return a[0] + b[0], ('h', a, b)
    return 1 / (1 / a[0] + 1 / b[0]), ('v', a, b)


def espalha(no, x, y, w, h, out):
    if not isinstance(no[1], tuple):
        out[no[1]] = (x, y, w, h)
        return
    d, a, b = no[1]
    if d == 'h':
        c = w * a[0] / (a[0] + b[0])
        espalha(a, x, y, c, h, out)
        espalha(b, x + c, y, w - c, h, out)
    else:
        c = h * (1 / a[0]) / (1 / a[0] + 1 / b[0])
        espalha(a, x, y, w, c, out)
        espalha(b, x, y + c, w, h - c, out)


def melhor(I, larg, alt, seed, n=20000):
    """Sorteia divisões e fica com a que menos corta e melhor respeita os pesos."""
    R = random.Random(seed)
    asp = [i.width / i.height for i in I]
    tot = sum(i.peso for i in I)
    alvo = [i.peso / tot * larg * alt for i in I]
    ids, best = list(range(len(I))), None
    for limite in (.08, .25, 9):                     # só aceita cortar mais se não houver outro jeito
        for _ in range(n):
            R.shuffle(ids)
            no = arvore(ids, R, asp)
            erro = abs(math.log(no[0] / (larg / alt)))
            if erro > limite:
                continue
            o = {}
            espalha(no, 0, 0, larg, alt, o)
            custo = sum(math.log(o[i][2] * o[i][3] / alvo[i]) ** 2 for i in ids) / len(ids) + 60 * erro ** 2
            custo += .3 * sum(max(0, 34 - min(o[i][2], o[i][3])) / 34 for i in ids)
            if best is None or custo < best[0]:
                best = custo, erro, o
        if best:
            break
    corte = 100 * (math.exp(best[1]) - 1)
    print('  %d imagens, corte de %.0f%%%s' % (len(I), corte, '  <- alto: troque uma imagem de bloco ou mude um recorte' if corte > 9 else ''))
    return best[2]


def pedacos(I, a):
    """Área com muitas imagens vira duas ou mais, lado a lado ou empilhadas, na ordem da lista."""
    k = math.ceil(len(I) / 8)
    if k < 2:
        return [(I, a)]
    x0, y0, x1, y1 = a
    tot, res, ini, pos = sum(i.peso for i in I), [], 0, 0.
    for j in range(k):
        fim = round(len(I) * (j + 1) / k)
        parte = I[ini:fim]
        d = sum(i.peso for i in parte) / tot
        res.append((parte, (x0 + (x1 - x0) * pos, y0, x0 + (x1 - x0) * (pos + d), y1) if x1 - x0 >= y1 - y0
                    else (x0, y0 + (y1 - y0) * pos, x1, y0 + (y1 - y0) * (pos + d))))
        ini, pos = fim, pos + d
    return res


def mosaico(folha, q, p, pasta, blocos):
    areas = [list(a) for a in p['areas']]
    if len(blocos) > len(areas) and p.get('faixa'):
        areas.append(list(p['faixa']))
    if len(blocos) > len(areas):
        raise SystemExit('São %d blocos, e este gabinete tem lugar para %d.' % (len(blocos), len(areas)))
    vx0, vy0, vx1, vy1 = p['visivel']
    ppp = []
    for k, (b, area) in enumerate(zip(blocos, areas)):
        for j, (I, (x0, y0, x1, y1)) in enumerate(pedacos([abre(pasta, d) for d in b], area)):
            for i, (x, y, a, h) in melhor(I, x1 - x0, y1 - y0, 3 + k * 10 + j).items():
                u0, v0, u1, v1 = x0 + x, y0 + y, x0 + x + a, y0 + y + h
                ppp.append((round(I[i].width / a * 25.4), I[i].nome))
                # nas bordas de fora a imagem segue um pouco por trás do metal
                u0 = u0 - SOBRA if abs(u0 - area[0]) < .5 else u0 + VAO / 2
                u1 = u1 + SOBRA if abs(u1 - area[2]) < .5 else u1 - VAO / 2
                v0 = v0 - SOBRA if abs(v0 - vy0) < .5 else v0 + VAO / 2
                v1 = v1 + SOBRA if abs(v1 - vy1) < .5 else v1 - VAO / 2
                u0, v0, u1, v1 = (round(v * q) for v in (u0, v0, u1, v1))
                folha.paste(cobre(I[i], u1 - u0, v1 - v0), (u0, v0))
    print('  resolução na impressão: a menor é %d ppp (%s)' % min(ppp))
    for r, n in sorted(x for x in ppp if x[0] < 200):
        print('  <- fraca: %s com %d ppp. Troque ou diminua o peso' % (n, r))
    # atrás do metal não passa luz: repete a borda e escurece
    w = np.asarray(folha)
    H, W = w.shape[:2]
    e, d, c, f = round((vx0 - SOBRA) * q), round((vx1 + SOBRA) * q), round((vy0 - SOBRA) * q), round((vy1 + SOBRA) * q)
    e, c, d, f = max(e, 0), max(c, 0), min(d, W), min(f, H)
    w = np.pad(w[c:f, e:d], ((c, H - f), (e, W - d), (0, 0)), 'edge')
    x, y = np.arange(W) / q, np.arange(H) / q
    fx = np.clip(1 - np.maximum(vx0 - SOBRA - x, x - vx1 - SOBRA) / 5, 0, 1)
    fy = np.clip(1 - np.maximum(vy0 - SOBRA - y, y - vy1 - SOBRA) / 5, 0, 1)
    return Image.fromarray((w * (fx[None, :] * fy[:, None])[..., None]).astype(np.uint8))


def clareia(im, g):
    """Sobe o brilho sem mudar a cor. Os tons quase pretos ficam pretos, para segurar a luz."""
    a = (np.asarray(im, np.float32) / 255) ** 2.2
    m = np.maximum(a.max(-1), 1e-4)
    t = np.clip(m / .02, 0, 1)
    k = np.minimum(m ** (g - 1), 8) * t + (1 - t)
    return Image.fromarray(np.clip(np.clip(a * k[..., None], 0, 1) ** (1 / 2.2) * 255 + .5, 0, 255).astype(np.uint8))


def svg(arq, tam):
    import resvg_py
    s = open(arq, encoding='utf8').read()
    b = resvg_py.svg_to_bytes(svg_string=s, width=tam[0], height=tam[1], resources_dir=os.path.dirname(os.path.abspath(arq)))
    im = Image.open(io.BytesIO(bytes(b))).convert('RGBA')
    if im.size != tuple(tam):
        raise SystemExit('%s: o viewBox não tem a proporção da folha.' % arq)
    return im


def monta(pasta, q):
    r = json.load(open(os.path.join(pasta, 'arte.json'), encoding='utf8'))
    p = perfil.carrega(r.get('gabinete', 'q500l'))
    tam = tuple(round(v * q) for v in p['folha'])
    folha = Image.new('RGB', tam, r.get('fundo', '#060404'))
    if r.get('inteira'):
        im = abre(pasta, r['inteira'])
        r_ = min(im.width / p['folha'][0], im.height / p['folha'][1]) * 25.4
        print('  imagem inteira com %d ppp%s' % (r_, '  <- fraca: procure uma maior' if r_ < 200 else ''))
        folha = cobre(im, *tam)
    if r.get('blocos'):
        folha = mosaico(folha, q, p, pasta, r['blocos'])
    if r.get('inteira') or r.get('blocos'):
        folha = clareia(folha, r.get('gama', .6))
    folha = folha.convert('RGBA')
    f = r.get('frente', [])
    for s in [f] if isinstance(f, str) else f:
        folha.alpha_composite(svg(os.path.join(pasta, s), tam))
    return folha.convert('RGB'), p


if __name__ == '__main__':
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    A.add_argument('pasta')
    A.add_argument('--previa', action='store_true')
    a = A.parse_args()
    q = 5 if a.previa else perfil.DPI / 25.4
    im, p = monta(a.pasta, q)
    if a.previa:
        im.save(os.path.join(a.pasta, 'previa.png'))
        perfil.guia(im, p).save(os.path.join(a.pasta, 'previa-guia.png'))
        print(os.path.join(a.pasta, 'previa.png'), '+ previa-guia.png')
    else:
        s = perfil.livre(os.path.join(a.pasta, 'Arte plana.png'))
        im.save(s, dpi=(perfil.DPI,) * 2)
        print(s, im.size)
