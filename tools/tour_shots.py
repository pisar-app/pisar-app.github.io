# Картинки для «Тура» на главной (телефон, при листании меняются главы, выноски выпрыгивают из экрана).
# Берёт снимки эмулятора и разметку скриншотов магазинов из pisar-android (tools/store-screens/v2: shots/, layout*.json,
# texts.json, langs.json) и делает: экран assets/tour/<яз>/<тема>-<n>.webp и выноски <тема>-<n>-<k>.webp (те же куски экрана,
# что крупно на скриншоте магазина), плюс tools/tour_data.json: подписи глав и где на экране лежит каждая выноска.
# В сборку (build.py) не входит: запускать, когда в pisar-android переснялись экраны:
#   python3 tools/tour_shots.py [путь к pisar-android]
import os, sys, json
from PIL import Image, ImageStat, ImageDraw

ANDROID = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/Documents/Project/pisar-android')
V2 = os.path.join(ANDROID, 'tools', 'store-screens', 'v2')
sys.path.insert(0, V2)
import compose as C  # fixbar, grey_gear, pill_clean: те же правки снимков, что у скриншотов магазина

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'assets', 'tour')
LANGS = ['ru', 'en', 'de', 'fr', 'es', 'it', 'pt', 'pl', 'nl', 'bg']
CHAPTERS = [2, 5, 3, 4, 6, 7]  # без интернета, словарь, голосовые, картинка, перевод, буфер (номер экрана магазина)
SCR_W = 810   # экран на сайте 230–290 px, втрое для плотных экранов (Xiaomi ×3)
POP_K = 0.9   # выноска на сайте крупнее экрана в 1,2–1,5 раза, тоже под ×3
T = json.load(open(os.path.join(V2, 'texts.json')))
T.update({k: v for k, v in json.load(open(os.path.join(V2, 'langs.json'))).items() if k not in T})


def bgc(im, xy): return im.getpixel(xy)


def tidy(scr):
    """Для сайта: экран уменьшен вчетверо, поэтому (1) часы и значки строки состояния отодвинуты от краёв, чтобы их не
    срезал скруглённый угол рамки; (2) значок Писаря в заголовке крупнее (60 → 84 px), надпись рядом, вместе по центру."""
    s = scr.copy(); d = ImageDraw.Draw(s); b = bgc(s, (540, 30))
    left = s.crop((20, 0, 220, 66)); right = s.crop((860, 0, 1060, 66))
    d.rectangle((0, 0, 1080, 76), fill=b); s.paste(left, (20 + 34, 10)); s.paste(right, (860 - 34, 10))
    # заголовок «P Писарь»: столбцы не цвета фона в полосе y 100–200, x 300–780
    hb = bgc(s, (300, 150)); y0, y1 = 100, 200
    ink = [x for x in range(300, 780) if any(C.diff(s.getpixel((x, y)), hb) > 40 for y in range(y0, y1, 2))]
    if not ink: return s
    runs = []; st = ink[0]; pv = ink[0]
    for x in ink[1:] + [10 ** 6]:
        if x - pv > 12: runs.append((st, pv)); st = x
        pv = x
    lx0, lx1 = runs[0]  # значок — первый кусок, дальше надпись
    if not (40 <= lx1 - lx0 <= 90) or len(runs) < 2: return s
    tx0, tx1 = runs[1][0], runs[-1][1]
    rows = [y for y in range(y0, y1) if any(C.diff(s.getpixel((x, y)), hb) > 40 for x in range(lx0, lx1 + 1, 2))]
    ly0, ly1 = rows[0], rows[-1]
    logo = s.crop((lx0, ly0, lx1 + 1, ly1 + 1)); text = s.crop((tx0, y0, tx1 + 1, y1))
    k = 1.4; logo = logo.resize((round(logo.width * k), round(logo.height * k)), Image.LANCZOS)
    gap = 26; w = logo.width + gap + text.width; x = 540 - w // 2; cy = (ly0 + ly1) // 2
    d.rectangle((300, y0 - 12, 780, y1 + 12), fill=hb)
    s.paste(logo, (x, cy - logo.height // 2)); s.paste(text, (x + logo.width + gap, y0))
    return s


data = {}
for lang in LANGS:
    cfg = json.load(open(os.path.join(V2, 'layout.json')))
    lp = os.path.join(V2, f'layout_{lang}.json')
    if os.path.exists(lp): cfg.update(json.load(open(lp)))
    os.makedirs(os.path.join(OUT, lang), exist_ok=True)
    d = data[lang] = {'caps': {str(n): T[lang]['cap'][str(n)] for n in CHAPTERS}, 'pops': {}}
    # в снимке чата бывает не полоска записи, а кнопка P (fr, pl тёмная на 09.12): левая половина однотонная.
    # Разметка общая для обеих тем, поэтому полоску ставим, только если она есть в обеих
    def pill_ok(theme):
        chat = Image.open(os.path.join(V2, 'shots', f'{lang}_{theme}_6chat.png')).convert('RGB')
        x0, y0, x1, y1 = cfg['6']['pill']
        return ImageStat.Stat(chat.crop((x0 + 10, y0 + 10, (x0 + x1) // 2, y1 - 10)).convert('L')).stddev[0] > 12
    has_pill = pill_ok('light') and pill_ok('dark')
    if not has_pill: print('нет полоски записи в чате, без неё:', lang)
    for theme in ('light', 'dark'):
        shot = lambda n: Image.open(os.path.join(V2, 'shots', f'{lang}_{theme}_{n}.png')).convert('RGB')
        for n in CHAPTERS:
            c = cfg[str(n)]; scr = C.fixbar(shot(n))
            assert scr.size == (1080, 2400), (lang, theme, n, scr.size)
            if n in (2, 6): scr = C.grey_gear(scr, shot(3))
            if n == 6:  # перевод: на экране настройки, выноски из чата: полоска RU→EN и поле с переводом
                chat = C.clean_send(C.fixbar(shot('6chat')))
                pill = C.pill_clean(chat, c['pill']); f = c['field']
                x1 = 1080 - 40; y1 = f[1] - 70  # полоска справа над полем, как на скриншоте магазина
                pops = [(f, chat.crop(tuple(f)))]
                # в снимке чата бывает не полоска записи, а кнопка P (fr, pl на 09.12): левая половина однотонная, полоску не ставим
                if has_pill: pops.insert(0, ([x1 - pill.width, y1 - pill.height, x1, y1], pill))
            elif 'cards' in c:
                pops = [(it['box'], scr.crop(tuple(it['box']))) for it in c['cards']]
            else:
                pops = [(c['box'], scr.crop(tuple(c['box'])))]
            scr = tidy(scr)
            scr.resize((SCR_W, SCR_W * 2400 // 1080), Image.LANCZOS).save(
                os.path.join(OUT, lang, f'{theme}-{n}.webp'), 'WEBP', quality=88, method=6)
            for k, (box, im) in enumerate(pops):
                im.resize((round(im.width * POP_K), round(im.height * POP_K)), Image.LANCZOS).save(
                    os.path.join(OUT, lang, f'{theme}-{n}-{k}.webp'), 'WEBP', quality=88, method=6)
            d['pops'][str(n)] = [[round(v / s * 100, 2) for v, s in zip(b, (1080, 2400, 1080, 2400))] for b, _ in pops]
json.dump({'chapters': CHAPTERS, 'pro': [3, 4, 6, 7], 'langs': data},
          open(os.path.join(HERE, 'tour_data.json'), 'w'), ensure_ascii=False, indent=1)
print('tour shots: ok')
