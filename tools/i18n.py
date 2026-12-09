# Языки сайта и строки шапки, подвала и подсказки о языке. Чтобы добавить язык, хватит правок в этом файле
# (словари HEAD и FOOT) и самих страниц /xx/...; подробно в README.md в корне сайта.
import os

SITE = 'https://pisar-app.ru'
EMAIL = 'poal0208@gmail.com'

# Порядок как в переключателе: код, название на своём языке
LANGS = [('ru', 'Русский'), ('en', 'English'), ('de', 'Deutsch'), ('fr', 'Français'), ('es', 'Español'),
         ('it', 'Italiano'), ('pt', 'Português'), ('pl', 'Polski'), ('nl', 'Nederlands'), ('bg', 'Български')]
CODES = [c for c, _ in LANGS]
NAMES = dict(LANGS)
FALLBACK = 'en'  # если страницы на языке нет, пункт ведёт сюда; если и её нет, язык неактивен
RU_ROOT = {'get', 'mac'}  # русские страницы без /ru/ в адресе (кроме главной)

# Строки шапки. Нет языка или ключа: берётся английский.
# hint: подсказка на языке браузера, показывается на странице другого языка, если версия на этом языке есть.
HEAD = {
    'ru': {'soon': 'скоро', 'notify': 'Сообщить о выходе', 'plat': 'Версия', 'brand': 'Писарь', 'features': 'Возможности', 'pro': 'Pro', 'blog': 'Статьи', 'faq': 'Вопросы',
           'mac': 'Для Mac (скоро)', 'get': 'Скачать', 'menu': 'Меню', 'lang': 'Язык', 'theme': 'Светлая или тёмная тема',
           'hint': 'Эта страница есть на русском', 'close': 'Закрыть'},
    'en': {'soon': 'soon', 'notify': 'Notify me', 'plat': 'Version', 'brand': 'Pisar', 'features': 'Features', 'pro': 'Pro', 'blog': 'Articles (RU)', 'faq': 'FAQ',
           'mac': 'For Mac (soon)', 'get': 'Download', 'menu': 'Menu', 'lang': 'Language', 'theme': 'Light or dark theme',
           'hint': 'This page is available in English', 'close': 'Close'},
    'de': {'soon': 'bald', 'notify': 'Benachrichtigen', 'plat': 'Version', 'brand': 'Pisar', 'features': 'Funktionen', 'pro': 'Pro', 'blog': 'Artikel (RU)', 'faq': 'Fragen',
           'mac': 'Für Mac (bald)', 'get': 'Download', 'menu': 'Menü', 'lang': 'Sprache', 'theme': 'Helles oder dunkles Design',
           'hint': 'Diese Seite gibt es auf Deutsch', 'close': 'Schließen'},
    'fr': {'soon': 'bientôt', 'notify': 'Me prévenir', 'plat': 'Version', 'brand': 'Pisar', 'features': 'Fonctions', 'pro': 'Pro', 'blog': 'Articles (RU)', 'faq': 'Questions',
           'mac': 'Pour Mac (bientôt)', 'get': 'Télécharger', 'menu': 'Menu', 'lang': 'Langue', 'theme': 'Thème clair ou sombre',
           'hint': 'Cette page existe en français', 'close': 'Fermer'},
    'es': {'soon': 'pronto', 'notify': 'Avisarme', 'plat': 'Versión', 'brand': 'Pisar', 'features': 'Funciones', 'pro': 'Pro', 'blog': 'Artículos (RU)', 'faq': 'Preguntas',
           'mac': 'Para Mac (pronto)', 'get': 'Descargar', 'menu': 'Menú', 'lang': 'Idioma', 'theme': 'Tema claro u oscuro',
           'hint': 'Esta página está disponible en español', 'close': 'Cerrar'},
    'it': {'soon': 'presto', 'notify': 'Avvisami', 'plat': 'Versione', 'brand': 'Pisar', 'features': 'Funzioni', 'pro': 'Pro', 'blog': 'Articoli (RU)', 'faq': 'Domande',
           'mac': 'Per Mac (presto)', 'get': 'Scarica', 'menu': 'Menu', 'lang': 'Lingua', 'theme': 'Tema chiaro o scuro',
           'hint': 'Questa pagina è disponibile in italiano', 'close': 'Chiudi'},
    'pt': {'soon': 'em breve', 'notify': 'Me avise', 'plat': 'Versão', 'brand': 'Pisar', 'features': 'Recursos', 'pro': 'Pro', 'blog': 'Artigos (RU)', 'faq': 'Perguntas',
           'mac': 'Para Mac (em breve)', 'get': 'Baixar', 'menu': 'Menu', 'lang': 'Idioma', 'theme': 'Tema claro ou escuro',
           'hint': 'Esta página está disponível em português', 'close': 'Fechar'},
    'pl': {'soon': 'wkrótce', 'notify': 'Powiadom mnie', 'plat': 'Wersja', 'brand': 'Pisar', 'features': 'Funkcje', 'pro': 'Pro', 'blog': 'Artykuły (RU)', 'faq': 'Pytania',
           'mac': 'Na Maca (wkrótce)', 'get': 'Pobierz', 'menu': 'Menu', 'lang': 'Język', 'theme': 'Jasny lub ciemny motyw',
           'hint': 'Ta strona jest dostępna po polsku', 'close': 'Zamknij'},
    'nl': {'soon': 'binnenkort', 'notify': 'Laat het me weten', 'plat': 'Versie', 'brand': 'Pisar', 'features': 'Functies', 'pro': 'Pro', 'blog': 'Artikelen (RU)', 'faq': 'Vragen',
           'mac': 'Voor Mac (binnenkort)', 'get': 'Downloaden', 'menu': 'Menu', 'lang': 'Taal', 'theme': 'Licht of donker thema',
           'hint': 'Deze pagina is beschikbaar in het Nederlands', 'close': 'Sluiten'},
    'bg': {'soon': 'скоро', 'notify': 'Уведомете ме', 'plat': 'Версия', 'brand': 'Pisar', 'features': 'Функции', 'pro': 'Pro', 'blog': 'Статии (RU)', 'faq': 'Въпроси',
           'mac': 'За Mac (скоро)', 'get': 'Изтегляне', 'menu': 'Меню', 'lang': 'Език', 'theme': 'Светла или тъмна тема',
           'hint': 'Тази страница е достъпна на български', 'close': 'Затвори'},
}

