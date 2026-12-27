"""Folha A4 com um pedaço da arte em tamanho real, para prender atrás do acrílico e ligar os LEDs antes de pagar a gráfica.

  python ferramentas/teste_papel.py "Arte plana.png" [--trecho x,y,largura,altura] [--gabinete q500l] [--saida teste.pdf]

O trecho é em mm e cabe até 180 x 256 (ou 264 x 172, com a folha deitada).
"""
import argparse, os
from PIL import Image, ImageDraw, ImageFont
import perfil

Image.MAX_IMAGE_PIXELS = None
A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
A.add_argument('arte')
A.add_argument('--trecho')
A.add_argument('--gabinete', default='q500l')
A.add_argument('--saida')
a = A.parse_args()
p = perfil.carrega(a.gabinete)
L, H = p['folha']
x, y, w, h = [float(v) for v in a.trecho.split(',')] if a.trecho else (p['visivel'][0], max(0, p['visivel'][3] - 256), min(180, L), min(256, H))
fw, fh = (297, 210) if w > h else (210, 297)
if w > fw - 24 or h > fh - 36 or x + w > L or y + h > H:
    raise SystemExit('Esse trecho não cabe na folha A4 ou sai da arte, que tem %g x %g mm.' % (L, H))
q = perfil.DPI / 25.4
im = Image.open(a.arte).convert('RGB')
k = im.width / L
folha = Image.new('RGB', (round(fw * q), round(fh * q)), 'white')
x0, y0 = (fw - w) / 2, 12
folha.paste(im.crop([round(v * k) for v in (x, y, x + w, y + h)]).resize((round(w * q), round(h * q)), Image.LANCZOS), (round(x0 * q), round(y0 * q)))
d, f = ImageDraw.Draw(folha), ImageFont.load_default(38)
d.text((x0 * q, (y0 + h + 3) * q), 'Imprima em 100%%, sem ajustar à página. A arte deve medir %g x %g mm.' % (w, h), fill='black', font=f)
d.text((x0 * q, (y0 + h + 8) * q), 'Papel: __________________    Impressora: __________________', fill='black', font=f)
s = a.saida or perfil.livre(os.path.join(os.path.dirname(a.arte), 'Teste de papel (A4).pdf'))
folha.save(s, resolution=perfil.DPI)
print(s)
