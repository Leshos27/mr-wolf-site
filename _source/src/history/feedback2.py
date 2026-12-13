"""Second round of client edits: wording, standards, expandable commercial objects,
residential objects, quality control block, new scenes."""
import os, re
SRC = os.path.dirname(__file__)
ROOT = os.path.dirname(SRC)
def rd(rel): return open(os.path.join(ROOT, rel)).read()
def wr(rel, s): open(os.path.join(ROOT, rel), 'w').write(s)
def rep(s, a, b, n=1):
    c = s.count(a); assert c == n, (a[:90], c); return s.replace(a, b)

# ---------- standards: Эконом -> Оптимальный, Оптимальный -> Премиальный ----------
def rename_std(s):
    s = s.replace('Оптимальн', '\x00')
    s = s.replace('Эконом', 'Оптимальный')
    s = s.replace('\x00ого', 'Премиального').replace('\x00ый', 'Премиальный')
    assert '\x00' not in s
    return s
for f in ('src/commercial.body.html', 'src/residential.body.html', 'src/index.body.html', 'assets/site.js'):
    wr(f, rename_std(rd(f)))

# standard choice goes first; "what happened" is marked as examples
def swap_picker(s):
    pat = re.compile(r'(<div class="picker" data-picker>\s*)(<fieldset>\s*<legend>Что случилось</legend>.*?</fieldset>)(\s*)(<fieldset>\s*<legend>Ваш стандарт</legend>.*?</fieldset>)', re.S)
    s, n = pat.subn(lambda m: m.group(1) + m.group(4) + m.group(3) + m.group(2).replace('<legend>Что случилось</legend>', '<legend>Что случилось <span class="legend-note">(примеры)</span></legend>'), s)
    assert n == 1, n
    return s

# ---------- commercial ----------
c = rd('src/commercial.body.html')
c = swap_picker(c)
c = rep(c, '<div><dt>Собственникам</dt><dd>5–10% от аренды</dd></div>', '<div><dt>Для собственников</dt><dd>5–10% от аренды</dd></div>')
c = rep(c, '<div><dt>Арендаторам</dt><dd>Абонентская плата</dd></div>', '<div><dt>Для арендаторов</dt><dd>Абонентская плата</dd></div>')
c = rep(c, '<span class="k">Собственнику помещения</span>\n          <div class="fig num">', '<span class="k">Для собственников помещений</span>\n          <div class="fig num">')
c = rep(c, '<span class="k">Арендатору помещения</span>\n          <div class="fig-text">', '<span class="k">Для арендаторов помещений</span>\n          <div class="fig-text">')
c = rep(c, '<h2 class="h2" id="faq-h">Вопросы и границы</h2>', '<h2 class="h2" id="faq-h">Частые вопросы</h2>')

