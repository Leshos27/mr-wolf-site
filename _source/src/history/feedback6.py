"""Round 6: a dedicated one-off services page with a catalogue filtered by object type,
an entry strip on the home page, a menu item, and short blocks on the inner pages."""
import os, re
SRC = os.path.dirname(__file__)
ROOT = os.path.dirname(SRC)
def rd(rel): return open(os.path.join(ROOT, rel)).read()
def wr(rel, s): open(os.path.join(ROOT, rel), 'w').write(s)
def rep(s, a, b, n=1):
    c = s.count(a); assert c == n, (a[:100], c); return s.replace(a, b)

# ---------- catalogue data: q = квартира, h = дом или дача, c = коммерческое помещение ----------
ALL = 'q h c'
GROUPS = [
  ('Уборка', [('Генеральная уборка', ALL), ('Уборка после ремонта', ALL), ('Поддерживающая уборка', ALL),
              ('Мойка окон', ALL), ('Химчистка мебели и ковров', ALL), ('Уборка после выезда жильцов или арендатора', ALL)]),
  ('Ремонт и мастер на час', [('Мастер на час', ALL), ('Мелкий ремонт и покраска', ALL), ('Двери, замки, доводчики', ALL),
              ('Сборка мебели и установка техники', 'q h'), ('Ремонт торгового зала или офиса', 'c')]),
  ('Сантехника и электрика', [('Протечки и засоры', ALL), ('Замена смесителей и сантехники', ALL),
              ('Розетки, освещение, электрика', ALL), ('Обслуживание кондиционеров', ALL)]),
  ('Высотные работы', [('Мойка окон и фасадов промышленными альпинистами', 'h c'), ('Очистка кровли от снега и наледи', 'h c'),
              ('Ремонт водостоков и фасада', 'h c')]),
  ('Кухни и общепит', [('Жироудаление: жироуловители, зонты, вентканалы', 'c'), ('Чистка вытяжки и вентиляции кухни', 'c'),
              ('Дезинсекция и дератизация', ALL)]),
  ('Вывоз и сезонные работы', [('Вывоз мусора и старой мебели', ALL), ('Консервация дома или дачи на зиму', 'h'),
              ('Расконсервация весной', 'h'), ('Уборка снега и территории', 'h c')]),
  ('Подготовка объекта', [('Подготовка к сдаче или продаже', ALL), ('Приёмка объекта у жильцов или арендатора', ALL),
              ('Фото и описание для объявления', ALL)]),
]
def catalogue():
    out = []
    for title, items in GROUPS:
        lis = ''.join(f'<li data-types="{t}"><span>{n}</span><em>по запросу</em></li>' for n, t in items)
        out.append(f'        <article class="card cat-group" data-group><h3>{title}</h3><ul>{lis}</ul></article>\n')
    return ''.join(out)

AUDIT_PAGE = """      <div class="audit" id="audit">
        <div class="audit-text">
          <span class="audit-k">Отдельная услуга</span>
          <h3>Ревизия работ сторонних подрядчиков</h3>
          <p>Проверим качество работ, которые выполнили не наши подрядчики: ремонт, отделку, монтаж, клининг, обслуживание. Специалист службы контроля качества осмотрит объект, сверит результат с договором или сметой и передаст вам отчёт с фото и списком замечаний. Стоимость по запросу.</p>
        </div>
        <a class="btn" href="#contact" data-role="Ревизия работ подрядчика">Заказать ревизию <span class="arr" aria-hidden="true">→</span></a>
      </div>
"""

idx = rd('src/index.body.html')
i = idx.index('  <!-- ============ QUALITY ============ -->')
j = idx.index('</section>\n', i) + len('</section>\n')
QC = idx[i:j]

