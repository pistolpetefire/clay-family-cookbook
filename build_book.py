import json, re, html, unicodedata, sys, math
exec(open('/workspace/recime-cookbook/classify.py').read())
from weasyprint import HTML

OUT = '/workspace/recime-cookbook/Clay-Family-Cookbook.pdf'

# ---------- revision (bump for each published revision) ----------
REVISION = 3
REVISION_DATE = "December 11, 2026"

# ---------- cleaning ----------
REPL = {'\u2011':'-', '\u2010':'-', '\u02da':'\u00b0', '\u2043':'\u2013', '\u25a0':'', '\u2063':'', '\u200b':'', '\u200d':'',
        '\ufe0f':'', '\ufe0e':'', '\u203c':'', '\u00a0':' ', '\u2022':'', '\u2192':'\u2192'}
def is_emoji(ch):
    o = ord(ch)
    return (0x1F000 <= o <= 0x1FAFF) or (0x2600 <= o <= 0x27BF) or (0x1F1E6 <= o <= 0x1F1FF) or (0xE000 <= o <= 0xF8FF) or o in (0x2B50, 0x2B55, 0x2705, 0x231A, 0x231B)
def clean(s):
    if s is None: return ''
    s = html.unescape(str(s))
    s = ''.join(REPL.get(ch, ch) for ch in s)
    s = ''.join(ch for ch in s if not is_emoji(ch) and (unicodedata.category(ch)[0] != 'C' or ch in '\n\t'))
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'\s+([,.;:!?])', r'\1', s)
    s = re.sub(r'([,;])(?=[A-Za-z])', r'\1 ', s)
    s = re.sub(r'\(\s+', '(', s); s = re.sub(r'\s+\)', ')', s)
    s = re.sub(r'\.{4,}', '...', s)
    return s.strip(' -\u2013')
ACR = {'BBQ','AI','KFC','USA','II','III'}
SMALL = {'a','an','and','as','at','but','by','for','in','of','on','or','the','to','with','au','di','al','n'}
def tcase(t):
    letters = [c for c in t if c.isalpha()]
    if not letters: return t
    up = sum(c.isupper() for c in letters)/len(letters)
    words = t.split(' ')
    out = []
    for i, w in enumerate(words):
        core = re.sub(r'[^A-Za-z]', '', w)
        if core.upper() in ACR: out.append(w.upper()); continue
        lw = w.lower()
        if i > 0 and core.lower() in SMALL and up >= 0.7: out.append(lw); continue
        if up < 0.7: # mixed/lowercase title: capitalise each word, keep existing capitals
            if i > 0 and core.lower() in SMALL and w == w.lower(): out.append(w); continue
            out.append(re.sub(r'^([^A-Za-z]*)([a-z])', lambda m: m.group(1)+m.group(2).upper(), w)); continue
        out.append(re.sub(r'^([^A-Za-z]*)([a-z])', lambda m: m.group(1)+m.group(2).upper(), lw))
    s = ' '.join(out)
    s = re.sub(r"(\w)'S\b", r"\1's", s)
    s = re.sub(r'\b(\d+)G\b', r'\1g', s)
    s = s.replace('Fil a ', 'Fil A ').replace(' Ish ', '-ish ')
    return s
def clean_title(t):
    t = clean(t)
    t = re.sub(r'\s*[\u2013-]\s*Get recipe$', '', t, flags=re.I)
    t = re.sub(r'\s*-\s*(EASY )?KETO REC\w*.*$', '', t, flags=re.I)
    t = re.sub(r'\s*\[\s*$', '', t)
    t = re.sub(r'\s+Serves\s+[\d\s-]+$', '', t, flags=re.I)
    t = re.sub(r'\[\s*', '(', t); t = re.sub(r'\s*\]', ')', t)
    if t.count('(') > t.count(')'): t += ')'
    t = t.strip(' ,!-')
    return tcase(t)

