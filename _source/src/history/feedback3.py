"""Third round: residential money model (rent goes straight to the owner; we bill a subscription
at the start of the month plus last month's jobs) and the quality department on the commercial page."""
import os
SRC = os.path.dirname(__file__)
ROOT = os.path.dirname(SRC)
def rd(rel): return open(os.path.join(ROOT, rel)).read()
def wr(rel, s): open(os.path.join(ROOT, rel), 'w').write(s)
def rep(s, a, b, n=1):
    c = s.count(a); assert c == n, (a[:90], c); return s.replace(a, b)

QC_TEXT = 'Отдел качества независимо проверяет, как подрядчик выполнил задачу, до того как отчёт уйдёт вам. Он не связан с исполнителями. Если что-то сделано не так, работа возвращается на доработку.'

# ---------- residential ----------
r = rd('src/residential.body.html')
r = rep(r, 'организуем ремонт и клининг, а каждый месяц переводим вам аренду с отчётом.</p>',
        'организуем ремонт и клининг. Аренда идёт напрямую вам, а мы берём только абонентскую плату и оплату выполненных работ.</p>')
r = rep(r, '<li>Контроль оплаты и ежемесячные выплаты</li>', '<li>Контроль своевременной оплаты аренды жильцами</li>')
r = rep(r, '<li><span class="t-k">05</span><h3>Выплаты</h3><p>Каждый месяц аренда и отчёт на ваш счёт.</p></li>',
        '<li><span class="t-k">05</span><h3>Счёт и отчёт</h3><p>В начале месяца: абонентская плата и работы прошлого месяца.</p></li>')
r = rep(r, '<p>У нас есть независимый отдел качества. Он не связан с исполнителями и проверяет результат до того, как отчёт уйдёт вам. Если что-то сделано не так, работа возвращается на доработку.</p>',
        f'<p>{QC_TEXT}</p>')
r = rep(r, '<span class="eyebrow">Выплаты</span>\n        <h2 class="h2" id="money-h">Аренда приходит вам с отчётом</h2>',
        '<span class="eyebrow">Оплата</span>\n        <h2 class="h2" id="money-h">Аренда идёт напрямую вам</h2>\n        <p class="muted">Мы не принимаем арендную плату за вас. Вы платите нам только абонентскую плату и фактически выполненные работы, раз в месяц, одним счётом с отчётом.</p>')
r = rep(r, """          <li><span>01</span>Жильцы оплачивают аренду</li>
          <li><span>02</span>Мы сверяем поступление</li>
          <li><span>03</span>Удерживаем абонентскую плату и согласованные расходы</li>
          <li><span>04</span>Переводим остаток вам и присылаем отчёт</li>""",
"""          <li><span>01</span>Жильцы платят аренду напрямую вам, мы следим за сроками</li>
          <li><span>02</span>В течение месяца выполняем работы по заявкам</li>
          <li><span>03</span>В начале следующего месяца присылаем один счёт: абонентская плата и работы прошлого месяца</li>
          <li><span>04</span>К счёту прикладываем отчёт: чеки, акты и фото, проверенные отделом качества</li>""")
r = rep(r, '<article class="card statement" data-statement>\n        <div class="st-top"><h3>Квартира, 2 комнаты</h3><span class="meta">Отчёт собственнику<br>Октябрь 2026</span></div>',
        '<article class="card statement" data-statement data-invoice>\n        <div class="st-top"><h3>Квартира, 2 комнаты</h3><span class="meta">Счёт собственнику<br>1 декабря 2026</span></div>')
r = rep(r, """          <li data-v="95000"><span class="what">Аренда за октябрь</span><span class="note">поступила 3 октября</span><span class="sum">+95&nbsp;000&nbsp;₽</span></li>
          <li data-v="-6650"><span class="what">Абонентская плата, 7%</span><span class="note">от полученной аренды, по договору</span><span class="sum minus">−6&nbsp;650&nbsp;₽</span></li>
          <li data-v="-2400"><span class="what">Замена картриджа смесителя</span><span class="note">чек, акт и фото в отчёте</span><span class="sum minus">−2&nbsp;400&nbsp;₽</span></li>""",
"""          <li data-v="6650"><span class="what">Абонентская плата за декабрь</span><span class="note">7% от арендной платы 95&nbsp;000&nbsp;₽</span><span class="sum">6&nbsp;650&nbsp;₽</span></li>
          <li data-v="2400"><span class="what">Замена картриджа смесителя</span><span class="note">работа 14 ноября, чек, акт и фото</span><span class="sum">2&nbsp;400&nbsp;₽</span></li>
          <li data-v="3500"><span class="what">Уборка перед показами</span><span class="note">работа 26 ноября, акт и фото</span><span class="sum">3&nbsp;500&nbsp;₽</span></li>""")
r = rep(r, '<div class="label"><b>Перечислено собственнику</b><span>5 октября</span></div>\n          <div class="amount" data-total>85&nbsp;950&nbsp;₽</div>',
        '<div class="label"><b>К оплате</b><span>до 5 декабря</span></div>\n          <div class="amount" data-total>12&nbsp;550&nbsp;₽</div>')
r = rep(r, '<p class="st-note">Пример расчёта. Процент и лимиты расходов фиксируются в договоре.</p>',
        '<p class="st-note">Пример счёта. Размер абонентской платы и лимит расходов фиксируются в договоре. Аренда в счёт не входит: её жильцы платят вам напрямую.</p>')
r = rep(r, '<p>Процент от фактически полученной арендной платы. Точная ставка зависит от объекта и объёма задач.</p>',
        '<p>Абонентская плата считается от арендной платы объекта и вносится в начале месяца. Точная ставка зависит от объекта и объёма задач.</p>')
