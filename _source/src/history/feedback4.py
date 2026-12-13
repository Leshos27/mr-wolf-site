"""Round 4: pricing model per audience, pilot 1–3 objects, quality-control service, one-off services,
"Вопросы и возможности", contact block "Нет нерешаемых вопросов"."""
import os, re
SRC = os.path.dirname(__file__)
ROOT = os.path.dirname(SRC)
def rd(rel): return open(os.path.join(ROOT, rel)).read()
def wr(rel, s): open(os.path.join(ROOT, rel), 'w').write(s)
def rep(s, a, b, n=1):
    c = s.count(a); assert c == n, (a[:100], c); return s.replace(a, b)
def resub(s, pat, new, flags=re.S):
    s2, n = re.subn(pat, lambda m: new, s, count=1, flags=flags); assert n == 1, pat[:80]; return s2

# ---------- shared blocks ----------
QC_SECTION = """  <!-- ============ QUALITY ============ -->
  <section class="section{extra}" id="quality" aria-labelledby="qc-h">
    <div class="wrap">
      <div class="sec-head">
        <div>
          <span class="eyebrow">Контроль качества</span>
          <h2 class="h2" id="qc-h">Независимая служба контроля качества</h2>
        </div>
        <p>Служба контроля качества не зависит от исполнителей. Она проверяет каждую выполненную задачу: всё ли сделано по заявке и по выбранному стандарту. Отчёт уходит вам только после её проверки, а если есть недочёты, работа возвращается подрядчику на доработку.</p>
      </div>
      <ol class="qc">
        <li class="card"><span class="qc-k">01</span><h3>Подрядчик выполнил задачу</h3><p>Закрывает заявку и прикладывает фото до и после.</p></li>
        <li class="card"><span class="qc-k">02</span><h3>Служба контроля качества проверяет</h3><p>Сверяет результат с заявкой, фотографиями и выбранным стандартом.</p></li>
        <li class="card"><span class="qc-k">03</span><h3>Вы получаете проверенный отчёт</h3><p>Фото, акт и отметка о проверке в истории объекта.</p></li>
      </ol>
    </div>
  </section>
"""

def oneoff(items):
    lis = ''.join(f'<li class="card">{x}</li>' for x in items)
    return f"""  <!-- ============ ONE-OFF SERVICES ============ -->
  <section class="section" id="oneoff" aria-labelledby="oneoff-h">
    <div class="wrap">
      <div class="sec-head">
        <div>
          <span class="eyebrow">Без абонемента</span>
          <h2 class="h2" id="oneoff-h">Разовые услуги</h2>
        </div>
        <p>Отдельную работу можно заказать без абонентского обслуживания. Оплата по факту, проверка службой контроля качества и отчёт с фото остаются.</p>
      </div>
      <ul class="oneoff">{lis}</ul>
      <div class="oneoff-foot">
        <p>Здесь самые частые задачи, есть и другие. Если нужной услуги нет в списке, спросите: скорее всего, мы её организуем.</p>
        <a class="btn" href="#contact">Заказать разовую услугу <span class="arr" aria-hidden="true">→</span></a>
      </div>
    </div>
  </section>

"""

FAQ_HEAD_OLD = """        <span class="eyebrow">Вопросы</span>
        <h2 class="h2" id="faq-h">Частые вопросы</h2>
      </div>"""
FAQ_HEAD_NEW = """        <h2 class="h2" id="faq-h">Вопросы и возможности</h2>
        <p class="muted faq-note">Не нашли ответа? Позвоните или напишите нам, разберёмся с любой задачей по объекту.</p>
        <div><a class="btn btn--ghost" href="#contact">Задать вопрос <span class="arr" aria-hidden="true">→</span></a></div>
      </div>"""