STEP_RE = re.compile(r'^\s*(?:step\s*\d+\s*[:.)\-\u2013]?|\d+\s*[.)]+\s*[)]?|\d+\s*[:\-\u2013]\s+|\(\d+\)|[-*\u2013\u2014])\s*', re.I)
SUBHEAD_RE = re.compile(r'^(how to|make the|making the|prep the|prepare the|cook the|cooking the|for the|to make|assemble|assembly|combine|the sauce|sauce|marinade|topping|toppings|to serve|serving)\b', re.I)
def is_heading(s, max_len=48):
    if s.startswith('@@H@@'): return True
    if len(s.split()) <= 7 and not re.search(r'[.!?,;)]$', s) and SUBHEAD_RE.match(s) and not re.search(r'\d', s): return True
    return (s.endswith(':') and len(s) <= max_len and not re.search(r'\d+\s*(g|oz|cup|tbsp|tsp|lb)', s, re.I))
def clean_step(s):
    s = clean(s)
    prev = None
    while prev != s:
        prev = s
        s = STEP_RE.sub('', s, count=1).strip()
    return s
def clean_ing(s):
    if isinstance(s, str) and s.startswith('@@H@@'):
        return '@@H@@' + clean(s[5:]).rstrip(':').strip()
    s = clean(s)
    s = re.sub(r'^[-*\u2013\u2014]\s*', '', s)
    return s

def esc(s): return html.escape(s, quote=True)
def autolink(s):
    return esc(s)

def fmt_time(t):
    if not t: return None
    t = str(t).strip()
    m = re.fullmatch(r'(\d+)h', t)
    if m: return f'{m.group(1)} hr'
    m = re.fullmatch(r'(\d+)m', t)
    if m: return f'{m.group(1)} min'
    return t

# ---------- data ----------
recs = json.load(open('/workspace/recime-cookbook/all_recipes.json'))
blank, partial, odd_serv = [], [], []
book = {k: [] for k in ORDER}
for r in recs:
    ings = [x for x in (clean_ing(i) for i in r['ingredients']) if x]
    steps = [x for x in (clean_step(i) for i in r['instructions']) if x]
    if not ings or not steps:
        blank.append((r['title'], r['id'], 'no ingredients' if not ings else '', 'no instructions' if not steps else '')); continue
    serv = r.get('servings')
    if serv is not None and (serv > 50 or serv <= 0):
        odd_serv.append((r['title'], serv)); serv = None
    rec = dict(id=r['id'], slug='r-'+r['id'][:8], title=clean_title(r['title']), ings=ings, steps=steps, serv=serv,
               prep=fmt_time(r.get('prep_time')), cook=fmt_time(r.get('cook_time')),
               src_label=clean(r.get('source_label')) or None, src_url=r.get('source_url') or r.get('website_url') or None,
               recime=r.get('url'), chapter=classify(r))
    if not ings or not steps:
        partial.append((rec['title'], r['id'], 'no instructions' if not steps else 'no ingredients'))
    book[rec['chapter']].append(rec)

# ---------- Aldi chapter (kept as its own chapter) ----------
ALDI_CH = "Poor College Kid Recipes (Aldi's)"
COST_OVR = {'aldi-01': '~$15', 'aldi-02': 'under $15', 'aldi-27': 'just over $10', 'aldi-41': 'under $10',
            'aldi-43': 'about $9\u201310', 'aldi-44': 'about $9\u201310', 'aldi-49': 'under $10', 'aldi-36': 'about $10'}
_M = r'\$\d+(?:\.\d\d)?(?:\s*[\u2013-]\s*\$?\d+(?:\.\d\d)?)?'
def aldi_cost(r):
    if r['id'] in COST_OVR: return COST_OVR[r['id']]
    n = r.get('notes') or ''
    m = re.search(r'(?:Aldi total per creator|Creator total|total on camera|Estimated Aldi cost|Est\. Aldi cost)\s*:?\s*(~?)\s*(' + _M + ')', n, re.I)
    if m: return (m.group(1) or '') + m.group(2)
    m = re.search(r'about (' + _M + r')', n, re.I)
    if m: return 'about ' + m.group(1)
    return None
aldi_raw = json.load(open('/workspace/recime-cookbook/aldi_college_recipes.json'))
for r in aldi_raw:
    ings = [x for x in (clean_ing(i) for i in r['ingredients']) if x]
    steps = [x for x in (clean_step(i) for i in r['instructions']) if x]
    if not ings or not steps:
        blank.append((r['title'], r['id'], 'no ingredients' if not ings else '', 'no instructions' if not steps else '')); continue
    serv = r.get('servings')
    if serv is not None and (serv > 50 or serv <= 0):
        odd_serv.append((r['title'], serv)); serv = None
    rec = dict(id=r['id'], slug='r-'+r['id'], title=clean_title(r['title']), ings=ings, steps=steps, serv=serv,
               prep=fmt_time(r.get('prep_time')), cook=fmt_time(r.get('cook_time')),
               src_label=clean(r.get('source_label')) or None, src_url=r.get('source_url') or None,
               recime=None, chapter=ALDI_CH, cost=aldi_cost(r), aldi=True)
    book[ALDI_CH].append(rec)

