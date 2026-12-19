import os, re, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
import partials as P
import json, html as H
from site_config import SITE, PLACEHOLDERS

SRC = os.path.dirname(__file__)
ROOT = os.path.dirname(SRC)
OUT = sys.argv[1]          # full static site
ART = sys.argv[2]          # artifact staging folder

# name, active menu item, title, description, body class, form role (None = page without the contact form)
PAGES = [
  ('index', 'home', 'управление недвижимостью', 'Управление коммерческой и жилой недвижимостью: сдача в аренду, эксплуатация, разовые услуги, независимый контроль качества.', 'page-home',
   'Собственник квартиры или дома'),
  ('commercial', 'commercial', 'коммерческая недвижимость', 'Управление коммерческими помещениями для собственников и арендаторов: поиск арендаторов, эксплуатация, жироудаление, отчёты.', 'page-commercial',
   'Собственник коммерческого помещения'),
  ('residential', 'residential', 'жилая недвижимость', 'Управление квартирами и загородными домами: поиск жильцов, заявки, клининг, абонентское обслуживание и разовые услуги.', 'page-residential',
   'Собственник квартиры или дома'),
  ('oneoff', 'oneoff', 'разовые услуги', 'Разовые услуги без абонемента: уборка, ремонт, мастер на час, сантехника и электрика, высотные работы, вывоз, ревизия работ сторонних подрядчиков.', 'page-oneoff',
   'Разовая услуга'),
  ('privacy', 'privacy', 'политика обработки персональных данных', 'Политика в отношении обработки персональных данных.', 'page-legal', None),
  ('consent', 'consent', 'согласие на обработку персональных данных', 'Согласие на обработку персональных данных.', 'page-legal', None),
]

def timeline_fix(html):
    def fix(m):
        block = m.group(0)
        block = re.sub(r'<ol class="timeline"([^>]*)>', r'<div class="timeline"\1 role="list">', block)
        block = block.replace('<li>', '<div class="ti" role="listitem">').replace('</li>', '</div>').replace('</ol>', '</div>')
        return block
    return re.sub(r'<ol class="timeline".*?</ol>', fix, html, flags=re.S)

ANALYTICS_OFF = '<p>2.3. Сайт не использует системы веб-аналитики и не устанавливает файлы cookie для отслеживания посетителей.</p>'
ANALYTICS_ON = ('<p>2.3. Сайт использует сервис веб-аналитики Яндекс Метрика (ООО «Яндекс») и файлы cookie, чтобы считать посещения и улучшать сайт. '
                'Метрика получает технические данные: сведения о браузере и устройстве, IP-адрес, просмотренные страницы и действия на сайте. '
                'Метрика включается только после того, как вы нажмёте «Принять» в уведомлении о cookie. Отказаться можно в том же уведомлении '
                'или удалив cookie в настройках браузера.</p>')
FOOT_OPERATOR = ', '.join(x for x in (SITE.get('OPERATOR_SHORT', ''), ('ИНН ' + SITE['OPERATOR_INN']) if SITE.get('OPERATOR_INN') else '') if x)
VERIFY = f'<meta name="yandex-verification" content="{H.escape(SITE["YANDEX_VERIFICATION"])}">\n' if SITE.get('YANDEX_VERIFICATION') else ''

# Optional blocks: <!--IF:KEY-->shown when SITE[KEY] is set<!--ELSE:KEY-->otherwise<!--/IF:KEY-->  (ELSE part is optional)
SITE.setdefault('PHONE_TEL', re.sub(r'[^\d+]', '', SITE.get('PHONE', '')))
def cond(html):
    def pick(m):
        yes, _, no = m.group(2).partition(f'<!--ELSE:{m.group(1)}-->')
        return yes if SITE.get(m.group(1)) else no
    while True:  # repeat for nested blocks
        out = re.sub(r'<!--IF:([A-Z_]+)-->(.*?)<!--/IF:\1-->', pick, html, flags=re.S)
        if out == html: return out
        html = out
