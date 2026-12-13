"""Fixes from the first round of client feedback."""
import os, re
SRC = os.path.dirname(__file__)
ROOT = os.path.dirname(SRC)

def rd(rel): return open(os.path.join(ROOT, rel)).read()
def wr(rel, s): open(os.path.join(ROOT, rel), 'w').write(s)
def rep(s, a, b, n=1):
    c = s.count(a)
    assert c == n, (a[:80], c)
    return s.replace(a, b)

# ---------- fonts ----------
p = rd('src/partials.py')
p = rep(p, 'family=Inter+Tight:wght@300;400;500;600&family=Inter:wght@400;500;600&display=swap',
        'family=Manrope:wght@400;500;600;700&display=swap')
wr('src/partials.py', p)

css = rd('assets/site.css')
css = rep(css, '--font-display: "Inter Tight", "Inter", system-ui', '--font-display: "Manrope", system-ui')
css = rep(css, '--font-text: "Inter", system-ui', '--font-text: "Manrope", system-ui')
def ls(m):
    v = float(m.group(1))
    return 'letter-spacing: -%sem' % ('0.02' if v >= 0.03 else '0.01' if v >= 0.02 else m.group(1))
css = re.sub(r'letter-spacing: -(0\.\d+)em', ls, css)
css = rep(css, '--t-h2: clamp(2.125rem, 1.3rem + 3.2vw, 4.25rem);', '--t-h2: clamp(2rem, 1.2rem + 2.8vw, 3.75rem);')
css = rep(css, '--t-h1: clamp(2.5rem, 1.1rem + 5.4vw, 6.5rem);', '--t-h1: clamp(2.375rem, 1.1rem + 4.4vw, 5.5rem);')
css = rep(css, 'font-size: clamp(2.25rem, 1rem + 3.4vw, 4.25rem); line-height: 1.02; font-weight: 500;', 'font-size: clamp(2.125rem, 1rem + 3vw, 3.875rem); line-height: 1.08; font-weight: 500;')
css = rep(css, '.tile h2 { font-size: clamp(2rem, 1rem + 3vw, 4rem); line-height: 1;', '.tile h2 { font-size: clamp(2rem, 1rem + 2.5vw, 3.5rem); line-height: 1.05;')
css = rep(css, '.statement-line { font-family: var(--font-display); font-weight: 400; font-size: clamp(2rem, 1rem + 3.6vw, 4.75rem); line-height: 1.05;',
          '.statement-line { font-family: var(--font-display); font-weight: 400; font-size: clamp(1.875rem, 1rem + 3vw, 4rem); line-height: 1.1;')

# ---------- gate & tiles: no viewport-height coupling, no stretching on hover ----------
css = rep(css, '.gate { min-height: 100svh; display: flex;', '.gate { display: flex;')
css = rep(css, '.tiles { flex: 1; display: flex; gap: 14px; min-height: clamp(420px, 54svh, 700px); }',
          '.tiles { display: flex; gap: 16px; height: clamp(440px, 40vw, 640px); }')
css = rep(css, '  transition: flex-grow 900ms var(--ease), border-color 400ms, transform 400ms var(--ease);\n',
          '  transition: border-color 400ms var(--ease), transform 500ms var(--ease), box-shadow 500ms var(--ease);\n')
css = rep(css, '@media (hover: hover) and (min-width: 961px) { .tiles:hover .tile:hover { flex-grow: 1.3; } }\n', '')
css = rep(css, '.tile:hover .photo img { transform: scale(1.04); }\n', '.tile:hover { transform: translateY(-4px); box-shadow: 0 30px 60px -30px color-mix(in srgb, var(--tile-acc) 55%, transparent); }\n')
css = rep(css, '.tile-go i { width: 48px; height: 48px; border-radius: 50%; display: grid; place-items: center; background: var(--text); color: var(--bg); font-style: normal; font-size: 1.125rem; transition: transform 400ms var(--ease), background 300ms; }',
          '.tile-go i { width: 48px; height: 48px; border-radius: 50%; display: grid; place-items: center; background: var(--text); color: var(--bg); font-style: normal; font-size: 1.125rem; transition: transform 500ms var(--ease), box-shadow 500ms var(--ease); }')
