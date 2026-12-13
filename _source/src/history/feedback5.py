"""Round 5: no fact label on the commercial tile; audit of third-party contractors as a separate
service inside the quality section (all pages); the form role preselects from the audit button."""
import os, re
SRC = os.path.dirname(__file__)
ROOT = os.path.dirname(SRC)
def rd(rel): return open(os.path.join(ROOT, rel)).read()
def wr(rel, s): open(os.path.join(ROOT, rel), 'w').write(s)
def rep(s, a, b, n=1):
    c = s.count(a); assert c == n, (a[:100], c); return s.replace(a, b)

AUDIT = """      <div class="audit">
        <div class="audit-text">
          <span class="audit-k">Отдельная услуга</span>
          <h3>Ревизия работ сторонних подрядчиков</h3>
          <p>Проверим качество работ, которые выполнили не наши подрядчики: ремонт, отделку, монтаж, клининг, обслуживание. Специалист службы контроля качества осмотрит объект, сверит результат с договором или сметой и передаст вам отчёт с фото и списком замечаний.</p>
        </div>
        <a class="btn" href="#contact" data-role="Ревизия работ подрядчика">Заказать ревизию <span class="arr" aria-hidden="true">→</span></a>
      </div>
"""
for f in ('src/index.body.html', 'src/commercial.body.html', 'src/residential.body.html'):
    s = rd(f)
    i = s.index('id="quality"')
    j = s.index('      </ol>\n', i) + len('      </ol>\n')
    s = s[:j] + AUDIT + s[j:]
    wr(f, s)

h = rd('src/index.body.html')
h = rep(h, '<span class="tile-tag">Коммерческая недвижимость</span><span class="tile-fact">Абонентское обслуживание</span>', '<span class="tile-tag">Коммерческая недвижимость</span>')
wr('src/index.body.html', h)

p = rd('src/partials.py')
p = rep(p, "'Арендатор коммерческого помещения', 'Разовая услуга', 'Другое']", "'Арендатор коммерческого помещения', 'Разовая услуга', 'Ревизия работ подрядчика', 'Другое']")
wr('src/partials.py', p)

js = rd('assets/site.js')
js = rep(js, "  /* ---------- 6a. Commercial objects:", """  /* ---------- 5b. Buttons that lead to the form preselect what the visitor needs ---------- */
  $$('[data-role]').forEach((a) => a.addEventListener('click', () => {
    const sel = $('#f-role');
    if (sel) sel.value = a.dataset.role;
  }));

  /* ---------- 6a. Commercial objects:""")
js = rep(js, "'.qc > li', '.oneoff > li', '.oneoff-foot',", "'.qc > li', '.audit', '.oneoff > li', '.oneoff-foot',")
wr('assets/site.js', js)

col = rd('assets/colors.css')
col += """
/* ---------- audit of third-party contractors (inside the quality section) ---------- */
.audit { position: relative; margin-top: 14px; display: flex; align-items: center; justify-content: space-between; gap: 28px;
  padding: clamp(24px, 3vw, 40px); border-radius: var(--r); overflow: hidden; border: 1px solid transparent;
  background: radial-gradient(600px circle at 0% 0%, color-mix(in srgb, var(--glow) 26%, transparent), transparent 65%) padding-box,
              linear-gradient(180deg, var(--surface-2), var(--surface)) padding-box,
              linear-gradient(155deg, rgba(255, 255, 255, 0.45), rgba(255, 255, 255, 0.05) 40%, color-mix(in srgb, var(--acc) 60%, transparent)) border-box; }
.audit-text { display: flex; flex-direction: column; gap: 10px; max-width: 70ch; min-width: 0; }
.audit-k { font-size: 0.8125rem; letter-spacing: 0.12em; text-transform: uppercase; color: var(--acc); }
.audit h3 { font-size: var(--t-h3); line-height: 1.2; font-weight: 500; }
.audit p { color: var(--muted); }
.audit .btn { flex: none; }
@media (max-width: 760px) { .audit { flex-direction: column; align-items: flex-start; } .audit .btn { width: 100%; } }
"""
wr('assets/colors.css', col)
print('ok')