def qc_words(s):
    s = s.replace('Работу, проверенную отделом качества:', 'Работу, проверенную службой контроля качества:')
    s = s.replace('проверяет наш независимый отдел качества', 'проверяет наша независимая служба контроля качества')
    s = s.replace('проверенные отделом качества', 'проверенные службой контроля качества')
    s = s.replace('<div><dt>Контроль</dt><dd>Отдел качества</dd></div>', '<div><dt>Контроль</dt><dd>Служба качества</dd></div>')
    s = s.replace('Работы перед отчётом проверяет отдел качества.', 'Каждую работу перед отчётом проверяет служба контроля качества.')
    assert 'тдел качества' not in s and 'тделом качества' not in s, 'leftover'
    return s

# ---------- commercial ----------
c = rd('src/commercial.body.html')
c = rep(c, '<div><dt>Для собственников</dt><dd>5–10% от аренды</dd></div>', '<div><dt>Для собственников</dt><dd>Абонентская плата</dd></div>')
c = rep(c, '<div><dt>Для арендаторов</dt><dd>Абонентская плата</dd></div>', '<div><dt>Для арендаторов</dt><dd>5–10% от аренды</dd></div>')
c = rep(c, 'Поиск арендаторов, переговоры, эксплуатация, выплаты и отчёты.', 'Поиск арендаторов, переговоры, эксплуатация и отчёты.')
c = rep(c, '<li class="card"><b>Контроль платежей</b><span>Следим за поступлением аренды и переводим вам с отчётом.</span></li>',
        '<li class="card"><b>Контроль платежей</b><span>Следим, чтобы арендатор платил вам аренду вовремя.</span></li>')
c = rep(c, '<p>Регулярная работа, ежемесячные выплаты и отчёты по объекту.</p>', '<p>Регулярная работа, один счёт в месяц и отчёты по объекту.</p>')
c = resub(c, r'    <section class="section band-deep" aria-labelledby="money-h">.*?</section>\n', """    <section class="section band-deep" aria-labelledby="money-h">
      <div class="wrap money-grid">
        <div class="money-text">
          <span class="eyebrow">Оплата</span>
          <h2 class="h2" id="money-h">Один счёт в месяц с отчётом</h2>
          <p class="muted">Аренду арендатор платит напрямую вам, мы её не принимаем. Нам вы платите только абонентскую плату и фактически выполненные работы.</p>
          <ol class="flow">
            <li><span>01</span>В начале месяца: абонентская плата за текущий месяц</li>
            <li><span>02</span>В том же счёте: работы, выполненные в прошлом месяце</li>
            <li><span>03</span>К счёту прикладываем чеки, акты и фото</li>
            <li><span>04</span>Каждую работу перед этим проверяет служба контроля качества</li>
          </ol>
        </div>
        <article class="card statement" data-statement data-invoice>
          <div class="st-top"><h3>Помещение под кафе, 120 м²</h3><span class="meta">Счёт собственнику<br>1 декабря 2026</span></div>
          <ul class="st-rows">
            <li data-v="15000"><span class="what">Абонентская плата за декабрь</span><span class="note">фиксированная, по договору</span><span class="sum">15&nbsp;000&nbsp;₽</span></li>
            <li data-v="9500"><span class="what">Плановая очистка жироуловителя</span><span class="note">работа 12 ноября, акт и фото</span><span class="sum">9&nbsp;500&nbsp;₽</span></li>
            <li data-v="4800"><span class="what">Замена доводчика входной двери</span><span class="note">работа 21 ноября, чек и фото</span><span class="sum">4&nbsp;800&nbsp;₽</span></li>
          </ul>
          <div class="st-total">
            <div class="label"><b>К оплате</b><span>до 5 декабря</span></div>
            <div class="amount" data-total>29&nbsp;300&nbsp;₽</div>
          </div>
          <p class="st-note">Пример счёта. Размер абонентской платы и лимит расходов фиксируются в договоре. Аренда в счёт не входит.</p>
        </article>
      </div>
    </section>
""")
c = resub(c, r'  <!-- ============ QUALITY \(both\) ============ -->.*?</section>\n', QC_SECTION.format(extra=''))
c = resub(c, r'<div class="terms2">.*?</article>.*?</article>\n      </div>', """<div class="terms2">
        <article class="card">
          <span class="k">Для собственников помещений</span>
          <div class="fig-text">Абонентская плата<br><span class="muted">+ работы по факту</span></div>
          <dl class="spec">
            <div><dt>Абонентская плата</dt><dd><b>Фиксированная сумма в месяц</b><span>Считаем после знакомства с объектом и задачами. Сдавать помещение для этого не обязательно</span></dd></div>
            <div><dt>Поиск арендатора</dt><dd><b>Оплачивается отдельно</b><span>Разовый платёж за найденного арендатора</span></dd></div>
            <div><dt>Материалы и подрядчики</dt><dd><b>По факту</b><span>Счётом в начале следующего месяца, с чеками и актами</span></dd></div>
            <div><dt>Лимит расходов</dt><dd><b>Согласуем заранее</b><span>Крупные траты только после вашего согласия</span></dd></div>
            <div><dt>Стандарт</dt><dd><b>Оптимальный или Премиальный</b><span>Выбирается один раз до начала работы</span></dd></div>
          </dl>
        </article>
        <article class="card">
          <span class="k">Для арендаторов помещений</span>
          <div class="fig num">5–10%<small>от аренды</small></div>
          <dl class="spec">
            <div><dt>Абонентская плата</dt><dd><b>5–10% от арендной платы помещения</b><span>За одну точку или сеть, ставка зависит от объёма задач</span></dd></div>
            <div><dt>Работы и материалы</dt><dd><b>По факту</b><span>С чеками, актами и фотоотчётом</span></dd></div>
            <div><dt>Мелкие работы</dt><dd><b>Без согласований</b><span>В пределах лимита и выбранного стандарта</span></dd></div>
            <div><dt>Крупные расходы</dt><dd><b>Отдельная смета</b><span>Нестандартные и выходящие за лимит работы</span></dd></div>
            <div><dt>История</dt><dd><b>По каждой точке</b><span>Что делали, когда, кто и за сколько</span></dd></div>
          </dl>
        </article>
      </div>""")