css = rep(css, '.tile:hover .tile-go i { transform: translateX(4px); background: var(--tile-acc); }',
          '.tile:hover .tile-go i { transform: translateX(4px); box-shadow: 0 0 0 6px color-mix(in srgb, var(--tile-acc) 22%, transparent), 0 0 24px color-mix(in srgb, var(--tile-acc) 60%, transparent); }')

# ---------- form fields: only the colour animates, the select arrow stays put ----------
css = rep(css, 'background: rgba(255, 255, 255, 0.04); border: 1px solid var(--line-2); color: var(--text); transition: border-color 200ms, background 200ms;',
          'background-color: rgba(255, 255, 255, 0.04); border: 1px solid var(--line-2); color: var(--text); transition: border-color 200ms, background-color 200ms;')
css = rep(css, '.field input:focus, .field select:focus, .field textarea:focus { outline: none; border-color: var(--acc); background: rgba(255, 255, 255, 0.06); }',
          '.field input:focus, .field select:focus, .field textarea:focus { outline: none; border-color: var(--acc); background-color: rgba(255, 255, 255, 0.06); }')
wr('assets/site.css', css)

# ---------- colours: static gradient headline, no sheen ----------
col = rd('assets/colors.css')
col = rep(col, """.metal { background: linear-gradient(100deg, #8E959F 0%, #FFFFFF 30%, #C9CED5 50%, #FFFFFF 70%, #8E959F 100%); background-size: 220% 100%; -webkit-background-clip: text; background-clip: text; color: transparent; animation: sheen 7s var(--ease-io) 1.5s infinite; }
@keyframes sheen { 0%, 60% { background-position: 100% 0; } 100% { background-position: -120% 0; } }""",
""".metal { background: linear-gradient(180deg, #FFFFFF 0%, #DDE2E8 55%, #A9B0BA 100%); -webkit-background-clip: text; background-clip: text; color: transparent; }
.gate-head h1 .metal { background: linear-gradient(90deg, var(--sapphire-soft) 0%, #EEF1F4 50%, var(--bronze-soft) 100%); -webkit-box-decoration-break: clone; box-decoration-break: clone; -webkit-background-clip: text; background-clip: text; }""")
col = rep(col, '@media (prefers-reduced-motion: reduce) { .metal { animation: none; } }\n', '')
col = rep(col, '@media (max-width: 640px) { .tile { min-height: 620px; } }\n', '')
col += """
/* ---------- reveal on scroll: a short fade with a small rise ---------- */
@keyframes rvIn { from { opacity: 0; translate: 0 26px; } to { opacity: 1; translate: 0 0; } }
.rv-ready .rv { opacity: 0; }
.rv-ready .rv.in { animation: rvIn 900ms var(--ease) both; animation-delay: calc(var(--rv-i, 0) * 90ms); }

/* ---------- tablet & phone: tiles become cards with their own stage for the scene ---------- */
@media (max-width: 960px) {
  .tiles { height: auto; flex-direction: column; gap: 16px; }
  .tile { min-height: 0; flex: none; justify-content: flex-start; }
  .tile::before, .tile::after { display: none; }
  .tile .viz { position: relative; inset: auto; z-index: 0; height: min(72vw, 440px); border-bottom: 1px solid rgba(255, 255, 255, 0.08); }
  .tile--com .viz { background: radial-gradient(75% 70% at 50% 58%, rgba(62, 116, 196, 0.32), transparent 70%), linear-gradient(180deg, #050913, #0A1222); }
  .tile--res .viz { background: radial-gradient(75% 70% at 50% 58%, rgba(201, 162, 106, 0.30), transparent 70%), linear-gradient(180deg, #0B0805, #17110A); }
  .tile-top { z-index: 2; top: 16px; left: 16px; right: 16px; }
  .tile-body { padding: 22px 20px 24px; gap: 14px; }
  .tile--com .tile-body { background: linear-gradient(180deg, #0A1222, #08101D); }
  .tile--res .tile-body { background: linear-gradient(180deg, #17110A, #130E08); }
  .tile h2 { font-size: clamp(2rem, 1.4rem + 3vw, 2.75rem); }
  .tile-foot { padding-top: 16px; }
  .tile-go { width: 100%; justify-content: space-between; }
  .tile { transition: transform 200ms var(--ease); }
  .tile:active { transform: scale(0.985); }
}
"""
wr('assets/colors.css', col)

