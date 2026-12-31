HEAD = """<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Mr. Wolf — {title}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0A0B0D">
<meta property="og:type" content="website">
<meta property="og:locale" content="ru_RU">
<meta property="og:title" content="Mr. Wolf — {title}">
<meta property="og:description" content="{desc}">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/manrope-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css">
<link rel="stylesheet" href="assets/colors.css">
<script>document.documentElement.classList.add('js')</script>
</head>
<body class="{body}">
<a class="skip" href="#main">Перейти к содержанию</a>
"""

def header(active, local=True):
    """local=False for pages without their own quality/contact sections (legal pages)."""
    pre = '' if local else 'index.html'
    def a(href, key, label):
        cur = ' aria-current="page"' if key == active else ''
        return f'<a href="{href}"{cur}>{label}</a>'
    links = [a('commercial.html', 'commercial', 'Коммерческая'), a('residential.html', 'residential', 'Жилая'), a('oneoff.html', 'oneoff', 'Разовые услуги'),
             '<a href="index.html#quality">Качество</a>', a('about.html', 'about', 'О компании'), f'<a href="{pre}#contact">Контакты</a>']
    nav = '\n      '.join(links)
    return f"""<header class="site-head" id="head">
  <div class="wrap head-row">
    <a class="brand" href="index.html" aria-label="На главную"><span class="brand-name" data-brand>Mr. Wolf</span><span class="brand-sub">Personal Estate &amp; Life Management</span></a>
    <nav class="nav" aria-label="Разделы">
      {nav}
    </nav>
    <a class="btn btn--sm head-cta" href="{pre}#contact">Получить расчёт</a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="mobile-menu"><span class="bars" aria-hidden="true"></span><span data-menu-label>Меню</span></button>
  </div>
</header>
<div class="mobile-menu" id="mobile-menu" hidden>
  <a href="index.html">Главная</a>
  {nav.replace(chr(10) + '      ', chr(10) + '  ')}
  <a class="btn" href="{pre}#contact">Получить расчёт</a>
</div>
"""

ROLES = ['Собственник квартиры или дома', 'Собственник коммерческого помещения', 'Арендатор коммерческого помещения', 'Разовая услуга', 'Ревизия работ подрядчика', 'Другое']

# Contact rows are filled from CONFIG in assets/site.js; until then the placeholder text stays.
CONTACT_LINES = """          <dl class="contact-lines">
            <div><dt>Телефон</dt><dd><a data-contact="phone">Номер добавим при запуске</a></dd></div>
<!--IF:TELEGRAM-->            <div><dt>Telegram</dt><dd><a data-contact="telegram">Добавим при запуске</a></dd></div>
<!--/IF:TELEGRAM--><!--IF:WHATSAPP-->            <div><dt>WhatsApp</dt><dd><a data-contact="whatsapp">Добавим при запуске</a></dd></div>
<!--/IF:WHATSAPP-->            <div><dt>Почта</dt><dd><a data-contact="email">Добавим при запуске</a></dd></div>
            <div><dt>Где работаем</dt><dd><span data-contact="city">Москва и Московская область</span></dd></div>
            <div data-contact-row="hours"><dt>Часы работы</dt><dd><span data-contact="hours">Добавим при запуске</span></dd></div>
          </dl>"""