# Строки подвала. offer только у русского: оферта есть только на русском (оплата в рублях).
FOOT = {
    'ru': {'tagline': 'Диктовка в любом приложении на Android.', 'col_app': 'Писарь', 'pro_long': 'Писарь Pro',
           'col_docs': 'Документы', 'privacy': 'Политика конфиденциальности', 'terms': 'Пользовательское соглашение',
           'offer': 'Оферта', 'col_contact': 'Связь', 'col_lang': 'Язык'},
    'en': {'tagline': 'Voice typing in any Android app. Your voice stays on your phone.', 'col_app': 'Pisar',
           'pro_long': 'Pisar Pro', 'col_docs': 'Documents', 'privacy': 'Privacy Policy', 'terms': 'Terms of Use',
           'col_contact': 'Contact', 'col_lang': 'Language'},
    'de': {'tagline': 'Spracheingabe in jeder Android-App. Ihre Stimme bleibt auf dem Handy.', 'col_app': 'Pisar',
           'pro_long': 'Pisar Pro', 'col_docs': 'Rechtliches', 'privacy': 'Datenschutzerklärung', 'terms': 'Nutzungsbedingungen',
           'col_contact': 'Kontakt', 'col_lang': 'Sprache'},
    'fr': {'tagline': 'La saisie vocale dans toutes les applis Android. Votre voix reste sur le téléphone.', 'col_app': 'Pisar',
           'pro_long': 'Pisar Pro', 'col_docs': 'Documents', 'privacy': 'Politique de confidentialité', 'terms': "Conditions d'utilisation",
           'col_contact': 'Contact', 'col_lang': 'Langue'},
    'es': {'tagline': 'Dictado por voz en cualquier app de Android. Tu voz no sale del teléfono.', 'col_app': 'Pisar',
           'pro_long': 'Pisar Pro', 'col_docs': 'Documentos', 'privacy': 'Política de privacidad', 'terms': 'Condiciones de uso',
           'col_contact': 'Contacto', 'col_lang': 'Idioma'},
    'it': {'tagline': 'Dettatura vocale in ogni app Android. La tua voce resta sul telefono.', 'col_app': 'Pisar',
           'pro_long': 'Pisar Pro', 'col_docs': 'Documenti', 'privacy': 'Informativa sulla privacy', 'terms': "Condizioni d'uso",
           'col_contact': 'Contatti', 'col_lang': 'Lingua'},
    'pt': {'tagline': 'Digitação por voz em qualquer app Android. Sua voz fica no celular.', 'col_app': 'Pisar',
           'pro_long': 'Pisar Pro', 'col_docs': 'Documentos', 'privacy': 'Política de privacidade', 'terms': 'Termos de uso',
           'col_contact': 'Contato', 'col_lang': 'Idioma'},
    'pl': {'tagline': 'Pisanie głosem w każdej aplikacji na Androida. Twój głos zostaje na telefonie.', 'col_app': 'Pisar',
           'pro_long': 'Pisar Pro', 'col_docs': 'Dokumenty', 'privacy': 'Polityka prywatności', 'terms': 'Warunki korzystania',
           'col_contact': 'Kontakt', 'col_lang': 'Język'},
    'nl': {'tagline': 'Spraakinvoer in elke Android-app. Je stem blijft op je telefoon.', 'col_app': 'Pisar',
           'pro_long': 'Pisar Pro', 'col_docs': 'Documenten', 'privacy': 'Privacybeleid', 'terms': 'Gebruiksvoorwaarden',
           'col_contact': 'Contact', 'col_lang': 'Taal'},
    'bg': {'tagline': 'Гласово въвеждане във всяко приложение за Android. Гласът ви остава на телефона.', 'col_app': 'Pisar',
           'pro_long': 'Pisar Pro', 'col_docs': 'Документи', 'privacy': 'Политика за поверителност', 'terms': 'Условия за ползване',
           'col_contact': 'Контакт', 'col_lang': 'Език'},
}