# ---------- wrap every :hover rule so touch screens never get sticky hover styles ----------
HOVER_MQ = '@media (hover: hover) and (pointer: fine)'

def split_top(sel):
    parts, depth, cur = [], 0, ''
    for ch in sel:
        if ch == '(': depth += 1
        if ch == ')': depth -= 1
        if ch == ',' and depth == 0: parts.append(cur); cur = ''
        else: cur += ch
    parts.append(cur)
    return [p.strip() for p in parts if p.strip()]

def match_brace(s, i):
    depth = 0
    for j in range(i, len(s)):
        if s[j] == '{': depth += 1
        elif s[j] == '}':
            depth -= 1
            if depth == 0: return j
    raise ValueError('unbalanced')

def transform(s):
    out, i = [], 0
    while i < len(s):
        j = s.find('{', i)
        if j < 0: out.append(s[i:]); break
        semi = s.find(';', i)
        pre = s[i:j]
        # a lone statement such as an @import before the next block
        if 0 <= semi < j and pre.lstrip().startswith('@'):
            out.append(s[i:semi + 1]); i = semi + 1; continue
        k = match_brace(s, j)
        body = s[j + 1:k]
        lead = re.match(r'(\s*(?:/\*.*?\*/\s*)*)', pre, re.S).group(1)
        sel = pre[len(lead):]
        if sel.strip().startswith('@media') or sel.strip().startswith('@supports'):
            out.append(lead + sel + '{' + transform(body) + '}')
        elif sel.strip().startswith('@'):
            out.append(pre + '{' + body + '}')
        elif ':hover' in sel:
            parts = split_top(sel)
            hov = [p for p in parts if ':hover' in p]
            rest = [p for p in parts if ':hover' not in p]
            ws = re.match(r'\s*', sel).group(0)
            chunk = lead + ws
            if rest: chunk += ', '.join(rest) + ' {' + body + '}\n'
            chunk += HOVER_MQ + ' { ' + ', '.join(hov) + ' {' + body + '} }'
            out.append(chunk)
        else:
            out.append(pre + '{' + body + '}')
        i = k + 1
    return ''.join(out)

for f in ('assets/site.css', 'assets/colors.css'):
    s = rd(f)
    t = transform(s)
    assert t.count('{') == t.count('}'), f
    wr(f, t)
    print(f, 'hover rules wrapped:', t.count(HOVER_MQ))

# ---------- tiles: scene placement for the stacked layout ----------
ix = rd('src/index.body.html')
ix = rep(ix, 'data-scene="commercial" data-cy="0.3" data-cym="0.25" data-zoom="0.78"', 'data-scene="commercial" data-cy="0.3" data-cym="0.54" data-zoom="0.78" data-zoomm="1.05"')
ix = rep(ix, 'data-scene="residential" data-cy="0.32" data-cym="0.26" data-zoom="0.85"', 'data-scene="residential" data-cy="0.32" data-cym="0.56" data-zoom="0.85" data-zoomm="1.1"')
wr('src/index.body.html', ix)
print('done')