PAGE = f"""<main id="main">

  <!-- ============ HERO ============ -->
  <section class="p-hero" aria-labelledby="hero-h">
    <div class="viz" data-scene="portfolio" data-cx="0.73" data-cy="0.4" data-cxm="0.5" data-cym="0.6" data-zoom="1.25" data-zoomm="1.2"></div>
    <div class="wrap p-hero-grid">
      <div class="p-hero-text">
        <a class="crumb rise" href="index.html"><span aria-hidden="true">←</span> Главная</a>
        <span class="eyebrow rise" style="--i:1">Без абонемента</span>
        <h1 class="rise" id="hero-h" style="--i:2">Разовые услуги</h1>
        <p class="lead rise" style="--i:3">Одна задача без абонентского обслуживания. Исполнитель из проверенной базы, проверка службой контроля качества и отчёт с фото. Для квартир, домов, дач и коммерческих помещений.</p>
        <div class="p-hero-actions rise" style="--i:4">
          <a class="btn" href="#contact" data-role="Разовая услуга">Описать задачу <span class="arr" aria-hidden="true">→</span></a>
          <a class="btn btn--ghost" href="#catalog">Смотреть услуги</a>
        </div>
      </div>
      <dl class="p-hero-side rise" style="--i:5">
        <div><dt>Абонемент</dt><dd>Не нужен</dd></div>
        <div><dt>Стоимость</dt><dd>По запросу</dd></div>
        <div><dt>Контроль</dt><dd>Служба качества</dd></div>
        <div><dt>Отчёт</dt><dd>Фото и акт</dd></div>
      </dl>
    </div>
  </section>

  <!-- ============ CATALOGUE ============ -->
  <section class="section" id="catalog" aria-labelledby="cat-h">
    <div class="wrap">
      <div class="sec-head">
        <div>
          <span class="eyebrow">Каталог</span>
          <h2 class="h2" id="cat-h">Что можно заказать</h2>
        </div>
        <p>Выберите тип объекта, чтобы оставить только подходящие услуги. Здесь самые частые задачи, есть и другие: если нужной нет в списке, спросите.</p>
      </div>
      <div class="filt" role="group" aria-label="Тип объекта" data-filter>
        <button type="button" data-f="all" aria-pressed="true">Все</button>
        <button type="button" data-f="q" aria-pressed="false">Квартира</button>
        <button type="button" data-f="h" aria-pressed="false">Дом или дача</button>
        <button type="button" data-f="c" aria-pressed="false">Коммерческое помещение</button>
      </div>
      <div class="catalog" data-catalog>
{catalogue()}      </div>
{AUDIT_PAGE}    </div>
  </section>

  <!-- ============ HOW ============ -->
  <section class="section" style="padding-top: 0" aria-labelledby="how-h">
    <div class="wrap">
      <div class="sec-head">
        <div>
          <span class="eyebrow">Как заказать</span>
          <h2 class="h2" id="how-h">Четыре шага до результата</h2>
        </div>
        <p>Цену и срок называем до начала работ, после того как поймём задачу. Ничего не делаем без вашего согласия.</p>
      </div>
      <ol class="timeline" data-timeline style="--n:4">
        <span class="bar" aria-hidden="true"></span>
        <li><span class="t-k">01</span><h3>Задача</h3><p>Опишите, что нужно сделать, по телефону, в мессенджере или через форму.</p></li>
        <li><span class="t-k">02</span><h3>Цена и срок</h3><p>Уточняем детали и согласовываем стоимость и время.</p></li>
        <li><span class="t-k">03</span><h3>Работа и проверка</h3><p>Исполнитель выполняет задачу, служба контроля качества проверяет результат.</p></li>
        <li><span class="t-k">04</span><h3>Отчёт и оплата</h3><p>Присылаем фото и акт, вы оплачиваете фактически выполненную работу.</p></li>
      </ol>
    </div>
  </section>

{QC.replace('class="section"', 'class="section" style="padding-top: 0"', 1)}
  <!-- ============ NEXT ============ -->
  <section class="section--tight" style="padding-top: 0" aria-label="Постоянное обслуживание">
    <div class="wrap">
      <a class="next" href="index.html">
        <div class="viz" data-scene="commercial" data-cx="0.74" data-cy="0.55" data-cxm="0.6" data-zoom="0.85"></div>
        <div>
          <span class="eyebrow">Постоянное обслуживание</span>
          <h2>Нужно регулярное управление объектом?</h2>
          <span class="go">Коммерческая и жилая недвижимость <i aria-hidden="true">→</i></span>
        </div>
      </a>
    </div>
  </section>
"""
wr('src/oneoff.body.html', PAGE)