c = rep(c, '  <!-- ============ TERMS (both) ============ -->', oneoff([
    'Уборка после ремонта', 'Жироудаление и чистка вытяжки', 'Мойка окон и фасадов промышленными альпинистами',
    'Мелкий ремонт и покраска', 'Замена замков и доводчиков', 'Вывоз мусора и старой мебели',
    'Подготовка помещения к сдаче', 'Очистка кровли от снега и наледи']) + '  <!-- ============ TERMS (both) ============ -->')
c = rep(c, FAQ_HEAD_OLD, FAQ_HEAD_NEW)
c = rep(c, 'Начать можно с пилота на 3–5 объектах.', 'Начать можно с пилота на 1–3 объектах.')
c = rep(c, 'Собственник, отдельно от ежемесячного вознаграждения за управление.', 'Собственник, отдельно от абонентской платы.')
c = qc_words(c)
wr('src/commercial.body.html', c)

# ---------- residential ----------
r = rd('src/residential.body.html')
r = rep(r, '<div><dt>Абонентская плата</dt><dd>5–10% от аренды</dd></div>', '<div><dt>Стоимость</dt><dd>Абонентская плата</dd></div>')
r = rep(r, '<div><dt>Объекты</dt><dd>Квартиры, дома, дачи</dd></div>', '<div><dt>Объекты</dt><dd>Квартиры, дома, дачи, усадьбы</dd></div>')
r = rep(r, 'Аренда идёт напрямую вам, а мы берём только абонентскую плату и оплату выполненных работ.',
        'Аренда, если объект сдаётся, идёт напрямую вам, а мы берём только абонентскую плату и оплату выполненных работ.')
r = resub(r, r'  <!-- ============ QUALITY ============ -->.*?</section>\n', QC_SECTION.format(extra='" style="padding-top: 0'))
r = rep(r, '<li data-v="6650"><span class="what">Абонентская плата за декабрь</span><span class="note">7% от арендной платы 95&nbsp;000&nbsp;₽</span><span class="sum">6&nbsp;650&nbsp;₽</span></li>',
        '<li data-v="7000"><span class="what">Абонентская плата за декабрь</span><span class="note">фиксированная, по договору</span><span class="sum">7&nbsp;000&nbsp;₽</span></li>')