OBJ = [
  ('cafe', 'Кафе и рестораны', '1.5', '1.25', ['Жироудаление: жироуловители, зонты, вентканалы', 'Вытяжка и вентиляция кухни', 'Сантехника и засоры', 'Электрика и освещение зала', 'Клининг кухни и зала', 'Дезинсекция и дератизация']),
  ('shop', 'Магазины и шоурумы', '1.3', '1.1', ['Мойка витрин и вывесок', 'Двери, замки, рольставни', 'Освещение и электрика', 'Поддерживающая уборка зала', 'Мелкий ремонт торгового зала', 'Обслуживание кондиционеров']),
  ('salon', 'Салоны красоты и студии', '1.45', '1.2', ['Сантехника у моек и раковин', 'Электрика под оборудование', 'Кондиционеры и вентиляция', 'Клининг рабочих зон', 'Мелкий ремонт и покраска', 'Двери и замки']),
  ('office', 'Офисы и бизнес-центры', '1.15', '1', ['Промышленный альпинизм: мойка окон и фасадов', 'Поддерживающая и генеральная уборка', 'Кондиционеры и вентиляция', 'Электрика и освещение', 'Мебель, двери, мелкий ремонт', 'Заявки сотрудников в одном окне']),
  ('warehouse', 'Склады и ПВЗ', '1.4', '1.15', ['Ворота, рольставни, шлагбаумы', 'Освещение складов', 'Уборка и вывоз мусора', 'Очистка кровли от снега и наледи', 'Мелкий ремонт и покраска', 'Плановая профилактика']),
  ('clinic', 'Медицинские центры', '1.3', '1.1', ['Сантехника и электрика', 'Вентиляция и кондиционеры', 'Регулярный клининг', 'Мелкий ремонт кабинетов', 'Двери, замки, мебель', 'Плановая профилактика']),
  ('fitness', 'Фитнес-клубы и студии', '1.25', '1.05', ['Душевые и сантехника', 'Вентиляция и кондиционеры', 'Уборка залов и раздевалок', 'Освещение и электрика', 'Шкафчики, двери, мелкий ремонт', 'Плановая профилактика']),
  ('factory', 'Производство и автосервисы', '1.2', '1', ['Ворота и электрика', 'Вытяжка и вентиляция', 'Уборка цехов и территории', 'Вывоз мусора', 'Промышленный альпинизм: кровля и фасады', 'Плановая профилактика']),
]
def card(i, o):
    key, title, z, zm, items = o
    is_open = i == 0
    li = ''.join(f'<li>{x}</li>' for x in items)
    return (f'          <article class="obj2{" is-open" if is_open else ""}" data-obj>'
            f'<div class="viz" data-scene="{key}" data-cy="0.34" data-zoom="{z}" data-cym="0.36" data-zoomm="{zm}"></div>'
            f'<button class="obj2-head" type="button" aria-expanded="{"true" if is_open else "false"}" aria-controls="o-{key}"><b>{title}</b><i aria-hidden="true"></i></button>'
            f'<ul class="obj2-list" id="o-{key}">{li}</ul></article>\n')
rows = ''.join('        <div class="obj-row">\n' + ''.join(card(i + r * 4, OBJ[i + r * 4]) for i in range(4)) + '        </div>\n' for r in range(2))
new_objects = '<div class="objects2" data-objects>\n' + rows + '      </div>\n'
c, n = re.subn(r'<div class="objects">.*?\n      </div>\n', lambda m: new_objects, c, count=1, flags=re.S); assert n == 1
c = rep(c, 'Одно помещение или сеть точек ведём по одной системе: общий контакт, единая история работ и понятная отчётность.',
        'Нажмите на тип помещения, чтобы увидеть, что мы чаще всего делаем на таких объектах. Одно помещение или сеть точек ведём по одной системе.')
wr('src/commercial.body.html', c)

# ---------- residential ----------
r = rd('src/residential.body.html')
r = swap_picker(r)
r = rep(r, """        <div><dt>Вознаграждение</dt><dd>5–10% от аренды</dd></div>
        <div><dt>Выплаты</dt><dd>Каждый месяц</dd></div>
        <div><dt>Отчёт</dt><dd>Фото, акты, чеки</dd></div>
        <div><dt>Объекты</dt><dd>Квартиры и дома</dd></div>""",
"""        <div><dt>Абонентская плата</dt><dd>5–10% от аренды</dd></div>
        <div><dt>Отчёт</dt><dd>Фото, акты, чеки</dd></div>
        <div><dt>Контроль</dt><dd>Отдел качества</dd></div>
        <div><dt>Объекты</dt><dd>Квартиры, дома, дачи</dd></div>""")
