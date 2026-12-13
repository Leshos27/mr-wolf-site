import os, re
SRC = os.path.dirname(__file__)
ROOT = os.path.dirname(SRC)

def fig(name):
    return re.compile(r'<figure class="photo"><img src="assets/img/' + name + r'\.jpg"[^>]*></figure>')

def sub1(s, pat, rep):
    s2, n = pat.subn(lambda m: rep, s, count=1)
    assert n == 1, (pat.pattern, n)
    return s2

def patch_file(rel, steps):
    p = os.path.join(SRC, rel); s = open(p).read()
    for kind, a, b in steps:
        if kind == 'fig':
            s = sub1(s, fig(a), b)
        else:
            assert s.count(a) == 1, (rel, a[:60], s.count(a)); s = s.replace(a, b)
    open(p, 'w').write(s)

V = lambda scene, extra='', cls='viz': f'<div class="{cls}" data-scene="{scene}"{extra}></div>'

patch_file('index.body.html', [
    ('fig', 'kitchen', V('commercial', ' data-cy="0.4" data-zoom="0.95"')),
    ('fig', 'house', V('residential', ' data-cy="0.42"')),
    ('fig', 'key', V('portfolio', ' data-cy="0.52" data-zoom="1.05"', 'viz vizbox')),
])

OBJ_OLD = re.compile(r'<div class="objects">.*?\n      </div>\n', re.S)
OBJ_NEW = '''<div class="objects">
        <div class="obj">''' + V('cafe', ' data-cy="0.4"') + '''<div><b>Кафе и рестораны</b><span>Жироудаление, вытяжка, сантехника, клининг кухни</span></div></div>
        <div class="obj">''' + V('shop', ' data-cy="0.4"') + '''<div><b>Магазины и салоны</b><span>Витрины, двери, освещение</span></div></div>
        <div class="obj">''' + V('warehouse', ' data-cy="0.42"') + '''<div><b>Склады и ПВЗ</b><span>Ворота, свет, уборка, профилактика</span></div></div>
        <div class="obj">''' + V('office', ' data-cy="0.4"') + '''<div><b>Офисы</b><span>Заявки сотрудников, ремонт, уборка</span></div></div>
      </div>
'''
p = os.path.join(SRC, 'commercial.body.html'); s = open(p).read()
s, n = OBJ_OLD.subn(lambda m: OBJ_NEW, s, count=1); assert n == 1
open(p, 'w').write(s)
patch_file('commercial.body.html', [
    ('fig', 'kitchen', V('commercial', ' data-cx="0.73" data-cy="0.5" data-cxm="0.5" data-cym="0.3" data-zoom="1.05"')),
    ('fig', 'cleaning', V('network', ' data-cy="0.5" data-zoom="1.1"', 'viz vizbox')),
    ('fig', 'house', V('residential', ' data-cx="0.74" data-cy="0.52" data-cxm="0.6" data-zoom="0.9"')),
])
patch_file('residential.body.html', [
    ('fig', 'house', V('residential', ' data-cx="0.73" data-cy="0.5" data-cxm="0.5" data-cym="0.3" data-zoom="1.05"')),
    ('fig', 'key', V('house', ' data-cy="0.5" data-zoom="1.05"', 'viz vizbox')),
    ('fig', 'kitchen', V('commercial', ' data-cx="0.74" data-cy="0.55" data-cxm="0.6" data-zoom="0.85"')),
])
patch_file('partials.py', [
    ('str', '<script src="assets/site.js"></script>', '<script src="assets/viz.js"></script>\n<script src="assets/site.js"></script>'),
    ('str', '    <p class="credits">Фотографии via Wikimedia Commons, показаны в ч/б: {cred}.</p>\n', ''),
])
patch_file('build.py', [
    ('str', "shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(d, 'assets'))", "shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(d, 'assets'), ignore=shutil.ignore_patterns('img'))"),
])
print('ok')