def contact(role, title='Нет нерешаемых вопросов', text='Остались вопросы? <!--IF:MESSENGERS-->Позвоните или напишите в мессенджер.<!--ELSE:MESSENGERS-->Позвоните или оставьте заявку.<!--/IF:MESSENGERS--> Перезвоним в рабочее время, разберёмся в задаче и предложим формат и стоимость.'):
    opts = '\n            '.join(f'<option{" selected" if r == role else ""}>{r}</option>' for r in ROLES)
    return f"""  <section class="section" id="contact" aria-labelledby="contact-h">
    <div class="wrap">
      <div class="card contact-card">
        <div class="contact-text">
          <span class="eyebrow">Контакты</span>
          <h2 class="h2" id="contact-h">{title}</h2>
          <p class="lead">{text}</p>
{CONTACT_LINES}
        </div>
        <form class="form" data-form novalidate>
          <div class="field"><label for="f-name">Как к вам обращаться</label><input id="f-name" class="ym-disable-keys" name="name" type="text" autocomplete="name" maxlength="80" required><span class="err" data-err="name"></span></div>
          <div class="field"><label for="f-contact">Телефон или Telegram</label><input id="f-contact" class="ym-disable-keys" name="contact" type="text" autocomplete="tel" maxlength="80" required><span class="err" data-err="contact"></span></div>
          <div class="field"><label for="f-role">Кто вы</label>
            <select id="f-role" name="role">
            {opts}
            </select>
          </div>
          <div class="field"><label for="f-msg">Коротко об объекте и задаче</label><textarea id="f-msg" class="ym-disable-keys" name="msg" rows="4" maxlength="2000"></textarea></div>
          <div class="hp" aria-hidden="true"><label for="f-company">Компания</label><input id="f-company" name="company" type="text" tabindex="-1" autocomplete="off"></div>
          <div class="field field--check">
            <label class="check" for="f-consent"><input id="f-consent" name="consent" type="checkbox" required><span>Я даю <a href="consent.html" target="_blank" rel="noopener">согласие на обработку персональных данных</a> и ознакомлен(а) с <a href="privacy.html" target="_blank" rel="noopener">политикой обработки персональных данных</a></span></label>
            <span class="err" data-err="consent"></span>
          </div>
          <button class="btn" type="submit" data-submit>Получить расчёт <span class="arr" aria-hidden="true">→</span></button>
          <p class="form-status" data-status role="status"></p>
        </form>
      </div>
    </div>
  </section>
"""

# Mobile: a request button that stays at the bottom of the screen (pages with the form only).
# {{PHONE_TEL}} / IF:PHONE are resolved by build.py.
MOBILE_CTA = """<div class="m-cta" data-mcta>
  <a class="btn" href="#contact">Оставить заявку <span class="arr" aria-hidden="true">→</span></a><!--IF:PHONE--><a class="btn btn--ghost m-call" href="tel:{{PHONE_TEL}}" aria-label="Позвонить"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1l-2.3 2.2z"/></svg></a><!--/IF:PHONE-->
</div>
"""

def footer(local=True):
    pre = '' if local else 'index.html'
    return f"""<footer class="foot">
  <div class="wrap">
    <div class="foot-mark" data-brand data-fit aria-hidden="true">Mr. Wolf</div>
    <div class="foot-grid">
      <div class="foot-brand">
        <span class="brand-name" data-brand>Mr. Wolf</span>
        <p>Управление коммерческой и жилой недвижимостью в Москве и Московской области.</p>
        <p class="foot-contacts"><span data-contact="city"></span><a data-contact="phone"></a><a data-contact="email"></a></p>
      </div>
      <nav class="foot-nav" aria-label="Разделы в подвале">
        <div><h4>Коммерческая</h4><a href="commercial.html#owner">Собственникам</a><a href="commercial.html#tenant">Арендаторам</a><a href="commercial.html#oneoff">Разовые услуги</a><a href="commercial.html#terms">Условия</a></div>
        <div><h4>Жилая</h4><a href="residential.html">Сдача под ключ</a><a href="residential.html#money">Оплата</a><a href="residential.html#oneoff">Разовые услуги</a><a href="residential.html#terms">Условия</a></div>
        <div><h4>Компания</h4><a href="about.html">О компании</a><a href="index.html">Главная</a><a href="oneoff.html">Разовые услуги</a><a href="index.html#quality">Контроль качества</a><a href="{pre}#contact">Контакты</a></div>
        <div><h4>Услуги</h4><!--SERVICE_LINKS--></div>
      </nav>
    </div>
    <div class="legal"><span>© <span data-year>2026</span> <span data-brand>Mr. Wolf</span> · <span data-operator></span></span><span class="legal-links"><a href="privacy.html">Политика обработки персональных данных</a><a href="consent.html">Согласие на обработку персональных данных</a></span></div>
  </div>
</footer>
{MOBILE_CTA if local else ''}<script src="assets/config.js"></script>
<script src="assets/viz.js"></script>
<script src="assets/site.js"></script>
</body>
</html>
"""