# ---------- EXTRA CHAPTERS (one JSON file per chapter in extra_chapters/) ----------
# File format: {"chapter": "Name", "source_label": "Author or book", "source_url": null,
#               "recipes": [{"id": "x-01", "title": ..., "ingredients": [...], "instructions": [...],
#                            "servings": 4, "prep_time": "10m", "cook_time": "20m", "notes": null}]}
import glob as _glob
def parse_servings(v):
    if v is None: return None, None
    s = str(v).strip()
    if not s: return None, None
    if re.fullmatch(r'\d+', s):
        n = int(s); return (n if 0 < n <= 50 else None), None
    m = re.fullmatch(r'(\d+)\s*(bites?|mini)', s, re.I)
    if m: return None, f'Makes {m.group(1)} {m.group(2).lower()}'
    m = re.fullmatch(r'(\d+)\s*[-\u2013]\s*(\d+)', s)
    if m: return None, f'Serves {m.group(1)}\u2013{m.group(2)}'
    return None, None   # e.g. "Makes" with no number
def fmt_time2(t):
    if not t: return None
    t = str(t).strip()
    t = re.sub(r'\b(\d+)\s*Mins?\b', r'\1 min', t, flags=re.I)
    t = re.sub(r'\b(\d+(?:-\d+)?)\s*Hours?\b', r'\1 hr', t, flags=re.I)
    return fmt_time(t) if re.fullmatch(r'\d+[hm]', t) else t
for _f in sorted(_glob.glob('/workspace/recime-cookbook/extra_chapters/*.json')):
    _d = json.load(open(_f)); _ch = _d['chapter']
    if _ch not in ORDER: ORDER.append(_ch)
    book.setdefault(_ch, [])
    for r in _d['recipes']:
        ings = [x for x in (clean_ing(i) for i in r['ingredients']) if x]
        steps = [x for x in (clean_step(i) for i in r['instructions']) if x]
        if not ings or not steps:
            blank.append((r['title'], r['id'], 'no ingredients' if not ings else '', 'no instructions' if not steps else '')); continue
        serv, serv_label = parse_servings(r.get('servings'))
        book[_ch].append(dict(id=r['id'], slug='r-'+r['id'], title=clean_title(r['title']), ings=ings, steps=steps, serv=serv, serv_label=serv_label,
            prep=fmt_time2(r.get('prep_time')), cook=fmt_time2(r.get('cook_time')),
            src_label=clean(r.get('source_label') or _d.get('source_label')) or None,
            src_url=r.get('source_url') or _d.get('source_url') or None, recime=None, chapter=_ch))
for k in ORDER: book[k].sort(key=lambda x: re.sub(r'[^a-z0-9 ]', '', x['title'].lower()))
N = sum(len(v) for v in book.values())

# ---------- sizing ----------
def estimate(rec, f):
    # chars per line from column widths (pt) and avg glyph width ~0.5em
    left_w, right_w = 0.37*7.5*72 - 14, 0.63*7.5*72 - 30
    cl, cr = left_w/(0.5*f), right_w/(0.5*f)
    L = sum(math.ceil(max(len(i),1)/cl) + 0.38 for i in rec['ings']) + 2.2
    R = sum(math.ceil(max(len(s),1)/cr) + 0.62 for s in rec['steps']) + 2.2
    return max(L, R) * f * 1.42
AVAIL = 0.80 * (11 - 0.55 - 0.85 - 1.55) * 72   # body height budget in pt
def pick_size(rec):
    f = 13.0
    while f > 6.5 and estimate(rec, f) > AVAIL: f -= 0.25
    return f

# ---------- html ----------
CSS = open('/workspace/recime-cookbook/book.css').read()

