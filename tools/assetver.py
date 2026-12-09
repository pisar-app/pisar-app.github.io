# Версия у ссылок на свои стили и скрипты: /assets/site.css?v=<8 знаков хеша содержимого>.
# Браузер держит старый файл без версии; с версией после каждой правки берёт новый.
# build.py зовёт «strip» первым (остальные скрипты ищут ссылки без версии) и «add» последним.
# Запуск: python3 tools/assetver.py . add|strip   (всё сразу: python3 tools/build.py)
import sys, os, re, hashlib

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'add'
REF = re.compile(r'((?:href|src)="/assets/([\w.-]+\.(?:css|js)))(?:\?v=[0-9a-f]+)?"')
SKIP = {'.git', '.worktrees', 'tools', 'node_modules'}


def ver(name, cache={}):
    if name not in cache:
        p = os.path.join(ROOT, 'assets', name)
        cache[name] = hashlib.sha256(open(p, 'rb').read()).hexdigest()[:8] if os.path.exists(p) else None
    return cache[name]


def fix(m):
    v = ver(m.group(2)) if MODE == 'add' else None
    return f'{m.group(1)}?v={v}"' if v else f'{m.group(1)}"'


n = 0
for d, dirs, files in os.walk(ROOT):
    dirs[:] = [x for x in dirs if x not in SKIP]
    for f in files:
        if not f.endswith('.html'):
            continue
        p = os.path.join(d, f)
        s0 = open(p, encoding='utf-8').read()
        s = REF.sub(fix, s0)
        if s != s0:
            open(p, 'w', encoding='utf-8').write(s); n += 1
print('assetver', MODE, n)
