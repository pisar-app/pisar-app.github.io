# «Тур» — первый экран главной на всех ширинах: телефон закреплён, при листании меняются главы. Заголовок главы
# перетекает через размытие, экран меняется, выноска выпрыгивает из экрана крупнее; справа шкала глав и кнопка ▶
# (листает главы сама). Глава 1 — живая диктовка: заголовок и подпись берутся из шапки (h1 и .note).
# Глава 1 — живая диктовка на настоящих снимках: палец тянет кнопку P, касание, полоска записи, ✓, текст в поле;
# значки магазинов скрипт переносит из шапки в раздел. Картинки и подписи: assets/tour/<яз>/, tools/tour_data.json (делает tools/tour_shots.py).
# Разметка ставится между <!-- tour --> и <!-- /tour --> в index.html: русская здесь (python3 tools/tour.py .),
# другие языки собирает intl.py через fill(). Стили и скрипт внутри index.html (.tour).
import os, re, sys, json, html

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'tour_data.json'), encoding='utf-8'))
MARK = re.compile(r'<!-- tour -->[\s\S]*?<!-- /tour -->')
UI = {  # подписи кнопок для экранных читалок: «показать по очереди», «пауза», «глава»
    'ru': ('Показать по очереди', 'Пауза', 'Глава'), 'en': ('Play', 'Pause', 'Chapter'),
    'de': ('Abspielen', 'Pause', 'Kapitel'), 'fr': ('Lecture', 'Pause', 'Chapitre'),
    'es': ('Reproducir', 'Pausa', 'Capítulo'), 'it': ('Riproduci', 'Pausa', 'Capitolo'),
    'pt': ('Reproduzir', 'Pausar', 'Capítulo'), 'pl': ('Odtwórz', 'Pauza', 'Rozdział'),
    'nl': ('Afspelen', 'Pauze', 'Hoofdstuk'), 'bg': ('Пусни', 'Пауза', 'Глава'),
}
PRO = '<span class="badge pro"><span class="mi">lock</span>Pro</span> '


H1 = re.compile(r'<div class="hero">[\s\S]*?<h1>(.*?)</h1>[\s\S]*?<p class="note">(.*?)</p>')


def block(lang, h1, note):
    L = D['langs'][lang]; play, pause, ch = UI[lang]; e = html.escape
    heads = [f'<div class="tour-t on"><h2>{h1}</h2><p>{note}</p></div>']
    lv = L['live']; P = lambda b: f'left:{b[0]}%;top:{b[1]}%;width:{b[2] - b[0]:.2f}%;height:{b[3] - b[1]:.2f}%'
    pb, lb = lv['p'], lv['pill']; dy = lv['drag']
    cx, cy = (pb[0] + pb[2]) / 2, (pb[1] + pb[3]) / 2; kx, ky = lb[2] - (lb[3] - lb[1]) * 2400 / 1080 / 2, (lb[1] + lb[3]) / 2
    # глава 1, живая диктовка на настоящих экранах: палец тянет кнопку P вниз, касание, полоска записи, ✓, текст в поле
    screens = [f'<div class="tour-ch on tour-dict" style="--y0:{pb[1]}%;--y1:{pb[1] + dy:.2f}%;--fy0:{cy}%;--fy1:{cy + dy:.2f}%">'
               f'<img class="tour-img" data-src="/assets/tour/{lang}/@-1.webp" alt="">'
               f'<img class="lv-t" data-src="/assets/tour/{lang}/@-1t.webp" alt="" style="{P(lv["text"])}">'
               f'<img class="lv-l" data-src="/assets/tour/{lang}/@-1l.webp" alt="" style="{P(lb)}">'
               f'<img class="lv-p" data-src="/assets/tour/{lang}/@-1p.webp" alt="" style="{P(pb)}">'
               f'<i class="lv-f" style="left:{cx:.2f}%"></i><i class="lv-f lv-f2" style="left:{kx:.2f}%;top:{ky:.2f}%"></i></div>']
    dots = [f'<button type="button" aria-label="{ch} 1: {e(re.sub("<[^>]+>", " ", h1))}"><i></i></button>']
    for i, n in enumerate(D['chapters'], 1):
        title, sub = L['caps'][str(n)]; on = ''
        heads.append(f'<div class="tour-t{on}"><h2>{PRO if n in D["pro"] else ""}{e(title)}</h2><p>{e(sub)}</p></div>')
        pops = ''.join(
            f'<img class="tour-pop" data-src="/assets/tour/{lang}/@-{n}-{k}.webp" alt="" '
            f'style="left:{x0}%;top:{y0}%;width:{x1 - x0:.2f}%;height:{y1 - y0:.2f}%">'
            for k, (x0, y0, x1, y1) in enumerate(L['pops'][str(n)]))
        screens.append(f'<div class="tour-ch{on}"><img class="tour-img" data-src="/assets/tour/{lang}/@-{n}.webp" alt="">{pops}</div>')
        dots.append(f'<button type="button" aria-label="{ch} {i + 1}: {e(title)}"><i></i></button>')
    nl = '\n      '
    return f'''<!-- tour --><section class="tour" id="tour">
  <div class="tour-pin">
    <div class="tour-head">
      {nl.join(heads)}
    </div>
    <div class="tour-stage">
      <div class="tour-phone"><div class="tour-scr">
      {nl.join(screens)}
      </div></div>
      <div class="tour-rail">
        <div class="tour-dots">{''.join(dots)}</div>
        <button type="button" class="tour-play" data-play="{e(play)}" data-pause="{e(pause)}" aria-label="{e(play)}"><svg viewBox="0 0 16 16" aria-hidden="true"><path class="i-play" d="M5 3.2v9.6L12.6 8z"/><path class="i-pause" d="M4.5 3h2.6v10H4.5zM8.9 3h2.6v10H8.9z"/></svg></button>
      </div>
    </div>
    <div class="tour-foot"></div>
  </div>
</section><!-- /tour -->'''


def fill(s, lang):
    """Поставить «Тур» на языке lang в страницу s (lang=None: пустая метка, чтобы переводчик главной его не трогал)."""
    assert len(MARK.findall(s)) == 1, 'метка <!-- tour --> не найдена или не одна'
    if not lang: return MARK.sub('<!-- tour --><!-- /tour -->', s, count=1)
    m = H1.search(s); assert m, 'в шапке нет h1 или .note'
    h1, note = m.group(1).strip(), m.group(2).strip()
    return MARK.sub(lambda _: block(lang, h1, note), s, count=1)


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    p = os.path.join(root, 'index.html')
    s = open(p, encoding='utf-8').read(); new = fill(s, 'ru')
    if new != s: open(p, 'w', encoding='utf-8').write(new)