def recipe_html(rec, chap_no, f):
    pills = []
    if rec['serv']: pills.append(f'<span class="pill">Serves {rec["serv"]}</span>')
    elif rec.get('serv_label'): pills.append(f'<span class="pill">{esc(rec["serv_label"])}</span>')
    if rec['prep']: pills.append(f'<span class="pill">Prep {esc(rec["prep"])}</span>')
    if rec['cook']: pills.append(f'<span class="pill">Cook {esc(rec["cook"])}</span>')
    if rec.get('cost'): pills.append(f'<span class="pill cost">Est. Aldi cost: {esc(rec["cost"])}</span>')
    pills.append(f'<span class="pill soft">{len([i for i in rec["ings"] if not is_heading(i)])} ingredients</span>')
    if rec['steps']: pills.append(f'<span class="pill soft">{len([s for s in rec["steps"] if not is_heading(s)])} steps</span>')
    # ingredients
    li = []
    for i in rec['ings']:
        if is_heading(i): li.append(f'<li class="sub">{esc(i.replace("@@H@@", "").rstrip(":"))}</li>')
        else: li.append(f'<li>{esc(i)}</li>')
    ing_html = f'<ul class="ings">{"".join(li)}</ul>' if rec['ings'] else '<p class="missing">Ingredients were not listed in ReciMe.</p>'
    st = []; n = 0
    for s in rec['steps']:
        if is_heading(s): st.append(f'<div class="ssub">{esc(s.rstrip(":"))}</div>')
        else:
            n += 1; st.append(f'<div class="step"><span class="num">{n}</span><div class="txt">{esc(s)}</div></div>')
    step_html = ''.join(st) if rec['steps'] else '<p class="missing">Instructions were not listed in ReciMe.</p>'
    if not rec['ings'] or not rec['steps']:
        if rec['src_url']:
            step_html += f'<p class="missing">See the original recipe: <a href="{esc(rec["src_url"])}">{esc(rec["src_label"] or rec["src_url"])}</a></p>'
    src = ''
    if rec['src_url']:
        src = f'Source: <a href="{esc(rec["src_url"])}">{esc(rec["src_label"] or "original recipe")}</a>'
    elif rec['src_label']:
        src = f'Source: {esc(rec["src_label"])}'
    else:
        src = 'From the Clay family ReciMe collection'
    title_cls = 'title long' if len(rec['title']) > 48 else 'title'
    return f'''<section class="recipe" id="{rec['slug']}" style="font-size:{f}pt">
<div class="rfoot"><span class="src">{src}</span><a class="back" href="#contents">&#8617; Back to Contents</a></div>
<header class="band"><div class="chap">Chapter {chap_no} &middot; {esc(rec['chapter'])}</div>
<h2 class="{title_cls}">{esc(rec['title'])}</h2><div class="pills">{''.join(pills)}</div></header>
<table class="body"><tr><td class="lcol"><h3>Ingredients</h3>{ing_html}</td><td class="rcol"><h3>Instructions</h3>{step_html}</td></tr></table>
</section>'''

COVER_SVG = '''<svg class="orn" viewBox="0 0 200 40" xmlns="http://www.w3.org/2000/svg"><g fill="none" stroke="#B5532E" stroke-width="1.4" stroke-linecap="round">
<line x1="10" y1="20" x2="78" y2="20"/><line x1="122" y1="20" x2="190" y2="20"/>
<path d="M100 6 C92 14 92 26 100 34 C108 26 108 14 100 6 Z" fill="#B5532E" fill-opacity="0.15"/>
<path d="M86 20 C90 12 96 12 100 20 C104 28 110 28 114 20"/><circle cx="82" cy="20" r="2" fill="#B5532E"/><circle cx="118" cy="20" r="2" fill="#B5532E"/></g></svg>'''