def t(table, lang, key):
    """Строка на языке lang, иначе английская."""
    return table.get(lang, {}).get(key) or table['en'].get(key, '')


def url(lang, pid):
    """Адрес страницы pid ('' главная, 'pro', 'blog/slug' ...) на языке lang."""
    if lang == 'ru':
        if not pid:
            return '/'
        return f'/{pid}/' if pid.split('/')[0] in RU_ROOT else f'/ru/{pid}/'
    return f'/{lang}/' + (pid + '/' if pid else '')


def exists(root, lang, pid):
    return os.path.isfile(os.path.join(root, url(lang, pid).strip('/'), 'index.html'))


def page_of(rel):
    """Путь папки страницы от корня ('' , 'get', 'ru/pro', 'en/privacy') -> (язык, pid)."""
    parts = [p for p in rel.split('/') if p and p != '.']
    if parts and parts[0] in CODES:
        return parts[0], '/'.join(parts[1:])
    return 'ru', '/'.join(parts)


def link(root, lang, pid):
    """Ссылка на pid для страницы языка lang: своя версия, иначе английская, иначе русская."""
    for l in (lang, FALLBACK, 'ru'):
        if exists(root, l, pid):
            return url(l, pid)
    return url('ru', pid)


def versions(root, pid):
    """Для переключателя: [(код, название, адрес или None, True если версия своя, иначе код запасной (en, ru) или False)]."""
    out = []
    for c, name in LANGS:
        if exists(root, c, pid):
            out.append((c, name, url(c, pid), True))
        elif exists(root, FALLBACK, pid):
            out.append((c, name, url(FALLBACK, pid), FALLBACK))
        elif exists(root, 'ru', pid):  # блог и оферта есть только на русском
            out.append((c, name, url('ru', pid), 'ru'))
        else:
            out.append((c, name, None, False))
    return out


def pages(root):
    """Все страницы сайта: [(файл, язык, pid)]."""
    skip = {'.git', '.worktrees', 'tools', 'assets', '_src', 'node_modules'}
    res = []
    for dp, dns, fs in os.walk(root):
        dns[:] = sorted(d for d in dns if d not in skip and not d.startswith('.'))
        if 'index.html' in fs:
            rel = os.path.relpath(dp, root).replace(os.sep, '/')
            lang, pid = page_of('' if rel == '.' else rel)
            res.append((os.path.join(dp, 'index.html'), lang, pid))
    return res

BOOSTY = 'https://boosty.to/pozdnekov'
# Плашка Boosty в подвале: подпись на языке страницы
SUPPORT = {'ru': 'Поддержать на Boosty', 'en': 'Support on Boosty', 'de': 'Auf Boosty unterstützen',
           'fr': 'Soutenir sur Boosty', 'es': 'Apoyar en Boosty', 'it': 'Sostieni su Boosty', 'pt': 'Apoiar no Boosty',
           'pl': 'Wesprzyj na Boosty', 'nl': 'Steun op Boosty', 'bg': 'Подкрепете в Boosty'}
HEART = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 21s-7.5-4.6-9.6-9.2C.9 8.4 3 5 6.4 5c2 0 3.6 1.1 4.4 2.6h2.4C14 6.1 15.6 5 17.6 5 21 5 23.1 8.4 21.6 11.8 19.5 16.4 12 21 12 21z"/></svg>'
def boosty_badge(lang):
    import html as _h
    txt = _h.escape(SUPPORT.get(lang, SUPPORT['en']))
    return f'<a class="boosty" href="{BOOSTY}" target="_blank" rel="noopener">{HEART}<span>{txt}</span></a>'


