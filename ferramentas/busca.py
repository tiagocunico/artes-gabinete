"""Procura imagens de uso livre, monta uma prancha numerada e baixa as escolhidas, já com o crédito.

  python ferramentas/busca.py procura <prancha.jpg> "commons:haeckel kunstformen|12" "met:samurai armor" "cma:marble head"
  python ferramentas/busca.py baixa <prancha.json> <pasta da arte> "3=Agua-viva" "7=Coral"
  python ferramentas/busca.py refaz <pasta da arte>          baixa de novo o que está no creditos.json

Fontes: commons (Wikimedia Commons), categoria (uma categoria inteira do Commons, com o nome exato), met (Metropolitan, só domínio público), cma (Museu de Arte de Cleveland, só CC0).
O |n no fim é o máximo de resultados. As imagens vão para <pasta da arte>/originais e os créditos, para o creditos.json.
"""
import html, io, json, os, re, sys, time
import urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
UA = 'busca-de-imagens/1.0 (script em Python, uso pessoal)'
CC0 = 'https://creativecommons.org/publicdomain/zero/1.0/'


def get(u, t=25, n=3):
    for k in range(n):
        try:
            r = urllib.request.Request(urllib.parse.quote(u, safe=":/?&=%+,;@!$'()*~#[]|"), headers={'User-Agent': UA})
            return urllib.request.urlopen(r, timeout=t).read()
        except Exception as e:
            err = e
            if getattr(e, 'code', 0) in (401, 403, 404, 410):                       # recusado: não insiste
                break
            time.sleep((8 if getattr(e, 'code', 0) == 429 else 1.5) * (k + 1))
    raise err


def wiki(p):
    """Pergunta ao Commons. Ele responde erro com código 200, então confere e tenta de novo quando está ocupado."""
    for k in range(4):
        d = json.loads(get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(p)))
        if 'error' not in d:
            return d.get('query', {}).get('pages', {})
        if 'busy' not in d['error']['code'] and d['error']['code'] not in ('ratelimited', 'maxlag'):
            break
        time.sleep(3 * (k + 1))
    raise RuntimeError(d['error']['info'])


