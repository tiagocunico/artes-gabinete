"""Mostra uma arte acesa na lateral do gabinete, na perspectiva da foto.

  python ferramentas/simula.py arte.png [--gabinete q500l] [--cor ventoinhas=#ffffff barra=#ff30a0] [--apagado] [--saida cena.png]

A posição e a forma vêm das medidas do perfil. O brilho é ESTIMADO: serve para comparar artes, não para prometer resultado.
Sem --saida, grava "No PC - <nome da arte>.png" ao lado da arte, sem sobrescrever.
"""
import argparse, os
import cv2
import numpy as np
from PIL import Image
import perfil

Image.MAX_IMAGE_PIXELS = None
E = 5                                                # pixels por mm no cálculo da luz
BRANCO = (1, .95, .9)


def suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def blur(a, r):
    a = a.astype(np.float32)
    q = int(r // 6)                                  # desfoque grande em resolução reduzida: bem mais rápido
    if q > 1:
        b = cv2.resize(a, (max(1, a.shape[1] // q), max(1, a.shape[0] // q)), interpolation=cv2.INTER_AREA)
        return cv2.resize(cv2.GaussianBlur(b, (0, 0), r / q, borderType=cv2.BORDER_REPLICATE), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(a, (0, 0), r, borderType=cv2.BORDER_REPLICATE)


def linear(cor):
    """'#rrggbb' para luz linear."""
    c = cor.lstrip('#')
    return tuple((int(c[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


def cena(arte, p, cores=None, apagado=False):
    """Devolve a cena em RGBA. arte: imagem com a proporção da folha. cores: {grupo de luz: (r, g, b) linear}."""
    cores = cores or {}
    LM, AM = p['folha']
    if abs(arte.width / arte.height / (LM / AM) - 1) > .01:
        raise SystemExit('A arte tem %d x %d px, e a folha deste gabinete é de %g x %g mm. A proporção tem de ser a mesma.' % (*arte.size, LM, AM))
    lw, lh = round(LM * E), round(AM * E)

    foto = Image.open(os.path.join(p['pasta'], p['foto'])).convert('RGBA')
    px = np.float32(p['cantos_px'])
    k = 1180 / max(np.linalg.norm(px[3] - px[0]), np.linalg.norm(px[2] - px[1]))     # lateral com uns 1180 px de altura
    k = min(k, 2600 / foto.width)
    foto = foto.resize((round(foto.width * k), round(foto.height * k)), Image.LANCZOS)
    W, H = foto.size
    alfa = np.asarray(foto.getchannel('A'))
    foto = (np.asarray(foto.convert('RGB'), np.float32) / 255) ** 2.2
    N = cv2.getPerspectiveTransform(np.float32(p['cantos_mm']), px * k)              # mm -> pixel
    escala = np.diag([1 / E, 1 / E, 1.])

    def warp(t):
        return np.clip(cv2.warpPerspective(t.astype(np.float32), N @ escala, (W, H), flags=cv2.INTER_AREA), 0, None)

    def pol(ps):
        m = np.zeros((lh, lw), np.float32)
        cv2.fillPoly(m, [np.round(np.float32(ps) * E).astype(np.int32)], 1.)
        return m

    x0, y0, x1, y1 = p['visivel']
    placa = np.ones((lh, lw), np.float32)
    for t in p.get('tampado', []):
        placa *= 1 - pol(t)
    aberto = placa * pol([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    aberto = blur(aberto, 4) * .97 + blur(aberto, 20) * .03
    mascara = blur(warp(placa), .8)[..., None]

    # luz que chega por trás em cada ponto da folha
    y, x = (np.mgrid[0:lh, 0:lw] / E).astype(np.float32)
    u, v = x / LM, y / AM
    luz = np.zeros((lh, lw, 3), np.float32)
    for z in [] if apagado else p['luzes']:
        dist, ao_longo = {'baixo': (1 - v, u), 'cima': (v, u), 'esquerda': (u, v), 'direita': (1 - u, v)}[z['lado']]
        i = z['forca'] * np.exp(-np.maximum(dist - z.get('folga', 0), 0) / z['alcance'])
        if 'centro' in z:
            i = i * np.exp(-np.abs(ao_longo - z['centro']) / z['largura'])
        if 'trecho' in z:
            a, b, c, d = z['trecho']
            i = i * suave(a, b, ao_longo) * (1 - suave(c, d, ao_longo) * z.get('queda', 1))
        for s in p.get('sombras', []):
            if s.get('luz') == z['nome']:
                i = i * (1 - s['forca'] * blur(pol(s['poligono']), s['borda'] * E))
        c = np.array(cores.get(z['grupo'], BRANCO), np.float32)
        luz += i[..., None] * c + .40 * z.get('difusa', 0) * c
    for s in p.get('sombras', []):
        if not s.get('luz'):
            luz *= (1 - s['forca'] * blur(pol(s['poligono']), s['borda'] * E))[..., None]

    a = (np.asarray(arte.convert('RGB').resize((lw, lh), Image.LANCZOS), np.float32) / 255) ** 2.2
    T, noite = p.get('transmissao', .33), p.get('noite', .045)
    pw = warp(a * .45 * luz * 1.7 * T * (aberto * placa)[..., None]) + warp(a * placa[..., None]) * noite * .45 * T * T
    o = foto * noite * np.array((.85, .92, 1.15), np.float32) * (1 - mascara) + pw
    perto = blur(pw, 26) * .5 + blur(pw, 130) * .9                                   # luz que escapa e bate em volta
    o += perto * np.clip(foto * 2.2, 0, 1) * (1 - mascara) * .55
    h = np.maximum(o - .5, 0)
    o += blur(h, 8) * .12 + blur(h, 40) * .08

    for fx, fy in p.get('furos', []):                                                # cabeças dos parafusos
        c = cv2.perspectiveTransform(np.float32([[(fx, fy), (fx + 6, fy), (fx, fy + 6)]]), N)[0]
        q = (int(c[0][0]), int(c[0][1]))
        r = (max(2, int(abs(c[1][0] - c[0][0]))), max(2, int(abs(c[2][1] - c[0][1]))))
        m, b = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
        cv2.ellipse(m, q, r, 0, 0, 360, 1., -1, cv2.LINE_AA)
        cv2.ellipse(b, (q[0] - 1, q[1] - 2), (max(1, r[0] // 2), max(1, r[1] // 2)), 0, 0, 360, 1., -1, cv2.LINE_AA)
        o = o * (1 - m[..., None]) + m[..., None] * (.25 * (.012 + .03 * blur(b, 2)))[..., None]

    o = o + np.maximum(o - .85, 0).mean(-1, keepdims=True) * .30                     # claro demais puxa para o branco
    o = np.clip(1 - np.exp(-1.45 * o), 0, 1) ** (1 / 2.2)
    o += np.random.default_rng(1).normal(0, .003, (H, W))[..., None]
    o = (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)
    return Image.fromarray(np.dstack([o, alfa]))


def no_escuro(im, cor=(18, 17, 22)):
    f = Image.new('RGB', im.size, cor)
    f.paste(im, (0, 0), im)
    return f


if __name__ == '__main__':
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    A.add_argument('arte')
    A.add_argument('--gabinete', default='q500l')
    A.add_argument('--cor', nargs='*', default=[], help='grupo=#rrggbb, com os grupos de luz do perfil')
    A.add_argument('--apagado', action='store_true')
    A.add_argument('--saida')
    a = A.parse_args()
    P = perfil.carrega(a.gabinete)
    cores = {}
    for c in a.cor:
        g, _, h = c.partition('=')
        grupos = {z['grupo'] for z in P['luzes']}
        if g not in grupos:
            raise SystemExit('Grupo de luz "%s" não existe. Use: %s' % (g, ', '.join(sorted(grupos))))
        cores[g] = linear(h)
    pasta, nome = os.path.split(a.arte)
    saida = a.saida or perfil.livre(os.path.join(pasta, 'No PC - %s.png' % os.path.splitext(nome)[0]))
    no_escuro(cena(Image.open(a.arte), P, cores, a.apagado)).save(saida)
    print(saida)