r = rep(r, '<li><span>03</span>Удерживаем вознаграждение и согласованные расходы</li>', '<li><span>03</span>Удерживаем абонентскую плату и согласованные расходы</li>')
r = rep(r, '<span class="what">Вознаграждение управляющего, 7%</span><span class="note">по договору</span>', '<span class="what">Абонентская плата, 7%</span><span class="note">от полученной аренды, по договору</span>')
r = rep(r, '<div><dt>Вознаграждение</dt><dd><b>5–10% от фактической арендной платы</b>', '<div><dt>Абонентская плата</dt><dd><b>5–10% от фактической арендной платы</b>')
r = rep(r, 'за вычетом вознаграждения и согласованных расходов', 'за вычетом абонентской платы и согласованных расходов')
r = rep(r, '<p>По каждой заявке вы получаете фотоотчёт, акт и запись в истории объекта: что делали, когда, кто и за сколько.</p>',
        '<p>Сначала работу проверяет наш независимый отдел качества. Только после этого вы получаете фотоотчёт, акт и запись в истории объекта: что делали, когда, кто и за сколько.</p>')
r = rep(r, '<div><dt>Вы получите</dt><dd>Фото до и после, акт выполненных работ и запись в истории объекта.</dd></div>',
        '<div><dt>Вы получите</dt><dd>Работу, проверенную отделом качества: фото до и после, акт и запись в истории объекта.</dd></div>')
r = rep(r, 'Для пустующей квартиры или загородного дома: присмотр, обслуживание и порядок, пока вас нет.',
        'Для пустующей квартиры, дачи или загородного дома: присмотр, обслуживание и порядок, пока вас нет.')
r = rep(r, '<li>Сезонное обслуживание загородного дома</li>', '<li>Сезонное обслуживание домов, дач и усадеб</li>')
r = rep(r, 'Несколько квартир и домов ведём по одной системе', 'Квартиры, апартаменты, дома и дачи ведём по одной системе')

RES = [
  ('flat', 'Квартиры', 'От студий до больших семейных квартир', '1.15'),
  ('apartments', 'Апартаменты', 'В жилых комплексах и апарт-отелях', '1'),
  ('house', 'Загородные дома и коттеджи', 'Круглогодичное проживание и сдача', '1.15'),
  ('townhouse', 'Таунхаусы', 'Секции в малоэтажных посёлках', '1.05'),
  ('dacha', 'Дачи', 'Сезонная сдача, присмотр, подготовка к зиме', '1.3'),
  ('estate', 'Усадьбы', 'Большие участки, гостевые дома и хозпостройки', '0.95'),
]
res_cards = ''.join(f'        <div class="obj"><div class="viz" data-scene="{k}" data-cy="0.4" data-zoom="{z}" data-cym="0.36"></div><div><b>{t}</b><span>{d}</span></div></div>\n' for k, t, d, z in RES)
RES_SECTION = f"""  <!-- ============ OBJECTS ============ -->
  <section class="section" aria-labelledby="robj-h">
    <div class="wrap">
      <div class="sec-head">
        <div>
          <span class="eyebrow">Объекты</span>
          <h2 class="h2" id="robj-h">Какую недвижимость мы ведём</h2>
        </div>
        <p>От квартиры в городе до усадьбы за городом: сдаём, обслуживаем и присматриваем по одной системе.</p>
      </div>
      <div class="res-objects">
{res_cards}      </div>
    </div>
  </section>

  <!-- ============ FORMATS ============ -->
  <section class="section" style="padding-top: 0" aria-labelledby="fmt-h">"""
r = rep(r, '  <!-- ============ FORMATS ============ -->\n  <section class="section" aria-labelledby="fmt-h">', RES_SECTION)