# Соцсети Писаря: ряд значков в подвале (footer.py) и sameAs у Organization (geo.py).
# Значки Simple Icons (CC0, simpleicons.org), одноцветные, цвет текста подвала.
# Rutube в Simple Icons нет: значок свой, буква R с точкой как в логотипе Rutube.
SOCIAL = [
    ('vk', 'VK', 'https://vk.ru/club244074878', 'm9.489.004.729-.003h3.564l.73.003.914.01.433.007.418.011.403.014.388.016.374.021.36.025.345.03.333.033c1.74.196 2.933.616 3.833 1.516.9.9 1.32 2.092 1.516 3.833l.034.333.029.346.025.36.02.373.025.588.012.41.013.644.009.915.004.98-.001 3.313-.003.73-.01.914-.007.433-.011.418-.014.403-.016.388-.021.374-.025.36-.03.345-.033.333c-.196 1.74-.616 2.933-1.516 3.833-.9.9-2.092 1.32-3.833 1.516l-.333.034-.346.029-.36.025-.373.02-.588.025-.41.012-.644.013-.915.009-.98.004-3.313-.001-.73-.003-.914-.01-.433-.007-.418-.011-.403-.014-.388-.016-.374-.021-.36-.025-.345-.03-.333-.033c-1.74-.196-2.933-.616-3.833-1.516-.9-.9-1.32-2.092-1.516-3.833l-.034-.333-.029-.346-.025-.36-.02-.373-.025-.588-.012-.41-.013-.644-.009-.915-.004-.98.001-3.313.003-.73.01-.914.007-.433.011-.418.014-.403.016-.388.021-.374.025-.36.03-.345.033-.333c.196-1.74.616-2.933 1.516-3.833.9-.9 2.092-1.32 3.833-1.516l.333-.034.346-.029.36-.025.373-.02.588-.025.41-.012.644-.013.915-.009ZM6.79 7.3H4.05c.13 6.24 3.25 9.99 8.72 9.99h.31v-3.57c2.01.2 3.53 1.67 4.14 3.57h2.84c-.78-2.84-2.83-4.41-4.11-5.01 1.28-.74 3.08-2.54 3.51-4.98h-2.58c-.56 1.98-2.22 3.78-3.8 3.95V7.3H10.5v6.92c-1.6-.4-3.62-2.34-3.71-6.92Z'),
    ('youtube', 'YouTube', 'https://www.youtube.com/@pozdnyakov-w1c', 'M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z'),
    ('tiktok', 'TikTok', 'https://www.tiktok.com/@pisarpro', 'M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z'),
    ('rutube', 'Rutube', 'https://rutube.ru/channel/83838182/', 'M2.5 4H13a5 5 0 0 1 2.1 9.5L18.6 21h-4.5l-3.2-7H6.6v7H2.5zM6.6 7.6v2.8h5.9a1.4 1.4 0 0 0 0-2.8zM20.5 1a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5z'),
]
SOCIAL_URLS = [u for _, _, u, _ in SOCIAL] + [BOOSTY]
# Заголовок ряда и подпись значка: «Писарь в {сеть}»
SOC_HEAD = {'ru': 'Мы в соцсетях', 'en': 'Follow us', 'de': 'Folgen Sie uns', 'fr': 'Suivez-nous', 'es': 'Síguenos',
            'it': 'Seguici', 'pt': 'Siga a gente', 'pl': 'Obserwuj nas', 'nl': 'Volg ons', 'bg': 'Последвайте ни'}
SOC_ON = {'ru': 'Писарь в {}', 'en': 'Pisar on {}', 'de': 'Pisar auf {}', 'fr': 'Pisar sur {}', 'es': 'Pisar en {}',
          'it': 'Pisar su {}', 'pt': 'Pisar no {}', 'pl': 'Pisar na {}', 'nl': 'Pisar op {}', 'bg': 'Pisar в {}'}
SOC_NAME = {'ru': {'vk': 'ВКонтакте'}}
def social_row(lang):
    import html as _h
    on = SOC_ON.get(lang, SOC_ON['en'])
    a = ''.join(
        f'<a href="{u}" target="_blank" rel="noopener" aria-label="{_h.escape(on.format(SOC_NAME.get(lang, {}).get(k, n)))}" '
        f'title="{_h.escape(on.format(SOC_NAME.get(lang, {}).get(k, n)))}"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="{d}"/></svg></a>'
        for k, n, u, d in SOCIAL)
    head = _h.escape(SOC_HEAD.get(lang, SOC_HEAD['en']))
    return f'<div class="fsoc"><span>{head}</span><div class="fsoc-row">{a}</div></div>'
