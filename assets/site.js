(() => {
  /* ---------- 0. Brand name lives here: change it once for the whole site ---------- */
  // Contacts, brand and the form address come from assets/config.js (generated from src/site_config.py)
  const CFG = Object.assign({ BRAND: 'Mr. Wolf', PHONE: '', TELEGRAM: '', WHATSAPP: '', EMAIL: '', HOURS: '', CITY: '', FORM_ENDPOINT: '', OPERATOR_NAME: '' }, window.SITE_CONFIG || {});
  const BRAND = CFG.BRAND;

  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const store = {
    get(k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { sessionStorage.setItem(k, v); } catch (e) { /* storage blocked: fine */ } },
  };

  $$('[data-brand]').forEach((el) => { el.textContent = BRAND; });
  document.title = document.title.replace(/^[^—]+/, BRAND + ' ');
  $$('[data-year]').forEach((el) => { el.textContent = new Date().getFullYear(); });

  /* ---------- 1. Russian typography: no hanging short words ---------- */
  const SHORT = /(^|[\s(«])(в|к|с|у|о|а|и|я|до|на|от|за|по|не|из|со|во|без|для|под|над|при|или|мы|вы|их)\s/gi;
  const nb = (s) => s.replace(SHORT, '$1$2 ').replace(SHORT, '$1$2 ').replace(/ —/g, ' —');
  const walk = (node) => {
    for (const n of node.childNodes) {
      if (n.nodeType === 3) n.nodeValue = nb(n.nodeValue);
      else if (n.nodeType === 1 && !/^(SCRIPT|STYLE|TEXTAREA|INPUT|SELECT|OPTION|SVG|CANVAS)$/i.test(n.tagName)) walk(n);
    }
  };
  walk(document.body);

  /* ---------- 2a. Header fit: hide the tagline, then the CTA, then the links when they do not fit ---------- */
  const headRow = $('.head-row');
  if (headRow) {
    const STEPS = ['hs1', 'hs2', 'hs3'];
    const fitHead = () => {
      headRow.classList.remove(...STEPS);
      for (let i = 0; i < STEPS.length && headRow.scrollWidth > headRow.clientWidth + 1; i++) headRow.classList.add(...STEPS.slice(0, i + 1));
    };
    fitHead();
    window.addEventListener('resize', fitHead);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitHead);
  }

  /* ---------- 2. Header & mobile menu ---------- */
  const head = $('#head');
  if (head) {
    const onScroll = () => head.classList.toggle('is-scrolled', window.scrollY > 10);
    onScroll(); window.addEventListener('scroll', onScroll, { passive: true });
  }
  const menuBtn = $('.menu-btn'), menu = $('#mobile-menu');
  if (menuBtn && menu) {
    const setMenu = (open) => {
      menuBtn.setAttribute('aria-expanded', String(open));
      menu.hidden = !open;
      $('[data-menu-label]', menuBtn).textContent = open ? 'Закрыть' : 'Меню';
      document.body.style.overflow = open ? 'hidden' : '';
      head.classList.toggle('is-solid', open);
    };
    menuBtn.addEventListener('click', () => setMenu(menuBtn.getAttribute('aria-expanded') !== 'true'));
    menu.addEventListener('click', (e) => { if (e.target.closest('a')) setMenu(false); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !menu.hidden) { setMenu(false); menuBtn.focus(); } });
    window.addEventListener('resize', () => { if (window.innerWidth > 960 && !menu.hidden) setMenu(false); });
  }

  /* ---------- 3. Play-once helper ---------- */
  const onView = (el, cb, threshold = 0.35) => {
    if (!el || reduce || !('IntersectionObserver' in window)) return;
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => { if (en.isIntersecting) { io.disconnect(); cb(); } });
    }, { threshold });
    io.observe(el);
  };

  /* ---------- 4. Intro: the tunnel launch (home page, once per visit) ---------- */
  const gate = $('[data-gate]');
  // The tunnel plays on every fresh visit and on reload. It is skipped only when the visitor
  // comes back to the home page from another page of this site (link or Back button).
  const nav = (performance.getEntriesByType && performance.getEntriesByType('navigation')[0]) || {};
  let fromInside = false;
  try { fromInside = !!document.referrer && new URL(document.referrer).origin === location.origin; } catch (e) { /* no referrer */ }
  const skipIntro = nav.type === 'back_forward' || (fromInside && nav.type !== 'reload');
  if (gate && !reduce && !skipIntro) {
    const root = document.documentElement;
    root.classList.add('intro-on');
    const ov = document.createElement('div');
    ov.className = 'intro';
    ov.innerHTML = '<canvas aria-hidden="true"></canvas><div class="intro-mark" aria-hidden="true"></div>';
    $('.intro-mark', ov).textContent = BRAND;
    document.body.appendChild(ov);
    const cv = $('canvas', ov), ctx = cv.getContext('2d');
    const mark = $('.intro-mark', ov);
    let W, H, DPR;
    const size = () => { DPR = Math.min(2, window.devicePixelRatio || 1); W = window.innerWidth; H = window.innerHeight; cv.width = W * DPR; cv.height = H * DPR; ctx.setTransform(DPR, 0, 0, DPR, 0, 0); };
    size(); window.addEventListener('resize', size);

    const DUR = 2900, FAR = 7;
    const frames = Array.from({ length: 34 }, (_, i) => ({ z: 0.25 + (i / 34) * FAR, tint: i % 4 === 0 ? 'steel' : i % 7 === 0 ? 'champ' : 'white' }));
    const streaks = Array.from({ length: 140 }, () => ({ a: Math.random() * Math.PI * 2, r: 0.05 + Math.random() * 0.9, w: 0.4 + Math.random() * 1.2 }));
    const col = { white: [226, 230, 236], steel: [92, 143, 222], champ: [214, 176, 116] };
    const ease = (x) => x * x * x;
    let t0 = null, done = false, raf;

    const rrect = (x, y, w, h, r) => { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); };

    const finish = () => {
      if (done) return; done = true;
      cancelAnimationFrame(raf);
      root.classList.remove('intro-on');
      ov.classList.add('is-done');
      setTimeout(() => ov.remove(), 800);
    };
    const frame = (now) => {
      if (t0 === null) t0 = now;
      const t = now - t0, p = Math.min(1, t / DUR);
      const speed = 0.6 + 16 * ease(p);
      const dt = 1 / 60;
      ctx.fillStyle = 'rgba(5, 6, 7, 0.55)';
      ctx.fillRect(0, 0, W, H);
      const cx = W / 2, cy = H / 2, base = Math.min(W, H) * 0.42, ar = W / H;

      // speed streaks
      for (const s of streaks) {
        s.r *= 1 + speed * dt * 0.9;
        if (s.r > 1.6) s.r = 0.04 + Math.random() * 0.1;
        const r1 = s.r * Math.max(W, H) * 0.6, r2 = r1 * (1 + 0.04 + speed * 0.012);
        const a = Math.min(1, s.r * 1.4) * (0.25 + 0.5 * p);
        ctx.strokeStyle = `rgba(220, 226, 234, ${a})`;
        ctx.lineWidth = s.w;
        ctx.beginPath();
        ctx.moveTo(cx + Math.cos(s.a) * r1, cy + Math.sin(s.a) * r1);
        ctx.lineTo(cx + Math.cos(s.a) * r2, cy + Math.sin(s.a) * r2);
        ctx.stroke();
      }
      // portal frames rushing towards the viewer
      for (const f of frames) {
        f.z -= speed * dt;
        if (f.z < 0.12) { if (p < 0.82) f.z += FAR; else continue; }
        const sc = 1 / f.z;
        const w = base * ar * 0.9 * sc, h = base * 0.9 * sc;
        const alpha = Math.min(1, (FAR - f.z) / FAR * 1.4) * Math.min(1, f.z / 0.5);
        const c = col[f.tint];
        ctx.strokeStyle = `rgba(${c[0]}, ${c[1]}, ${c[2]}, ${alpha * (f.tint === 'white' ? 0.55 : 0.9)})`;
        ctx.lineWidth = Math.min(3, 0.6 * Math.sqrt(sc));
        rrect(cx - w / 2, cy - h / 2, w, h, Math.min(28 * sc, h / 2));
        ctx.stroke();
      }
      // a soft light at the end of the tunnel
      const glow = ctx.createRadialGradient(cx, cy, 0, cx, cy, base * (0.5 + 2.5 * ease(p)));
      glow.addColorStop(0, `rgba(225, 233, 245, ${0.06 + 0.22 * ease(p)})`);
      glow.addColorStop(0.45, `rgba(62, 116, 196, ${0.05 + 0.12 * ease(p)})`);
      glow.addColorStop(1, 'rgba(62, 116, 196, 0)');
      ctx.fillStyle = glow; ctx.fillRect(0, 0, W, H);

      // the name flies through
      const mp = Math.min(1, t / 700);
      const fly = Math.max(0, (t - 1100) / 1500);
      mark.style.opacity = String(Math.min(mp, 1 - Math.min(1, fly * 1.4)));
      mark.style.transform = `scale(${1 + ease(Math.min(1, fly)) * 5})`;
      mark.style.letterSpacing = `${0.4 + 0.25 * mp}em`;

      if (t > DUR) { finish(); return; }
      raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);
    ov.addEventListener('click', finish);
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') finish(); }, { once: true });
    setTimeout(finish, DUR + 1500); // safety net
  }

  /* ---------- 4b. Footer wordmark fits the width ---------- */
  const fit = () => $$('[data-fit]').forEach((el) => {
    const box = el.parentElement, cs = getComputedStyle(box);
    const w = box.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
    el.style.fontSize = '100px';
    el.style.fontSize = Math.floor(100 * w / el.scrollWidth * 0.995) + 'px';
  });
  fit(); window.addEventListener('resize', fit);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);

  /* ---------- 5. Tiles: light follows the pointer; a launch into the page ---------- */
  const finePointer = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  $$('.tile').forEach((tile) => {
    if (finePointer) tile.addEventListener('pointermove', (e) => {
      const r = tile.getBoundingClientRect();
      tile.style.setProperty('--mx', `${e.clientX - r.left}px`);
      tile.style.setProperty('--my', `${e.clientY - r.top}px`);
    });
    tile.addEventListener('click', (e) => {
      if (reduce || e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
      e.preventDefault();
      const r = tile.getBoundingClientRect();
      const v = document.createElement('div');
      v.className = 'launch-veil';
      Object.assign(v.style, { left: r.left + 'px', top: r.top + 'px', width: r.width + 'px', height: r.height + 'px', opacity: '0' });
      document.body.appendChild(v);
      requestAnimationFrame(() => {
        v.style.opacity = '1';
        requestAnimationFrame(() => Object.assign(v.style, { left: '0px', top: '0px', width: window.innerWidth + 'px', height: window.innerHeight + 'px', borderRadius: '0px' }));
      });
      setTimeout(() => { window.location.href = tile.getAttribute('href'); }, 720);
      setTimeout(() => v.remove(), 3000);
    });
  });
  window.addEventListener('pageshow', (e) => { if (e.persisted) $$('.launch-veil').forEach((v) => v.remove()); });

  /* ---------- 6. Audience switch (commercial: owner / tenant) ---------- */
  const aud = $('[data-aud]');
  if (aud) {
    const btns = $$('button', aud);
    const panels = $$('[data-panel]');
    const roleSel = $('#f-role');
    const show = (key, scroll, user) => {
      btns.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.for === key)));
      panels.forEach((p) => {
        const on = p.dataset.panel === key;
        p.hidden = !on;
        if (on && user && !reduce) { p.classList.remove('is-in'); void p.offsetWidth; p.classList.add('is-in'); }
      });
      if (roleSel) roleSel.value = key === 'tenant' ? 'Арендатор коммерческого помещения' : 'Собственник коммерческого помещения';
      if (user && history.replaceState) { try { history.replaceState(null, '', '#' + key); } catch (e) { /* sandboxed: fine */ } }
      if (scroll) $('#audience').scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
      startTimelines();
    };
    btns.forEach((b) => b.addEventListener('click', () => show(b.dataset.for, false, true)));
    $$('[data-goto]').forEach((a) => a.addEventListener('click', (e) => { e.preventDefault(); show(a.dataset.goto, true, true); }));
    // links to #owner / #tenant on this same page (footer, header) switch the view instead of doing nothing
    $$('a[href*="#owner"], a[href*="#tenant"]').forEach((a) => {
      if (a.hasAttribute('data-goto')) return;
      a.addEventListener('click', (e) => {
        if (a.pathname !== location.pathname) return;
        e.preventDefault();
        show(a.hash.slice(1), true, true);
      });
    });
    window.addEventListener('hashchange', () => {
      const k = location.hash.slice(1);
      if (k === 'owner' || k === 'tenant') show(k, true, false);
    });
    const fromHash = location.hash.replace('#', '');
    if (fromHash === 'tenant' || fromHash === 'owner') { show(fromHash, false, false); setTimeout(() => $('#audience').scrollIntoView(), 60); }
    else show('owner', false, false);
  }

  /* ---------- 5b. Buttons that lead to the form preselect what the visitor needs ---------- */
  $$('[data-role]').forEach((a) => a.addEventListener('click', () => {
    const sel = $('#f-role');
    if (sel) sel.value = a.dataset.role;
  }));

  /* ---------- 5c. One-off catalogue: filter by object type ---------- */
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

  /* ---------- 6a. Commercial objects: a card opens into its list of most common jobs ---------- */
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

  /* ---------- 6b. Reveal on scroll: a short fade with a small rise ---------- */
  if (!reduce && 'IntersectionObserver' in window) {
    const SEL = ['.sec-head > *', '.pillar', '.svc > li', '.obj', '.aud > button', '.money-text', '.statement', '.timeline',
      '.formats > .format', '.terms2 > .card', '.qc > li', '.ben-list > li', '.compare', '.audit', '.cat-group', '.oneoff-strip', '.oneoff > li', '.oneoff-foot', '.res-objects > .obj', '.obj-row', '.spec-hero', '.spec-grid > .spec', '.std-grid > *', '.faq-grid > *', '.contact-card',
      '.split > *', '.next', '.price-foot', '.foot-grid > *'];
    const els = $$(SEL.join(','));
    els.forEach((el) => {
      el.classList.add('rv');
      const sibs = [...el.parentElement.children].filter((c) => els.includes(c));
      el.style.setProperty('--rv-i', Math.min(6, sibs.indexOf(el)));
    });
    document.documentElement.classList.add('rv-ready');
    const rio = new IntersectionObserver((entries) => entries.forEach((en) => {
      if (en.isIntersecting) { en.target.classList.add('in'); rio.unobserve(en.target); }
    }), { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
    els.forEach((el) => rio.observe(el));
  }

  /* ---------- 7. Owner statement ---------- */
  const fmt = (n) => (n < 0 ? '−' : '+') + Math.abs(n).toLocaleString('ru-RU').replace(/\s/g, ' ') + ' ₽';
  const fmtPlain = (n) => Math.round(n).toLocaleString('ru-RU').replace(/\s/g, ' ') + ' ₽';
  $$('[data-statement]').forEach((st) => {
    const rows = $$('.st-rows li', st);
    const total = rows.reduce((s, li) => s + Number(li.dataset.v), 0);
    const invoice = st.hasAttribute('data-invoice');
    rows.forEach((li, i) => { li.style.setProperty('--i', i); $('.sum', li).textContent = invoice ? fmtPlain(Number(li.dataset.v)) : fmt(Number(li.dataset.v)); });
    const totalEl = $('[data-total]', st);
    totalEl.textContent = fmtPlain(total);
    onView(st, () => {
      st.classList.add('play');
      const t0 = performance.now();
      const tick = (t) => {
        const p = Math.min(1, (t - t0 - 600) / 1300);
        if (p > 0) totalEl.textContent = fmtPlain(total * (1 - Math.pow(1 - p, 3)));
        if (p < 1) requestAnimationFrame(tick);
      };
      totalEl.textContent = fmtPlain(0);
      requestAnimationFrame(tick);
    });
  });

  /* ---------- 7b. Benefit examples: switch by hand or by themselves (a progress line on the active tab;
     its end moves to the next example; hover, focus and being off-screen pause it) ---------- */
  $$('[data-cases]').forEach((box) => {
    const cases = $$('[data-case]', box), tabs = $$('[data-case-tab]', box);
    if (cases.length < 2) return;
    let i = 0;
    const show = (n) => {
      i = (n + cases.length) % cases.length;
      cases.forEach((c, k) => { c.classList.toggle('is-on', k === i); c.toggleAttribute('aria-hidden', k !== i); });
      tabs.forEach((t, k) => { t.classList.toggle('is-on', k === i); t.setAttribute('aria-pressed', String(k === i)); t.classList.toggle('run', false); });
      void tabs[i].offsetWidth;
      tabs[i].classList.add('run');
    };
    tabs.forEach((t, k) => {
      t.addEventListener('click', () => show(k));
      t.addEventListener('animationend', () => { if (t.classList.contains('is-on')) show(i + 1); });
    });
    if ('IntersectionObserver' in window) {
      box.classList.add('idle');
      new IntersectionObserver(([en]) => box.classList.toggle('idle', !en.isIntersecting), { threshold: 0.4 }).observe(box);
    }
  });

  /* ---------- 8. Timelines: a light runs through the stages ---------- */
  function startTimelines() {
    $$('[data-timeline]').forEach((tl) => {
      if (tl.dataset.bound || tl.closest('[hidden]')) return;
      tl.dataset.bound = '1';
      const items = $$('.ti', tl), bar = $('.bar', tl);
      onView(tl, () => {
        tl.classList.add('playing');
        items.forEach((li) => li.classList.remove('on'));
        bar.style.transition = 'none'; bar.style.transform = 'scaleX(0)';
        void tl.offsetWidth; bar.style.transition = '';
        requestAnimationFrame(() => { bar.style.transform = 'scaleX(1)'; });
        const step = 3600 / items.length;
        items.forEach((li, i) => setTimeout(() => li.classList.add('on'), 120 + i * step));
        setTimeout(() => tl.classList.remove('playing'), 200 + items.length * step);
      }, 0.5);
    });
  }
  startTimelines();

  /* ---------- 9. Scenario picker: what happened × which standard ---------- */
  const STD = {
    eco: 'Оптимальный: разумное восстановление работоспособности с минимально необходимыми затратами.',
    opt: 'Премиальный: приоритет надёжности, ресурса и снижения вероятности повторных проблем.',
  };
  const CASES = {
    tap: { title: 'Течёт смеситель в квартире', who: 'Сантехник из проверенной базы. Время визита согласуем с жильцами.',
      eco: 'Устраняем течь: меняем картридж или прокладки, подтягиваем соединения.',
      opt: 'Меняем смеситель на надёжную модель, проверяем подводку и запорные краны, чтобы течь не повторилась.',
      okEco: 'Обычная работа в пределах лимита, без отдельного согласования.',
      okOpt: 'Если новый смеситель дороже лимита, сначала пришлём смету на согласование.' },
    washer: { title: 'Сломалась стиральная машина у жильцов', who: 'Мастер по бытовой технике. Визит согласуем с жильцами.',
      eco: 'Диагностика и ремонт: замена насоса, ремня, датчика или уплотнителя.',
      opt: 'Если ремонт дорогой или поломка повторная, предлагаем замену машины с доставкой и установкой.',
      okEco: 'Ремонт в пределах лимита, без отдельного согласования.',
      okOpt: 'Покупку новой техники согласуем с вами: модель и цену.' },
    vacant: { title: 'Жильцы съехали, квартиру пора сдавать', who: 'Управляющий, клининг и мастер.',
      eco: 'Принимаем квартиру по описи с фото, делаем уборку и мелкий ремонт, запускаем показы.',
      opt: 'Плюс косметический ремонт и замена изношенного. Ищем и проверяем новых жильцов, готовим договор.',
      okEco: 'Мелкие работы в пределах лимита.',
      okOpt: 'Ремонт сверх лимита отдельной сметой. Поиск жильцов оплачивается отдельно.' },
    winter: { title: 'Загородный дом нужно подготовить к зиме', who: 'Управляющий и профильные мастера.',
      eco: 'Осмотр дома, проверка кровли и водостоков, консервация того, что может замёрзнуть.',
      opt: 'Плюс проверка отопления и электрики профильными мастерами, график плановых визитов на зиму с фотоотчётом.',
      okEco: 'В пределах лимита, без отдельного согласования.',
      okOpt: 'Работы по итогам проверки идут отдельной сметой на согласование.' },
    power: { title: 'Выбило автомат, в зале кафе нет света', who: 'Электрик с допуском. Приезд согласуем с вашей сменой.',
      eco: 'Находим причину, восстанавливаем питание, меняем неисправный автомат.',
      opt: 'Плюс ревизия щита и нагрузки по линиям, с рекомендациями, чтобы автомат не выбивало снова.',
      okEco: 'В пределах лимита, без отдельного согласования.',
      okOpt: 'Работы по итогам ревизии идут отдельной сметой на согласование.' },
    grease: { title: 'Переполнен жироуловитель, запах на кухне', who: 'Специализированная бригада по жироудалению.',
      eco: 'Внеплановая откачка и очистка жироуловителя.',
      opt: 'Очищаем жироуловитель, вытяжной зонт, фильтры и вентканалы, ставим кухню на регулярный график.',
      okEco: 'Разовая очистка в пределах лимита.',
      okOpt: 'Регулярный график закрепляем в договоре, дальше без отдельных согласований.' },
    door: { title: 'Не закрывается входная дверь магазина', who: 'Мастер по дверям и замкам.',
      eco: 'Регулируем дверь и доводчик, при необходимости меняем личинку замка.',
      opt: 'Меняем доводчик или замок на более надёжный, проверяем петли и фурнитуру.',
      okEco: 'В пределах лимита, без отдельного согласования.',
      okOpt: 'Если замок или доводчик дороже лимита, согласуем модель и цену.' },
    clean: { title: 'Нужна уборка после ремонта', who: 'Клининговая бригада.',
      eco: 'Генеральная уборка помещения после ремонта.',
      opt: 'Генеральная уборка, мойка окон и витрин, вывоз строительного мусора.',
      okEco: 'В пределах лимита, без отдельного согласования.',
      okOpt: 'Вывоз мусора считаем по объёму, стоимость согласуем заранее.' },
  };
  $$('[data-picker]').forEach((picker) => {
    const ticket = $('[data-ticket]', picker.parentElement);
    const meta = $('[data-t-no]', ticket);
    if (meta) meta.textContent = 'Заявка · ' + new Date().toLocaleDateString('ru-RU');
    const render = () => {
      const c = CASES[$('input[data-case]:checked', picker).value];
      const s = $('input[data-std]:checked', picker).value;
      $('[data-t-title]', ticket).textContent = nb(c.title);
      $('[data-t-std]', ticket).textContent = nb(STD[s]);
      $('[data-t-what]', ticket).textContent = nb(s === 'eco' ? c.eco : c.opt);
      $('[data-t-who]', ticket).textContent = nb(c.who);
      $('[data-t-ok]', ticket).textContent = nb(s === 'eco' ? c.okEco : c.okOpt);
      if (!reduce) { ticket.classList.remove('swap'); void ticket.offsetWidth; ticket.classList.add('swap'); }
    };
    picker.addEventListener('change', render);
  });

  /* ---------- 10. Contacts from the config ---------- */
  const digits = (v) => v.replace(/[^\d+]/g, '');
  const LINKS = {
    phone: (v) => ['tel:' + digits(v), v],
    telegram: (v) => ['https://t.me/' + v.replace(/^@/, ''), '@' + v.replace(/^@/, '')],
    whatsapp: (v) => ['https://wa.me/' + digits(v).replace(/^\+/, ''), v],
    email: (v) => ['mailto:' + v, v],
  };
  const VALUES = { phone: CFG.PHONE, telegram: CFG.TELEGRAM, whatsapp: CFG.WHATSAPP, email: CFG.EMAIL, hours: CFG.HOURS, city: CFG.CITY };
  $$('[data-contact]').forEach((el) => {
    const key = el.dataset.contact, v = (VALUES[key] || '').trim();
    if (!v) { if (!el.textContent.trim()) el.remove(); return; }
    if (LINKS[key]) {
      const [href, text] = LINKS[key](v);
      el.setAttribute('href', href); el.textContent = text;
      if (href.startsWith('http')) { el.target = '_blank'; el.rel = 'noopener'; }
    } else el.textContent = v;
  });

  /* ---------- 11. Form: validation, consent, sending ---------- */
  $$('[data-form]').forEach((form) => {
    const status = $('[data-status]', form), btn = $('[data-submit]', form);
    const btnHtml = btn.innerHTML;
    const setErr = (name, msg) => {
      const input = form.elements[name], err = $(`[data-err="${name}"]`, form);
      input.closest('.field').classList.toggle('invalid', !!msg);
      input.setAttribute('aria-invalid', String(!!msg));
      if (err) err.textContent = msg || '';
      return !msg;
    };
    const say = (text, kind) => { status.textContent = text; status.dataset.kind = kind || ''; };
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const name = form.elements.name.value.trim(), contact = form.elements.contact.value.trim();
      const okName = setErr('name', name ? '' : 'Напишите, как к вам обращаться.');
      const okContact = setErr('contact', contact.replace(/\D/g, '').length >= 10 || /@?[a-zA-Z][\w]{3,}/.test(contact) ? '' : 'Оставьте номер телефона или ник в Telegram, чтобы мы могли связаться.');
      const okConsent = setErr('consent', form.elements.consent.checked ? '' : 'Без согласия на обработку данных мы не сможем принять заявку.');
      if (!okName || !okContact || !okConsent) {
        const first = form.querySelector('[aria-invalid="true"]'); if (first) first.focus();
        say(''); return;
      }
      if (form.elements.company.value) { say('Заявка отправлена. Перезвоним в рабочее время.', 'ok'); form.reset(); return; } // bot trap
      // on the github.io preview there is no PHP, so the form only checks itself there
      const endpoint = /github\.io$/.test(location.hostname) ? '' : CFG.FORM_ENDPOINT;
      if (!endpoint) { say('Заявка заполнена верно. Отправка заработает на основном домене сайта.', 'info'); return; }
      btn.disabled = true; btn.textContent = 'Отправляем…'; say('');
      try {
        const res = await fetch(endpoint, {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ name, contact, role: form.elements.role.value, msg: form.elements.msg.value.trim(),
            consent: true, page: document.title, url: location.href, company: form.elements.company.value }),
        });
        if (!res.ok) throw new Error('HTTP ' + res.status);
        form.reset();
        say('Спасибо! Заявка отправлена. Перезвоним в рабочее время.', 'ok');
        if (window.ym && CFG.METRIKA_ID) window.ym(Number(CFG.METRIKA_ID), 'reachGoal', 'lead');
      } catch (err) {
        const alt = CFG.PHONE ? ` Позвоните нам: ${CFG.PHONE}.` : (CFG.TELEGRAM ? ` Напишите в Telegram: @${CFG.TELEGRAM.replace(/^@/, '')}.` : '');
        say('Не получилось отправить заявку. Проверьте интернет и попробуйте ещё раз.' + alt, 'err');
      } finally {
        btn.disabled = false; btn.innerHTML = btnHtml;
      }
    });
  });

  /* ---------- 11b. Mobile: "request" buttons lead straight to the form; sticky request bar ---------- */
  const mobile = window.matchMedia('(max-width: 960px)');
  const formEl = $('[data-form]'), contactSec = $('#contact');
  if (formEl) {
    const toForm = (smooth) => formEl.scrollIntoView({ behavior: smooth && !reduce ? 'smooth' : 'auto', block: 'start' });
    document.addEventListener('click', (e) => {
      const a = e.target.closest('a[href="#contact"]');
      if (!a || !mobile.matches) return;
      e.preventDefault();
      history.replaceState(null, '', '#contact');
      toForm(true);
    });
    if (location.hash === '#contact' && mobile.matches) window.addEventListener('load', () => setTimeout(() => toForm(false), 60));
  }
  const mcta = $('[data-mcta]');
  if (mcta && contactSec) {
    let past = false, near = false;
    const upd = () => {
      const on = mobile.matches && past && !near && (!menu || menu.hidden);
      mcta.classList.toggle('on', on);
      document.body.classList.toggle('mcta-on', on);
    };
    const onScroll = () => { past = window.scrollY > window.innerHeight * 0.5; upd(); };
    window.addEventListener('scroll', onScroll, { passive: true });
    mobile.addEventListener ? mobile.addEventListener('change', upd) : mobile.addListener(upd);
    if ('IntersectionObserver' in window) new IntersectionObserver(([en]) => { near = en.isIntersecting; upd(); }).observe(contactSec);
    if (menuBtn) menuBtn.addEventListener('click', () => setTimeout(upd, 0));
    onScroll();
  }

  /* ---------- 12. Cookie notice; Yandex Metrica loads only after the visitor accepts ---------- */
  if (CFG.METRIKA_ID) {
    const KEY = 'mw-cookie-consent';
    let choice = null;
    try { choice = localStorage.getItem(KEY); } catch (e) { /* storage blocked */ }
    const loadMetrika = () => {
      (function (m, e, t, r, i, k, a) { m[i] = m[i] || function () { (m[i].a = m[i].a || []).push(arguments); }; m[i].l = 1 * new Date();
        k = e.createElement(t); a = e.getElementsByTagName(t)[0]; k.async = 1; k.src = r; a.parentNode.insertBefore(k, a); })(window, document, 'script', 'https://mc.yandex.ru/metrika/tag.js', 'ym');
      window.ym(Number(CFG.METRIKA_ID), 'init', { clickmap: true, trackLinks: true, accurateTrackBounce: true, webvisor: true });
    };
    if (choice === 'yes') loadMetrika();
    else if (choice !== 'no') {
      const bar = document.createElement('div');
      bar.className = 'cookie'; bar.setAttribute('role', 'region'); bar.setAttribute('aria-label', 'Уведомление о cookie');
      bar.innerHTML = '<p>Мы используем cookie и Яндекс Метрику, чтобы понимать, как работает сайт. Подробнее в <a href="privacy.html">политике обработки персональных данных</a>.</p>'
        + '<div class="cookie-btns"><button class="btn btn--sm" type="button" data-ck="yes">Принять</button><button class="btn btn--sm btn--ghost" type="button" data-ck="no">Отказаться</button></div>';
      document.body.appendChild(bar);
      bar.addEventListener('click', (e) => {
        const b = e.target.closest('[data-ck]'); if (!b) return;
        try { localStorage.setItem(KEY, b.dataset.ck); } catch (err) { /* storage blocked */ }
        if (b.dataset.ck === 'yes') loadMetrika();
        bar.hidden = true;
      });
    }
  }
})();
