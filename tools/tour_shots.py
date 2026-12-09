# Картинки для «Тура» на главной (телефон, при листании меняются главы, выноски выпрыгивают из экрана).
# Берёт снимки эмулятора и разметку скриншотов магазинов из pisar-android (tools/store-screens/v2: shots/, layout*.json,
# texts.json, langs.json) и делает: экран assets/tour/<яз>/<тема>-<n>.webp и выноски <тема>-<n>-<k>.webp (те же куски экрана,
# что крупно на скриншоте магазина), плюс tools/tour_data.json: подписи глав и где на экране лежит каждая выноска.
# В сборку (build.py) не входит: запускать, когда в pisar-android переснялись экраны:
#   python3 tools/tour_shots.py [путь к pisar-android]
import os, sys, json
from PIL import Image, ImageDraw, ImageStat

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


def field_box(s):
    """Поле ввода в чате: последняя полоса не цвета фона на линии x=300 (как в compose.clean_send)."""
    bg = s.getpixel((8, 1450)); runs = []; cur = None
    for y in range(1150, 1720):
        on = C.diff(s.getpixel((300, y)), bg) > 8
        if on and cur is None: cur = y
        if not on and cur is not None: runs.append((cur, y)); cur = None
    return runs[-1]


def live(lang, theme, cfg):
    """Глава 1, живая диктовка, из настоящих снимков: чат без текста в поле (фон), кусок поля с текстом (встаёт после ✓),
    кнопка P и полоска записи (с экрана «Диктовка» Писаря). Возвращает картинки и места в процентах экрана."""
    sh = lambda n: Image.open(os.path.join(V2, 'shots', f'{lang}_{theme}_{n}.png')).convert('RGB')
    full = tidy(C.fixbar(sh(1)))  # compose.clean_send путает поле в 4 строки с сообщением выше, кнопку не трогаем
    fy0, fy1 = field_box(full)
    fc = full.getpixel((110, fy0 + 24))  # цвет поля слева от текста
    dr = ImageDraw.Draw(full)
    # в снимках не на русском кнопка P уже стоит в углу чата (из эмулятора): убираем, её показывает анимация
    org = [(x, y) for x in range(860, 1080, 3) for y in range(150, fy0, 3)
           if (lambda q: q[0] > 200 and 120 < q[1] < 200 and q[2] < 100)(full.getpixel((x, y)))]
    if org:
        oy = (min(q[1] for q in org) + max(q[1] for q in org)) // 2
        dr.rectangle((940, oy - 75, 1079, oy + 75), fill=full.getpixel((930, oy)))
    # полоса над клавиатурой с микрофоном: в постах клавиатура без неё (иконки закрашиваем цветом клавиатуры)
    kb = full.getpixel((3, fy1 + 300)); y = fy1 + 4
    while y < fy1 + 120 and C.diff(full.getpixel((3, y)), kb) > 6: y += 1  # верх клавиатуры
    y += 4; top = y; band = None
    while y < top + 260:
        busy = any(C.diff(full.getpixel((x, y)), kb) > 30 for x in range(20, 1060, 6))
        if busy and band is None: band = [y, y]
        elif busy: band[1] = y
        elif band: break
        y += 2
    if band and band[1] - band[0] <= 90:
        dr.rectangle((0, band[0] - 6, 1079, band[1] + 6), fill=kb)
    tb = (118, fy0 + 6, 800, fy1 - 6)    # текст: от «+» до смайлика
    empty = full.copy(); dr = ImageDraw.Draw(empty); dr.rectangle(tb, fill=fc)
    dr.rectangle((900, fy0 - 10, 1079, fy1 - 150), fill=full.getpixel((1070, fy0 - 20)))  # счётчик «42 / 2» над кнопкой: в пустом поле его нет
    text = full.crop(tb)
    # без клавиатуры: чат с полем ввода внизу экрана, как до касания поля (просьба 09.12 «клавиатура не нужна»)
    bg = full.getpixel((540, 300)); hb = 140
    while hb < 400 and C.diff(full.getpixel((700, hb)), bg) > 6: hb += 1  # низ заголовка чата
    cut = fy1 + 18; d = 2400 - 120 - cut
    calm = Image.new('RGB', (1080, 2400), bg); calm.paste(empty.crop((0, 0, 1080, hb)), (0, 0))
    calm.paste(empty.crop((0, hb, 1080, cut)), (0, hb + d))
    lum = sum(bg) / 3; ImageDraw.Draw(calm).rounded_rectangle((390, 2346, 690, 2358), 6, fill=(205, 205, 210) if lum < 128 else (40, 40, 46))
    empty = calm; tb = (tb[0], tb[1] + d, tb[2], tb[3] + d); fy0 += d
    tip = C.fixbar(sh('tip'))
    org = [(x, y) for x in range(100, 500, 2) for y in range(1050, 1500, 2)
           if (lambda q: q[0] > 220 and 130 < q[1] < 200 and q[2] < 90)(tip.getpixel((x, y)))]
    gx0, gx1 = min(q[0] for q in org), max(q[0] for q in org); gy0, gy1 = min(q[1] for q in org), max(q[1] for q in org)
    cx, cy = (gx0 + gx1) // 2, (gy0 + gy1) // 2; card = tip.getpixel((gx0 - 60, cy))
    x0 = gx0
    while x0 > gx0 - 60 and C.diff(tip.getpixel((x0, cy)), card) > 6: x0 -= 1
    x1 = gx1
    while x1 < gx1 + 60 and C.diff(tip.getpixel((x1, cy)), card) > 6: x1 += 1
    y0 = gy0
    while y0 > gy0 - 60 and C.diff(tip.getpixel((cx, y0)), card) > 6: y0 -= 1
    y1 = gy1
    while y1 < gy1 + 60 and C.diff(tip.getpixel((cx, y1)), card) > 6: y1 += 1
    r = max(8, (x1 - x0) // 4)
    pb = C.shape_clean(tip, (x0, y0, x1 + 1, y1 + 1), r).convert('RGBA'); pb.putalpha(C.rmask(pb.width, pb.height, r))
    pill = C.shape_clean(tip, cfg['1']['pill'], 38).convert('RGBA'); pill.putalpha(C.rmask(pill.width, pill.height, pill.height // 2))
    # на экране: P у правого края на 44 % высоты (палец потом тянет её ниже), полоска на её месте, правым краем к краю
    P = lambda b: [round(b[0] / 10.8, 2), round(b[1] / 24, 2), round(b[2] / 10.8, 2), round(b[3] / 24, 2)]
    py = fy0 - 40 - 300 - int(pb.height * 1.25);  # P после перетаскивания (на 300 px ниже) встаёт над полем ввода, не на кнопку отправки
    bw, bh = int(pb.width * 1.25), int(pb.height * 1.25)
    pbox = [1080 - 20 - bw, py, 1080 - 20, py + bh]
    lw, lh = int(pill.width * 1.25), int(pill.height * 1.25); ly = py + 300 + (bh - lh) // 2
    lbox = [1080 - 20 - lw, ly, 1080 - 20, ly + lh]
    return ({'e': empty, 't': text, 'p': pb.resize((bw, bh), Image.LANCZOS), 'l': pill.resize((lw, lh), Image.LANCZOS)},
            {'text': P(tb), 'p': P(pbox), 'pill': P(lbox), 'drag': round(300 / 24, 2)})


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
        ims, pos = live(lang, theme, cfg); d['live'] = pos
        ims['e'].resize((SCR_W, SCR_W * 2400 // 1080), Image.LANCZOS).save(
            os.path.join(OUT, lang, f'{theme}-1.webp'), 'WEBP', quality=88, method=6)
        for k in ('t', 'p', 'l'):
            im = ims[k]; im.resize((round(im.width * .75), round(im.height * .75)), Image.LANCZOS).save(
                os.path.join(OUT, lang, f'{theme}-1{k}.webp'), 'WEBP', quality=90, method=6)
        for n in CHAPTERS:
            c = cfg[str(n)]; scr = C.fixbar(shot(n))
            assert scr.size == (1080, 2400), (lang, theme, n, scr.size)
            if n in (2, 6): scr = C.grey_gear(scr, shot(3))
            if n == 6:  # перевод: на экране настройки, выноски из чата: полоска RU→EN и поле с переводом
                chat = C.clean_send(C.fixbar(shot('6chat')))
                pill = C.pill_clean(chat, c['pill']).convert('RGBA'); pill.putalpha(C.rmask(pill.width, pill.height, pill.height // 2))
                f = c['field']; x1 = 1080 - 44; y1 = f[1] - 36  # справа над полем, как на скриншоте магазина
                pops = [(f, chat.crop(tuple(f)))]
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