def build(sizes):
    parts = [f'<!doctype html><html><head><meta charset="utf-8"><title>Clay Family Cookbook</title><meta name="author" content="Clay Family"><style>{CSS}</style></head><body>']
    parts.append(f'''<section class="cover"><div class="frame">
<div class="kicker">From Our Kitchen to Yours</div>{COVER_SVG}
<h1 class="ctitle">Clay Family<br/>Cookbook</h1>
<div class="csub">Family Recipe Collection</div>{COVER_SVG}
<div class="ccount">{N} recipes &nbsp;&middot;&nbsp; {len(ORDER)} chapters</div>
<div class="crev">Revision {REVISION} &nbsp;&middot;&nbsp; {REVISION_DATE}</div>
<div class="cfoot">Gathered from our ReciMe kitchen &middot; 2026</div></div></section>''')
    toc = ['<section class="toc" id="contents"><h1 class="tochead">Contents</h1><div class="toccols">']
    for ci, ch in enumerate(ORDER, 1):
        toc.append(f'<div class="tch"><a href="#ch{ci}"><span class="tnum">{ci:02d}</span> {esc(ch)}</a></div>')
        for rec in book[ch]:
            toc.append(f'<div class="tr"><a href="#{rec["slug"]}">{esc(rec["title"])}</a></div>')
    toc.append('</div></section>')
    parts += toc
    for ci, ch in enumerate(ORDER, 1):
        parts.append(f'''<section class="divider" id="ch{ci}"><div class="dnum">Chapter {ci:02d}</div>{COVER_SVG}
<h1 class="dtitle">{esc(ch)}</h1><div class="dcount">{len(book[ch])} recipes</div>
<a class="dback" href="#contents">Back to Contents</a></section>''')
        for rec in book[ch]:
            parts.append(recipe_html(rec, f'{ci:02d}', sizes[rec['slug']]))
    parts.append('</body></html>')
    return ''.join(parts)

def render(sizes):
    doc = HTML(string=build(sizes), base_url='/workspace/recime-cookbook/').render()
    anchor_page = {}
    for pi, p in enumerate(doc.pages):
        for a in p.anchors: anchor_page.setdefault(a, pi)
    return doc, anchor_page

if __name__ == '__main__':
    allrec = [r for ch in ORDER for r in book[ch]]
    order = [r['slug'] for r in allrec]
    sizes = {r['slug']: pick_size(r) for r in allrec}
    if '--reuse' in sys.argv:
        old = json.load(open('/workspace/recime-cookbook/build_meta.json'))['sizes']
        sizes = {s: old.get(s, sizes[s]) for s in sizes}
    NEW = set(order) - set(old.keys()) if '--reuse' in sys.argv else set(order)
    if '--refit' in sys.argv:
        NEW |= set(json.load(open('/workspace/recime-cookbook/carb_balance_changes.json'))['main'] + ['r-' + x for x in json.load(open('/workspace/recime-cookbook/carb_balance_changes.json'))['aldi']])
    MAXF = 13.0
    def overflows(doc, ap):
        total = len(doc.pages)
        starts = sorted(set(ap[k] for k in ap if k.startswith('r-') or re.fullmatch(r'ch\d+', k)))
        over = []
        for s in order:
            p = ap[s]; nxt = next((q for q in starts if q > p), total)
            if nxt - p != 1: over.append(s)
        return over
    # phase 1: shrink until nothing overflows
    for it in range(10):
        doc, ap = render(sizes); over = overflows(doc, ap)
        print(f'shrink {it}: pages={len(doc.pages)} overflow={len(over)}', flush=True)
        if not over: break
        for s in over: sizes[s] = max(5.5, sizes[s] - 0.5)
    # phase 2: grow each recipe as large as fits (cap MAXF), reverting any that overflow
    frozen = set()
    for step in [2.0, 1.0, 0.5, 0.25]:
        for rep in range(2):
            trial = dict(sizes); cand = [s for s in order if s in NEW and s not in frozen and sizes[s] < MAXF]
            if not cand: break
            for s in cand: trial[s] = min(MAXF, sizes[s] + step)
            doc, ap = render(trial); over = set(overflows(doc, ap))
            grown = 0
            for s in cand:
                if s in over: 
                    if step == 0.25: frozen.add(s)
                else: sizes[s] = trial[s]; grown += 1
            print(f'grow step {step} rep {rep}: tried {len(cand)} grew {grown} overflow {len(over)}', flush=True)
            if not over: break
    doc, ap = render(sizes); over = overflows(doc, ap); total = len(doc.pages)
    print('final pages', total, 'overflow', len(over), flush=True)
    assert not over
    doc.write_pdf(OUT)
    json.dump(dict(sizes=sizes, blank=blank, partial=partial, odd_serv=odd_serv, chapters={k: [(r['title'], r['slug'], ap[r['slug']]+1) for r in book[k]] for k in ORDER}, chap_pages={k: ap[f'ch{i}']+1 for i,k in enumerate(ORDER,1)}, total=total, toc_page=ap['contents']+1),
              open('/workspace/recime-cookbook/build_meta.json','w'), indent=1)
    print('done', OUT)
