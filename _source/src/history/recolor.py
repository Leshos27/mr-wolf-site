import os
SRC = os.path.dirname(__file__)
ROOT = os.path.dirname(SRC)

def patch(path, pairs):
    p = os.path.join(ROOT, path)
    s = open(p).read()
    for a, b, n in pairs:
        c = s.count(a)
        assert c == n, (path, a, c)
        s = s.replace(a, b)
    open(p, 'w').write(s)

patch('src/partials.py', [
    ('<link rel="stylesheet" href="assets/site.css">', '<link rel="stylesheet" href="assets/site.css">\n<link rel="stylesheet" href="assets/colors.css">', 1),
    ('<footer class="foot">\n  <div class="wrap">\n', '<footer class="foot">\n  <div class="wrap">\n    <div class="foot-mark" data-brand data-fit aria-hidden="true">Mr. Wolf</div>\n', 1),
])
patch('src/index.body.html', [
    ('<section class="section" id="approach"', '<section class="section band-platinum" id="approach"', 1),
    ('<section class="section--tight" aria-labelledby="pilot-h">', '<section class="section band-deep" aria-labelledby="pilot-h">', 1),
])
patch('src/commercial.body.html', [
    ('<section class="section" style="padding-top: 0" aria-labelledby="money-h">', '<section class="section band-deep" aria-labelledby="money-h">', 1),
    ('<section class="section" style="padding-top: 0" aria-labelledby="start-h">', '<section class="section" aria-labelledby="start-h">', 1),
    ('<section class="section" id="terms" aria-labelledby="terms-h" style="padding-top: 0">', '<section class="section band-platinum" id="terms" aria-labelledby="terms-h">', 1),
    ('<section class="section" style="padding-top: 0" aria-labelledby="faq-h">', '<section class="section" aria-labelledby="faq-h">', 1),
])
patch('src/residential.body.html', [
    ('<section class="section" id="money" aria-labelledby="money-h">', '<section class="section band-deep" id="money" aria-labelledby="money-h">', 1),
    ('<section class="section" style="padding-top: 0" aria-labelledby="std-h">', '<section class="section" aria-labelledby="std-h">', 1),
    ('<section class="section" id="terms" style="padding-top: 0" aria-labelledby="terms-h">', '<section class="section band-platinum" id="terms" aria-labelledby="terms-h">', 1),
    ('<section class="section" style="padding-top: 0" aria-labelledby="faq-h">', '<section class="section" aria-labelledby="faq-h">', 1),
])
patch('assets/site.js', [
    ("tint: i % 9 === 0 ? 'steel' : i % 13 === 0 ? 'champ' : 'white'", "tint: i % 4 === 0 ? 'steel' : i % 7 === 0 ? 'champ' : 'white'", 1),
    ("steel: [143, 181, 218], champ: [215, 191, 147]", "steel: [92, 143, 222], champ: [214, 176, 116]", 1),
    ("glow.addColorStop(0, `rgba(235, 240, 245, ${0.06 + 0.2 * ease(p)})`);\n      glow.addColorStop(1, 'rgba(235, 240, 245, 0)');",
     "glow.addColorStop(0, `rgba(225, 233, 245, ${0.06 + 0.22 * ease(p)})`);\n      glow.addColorStop(0.45, `rgba(62, 116, 196, ${0.05 + 0.12 * ease(p)})`);\n      glow.addColorStop(1, 'rgba(62, 116, 196, 0)');", 1),
    ("  /* ---------- 5. Tiles:",
     """  /* ---------- 4b. Footer wordmark fits the width ---------- */
  const fit = () => $$('[data-fit]').forEach((el) => {
    const box = el.parentElement, cs = getComputedStyle(box);
    const w = box.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
    el.style.fontSize = '100px';
    el.style.fontSize = Math.floor(100 * w / el.scrollWidth * 0.995) + 'px';
  });
  fit(); window.addEventListener('resize', fit);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);

  /* ---------- 5. Tiles:""", 1),
])
print('patched')