QC = """  <!-- ============ QUALITY ============ -->
  <section class="section" style="padding-top: 0" aria-labelledby="qc-h">
    <div class="wrap">
      <div class="sec-head">
        <div>
          <span class="eyebrow">Отдел качества</span>
          <h2 class="h2" id="qc-h">Каждую работу проверяем до отчёта</h2>
        </div>
        <p>У нас есть независимый отдел качества. Он не связан с исполнителями и проверяет результат до того, как отчёт уйдёт вам. Если что-то сделано не так, работа возвращается на доработку.</p>
      </div>
      <ol class="qc">
        <li class="card"><span class="qc-k">01</span><h3>Подрядчик выполнил работу</h3><p>Закрывает заявку и прикладывает фото до и после.</p></li>
        <li class="card"><span class="qc-k">02</span><h3>Отдел качества проверяет</h3><p>Сверяет результат с заявкой, фотографиями и выбранным стандартом.</p></li>
        <li class="card"><span class="qc-k">03</span><h3>Вы получаете отчёт</h3><p>Фото, акт и отметка о проверке качества в истории объекта.</p></li>
      </ol>
    </div>
  </section>

  <!-- ============ KEYS ============ -->"""
r = rep(r, '  <!-- ============ KEYS ============ -->', QC)
wr('src/residential.body.html', r)

# ---------- home ----------
h = rd('src/index.body.html')
h = rep(h, '<span class="tile-tag">Жилая недвижимость</span><span class="tile-fact">Выплаты каждый месяц</span>', '<span class="tile-tag">Жилая недвижимость</span>')
h = rep(h, '<div class="tile-for"><span>Квартиры</span><span>Загородные дома</span></div>', '<div class="tile-for"><span>Квартиры и апартаменты</span><span>Дома, дачи, усадьбы</span></div>')
h = rep(h, 'Квартиры и загородные дома. Находим жильцов', 'Квартиры, апартаменты, дома и дачи. Находим жильцов')
wr('src/index.body.html', h)

# ---------- scripts ----------
js = rd('assets/site.js')
js = rep(js, "'.formats > .format', '.terms2 > .card',", "'.formats > .format', '.terms2 > .card', '.qc > li', '.res-objects > .obj', '.obj-row',")
js = rep(js, "  /* ---------- 6b. Reveal on scroll",
"""  /* ---------- 6a. Commercial objects: a card opens into its list of most common jobs ---------- */
  $$('[data-objects]').forEach((box) => {
    const cards = $$('[data-obj]', box);
    cards.forEach((card) => card.addEventListener('click', () => {
      const open = !card.classList.contains('is-open');
      cards.forEach((x) => {
        const on = x === card && open;
        x.classList.toggle('is-open', on);
        $('.obj2-head', x).setAttribute('aria-expanded', String(on));
      });
    }));
  });

  /* ---------- 6b. Reveal on scroll""")
wr('assets/site.js', js)