# ---------- home: entry strip under the two tiles ----------
h = rd('src/index.body.html')
STRIP = """      <a class="oneoff-strip" href="oneoff.html">
        <span class="os-text"><span class="os-tag">Без абонемента</span><strong>Нужна разовая услуга?</strong><span class="os-sub">Уборка, ремонт, мастер на час, вывоз, ревизия чужих подрядчиков</span></span>
        <span class="os-go">Все разовые услуги <i aria-hidden="true">→</i></span>
      </a>
"""
pat = re.compile(r'(<div class="tiles">.*?</a>\s*</div>\n)', re.S)
m = pat.search(h); assert m
h = h[:m.end()] + STRIP + h[m.end():]
wr('src/index.body.html', h)

# ---------- inner pages: short block with a link to the full page ----------
def shorten(s, drop):
    for x in drop:
        s = rep(s, f'<li class="card">{x}</li>', '')
    s = rep(s, """        <p>Здесь самые частые задачи, есть и другие. Если нужной услуги нет в списке, спросите: скорее всего, мы её организуем.</p>
        <a class="btn" href="#contact">Заказать разовую услугу <span class="arr" aria-hidden="true">→</span></a>""",
"""        <p>Здесь самые частые задачи. Полный список, в том числе ревизия работ сторонних подрядчиков, на странице разовых услуг.</p>
        <div class="oneoff-btns"><a class="btn" href="oneoff.html">Все разовые услуги <span class="arr" aria-hidden="true">→</span></a><a class="btn btn--ghost" href="#contact" data-role="Разовая услуга">Заказать</a></div>""")
    return s
wr('src/commercial.body.html', shorten(rd('src/commercial.body.html'), ['Подготовка помещения к сдаче', 'Очистка кровли от снега и наледи']))
wr('src/residential.body.html', shorten(rd('src/residential.body.html'), ['Вывоз мусора и старой мебели', 'Консервация дачи или дома на зиму']))

# ---------- partials: menu item, footer, page list ----------
p = rd('src/partials.py')
p = rep(p, "a('residential.html', 'residential', 'Жилая'),", "a('residential.html', 'residential', 'Жилая'), a('oneoff.html', 'oneoff', 'Разовые услуги'),")
p = rep(p, """             '<a href="#terms">Условия</a>' if active != 'home' else '<a href="#approach">Как работаем</a>',
             """, """             """)
p = rep(p, '<div><h4>Компания</h4><a href="index.html">Главная</a>', '<div><h4>Компания</h4><a href="index.html">Главная</a><a href="oneoff.html">Разовые услуги</a>')
wr('src/partials.py', p)

b = rd('src/build.py')
b = rep(b, "   'Собственник квартиры или дома', ['house', 'key', 'kitchen']),\n]",
"""   'Собственник квартиры или дома', ['house', 'key', 'kitchen']),
  ('oneoff', 'oneoff', 'разовые услуги', 'Разовые услуги без абонемента: уборка, ремонт, мастер на час, сантехника и электрика, высотные работы, вывоз, ревизия работ сторонних подрядчиков.', 'page-oneoff',
   'Разовая услуга', []),
]""")
wr('src/build.py', b)

# ---------- scripts ----------
js = rd('assets/site.js')
js = rep(js, "  /* ---------- 6a. Commercial objects:", """  /* ---------- 5c. One-off catalogue: filter by object type ---------- */
  const filt = $('[data-filter]'), cat = $('[data-catalog]');
  if (filt && cat) {
    const fb = $$('button', filt);
    fb.forEach((btn) => btn.addEventListener('click', () => {
      const f = btn.dataset.f;
      fb.forEach((x) => x.setAttribute('aria-pressed', String(x === btn)));
      $$('[data-group]', cat).forEach((g) => {
        let shown = 0;
        $$('li', g).forEach((li) => { const on = f === 'all' || li.dataset.types.split(' ').includes(f); li.hidden = !on; if (on) shown++; });
        g.hidden = !shown;
        if (shown && !reduce) { g.classList.remove('flash'); void g.offsetWidth; g.classList.add('flash'); }
      });
    }));
  }

  /* ---------- 6a. Commercial objects:""")
js = rep(js, "'.audit', '.oneoff > li',", "'.audit', '.cat-group', '.oneoff-strip', '.oneoff > li',")
wr('assets/site.js', js)