r = rep(r, '<div class="amount" data-total>12&nbsp;550&nbsp;₽</div>', '<div class="amount" data-total>12&nbsp;900&nbsp;₽</div>')
r = rep(r, '<div class="fig num">5–10%<small>от аренды</small></div>', '<div class="fig-text">Абонентская плата<br><span class="muted">+ работы по факту</span></div>')
r = rep(r, '<p>Абонентская плата считается от арендной платы объекта и вносится в начале месяца. Точная ставка зависит от объекта и объёма задач.</p>',
        '<p>Фиксированная сумма в месяц, вносится в начале месяца. Размер зависит от объекта и объёма задач. Сдавать объект для этого не обязательно.</p>')
r = rep(r, '<div><dt>Абонентская плата</dt><dd><b>5–10% от арендной платы объекта</b><span>В начале месяца, с минимальным платежом за объект</span></dd></div>',
        '<div><dt>Абонентская плата</dt><dd><b>Фиксированная сумма в месяц</b><span>Оплачивается в начале месяца, считаем после знакомства с объектом</span></dd></div>')
r = rep(r, '<div><dt>Сопровождение без сдачи</dt><dd><b>Ежемесячная плата</b><span>Зависит от объекта и частоты визитов</span></dd></div>',
        '<div><dt>Сопровождение без сдачи</dt><dd><b>Та же абонентская плата</b><span>Зависит от объекта и частоты визитов</span></dd></div>')
r = rep(r, '  <!-- ============ TERMS ============ -->', oneoff([
    'Генеральная уборка', 'Уборка после ремонта или выезда жильцов', 'Мастер на час: мелкий ремонт',
    'Сантехника и электрика', 'Сборка мебели и установка техники', 'Мойка окон',
    'Вывоз мусора и старой мебели', 'Консервация дачи или дома на зиму']) + '  <!-- ============ TERMS ============ -->')
r = rep(r, FAQ_HEAD_OLD, FAQ_HEAD_NEW)
r = qc_words(r)
wr('src/residential.body.html', r)

# ---------- home ----------
h = rd('src/index.body.html')
h = rep(h, '<span class="tile-fact">Управление от 5% аренды</span>', '<span class="tile-fact">Абонентское обслуживание</span>')
h = rep(h, '<span class="big metal">5–10%</span>', '<span class="big metal">1 счёт в месяц</span>')
h = rep(h, 'Начните с пилота: <em>3–5 объектов</em> на 1–2 месяца', 'Начните с пилота: <em>1–3 объекта</em> на 1–2 месяца')
h = rep(h, '  <!-- ============ PILOT ============ -->', QC_SECTION.format(extra='') + '\n  <!-- ============ PILOT ============ -->')
h = qc_words(h)
wr('src/index.body.html', h)

# ---------- partials: nav, contact, footer, roles ----------
p = rd('src/partials.py')
p = rep(p, "             '<a href=\"#contact\">Контакты</a>']",
        "             '<a href=\"#quality\">Качество</a>', '<a href=\"#contact\">Контакты</a>']")
p = rep(p, "ROLES = ['Собственник квартиры или дома', 'Собственник коммерческого помещения', 'Арендатор коммерческого помещения', 'Другое']",
        "ROLES = ['Собственник квартиры или дома', 'Собственник коммерческого помещения', 'Арендатор коммерческого помещения', 'Разовая услуга', 'Другое']")
p = rep(p, "def contact(role, title='Расскажите об объекте', text='Перезвоним в рабочее время, уточним детали и предложим формат и стоимость управления.'):",
        "def contact(role, title='Нет нерешаемых вопросов', text='Остались вопросы? Позвоните или напишите в Telegram или WhatsApp. Перезвоним в рабочее время, разберёмся в задаче и предложим формат и стоимость.'):")