v = rd('assets/viz.js')
v = rep(v, "    portfolio: { acc: 'com', portfolio: true, items: [",
"""    salon: { acc: 'com', items: [
      B(0, 0, 4.4, 3, 3.2, { front: 'store', sign: true }), B(0, -0.3, 4.4, 2.4, 2.6, { y: 3.2, win: [2, 4] }),
      Tr(-3.4, 1.6, 2, 0.6),
    ] },
    clinic: { acc: 'com', items: [
      B(0, 0, 5.4, 3.6, 5.2, { win: [4, 4], door: true, cross: true }), B(-3.9, 0.4, 2.2, 2.8, 2.4, { win: [2, 2] }),
    ] },
    fitness: { acc: 'com', items: [
      B(0, 0, 7, 4.2, 3.6, { front: 'store', sign: true }), B(1.6, -0.4, 3, 3, 1.2, { y: 3.6 }),
    ] },
    factory: { acc: 'com', items: [
      B(-0.6, 0, 6.6, 4.4, 4, { roof: 1, gates: 2 }), B(4, 1.4, 0.8, 0.8, 7.5, {}), B(-5.2, 1.4, 2, 1.8, 1.6, {}),
    ] },
    flat: { acc: 'res', items: [
      B(0, 0, 5.2, 3, 8, { win: [9, 5], door: true }), Tr(-3.8, 2, 2.4, 0.8), Tr(3.8, 2.2, 2, 0.7),
    ] },
    apartments: { acc: 'res', items: [
      B(0, 0, 3.4, 3.4, 11, { win: [13, 3] }), B(0, 0, 5, 4.4, 1.4, { front: 'store' }), B(3.4, -1.6, 2.2, 2.2, 7, { win: [8, 2] }),
    ] },
    townhouse: { acc: 'res', items: [
      B(-3, 0, 2.9, 3.4, 3.2, { roof: 1.4, win: [2, 1], door: true }), B(0, 0, 2.9, 3.4, 3.2, { roof: 1.4, win: [2, 1], door: true }),
      B(3, 0, 2.9, 3.4, 3.2, { roof: 1.4, win: [2, 1], door: true }), Tr(-5.6, 2.4, 2.2, 0.7), Tr(5.6, 2.2, 2.4, 0.8),
    ] },
    dacha: { acc: 'res', items: [
      B(0, 0, 3.6, 3, 2.2, { roof: 1.6, win: [1, 2], door: true }), B(3.3, 1.4, 1.4, 1.4, 1.4, { roof: 0.6 }),
      Tr(-3.2, 1.6, 2.6, 0.9), Tr(-2.4, -2.6, 2.2, 0.8), Tr(2.6, -2.4, 2.8, 0.9),
    ] },
    estate: { acc: 'res', items: [
      B(0, 0, 7, 4, 3.6, { roof: 1.8, win: [2, 5], door: true }),
      B(-5.4, 0.8, 2.6, 3, 2.6, { roof: 1.2, win: [1, 2] }), B(5.4, 0.8, 2.6, 3, 2.6, { roof: 1.2, win: [1, 2] }),
      Tr(-2.6, 4, 2.6, 0.8), Tr(2.6, 4, 2.6, 0.8),
    ] },
    portfolio: { acc: 'com', portfolio: true, items: [""")
v = rep(v, "          if (b.sign) line(", """          if (b.cross) {
            const yc = y0 + b.h * 0.8, s = 0.55;
            line(fp(-s, yc), fp(s, yc), acc, 0.95 * wf, 2.4);
            line(fp(0, yc - s), fp(0, yc + s), acc, 0.95 * wf, 2.4);
          }
          if (b.sign) line(""")
# a resize repaints at once, so a card changing width never shows an empty frame
v = rep(v, "let W = 0, H = 0, DPR = 1, t0 = null,", "let lastT = 0, W = 0, H = 0, DPR = 1, t0 = null,")
v = rep(v, "      if (!running) draw(reduce || seen || !build ? 99 : 0);", "      draw(running ? lastT : (reduce || seen || !build ? 99 : 0));")
v = rep(v, "      draw((now - t0) / 1000 + OFF);", "      lastT = (now - t0) / 1000 + OFF;\n      draw(lastT);")
wr('assets/viz.js', v)

