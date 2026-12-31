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
  ('index', 'home', 'персональное управление недвижимостью', 'Управление коммерческой и жилой недвижимостью: сдача в аренду, эксплуатация, разовые услуги, независимый контроль качества.', 'page-home',
   'Собственник квартиры или дома'),
  ('commercial', 'commercial', 'коммерческая недвижимость', 'Управление коммерческими помещениями для собственников и арендаторов: поиск арендаторов, эксплуатация, жироудаление, отчёты.', 'page-commercial',
   'Собственник коммерческого помещения'),
  ('residential', 'residential', 'жилая недвижимость', 'Управление квартирами и загородными домами: поиск жильцов, заявки, клининг, абонентское обслуживание и разовые услуги.', 'page-residential',
   'Собственник квартиры или дома'),
  ('oneoff', 'oneoff', 'разовые услуги', 'Разовые услуги без абонемента: уборка, ремонт, мастер на час, сантехника и электрика, высотные работы, вывоз, ревизия работ сторонних подрядчиков.', 'page-oneoff',
   'Разовая услуга'),
  ('about', 'about', 'о компании', 'Mr. Wolf — управление коммерческой и жилой недвижимостью в Москве и Московской области. Откуда мы и во что верим.', 'page-about',
   'Другое'),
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
SITE.setdefault('MESSENGERS', 'yes' if SITE.get('TELEGRAM') or SITE.get('WHATSAPP') else '')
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

import services as S
BASE = f"https://{SITE['DOMAIN']}/" if SITE.get('DOMAIN') else ''
JOBS = [dict(name=n, active=a, title=t, desc=d, body=b, role=r) for n, a, t, d, b, r in PAGES]
for s in S.SERVICES:
    href, dname, bcls, active = S.DIRS[s['dir']]
    JOBS.append(dict(name=s['slug'], active=active, title=s['title'], desc=s['desc'], body=bcls + ' page-service', role=s['role'],
                     main=S.render(s), crumbs=[(dname, href), (s['h1'], s['slug'] + '.html')], service=s['h1']))
JOBS.append(dict(name='404', active=None, title='страница не найдена', desc='Такой страницы нет. Перейдите на главную или в нужный раздел.',
                 body='page-oneoff page-404', role=None, noindex=True))
CRUMBS = {'commercial': [('Коммерческая недвижимость', 'commercial.html')], 'residential': [('Жилая недвижимость', 'residential.html')],
          'oneoff': [('Разовые услуги', 'oneoff.html')], 'about': [('О компании', 'about.html')], 'privacy': [('Политика обработки персональных данных', 'privacy.html')],
          'consent': [('Согласие на обработку персональных данных', 'consent.html')]}
SERVICE_OF = {'commercial': 'Управление коммерческой недвижимостью', 'residential': 'Управление жилой недвижимостью', 'oneoff': 'Разовые услуги по недвижимости'}
OG_OF = {'page-commercial': 'og-commercial.jpg', 'page-residential': 'og-residential.jpg'}
AREA = [{'@type': 'City', 'name': 'Москва'}, {'@type': 'AdministrativeArea', 'name': 'Московская область'}]
SERVICE_LINKS = ''.join(f'<a href="{x["slug"]}.html">{x["short"]}</a>' for x in S.SERVICES)

def strip_tags(t): return H.unescape(re.sub(r'<[^>]+>', '', t)).strip()

def schema(job, main, url):
    # Schema.org JSON-LD: who we are, where the page sits, what service it describes, its FAQ
    org = {'@type': 'Organization', '@id': BASE + '#org', 'name': SITE['BRAND'], 'url': BASE, 'areaServed': AREA,
           'image': BASE + 'assets/og.jpg'}
    if SITE.get('EMAIL'): org['email'] = SITE['EMAIL']
    if SITE.get('PHONE'): org['telephone'] = SITE['PHONE']
    graph = []
    if job['name'] == 'index':
        graph += [org, {'@type': 'WebSite', '@id': BASE + '#site', 'url': BASE, 'name': SITE['BRAND'], 'inLanguage': 'ru', 'publisher': {'@id': BASE + '#org'}}]
    else:
        crumbs = [('Главная', '')] + job.get('crumbs', CRUMBS.get(job['name'], []))
        graph.append({'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i, 'name': n, 'item': BASE + h} for i, (n, h) in enumerate(crumbs, 1)]})
        name = job.get('service') or SERVICE_OF.get(job['name'])
        if name:
            graph.append({'@type': 'Service', 'name': name, 'description': job['desc'], 'url': url, 'areaServed': AREA,
                          'provider': {'@type': 'Organization', '@id': BASE + '#org', 'name': SITE['BRAND'], 'url': BASE}})
    qa = re.findall(r'<summary>(.*?)<i aria-hidden="true"></i></summary><p>(.*?)</p></details>', main, flags=re.S)
    if qa:
        graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': strip_tags(q),
                      'acceptedAnswer': {'@type': 'Answer', 'text': strip_tags(a)}} for q, a in qa]})
    data = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=1).replace('</', '<\\/')
    return f'<script type="application/ld+json">\n{data}\n</script>\n'