def commons(q, n, categoria=False):
    g = (dict(generator='categorymembers', gcmtitle='Category:' + q, gcmtype='file', gcmlimit=min(n * 2, 50)) if categoria
         else dict(generator='search', gsrsearch=q, gsrnamespace=6, gsrlimit=min(n * 2, 50)))
    p = dict(g, action='query', format='json',
             prop='imageinfo', iiprop='url|size|mime|extmetadata', iiurlwidth=1920, iiextmetadatafilter='Artist|LicenseShortName|LicenseUrl')
    o = []
    for x in sorted(wiki(p).values(), key=lambda x: x.get('index', 0)):
        i = (x.get('imageinfo') or [{}])[0]
        if i.get('mime') not in ('image/jpeg', 'image/png', 'image/tiff') or min(i['width'], i['height']) < 700:
            continue
        m = {k: re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', v['value']))).strip() for k, v in i.get('extmetadata', {}).items()}
        nome = os.path.splitext(x['title'].split(':', 1)[1])[0]
        mini = re.sub(r'/\d+px-', '/330px-', i['thumburl']) if '/thumb/' in i['thumburl'] else i['thumburl']
        o.append(dict(nome=nome, w=i['width'], h=i['height'], url=i['thumburl'], mini=mini, fonte=i['descriptionurl'],
                      autor=m.get('Artist', '')[:120] or 'não informado', licenca=m.get('LicenseShortName', 'ver a página'), licenca_url=m.get('LicenseUrl', '')))
    return o[:n]


def met(q, n):
    api = 'https://collectionapi.metmuseum.org/public/collection/'
    d = json.loads(get(api + 'v1.1/search?isPublicDomain=true&hasImages=true&limit=%d&q=%s' % (min(n * 4, 60), urllib.parse.quote(q))))         # muitos itens vêm sem foto aberta

    def um(i):
        try:
            x = json.loads(get(api + 'v1/objects/%d' % i))
        except Exception:
            return None
        if x.get('isPublicDomain') and x.get('primaryImage'):
            return dict(nome=x['title'], w=0, h=0, url=x['primaryImage'], mini=x['primaryImageSmall'], fonte=x['objectURL'],
                        autor=x.get('artistDisplayName') or x.get('culture') or 'não informado', licenca='CC0', licenca_url=CC0)
    with ThreadPoolExecutor(4) as ex:
        return [x for x in ex.map(um, d.get('objectIDs') or []) if x][:n]


def cma(q, n):
    d = json.loads(get('https://openaccess-api.clevelandart.org/api/artworks/?cc0=1&has_image=1&limit=%d&q=%s' % (n, urllib.parse.quote(q))))
    return [dict(nome=x['title'], w=int(x['images']['print']['width']), h=int(x['images']['print']['height']), url=x['images']['print']['url'], mini=x['images']['web']['url'],
                 fonte=x['url'], autor=', '.join(c['description'] for c in x.get('creators', []))[:120] or 'não informado', licenca='CC0', licenca_url=CC0)
            for x in d['data'] if (x.get('images') or {}).get('print') and x['images'].get('web')]


def mini(x):
    try:
        i = Image.open(io.BytesIO(get(x['mini'], 20, 2))).convert('RGB')
        i.thumbnail((250, 230))
        return i
    except Exception:
        return None


def procura(saida, termos):
    L, visto = [], set()
    for t in termos:
        f, _, q = t.partition(':')
        q, _, n = q.partition('|')
        if f not in FONTES:
            raise SystemExit('Fonte "%s" não existe. Use: %s' % (f, ', '.join(FONTES)))
        try:
            r = [x for x in FONTES[f](q, int(n or 10)) if x['url'] not in visto]
            visto.update(x['url'] for x in r)
            L += r
            print('##', t, len(r))
        except Exception as e:
            print('!!', t, e)
    with ThreadPoolExecutor(3) as ex:
        P = [(x, m) for x, m in zip(L, ex.map(mini, L)) if m]
    if len(P) < len(L):
        print('!! %d miniaturas não abriram e ficaram de fora' % (len(L) - len(P)))
    C, cw, ch = 7, 260, 292
    F = Image.new('RGB', (C * cw, max(1, -(-len(P) // C)) * ch), (25, 25, 30))
    d, ft = ImageDraw.Draw(F), ImageFont.load_default(13)
    for k, (x, m) in enumerate(P):
        X, Y = k % C * cw, k // C * ch
        F.paste(m, (X + 5, Y + 5))
        d.text((X + 5, Y + 238), '%d  %s' % (k, '%dx%d' % (x['w'], x['h']) if x['w'] else 'medida ao baixar'), font=ft, fill=(255, 220, 90))
        d.text((X + 5, Y + 254), x['nome'][:34], font=ft, fill=(220, 220, 220))
        d.text((X + 5, Y + 270), x['licenca'][:34], font=ft, fill=(150, 200, 160))
    os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
    F.save(saida, quality=88)
    json.dump([x for x, _ in P], open(os.path.splitext(saida)[0] + '.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(len(P), 'imagens em', saida)


def salva(x, p):
    i = Image.open(io.BytesIO(get(x['url'], 90))).convert('RGB')
    if max(i.size) > 2600:
        i.thumbnail((2600, 2600), Image.LANCZOS)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    i.save(p, quality=93)
    print('%s | %dx%d | %s | %s' % (os.path.basename(p), *i.size, x['autor'], x['licenca']))


def baixa(lista, pasta, pares):
    L = json.load(open(lista, encoding='utf8'))
    c = os.path.join(pasta, 'creditos.json')
    cred = json.load(open(c, encoding='utf8')) if os.path.exists(c) else []
    for par in pares:
        k, _, nome = par.partition('=')
        x = L[int(k)]
        p = os.path.join(pasta, 'originais', nome + '.jpg')
        if os.path.exists(p):
            print('!! já existe, não mexi:', p)
            continue
        salva(x, p)
        cred.append(dict(img='originais/%s.jpg' % nome, titulo=x['nome'], autor=x['autor'], licenca=x['licenca'], licenca_url=x['licenca_url'], fonte=x['fonte'], url=x['url']))
        with open(c, 'w', encoding='utf8') as f:
            json.dump(cred, f, ensure_ascii=False, indent=1)
        time.sleep(1.5)


def refaz(pasta):
    for x in json.load(open(os.path.join(pasta, 'creditos.json'), encoding='utf8')):
        p = os.path.join(pasta, *x['img'].split('/'))
        if x.get('url') and not os.path.exists(p):
            salva(x, p)
            time.sleep(1.5)


FONTES = {'commons': commons, 'categoria': lambda q, n: commons(q, n, True), 'met': met, 'cma': cma}
if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == 'procura':
        procura(a[1], a[2:])
    elif len(a) >= 4 and a[0] == 'baixa':
        baixa(a[1], a[2], a[3:])
    elif len(a) == 2 and a[0] == 'refaz':
        refaz(a[1])
    else:
        print(__doc__)
