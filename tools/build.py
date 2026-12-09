# Сборка сайта целиком, по порядку. Запуск из корня сайта: python3 tools/build.py
# blog: статьи и assets/blog.css; geo: разметка и llms.txt; tour: «Тур» на русской главной; intl: страницы на 9 других языках (tools/lang/);
# footer и nav: подвал, шапка, языки на всех страницах; toc: оглавление сбоку у документов;
# assetver: версия ?v=<хеш> у ссылок на свои CSS и JS (сначала снимается, в конце ставится заново).
import subprocess, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
run = lambda step, *a: subprocess.run([sys.executable, os.path.join(HERE, step + '.py'), ROOT, *a], check=True)
run('assetver', 'strip')  # снять ?v= у /assets/*.css и *.js: скрипты ниже ищут ссылки без версии
for step in ('blog', 'geo', 'tour', 'intl', 'footer', 'nav', 'toc'):
    run(step)
run('assetver', 'add')  # версия по хешу содержимого: браузер не держит старый файл