r = rep(r, '<div><dt>Абонентская плата</dt><dd><b>5–10% от фактической арендной платы</b><span>С минимальным платежом за объект</span></dd></div>',
        '<div><dt>Абонентская плата</dt><dd><b>5–10% от арендной платы объекта</b><span>В начале месяца, с минимальным платежом за объект</span></dd></div>')
r = rep(r, '<div><dt>Ремонт, клининг, материалы</dt><dd><b>По факту</b><span>С чеками и актами, без скрытой наценки</span></dd></div>',
        '<div><dt>Ремонт, клининг, материалы</dt><dd><b>По факту выполненных работ</b><span>Счётом в начале следующего месяца, с чеками и актами</span></dd></div>')
r = rep(r, '<div><dt>Выплаты</dt><dd><b>Ежемесячно, в дату из договора</b><span>С отчётом о поступлениях и расходах</span></dd></div>',
        '<div><dt>Аренда</dt><dd><b>Жильцы платят напрямую вам</b><span>Мы не принимаем арендную плату, только следим за сроками</span></dd></div>')
r = rep(r, '<details open><summary>Как и когда я получаю деньги?<i aria-hidden="true"></i></summary><p>Раз в месяц, в дату из договора. Мы переводим аренду за вычетом абонентской платы и согласованных расходов и присылаем отчёт: что поступило, что удержано и почему.</p></details>',
        '<details open><summary>Как устроена оплата?<i aria-hidden="true"></i></summary><p>Аренду жильцы платят напрямую вам, мы её не принимаем. В начале месяца вы оплачиваете один счёт: абонентскую плату за текущий месяц и работы, выполненные в прошлом месяце. К счёту прикладываем отчёт с чеками, актами и фото.</p></details>')
wr('src/residential.body.html', r)

# ---------- commercial: quality department ----------
c = rd('src/commercial.body.html')
c = rep(c, '        <div><dt>Старт</dt><dd>Пилот на 1–2 месяца</dd></div>',
        '        <div><dt>Контроль</dt><dd>Отдел качества</dd></div>\n        <div><dt>Старт</dt><dd>Пилот на 1–2 месяца</dd></div>')
c = rep(c, '<div><dt>Вы получите</dt><dd>Фото до и после, акт выполненных работ и запись в истории объекта.</dd></div>',
        '<div><dt>Вы получите</dt><dd>Работу, проверенную отделом качества: фото до и после, акт и запись в истории объекта.</dd></div>')
c = rep(c, '<p>По каждой заявке вы получаете фотоотчёт, акт и запись в истории объекта: что делали, когда, кто и за сколько.</p>',
        '<p>Сначала работу подрядчика проверяет наш независимый отдел качества. Только после этого вы получаете фотоотчёт, акт и запись в истории объекта: что делали, когда, кто и за сколько.</p>')
QC = f"""  <!-- ============ QUALITY (both) ============ -->
  <section class="section" aria-labelledby="qc-h">
    <div class="wrap">
      <div class="sec-head">
        <div>
          <span class="eyebrow">Отдел качества</span>
          <h2 class="h2" id="qc-h">Каждую работу проверяем до отчёта</h2>
        </div>
        <p>{QC_TEXT}</p>
      </div>
      <ol class="qc">
        <li class="card"><span class="qc-k">01</span><h3>Подрядчик выполнил работу</h3><p>Закрывает заявку и прикладывает фото до и после.</p></li>
        <li class="card"><span class="qc-k">02</span><h3>Отдел качества проверяет</h3><p>Сверяет результат с заявкой, фотографиями и выбранным стандартом.</p></li>
        <li class="card"><span class="qc-k">03</span><h3>Вы получаете отчёт</h3><p>Фото, акт и отметка о проверке качества в истории объекта.</p></li>
      </ol>
    </div>
  </section>

  <!-- ============ TERMS (both) ============ -->"""
c = rep(c, '  <!-- ============ TERMS (both) ============ -->', QC)
wr('src/commercial.body.html', c)

# ---------- home & footer ----------
h = rd('src/index.body.html')
h = rep(h, 'Находим жильцов, решаем их вопросы и каждый месяц переводим вам аренду с отчётом.',
        'Находим жильцов, решаем их вопросы и присылаем отчёт. Аренда идёт напрямую вам.')
h = rep(h, '<h3>Деньги с отчётом</h3>\n          <p>Аренда приходит ежемесячно. Каждая строка отчёта подтверждена чеком, актом или фото.</p>',
        '<h3>Прозрачные счета</h3>\n          <p>Каждая строка счёта подтверждена чеком, актом или фото. Работы перед отчётом проверяет отдел качества.</p>')
wr('src/index.body.html', h)
p = rd('src/partials.py')
p = rep(p, '<a href="residential.html#money">Выплаты</a>', '<a href="residential.html#money">Оплата</a>')
wr('src/partials.py', p)

# ---------- statement: an invoice shows plain amounts, no plus/minus ----------
js = rd('assets/site.js')
js = rep(js, "    rows.forEach((li, i) => { li.style.setProperty('--i', i); $('.sum', li).textContent = fmt(Number(li.dataset.v)); });",
         "    const invoice = st.hasAttribute('data-invoice');\n    rows.forEach((li, i) => { li.style.setProperty('--i', i); $('.sum', li).textContent = invoice ? fmtPlain(Number(li.dataset.v)) : fmt(Number(li.dataset.v)); });")
wr('assets/site.js', js)
print('ok')
