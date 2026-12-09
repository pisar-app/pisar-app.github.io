# «Тур» на главной, только на телефоне (до 1024 px): телефон закреплён, при листании меняются главы. Заголовок главы
# перетекает через размытие, экран меняется, выноска выпрыгивает из экрана крупнее; справа шкала глав и кнопка ▶
# (листает главы сама). Картинки и подписи: assets/tour/<яз>/, tools/tour_data.json (делает tools/tour_shots.py).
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


def block(lang):
    L = D['langs'][lang]; play, pause, ch = UI[lang]; e = html.escape
    heads, screens, dots = [], [], []
    for i, n in enumerate(D['chapters']):
        title, sub = L['caps'][str(n)]; on = ' on' if i == 0 else ''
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
  </div>
</section><!-- /tour -->'''


def fill(s, lang):
    """Поставить «Тур» на языке lang в страницу s (lang=None: пустая метка, чтобы переводчик главной его не трогал)."""
    assert len(MARK.findall(s)) == 1, 'метка <!-- tour --> не найдена или не одна'
    return MARK.sub(lambda m: block(lang) if lang else '<!-- tour --><!-- /tour -->', s, count=1)


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    p = os.path.join(root, 'index.html')
    s = open(p, encoding='utf-8').read(); new = fill(s, 'ru')
    if new != s: open(p, 'w', encoding='utf-8').write(new)