# ---------- styles ----------
col = rd('assets/colors.css')
col += """
/* ---------- one-off services: page accent, entry strip, catalogue ---------- */
.page-oneoff { --acc: #C9D3E0; --deep: #10151D; --glow: #5C7EAE; }
.oneoff-strip { display: flex; align-items: center; justify-content: space-between; gap: 24px; padding: 22px 28px; border-radius: var(--r-lg);
  text-decoration: none; color: var(--text); border: 1px solid transparent; position: relative;
  background: linear-gradient(90deg, rgba(62, 116, 196, 0.16), rgba(255, 255, 255, 0.03) 50%, rgba(201, 162, 106, 0.16)) padding-box,
              linear-gradient(var(--surface), var(--surface)) padding-box,
              linear-gradient(90deg, rgba(157, 192, 236, 0.55), rgba(255, 255, 255, 0.18), rgba(227, 201, 155, 0.55)) border-box;
  transition: transform 500ms var(--ease), box-shadow 500ms var(--ease); }
.os-text { display: flex; align-items: baseline; gap: 16px; flex-wrap: wrap; min-width: 0; }
.os-tag { font-size: 0.75rem; letter-spacing: 0.12em; text-transform: uppercase; padding: 6px 12px; border-radius: 999px; background: rgba(255, 255, 255, 0.08); color: #E3E5E8; align-self: center; }
.os-text strong { font-family: var(--font-display); font-weight: 500; font-size: clamp(1.25rem, 1rem + 0.8vw, 1.75rem); letter-spacing: -0.01em; }
.os-sub { color: var(--muted); font-size: 0.975rem; }
.os-go { display: inline-flex; align-items: center; gap: 12px; font-weight: 500; flex: none; }
.os-go i { width: 44px; height: 44px; border-radius: 50%; display: grid; place-items: center; background: var(--metal-btn); color: #0A0B0D; font-style: normal; box-shadow: inset 0 1px 0 #fff; transition: transform 500ms var(--ease); }
@media (hover: hover) and (pointer: fine) {
  .oneoff-strip:hover { transform: translateY(-3px); box-shadow: 0 24px 50px -28px rgba(157, 192, 236, 0.6); }
  .oneoff-strip:hover .os-go i { transform: translateX(4px); }
}
.oneoff-btns { display: flex; gap: 10px; flex-wrap: wrap; }

.filt { display: inline-flex; flex-wrap: wrap; gap: 6px; padding: 5px; border-radius: 999px; background: var(--surface); border: 1px solid var(--line); margin-bottom: 22px; max-width: 100%; }
.filt button { border: 0; background: none; color: var(--muted); padding: 10px 18px; min-height: 42px; border-radius: 999px; font: inherit; font-size: 0.9375rem; font-weight: 500; cursor: pointer; transition: color 240ms, background 240ms; }
.filt button[aria-pressed="true"] { background: var(--metal-btn); color: #0A0B0D; }
@media (hover: hover) and (pointer: fine) { .filt button:hover { color: var(--text); } .filt button[aria-pressed="true"]:hover { color: #0A0B0D; } }
.catalog { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; align-items: start; }
.cat-group { padding: clamp(22px, 2.4vw, 30px); display: flex; flex-direction: column; gap: 14px; }
.cat-group h3 { font-size: var(--t-h3); line-height: 1.2; font-weight: 500; }
.cat-group ul { border-top: 1px solid var(--line-2); }
.cat-group li { display: flex; justify-content: space-between; align-items: baseline; gap: 16px; padding-block: 12px; border-bottom: 1px solid var(--line); font-size: 0.975rem; line-height: 1.4; }
.cat-group li em { font-style: normal; flex: none; font-size: 0.8125rem; color: var(--faint); white-space: nowrap; }
@keyframes flashIn { from { opacity: 0.35; } to { opacity: 1; } }
.cat-group.flash { animation: flashIn 500ms var(--ease) both; }
#catalog .audit { margin-top: 24px; }

@media (max-width: 1100px) { .catalog { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 760px) {
  .oneoff-strip { flex-direction: column; align-items: flex-start; padding: 20px; }
  .os-go { width: 100%; justify-content: space-between; }
  .catalog { grid-template-columns: 1fr; }
  .filt { border-radius: 22px; }
  .oneoff-btns .btn { width: 100%; }
}
"""
wr('assets/colors.css', col)
print('ok')