p = rep(p, '          <span class="eyebrow">Заявка</span>\n          <h2 class="h2" id="contact-h">', '          <span class="eyebrow">Контакты</span>\n          <h2 class="h2" id="contact-h">')
p = rep(p, '<a href="commercial.html#terms">Условия</a></div>', '<a href="commercial.html#oneoff">Разовые услуги</a><a href="commercial.html#terms">Условия</a></div>')
p = rep(p, '<a href="residential.html#money">Оплата</a><a href="residential.html#terms">Условия</a></div>', '<a href="residential.html#money">Оплата</a><a href="residential.html#oneoff">Разовые услуги</a><a href="residential.html#terms">Условия</a></div>')
p = rep(p, '<div><h4>Компания</h4><a href="index.html">Главная</a><a href="#contact">Заявка</a></div>', '<div><h4>Компания</h4><a href="index.html">Главная</a><a href="index.html#quality">Контроль качества</a><a href="#contact">Контакты</a></div>')
wr('src/partials.py', p)

b = rd('src/build.py')
b = rep(b, "сдача в аренду, эксплуатация, выплаты собственнику с отчётом.", "сдача в аренду, эксплуатация, разовые услуги, независимый контроль качества.")
b = rep(b, "поиск жильцов, заявки, клининг, ежемесячные выплаты собственнику с отчётом.", "поиск жильцов, заявки, клининг, абонентское обслуживание и разовые услуги.")
wr('src/build.py', b)

# ---------- scene: the pilot shows three objects ----------
v = rd('assets/viz.js')
v = resub(v, r"    portfolio: \{ acc: 'com', portfolio: true, items: \[.*?\] \},", """    portfolio: { acc: 'com', portfolio: true, items: [
      B(-4.6, 0.4, 2.6, 2.4, 4.2, { win: [5, 2] }), B(0, -0.4, 3, 2.6, 2.4, { roof: 1.4, win: [1, 2], door: true }),
      B(4.6, 0.4, 2.6, 2.6, 6, { win: [7, 2] }),
    ] },""")
wr('assets/viz.js', v)

# ---------- styles ----------
col = rd('assets/colors.css')
col += """
/* ---------- round 4: one-off services, faq note, text figure in the residential terms ---------- */
.oneoff { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }
.oneoff li { padding: 20px 22px; display: flex; gap: 12px; align-items: baseline; font-size: 1rem; line-height: 1.45; min-height: 96px; }
.oneoff li::after { content: ""; position: absolute; left: 22px; top: 0; width: 28px; height: 2px; background: linear-gradient(90deg, var(--silver-1), var(--acc)); border-radius: 2px; }
.oneoff-foot { display: flex; justify-content: space-between; align-items: center; gap: 24px; flex-wrap: wrap; margin-top: 18px; padding: clamp(20px, 2.6vw, 28px); border-radius: var(--r); border: 1px dashed var(--line-2); }
.oneoff-foot p { color: var(--muted); max-width: 60ch; }
.faq-note { max-width: 34ch; }
.spec-hero .fig-text { font-family: var(--font-display); font-weight: 400; font-size: clamp(2.25rem, 1.4rem + 2.6vw, 3.75rem); line-height: 1.02; letter-spacing: -0.02em;
  background: var(--metal); -webkit-background-clip: text; background-clip: text; color: transparent; }
.spec-hero .fig-text .muted { -webkit-text-fill-color: currentColor; color: var(--muted); font-size: 0.55em; }
.terms2 .fig-text .muted { -webkit-text-fill-color: currentColor; color: var(--muted); }
@media (max-width: 1100px) { .oneoff { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 640px) { .oneoff { grid-template-columns: 1fr; } .oneoff li { min-height: 0; } .oneoff-foot .btn { width: 100%; } }
"""
wr('assets/colors.css', col)

js = rd('assets/site.js')
js = rep(js, "'.qc > li',", "'.qc > li', '.oneoff > li', '.oneoff-foot',")
wr('assets/site.js', js)
print('ok')