if not SITE.get('ONEOFF_CATALOG'):
    PAGES[3] = PAGES[3][:3] + ('Разовые услуги без абонемента: оперативно решаем практически любую задачу по квартире, дому, даче или коммерческому помещению. Позвоните или оставьте заявку.',) + PAGES[3][4:]

os.makedirs(OUT, exist_ok=True); os.makedirs(ART, exist_ok=True)
for name, active, title, desc, body, role in PAGES:
    main = open(os.path.join(SRC, f'{name}.body.html')).read()
    main = cond(main)
    main = main.replace('{{ANALYTICS_TEXT}}', ANALYTICS_ON if SITE.get('METRIKA_ID') else ANALYTICS_OFF)
    missing = []
    def fill(m):
        k = m.group(1); v = SITE.get(k, '')
        if v: return H.escape(v)
        missing.append(k); return f'<mark class="todo">[{PLACEHOLDERS.get(k, k)}]</mark>'
    main = re.sub(r'\{\{([A-Z_]+)\}\}', fill, main)
    main = main.replace('<!--DRAFT-->', '<p class="legal-draft">Черновик. Реквизиты оператора ещё не заполнены, перед запуском текст нужно проверить с юристом.</p>' if missing else '')
    local = role is not None
    html = (P.HEAD.format(title=title, desc=desc, body=body) + P.header(active, local) + timeline_fix(main)
            + (P.contact(role) if local else '') + '</main>\n' + P.footer(local))
    html = html.replace('<span data-operator></span>', f'<span>{H.escape(FOOT_OPERATOR)}</span>')
    if VERIFY and name == 'index':
        html = html.replace('<link rel="icon"', VERIFY + '<link rel="icon"', 1)
    if SITE.get('DOMAIN'):
        url = f"https://{SITE['DOMAIN']}/" + ('' if name == 'index' else f'{name}.html')
        html = html.replace('<link rel="icon"', f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n<link rel="icon"', 1)
    open(os.path.join(OUT, f'{name}.html'), 'w').write(html)
    if name == 'index':
        head = html.split('<head>', 1)[1].split('</head>', 1)[0]
        head = re.sub(r'<meta charset[^>]*>\n|<meta name="viewport"[^>]*>\n', '', head)
        b = html[html.index('<body'):]
        b = b[b.index('>') + 1:].rsplit('</body>', 1)[0]
        art = head.strip() + f'\n<script>document.body && document.body.classList.add("{body}");</script>\n' + b
        open(os.path.join(ART, 'index.html'), 'w').write(art)
    else:
        open(os.path.join(ART, f'{name}.html'), 'w').write(html)

for d in (OUT, ART):
    if os.path.exists(os.path.join(d, 'assets')):
        shutil.rmtree(os.path.join(d, 'assets'))
    shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(d, 'assets'), ignore=shutil.ignore_patterns('img'))
PUBLIC = {k: SITE[k] for k in ('BRAND', 'PHONE', 'TELEGRAM', 'WHATSAPP', 'EMAIL', 'HOURS', 'CITY', 'FORM_ENDPOINT', 'METRIKA_ID')}
if SITE.get('DOMAIN'):
    base = f"https://{SITE['DOMAIN']}/"
    pages = [base] + [base + f'{n}.html' for n in ('commercial', 'residential', 'oneoff', 'privacy', 'consent')]
    with open(os.path.join(OUT, 'sitemap.xml'), 'w') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + ''.join(f'  <url><loc>{u}</loc></url>\n' for u in pages) + '</urlset>\n')
    with open(os.path.join(OUT, 'robots.txt'), 'w') as f:
        f.write(f'User-agent: *\nDisallow: /form.php\nDisallow: /form-config.php\n\nSitemap: {base}sitemap.xml\n')
for d in (OUT, ART):
    with open(os.path.join(d, 'assets', 'config.js'), 'w') as f:
        f.write('/* Generated from src/site_config.py */\nwindow.SITE_CONFIG = ' + json.dumps(PUBLIC, ensure_ascii=False, indent=2) + ';\n')
print('built', OUT, ART)