os.makedirs(OUT, exist_ok=True); os.makedirs(ART, exist_ok=True)
for job in JOBS:
    name, active, title, desc, body, role = (job[k] for k in ('name', 'active', 'title', 'desc', 'body', 'role'))
    main = job.get('main') or open(os.path.join(SRC, f'{name}.body.html')).read()
    main = main.replace('<!--SERVICE_LINKS-->', SERVICE_LINKS)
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
    html = cond(html).replace('{{PHONE_TEL}}', H.escape(SITE['PHONE_TEL']))
    html = html.replace('<span data-operator></span>', f'<span>{H.escape(FOOT_OPERATOR)}</span>')
    html = html.replace('<!--SERVICE_LINKS-->', SERVICE_LINKS)
    # one address for the home page: links point to ./ instead of index.html
    html = re.sub(r'href="index\.html(#[^"]*)?"', lambda m: f'href="./{m.group(1) or ""}"', html)
    if VERIFY and name == 'index':
        html = html.replace('<link rel="icon"', VERIFY + '<link rel="icon"', 1)
    if BASE and not job.get('noindex'):
        url = BASE + ('' if name == 'index' else f'{name}.html')
        og = BASE + 'assets/' + next((v for k, v in OG_OF.items() if k in body), 'og.jpg')
        html = html.replace('<link rel="icon"', f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n'
                            f'<meta property="og:site_name" content="{H.escape(SITE["BRAND"])}">\n<meta property="og:image" content="{og}">\n'
                            '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
                            '<meta name="twitter:card" content="summary_large_image">\n<link rel="icon"', 1)
        html = html.replace('</head>', schema(job, main, url) + '</head>', 1)
    if job.get('noindex'):
        # 404 is served at any address, so every relative link must start from the site root
        html = html.replace('<link rel="icon"', '<meta name="robots" content="noindex">\n<link rel="icon"', 1)
        html = re.sub(r'(href|src)="(?!https?:|#|/|mailto:|tel:|data:)(?:\./)?([^"]*)"', r'\1="/\2"', html)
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
    pages = [base] + [base + f'{n}.html' for n in ('commercial', 'residential', 'oneoff')] + [base + f'{x["slug"]}.html' for x in S.SERVICES] + [base + 'about.html'] + [base + f'{n}.html' for n in ('privacy', 'consent')]
    with open(os.path.join(OUT, 'sitemap.xml'), 'w') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + ''.join(f'  <url><loc>{u}</loc></url>\n' for u in pages) + '</urlset>\n')
    with open(os.path.join(OUT, 'robots.txt'), 'w') as f:
        f.write(f'User-agent: *\nDisallow: /form.php\nDisallow: /form-config.php\n\nSitemap: {base}sitemap.xml\n')
for d in (OUT, ART):
    with open(os.path.join(d, 'assets', 'config.js'), 'w') as f:
        f.write('/* Generated from src/site_config.py */\nwindow.SITE_CONFIG = ' + json.dumps(PUBLIC, ensure_ascii=False, indent=2) + ';\n')
# Cache busting: the host tells browsers to keep CSS/JS for a year, so every build stamps their URLs with a content hash
import hashlib
def stamp(d):
    tags = {}
    for f in ('site.css', 'colors.css', 'config.js', 'viz.js', 'site.js'):
        fp = os.path.join(d, 'assets', f)
        if os.path.exists(fp): tags[f] = hashlib.md5(open(fp, 'rb').read()).hexdigest()[:10]
    for f in os.listdir(d):
        if not f.endswith('.html') or f.startswith('yandex_'): continue
        fp = os.path.join(d, f); h = open(fp).read()
        h = re.sub(r'((?:href|src)="/?assets/)(site\.css|colors\.css|config\.js|viz\.js|site\.js)(?:\?v=[0-9a-f]+)?"',
                   lambda m: f'{m.group(1)}{m.group(2)}?v={tags[m.group(2)]}"', h)
        open(fp, 'w').write(h)
for d in (OUT, ART): stamp(d)
print('built', OUT, ART)
