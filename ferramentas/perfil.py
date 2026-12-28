"""Lê o perfil de um gabinete (gabinetes/<nome>/perfil.json) e desenha a guia de áreas.

  python ferramentas/perfil.py <nome>     grava gabinetes/<nome>/conferir.png: uma grade de 50 em 50 mm em cima da foto,
                                          para ver se os cantos, a abertura e os botões batem com a peça

Tudo em mm, com a origem no canto de cima, à esquerda, olhando a lateral por fora. x para a direita, y para baixo.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
DPI = 300


def carrega(nome='q500l'):
    pasta = os.path.join(RAIZ, 'gabinetes', nome)
    arq = os.path.join(pasta, 'perfil.json')
    if not os.path.exists(arq):
        raise SystemExit('Não achei o gabinete "%s". Existem: %s' % (nome, ', '.join(sorted(os.listdir(os.path.join(RAIZ, 'gabinetes'))))))
    p = json.load(open(arq, encoding='utf8'))
    p['pasta'] = pasta
    return p


def fonte(t):
    """Uma fonte do sistema que tenha acentos. A padrão do Pillow não tem á nem à."""
    for f in ('segoeui.ttf', 'DejaVuSans.ttf', 'LiberationSans-Regular.ttf', 'Arial.ttf', 'Helvetica.ttc', 'NotoSans-Regular.ttf'):
        try:
            return ImageFont.truetype(f, t)
        except OSError:
            pass
    return ImageFont.load_default(t)


def livre(p):
    """O próprio caminho ou, se ele já existe, o próximo número livre. Nada é sobrescrito."""
    r, e = os.path.splitext(p)
    k = 2
    while os.path.exists(p):
        p, k = '%s %d%s' % (r, k, e), k + 1
    return p


def guia(im, p):
    """A arte com o que a moldura e os botões escondem em vermelho, e o centro da parte visível em amarelo."""
    L, A = p['folha']
    im = im.convert('RGB').resize((1200, round(1200 * A / L)), Image.LANCZOS)
    q = im.width / L
    m = Image.new('L', im.size, 150)
    d = ImageDraw.Draw(m)
    x0, y0, x1, y1 = p['visivel']
    d.rectangle([x0 * q, y0 * q, x1 * q, y1 * q], fill=0)
    for t in p.get('tampado', []):
        d.polygon([(x * q, y * q) for x, y in t], fill=150)
    im.paste((225, 30, 40), (0, 0), m)
    livre_ = np.asarray(m) == 0
    d, f = ImageDraw.Draw(im), fonte(17)
    for a in p.get('areas', []):
        yy = slice(round(a[1] * q), round(a[3] * q))
        c = np.nonzero(livre_[yy].mean(0) > .9)[0]
        cx, cy = (c[0] + c[-1]) / 2, (a[1] + a[3]) / 2 * q
        d.line([cx - 16, cy, cx + 16, cy], fill=(255, 220, 0), width=3)
        d.line([cx, cy - 16, cx, cy + 16], fill=(255, 220, 0), width=3)
        d.text((cx + 20, cy + 4), 'centro x %.0f, y %.0f' % (cx / q, cy / q), fill=(255, 220, 0), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
    for v in range(0, int(L), 50):
        d.text((v * q + 3, 2), str(v), fill=(255, 255, 255), font=f)
        d.line([v * q, 0, v * q, 10], fill=(255, 255, 255), width=2)
    for v in range(50, int(A), 50):
        d.text((3, v * q + 2), str(v), fill=(255, 255, 255), font=f)
        d.line([0, v * q, 10, v * q], fill=(255, 255, 255), width=2)
    return im


def confere(nome):
    """Desenha as medidas do perfil sobre a foto, sem escurecer, para conferir a olho."""
    import cv2
    p = carrega(nome)
    foto = Image.open(os.path.join(p['pasta'], p['foto'])).convert('RGBA')
    k = 1600 / foto.width
    foto = foto.resize((1600, round(foto.height * k)), Image.LANCZOS)
    im = Image.new('RGB', foto.size, (90, 90, 95))
    im.paste(foto, (0, 0), foto)
    N = cv2.getPerspectiveTransform(np.float32(p['cantos_mm']), np.float32(p['cantos_px']) * k)
    d = ImageDraw.Draw(im)

    def linha(ps, cor, w, fecha=False):
        q = cv2.perspectiveTransform(np.float32([ps + ps[:1] if fecha else ps]), N)[0]
        d.line([tuple(map(float, v)) for v in q], fill=cor, width=w)
    L, A = p['folha']
    for v in range(0, int(L) + 1, 50):
        linha([(v, 0), (v, A)], (70, 190, 255), 2)
    for v in range(0, int(A) + 1, 50):
        linha([(0, v), (L, v)], (70, 190, 255), 2)
    x0, y0, x1, y1 = p['visivel']
    linha([(0, 0), (L, 0), (L, A), (0, A)], (255, 255, 255), 4, True)
    linha([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (90, 255, 120), 4, True)
    for t in p.get('tampado', []):
        linha([tuple(v) for v in t], (255, 80, 80), 4, True)
    s = os.path.join(p['pasta'], 'conferir.png')
    im.save(s)
    print(s, '| branco: folha. verde: parte que aparece. vermelho: o que tampa. azul: de 50 em 50 mm')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    confere(sys.argv[1])