# ---------- styles ----------
col = rd('assets/colors.css')
col += """
/* ---------- standards picker: note on the examples ---------- */
.legend-note { text-transform: none; letter-spacing: 0; color: var(--faint); }

/* ---------- commercial objects: cards that open into a list ---------- */
.objects2 { display: flex; flex-direction: column; gap: 14px; }
.obj-row { display: flex; gap: 14px; height: clamp(380px, 31vw, 450px); }
.obj2 { position: relative; flex: 1 1 0; min-width: 0; border-radius: var(--r); overflow: hidden; isolation: isolate; cursor: pointer;
  border: 1px solid var(--line); display: flex; flex-direction: column; justify-content: flex-end;
  transition: flex-grow 700ms var(--ease), border-color 300ms var(--ease); }
.obj2::before { content: ""; position: absolute; inset: 0; z-index: -1; pointer-events: none;
  background: linear-gradient(180deg, transparent 30%, rgba(4, 6, 10, 0.94) 82%); }
.obj2.is-open { flex-grow: 2.4; border-color: color-mix(in srgb, var(--acc) 55%, transparent); }
.obj2.is-open::before { background: linear-gradient(180deg, transparent 10%, rgba(4, 6, 10, 0.95) 58%); }
.obj2-head { appearance: none; background: none; border: 0; color: var(--text); font: inherit; text-align: left; cursor: pointer;
  width: 100%; padding: 20px 22px; display: flex; justify-content: space-between; align-items: flex-end; gap: 14px; }
.obj2-head b { font-family: var(--font-display); font-weight: 500; font-size: 1.1875rem; line-height: 1.25; letter-spacing: -0.01em; }
.obj2-head i { flex: none; width: 32px; height: 32px; border-radius: 50%; border: 1px solid var(--line-2); position: relative; transition: transform 500ms var(--ease), background 300ms, border-color 300ms; }
.obj2-head i::before, .obj2-head i::after { content: ""; position: absolute; left: 50%; top: 50%; width: 11px; height: 1.5px; background: currentColor; translate: -50% -50%; }
.obj2-head i::after { rotate: 90deg; }
.obj2.is-open .obj2-head i { transform: rotate(45deg); background: var(--metal-btn); color: #0A0B0D; border-color: #fff; }
.obj2-list { display: grid; grid-template-columns: 1fr 1fr; gap: 10px 22px; margin: 0; padding: 0 22px; max-height: 0; opacity: 0; overflow: hidden;
  transition: max-height 600ms var(--ease), opacity 300ms, padding 600ms var(--ease); }
.obj2.is-open .obj2-list { max-height: 300px; opacity: 1; padding: 0 22px 24px; transition: max-height 700ms var(--ease), opacity 500ms 250ms, padding 700ms var(--ease); }
.obj2-list li { display: flex; gap: 10px; align-items: baseline; font-size: 0.9375rem; line-height: 1.4; color: #D4D7DB; }
.obj2-list li::before { content: ""; flex: none; width: 5px; height: 5px; border-radius: 50%; background: var(--acc); transform: translateY(-2px); }
@media (hover: hover) and (pointer: fine) { .obj2:hover { border-color: var(--line-2); } .obj2.is-open:hover { border-color: color-mix(in srgb, var(--acc) 70%, transparent); } }

/* ---------- residential objects ---------- */
.res-objects { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
.res-objects .obj { aspect-ratio: 4 / 3; }
.viz[data-scene="flat"], .viz[data-scene="apartments"], .viz[data-scene="townhouse"], .viz[data-scene="dacha"], .viz[data-scene="estate"] { --vacc: var(--bronze); }

/* ---------- quality control steps ---------- */
.qc { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
.qc li { padding: clamp(24px, 2.6vw, 34px); display: flex; flex-direction: column; gap: 12px; }
.qc-k { font-size: 0.875rem; color: var(--acc); font-variant-numeric: tabular-nums; letter-spacing: 0.06em; }
.qc h3 { font-size: var(--t-h3); line-height: 1.2; font-weight: 500; }
.qc p { color: var(--muted); }

@media (max-width: 960px) {
  .obj-row { display: grid; grid-template-columns: 1fr 1fr; grid-auto-flow: dense; height: auto; gap: 12px; }
  .objects2 { gap: 12px; }
  .obj2 { min-height: 250px; }
  .obj2.is-open { grid-column: 1 / -1; min-height: 420px; }
  .res-objects { grid-template-columns: 1fr 1fr; }
  .qc { grid-template-columns: 1fr; }
}
@media (max-width: 640px) {
  .obj2 { min-height: 210px; }
  .obj2-head { padding: 16px; }
  .obj2-head b { font-size: 1rem; }
  .obj2-list { grid-template-columns: 1fr; }
  .obj2.is-open .obj2-list { max-height: 360px; padding: 0 16px 20px; }
  .res-objects .obj { aspect-ratio: 3 / 4; }
}
"""
wr('assets/colors.css', col)
print('done')
