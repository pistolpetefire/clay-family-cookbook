import json, re, html, unicodedata, sys, math
sys.path.insert(0, '.')
import macros
exec(open('classify.py').read())
from weasyprint import HTML

OUT = 'Clay-Family-Cookbook.pdf'

# ---------- revision (automatic) ----------
# revision.json holds the current revision and its date. The first build on a
# new day (US Central time) bumps the revision and stamps that day's date, so
# the cover never goes stale. Rebuilding again the same day keeps both.
def _revision():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    today = datetime.now(ZoneInfo('America/Chicago')).date().isoformat()
    try:
        r = json.load(open('revision.json'))
    except FileNotFoundError:
        r = {'revision': 0, 'date': ''}
    if r['date'] != today:
        r = {'revision': r['revision'] + 1, 'date': today}
        open('revision.json', 'w').write(json.dumps(r, indent=1) + '\n')
    d = datetime.strptime(r['date'], '%Y-%m-%d')
    return r['revision'], f"{d:%B} {d.day}, {d.year}"
REVISION, REVISION_DATE = _revision()

# ---------- cleaning ----------
REPL = {'\u2011':'-', '\u2010':'-', '\u02da':'\u00b0', '\u2043':'\u2013', '\u25a0':'', '\u2063':'', '\u200b':'', '\u200d':'',
        '\ufe0f':'', '\ufe0e':'', '\u203c':'', '\u00a0':' ', '\u2022':'', '\u2192':'\u2192'}
def is_emoji(ch):
    o = ord(ch)
    return (0x1F000 <= o <= 0x1FAFF) or (0x2600 <= o <= 0x27BF) or (0x1F1E6 <= o <= 0x1F1FF) or (0xE000 <= o <= 0xF8FF) or o in (0x2B50, 0x2B55, 0x2705, 0x231A, 0x231B)
TYPOS = [(r'\bpeprika\b','paprika'), (r'\bparika\b','paprika'), (r'\bvinager\b','vinegar'), (r'\bromain\b','romaine'),
         (r'\bsiracha\b','sriracha'), (r'\bonion powered\b','onion powder'), (r'\bonion ponder\b','onion powder'),
         (r'\bclioves\b','cloves'), (r'\bbox’s\b','boxes')]
def fix_typos(s):
    for a, b in TYPOS:
        s = re.sub(a, lambda m, b=b: b[0].upper()+b[1:] if m.group(0)[0].isupper() else b, s, flags=re.I)
    return s
def clean(s):
    if s is None: return ''
    s = fix_typos(macros.unesc(html.unescape(str(s))))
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
# recipes removed because the written steps are missing, cut off, or belong to another dish
DROP = set('''94ae6e8a 618b0e8a cd55ef6e f7bd336b eca70ff2 e1e9b77f db61b6c1 66a91193 6a876c6b 7033aa7b d5218fd6 d33d0b76
cd754a34 c7affd84 c0f09ec5 bf404c4f bca1700d bb58fb11 b7910596 b6b26d2f b4aea57e b1a7fa39 293e2efa b06ca08d ae23a9ba a9a95e38
a890199c a76fdf9b a068d88c 9e394af6 82300f00 303ded69 6e382046 63aacec3 64ad07da 612a049e 567440bd 54200f58 530377ad 4ff2b2af
4e770c0e 4845358f 41286343 3970f465 35869d19 333528df 2a9b60a1 1a7442ba ff627413 ad0620f0 16db24b7 093005db 0835630e 0764cc4b
0585d3e7 0cbb56b6 20090bf1'''.split())
# steps that were only missing their ending: (recipe id, old, new)
STEPFIX = [('c17-001', 'filling them', 'filling them about 3/4 full.'),
           ('c17-005', 'creamy peanut', 'creamy peanut butter.'),
           ('c17-055', 'to ensure even', 'to ensure even cooking.'),
           ('c17-062', 'until golden brown', 'until golden brown).'),
           ('5827fba4', 'until the', 'until the chicken reaches 165°F.'),
           ('ab1c3aca', 'together.', 'Mix the chicken, cheddar, egg and baking powder together.'),
           ('8d5bd768', '200F', '200°C (400°F)')]
seen_recipe = set()
def prep_steps(r):
    out = []
    for x in r['instructions']:
        for rid, a, b in STEPFIX:
            if r['id'].startswith(rid) and b not in x and x.rstrip().endswith(a) : x = x.rstrip()[:-len(a)] + b
            elif r['id'].startswith(rid) and rid == '8d5bd768': x = x.replace('at 200F', 'at 200°C (400°F)')
        x = clean_step(x)
        if x and not (len(x) > 25 and x in out): out.append(x)
    return out
def skip(r, ings, steps):
    if r['id'][:8] in DROP: return True
    key = (re.sub('[^a-z]', '', r['title'].lower()), tuple(ings))
    if key in seen_recipe: return True
    seen_recipe.add(key); return False
def add_macros(rec, sauce=False):
    stated = rec['serv']
    if not stated and rec.get('serv_label'):
        m = re.search(r'\d+', rec['serv_label']); stated = int(m.group()) if m else None
    rec['mac'], rec['mserv'], rec['assumed'] = macros.per_serving(rec['raw_ings'], stated, ' '.join(rec['steps'] + rec['raw_ings']), sauce, bool(rec.get('aldi') or rec.get('trust_servings') or rec['id'].startswith('c17')))
    if rec['assumed']: rec['serv'] = None; rec['serv_label'] = None
    elif rec['mserv'] and not rec['serv'] and not rec.get('serv_label'): rec['serv'] = rec['mserv']
    if rec.get('macro_groups'):
        # one recipe page holding several separate batches (e.g. three sauces): macros per ingredient group
        groups = []
        for i in rec['raw_ings']:
            if isinstance(i, str) and i.startswith('@@H@@'): groups.append((clean(i[5:]).rstrip(':').strip(), []))
            elif groups: groups[-1][1].append(i)
        rec['mgroups'] = [(g, macros.per_serving(l, None, '', True)[0]) for g, l in groups if l]
        rec['mac'] = max((m for _, m in rec['mgroups']), key=lambda m: m['cal'])
        rec['mserv'], rec['assumed'] = 0, False

recs = json.load(open('all_recipes.json'))
blank, partial, odd_serv = [], [], []
book = {k: [] for k in ORDER}
for r in recs:
    ings = [x for x in (clean_ing(i) for i in r['ingredients']) if x]
    steps = prep_steps(r)
    if not ings or not steps:
        blank.append((r['title'], r['id'], 'no ingredients' if not ings else '', 'no instructions' if not steps else '')); continue
    if skip(r, ings, steps): continue
    serv = r.get('servings')
    if serv is not None and (serv > 50 or serv <= 0):
        odd_serv.append((r['title'], serv)); serv = None
    rec = dict(id=r['id'], slug='r-'+r['id'][:8], title=clean_title(r['title']), ings=ings, steps=steps, serv=serv,
               prep=fmt_time(r.get('prep_time')), cook=fmt_time(r.get('cook_time')),
               src_label=clean(r.get('source_label')) or None, src_url=r.get('source_url') or r.get('website_url') or None,
               recime=r.get('url'), chapter=classify(r), macro_groups=bool(r.get('macro_groups')), trust_servings=bool(r.get('trust_servings')))
    if not ings or not steps:
        partial.append((rec['title'], r['id'], 'no instructions' if not steps else 'no ingredients'))
    rec['raw_ings'] = r['ingredients']; add_macros(rec, rec['chapter'].startswith('Sauces'))
    book[rec['chapter']].append(rec)

# ---------- Aldi chapter (kept as its own chapter) ----------
SITE = 'https://pistolpetefire.github.io/clay-family-cookbook/'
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
aldi_raw = json.load(open('aldi_college_recipes.json'))
for r in aldi_raw:
    ings = [x for x in (clean_ing(i) for i in r['ingredients']) if x]
    steps = prep_steps(r)
    if not ings or not steps:
        blank.append((r['title'], r['id'], 'no ingredients' if not ings else '', 'no instructions' if not steps else '')); continue
    if skip(r, ings, steps): continue
    serv = r.get('servings')
    if serv is not None and (serv > 50 or serv <= 0):
        odd_serv.append((r['title'], serv)); serv = None
    rec = dict(id=r['id'], slug='r-'+r['id'], title=clean_title(r['title']), ings=ings, steps=steps, serv=serv,
               prep=fmt_time(r.get('prep_time')), cook=fmt_time(r.get('cook_time')),
               src_label=clean(r.get('source_label')) or None, src_url=r.get('source_url') or None,
               recime=None, chapter=ALDI_CH, cost=aldi_cost(r), aldi=True)
    rec['raw_ings'] = r['ingredients']; add_macros(rec)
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
for _f in sorted(_glob.glob('extra_chapters/*.json')):
    _d = json.load(open(_f)); _ch = _d['chapter']
    if _ch not in ORDER: ORDER.append(_ch)
    book.setdefault(_ch, [])
    for r in _d['recipes']:
        ings = [x for x in (clean_ing(i) for i in r['ingredients']) if x]
        steps = prep_steps(r)
        if not ings or not steps:
            blank.append((r['title'], r['id'], 'no ingredients' if not ings else '', 'no instructions' if not steps else '')); continue
        if skip(r, ings, steps): continue
        serv, serv_label = parse_servings(r.get('servings'))
        rec = dict(id=r['id'], slug='r-'+r['id'], title=clean_title(r['title']), ings=ings, steps=steps, serv=serv, serv_label=serv_label,
            prep=fmt_time2(r.get('prep_time')), cook=fmt_time2(r.get('cook_time')),
            src_label=clean(r.get('source_label') or _d.get('source_label')) or None,
            src_url=r.get('source_url') or _d.get('source_url') or None, recime=None, chapter=_ch)
        nm = re.search(r'Calories:\s*([\d.]+).*?Protein:\s*([\d.]+)g.*?Carbohydrates:\s*([\d.]+)g.*?Fat:\s*([\d.]+)g', r.get('notes') or '', re.I)
        rec['creator'] = nm.groups() if nm else None
        rec['raw_ings'] = r['ingredients']
        add_macros(rec, bool(re.search(r'sauce|spread|chimichurri|dressing', rec['title'], re.I)) and serv is None)
        book[_ch].append(rec)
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
AVAIL = 0.80 * (11 - 0.55 - 0.85 - 1.55 - 0.85) * 72   # body height budget in pt
def pick_size(rec):
    f = 13.0
    while f > 6.5 and estimate(rec, f) > AVAIL: f -= 0.25
    return f

# ---------- html ----------
CSS = open('book.css').read()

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
        if is_heading(s): st.append(f'<div class="ssub">{esc(s.replace("@@H@@", "").rstrip(":"))}</div>')
        else:
            n += 1; st.append(f'<div class="step"><span class="num"><i>{n}</i></span><div class="txt">{esc(s)}</div></div>')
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
        src = 'From Kev’s ReciMe collection'
    m = rec['mac']; n = rec['mserv']
    if not n: head = 'Whole batch'
    elif rec['assumed']: head = f'Per serving &middot; 1/{n} of recipe'
    else: head = 'Per serving' + (f' &middot; makes {n}')
    cells = ''.join(f'<td><b>{v}</b><span>{k}</span></td>' for k, v in (('Calories', m['cal']), ('Protein', f"{m['p']}g"), ('Carbs', f"{m['c']}g"), ('Fat', f"{m['f']}g"), ('Fiber', f"{m['fb']}g")))
    note = 'Estimated from the ingredient list.'
    if sum(bool(re.search(r'\d|½|¼|¾|⅓|⅔', i)) for i in rec['ings']) < 0.5 * len(rec['ings']):
        note = 'Rough estimate: the source gives few amounts.'
    if rec.get('creator'):
        c = rec['creator']; note += f' Creator lists {c[0]} cal, {c[1]}g protein, {c[2]}g carbs, {c[3]}g fat.'
    if rec.get('mgroups'):
        head = 'Whole batch of each'
        rows = ''.join('<tr><th>' + esc(g) + '</th>' + ''.join(f'<td><b>{v}</b><span>{k}</span></td>' for k, v in (('Cal', gm['cal']), ('Protein', f"{gm['p']}g"), ('Carbs', f"{gm['c']}g"), ('Fat', f"{gm['f']}g"), ('Fiber', f"{gm['fb']}g"))) + '</tr>' for g, gm in rec['mgroups'])
        macro_html = f'<div class="macros groups"><div class="mhead">{head}</div><table>{rows}</table><div class="mnote">{note}</div></div>'
    else:
        macro_html = f'<div class="macros"><div class="mhead">{head}</div><table><tr>{cells}</tr></table><div class="mnote">{note}</div></div>'
    title_cls = 'title long' if len(rec['title']) > 48 else 'title'
    return f'''<section class="recipe" id="{rec['slug']}" style="font-size:{f}pt">
<div class="rfoot"><span class="src">{src}</span></div>
<div class="rhead"><b>{chap_no}</b> {esc(rec['chapter'])}</div>
<header class="band">
<h2 class="{title_cls}">{esc(rec['title'])}</h2><div class="pills">{''.join(pills)}</div></header>
<table class="body"><tr><td class="lcol"><h3>Ingredients</h3>{ing_html}</td><td class="rcol"><h3>Instructions</h3>{step_html}</td></tr></table>
{macro_html}
</section>'''

COVER_SVG = '''<svg class="orn" viewBox="0 0 200 40" xmlns="http://www.w3.org/2000/svg"><g fill="none" stroke="#B5532E" stroke-width="1.4" stroke-linecap="round">
<line x1="10" y1="20" x2="78" y2="20"/><line x1="122" y1="20" x2="190" y2="20"/>
<path d="M100 6 C92 14 92 26 100 34 C108 26 108 14 100 6 Z" fill="#B5532E" fill-opacity="0.15"/>
<path d="M86 20 C90 12 96 12 100 20 C104 28 110 28 114 20"/><circle cx="82" cy="20" r="2" fill="#B5532E"/><circle cx="118" cy="20" r="2" fill="#B5532E"/></g></svg>'''

DIV_SVG = COVER_SVG.replace('#B5532E', '#E9B38F').replace('class="orn"', 'class="orn dorn"')

REF = json.load(open('kitchen_reference.json'))
def reference_html():
    t, o = REF['temps'], REF['oven']
    rows = ''.join(f'<tr><td class="rk">{esc(a)}</td><td class="rd">{esc(b)}</td><td class="rt">{esc(c)}</td><td class="rr">{esc(d)}</td></tr>' for a, b, c, d in t['rows'])
    p1 = f'''<section class="refpage" id="ref-temps"><div class="rfoot"><span class="src">Source: <a href="{esc(t['source_url'])}">{esc(t['source'])}</a></span></div>
<div class="rhead"><b>REF</b> Kitchen Reference</div>
<header class="band"><h2 class="reftitle">{esc(t['title'])}</h2></header>
<p class="refintro">{esc(t['intro'])}</p>
<table class="reft"><thead><tr><th>Food</th><th>Includes</th><th>Done at</th><th>Rest / check</th></tr></thead><tbody>{rows}</tbody></table>
<p class="refnote">Color is not a safe sign of doneness. A burger can brown before it reaches 160°F, so use a thermometer.</p></section>'''
    body = ''
    for g, items in o['groups']:
        body += f'<tr class="rg"><td colspan="3">{esc(g)}</td></tr>' + ''.join(f'<tr><td class="rk2">{esc(a)}</td><td class="rt">{esc(b)}</td><td class="rt">{esc(c)}</td></tr>' for a, b, c in items)
    p2 = f'''<section class="refpage" id="ref-oven"><div class="rfoot"><span class="src">Source: <a href="{esc(o['source_url'])}">USDA / FoodSafety.gov roasting charts</a></span></div>
<div class="rhead"><b>REF</b> Kitchen Reference</div>
<header class="band"><h2 class="reftitle">{esc(o['title'])}</h2></header>
<p class="refintro">{esc(o['intro'])}</p>
<table class="reft oven"><thead><tr><th>Food</th><th>Oven</th><th>Time</th></tr></thead><tbody>{body}</tbody></table>
<p class="refnote">{esc(o['source'])}</p></section>'''
    m, w = REF['measure'], REF['weights']
    def pairs(rows, cls, n=2):
        h = (len(rows) + n - 1) // n
        out = ''
        for i in range(h):
            out += '<tr>'
            for j in range(n):
                a = rows[i + j * h] if i + j * h < len(rows) else ['', '']
                out += f'<td class="{cls[0]}{" c2" if j else ""}">{esc(a[0])}</td><td class="{cls[1]}">{esc(a[1])}</td>'
            out += '</tr>'
        return out
    eq = ''.join(f'<tr><td class="rk">{esc(a)}</td><td class="rd">{esc(b)}</td><td class="rt">{esc(c)}</td><td class="rt">{esc(d)}</td></tr>' for a, b, c, d in m['equiv'])
    p3 = f'''<section class="refpage" id="ref-measure"><div class="rfoot"><span class="src">US customary measures</span></div>
<div class="rhead"><b>REF</b> Kitchen Reference</div>
<header class="band"><h2 class="reftitle">{esc(m['title'])}</h2></header>
<p class="refintro">{esc(m['intro'])}</p>
<h3 class="refsub">Abbreviations</h3>
<table class="reft abbr"><tbody>{pairs(m['abbrevs'], ('ra', 'rm'))}</tbody></table>
<p class="refnote tight">{esc(m['abbrev_note'])}</p>
<h3 class="refsub">Equivalents</h3>
<table class="reft eqv"><thead><tr><th>Measure</th><th>Same as</th><th>Fluid oz</th><th>Metric</th></tr></thead><tbody>{eq}</tbody></table>
<p class="refnote">{esc(m['note'])}</p></section>'''
    body = ''
    for g, items in w['groups']:
        body += f'<tr class="rg"><td colspan="4">{esc(g)}</td></tr>' + ''.join(f'<tr><td class="rk2">{esc(a)}</td><td class="rd2">{esc(b)}</td><td class="rt">{esc(c)}</td><td class="rt">{esc(d)}</td></tr>' for a, b, c, d in items)
    p4 = f'''<section class="refpage" id="ref-weights"><div class="rfoot"><span class="src">Source: <a href="{esc(w['source_url'])}">{esc(w['source'])}</a></span></div>
<div class="rhead"><b>REF</b> Kitchen Reference</div>
<header class="band"><h2 class="reftitle">{esc(w['title'])}</h2></header>
<p class="refintro">{esc(w['intro'])}</p>
<h3 class="refsub">Grams to ounces</h3>
<table class="reft abbr gz"><tbody>{pairs(w['g_oz'], ('rt', 'rm'), 3)}</tbody></table>
<h3 class="refsub">Grams per cup or spoon</h3>
<table class="reft oven cups"><thead><tr><th>Ingredient</th><th>Amount</th><th>Grams</th><th>Ounces</th></tr></thead><tbody>{body}</tbody></table></section>'''
    return p1 + p2 + p3 + p4

def build(sizes):
    parts = [f'<!doctype html><html><head><meta charset="utf-8"><title>Kev\'s Collection of Recipes</title><meta name="author" content="Kev"><style>{CSS}</style></head><body>']
    parts.append(f'''<section class="cover"><div class="frame">
<img class="portrait" src="chef-dog.svg" alt="Chef dog"/>
<h1 class="ctitle">Kev’s Collection<br/>of Recipes</h1>
{COVER_SVG}
<div class="ccount">{N} recipes &nbsp;&middot;&nbsp; {len(ORDER)} chapters</div>
<div class="crev">Revision {REVISION} &nbsp;&middot;&nbsp; {REVISION_DATE}</div>
<div class="cfoot">Gathered from our ReciMe kitchen &middot; 2026</div><a class="homebtn onpage" href="#contents">&#8962; Home</a><a class="homebtn onpage search" href="{SITE}">Search</a></div></section>''')
    toc = ['<section class="toc" id="contents"><div class="homewrap"><a class="homebtn" href="#contents">&#8962; Home</a> <a class="homebtn" href="' + SITE + '">Search</a></div><h1 class="tochead">Contents</h1><div class="toccols">']
    for ci, ch in enumerate(ORDER, 1):
        toc.append(f'<div class="tch"><a href="#ch{ci}"><span class="tnum">{ci:02d}</span> {esc(ch)}</a></div>')
        for rec in book[ch]:
            toc.append(f'<div class="tr"><a href="#{rec["slug"]}">{esc(rec["title"])}</a></div>')
    toc.append('<div class="tch"><a href="#ref"><span class="tnum">REF</span> Kitchen Reference</a></div>')
    toc.append('<div class="tr"><a href="#ref-temps">Safe Internal Temperatures</a></div><div class="tr"><a href="#ref-oven">Oven Temperatures &amp; Times</a></div><div class="tr"><a href="#ref-measure">Measurements &amp; Abbreviations</a></div><div class="tr"><a href="#ref-weights">Grams, Ounces &amp; Cups</a></div>')
    toc.append('</div></section>')
    parts += toc
    for ci, ch in enumerate(ORDER, 1):
        parts.append(f'''<section class="divider" id="ch{ci}"><div class="dnum">{ci:02d}</div>
<h1 class="dtitle">{esc(ch)}</h1>{DIV_SVG}<div class="dcount">{len(book[ch])} recipes</div>
<a class="homebtn divhome" href="#contents">&#8962; Home</a><a class="homebtn divhome search" href="{SITE}">Search</a></section>''')
        for rec in book[ch]:
            parts.append(recipe_html(rec, f'{ci:02d}', sizes[rec['slug']]))
    parts.append(f'''<section class="divider" id="ref"><div class="dnum dref"></div>
<h1 class="dtitle">Kitchen Reference</h1>{DIV_SVG}<div class="dcount">Safe temps, oven times &amp; measurements</div>
<a class="homebtn divhome" href="#contents">&#8962; Home</a><a class="homebtn divhome search" href="{SITE}">Search</a></section>''')
    parts.append(reference_html())
    parts.append('</body></html>')
    return ''.join(parts)

def render(sizes):
    doc = HTML(string=build(sizes), base_url='.').render()
    anchor_page = {}
    for pi, p in enumerate(doc.pages):
        for a in p.anchors: anchor_page.setdefault(a, pi)
    return doc, anchor_page

if __name__ == '__main__':
    allrec = [r for ch in ORDER for r in book[ch]]
    order = [r['slug'] for r in allrec]
    sizes = {r['slug']: pick_size(r) for r in allrec}
    if '--reuse' in sys.argv:
        old = json.load(open('build_meta.json'))['sizes']
        sizes = {s: old.get(s, sizes[s]) for s in sizes}
    NEW = set(order) - set(old.keys()) if '--reuse' in sys.argv else set(order)
    if '--refit' in sys.argv:
        NEW |= set(json.load(open('carb_balance_changes.json'))['main'] + ['r-' + x for x in json.load(open('carb_balance_changes.json'))['aldi']])
    MAXF = 13.0
    def overflows(doc, ap):
        total = len(doc.pages)
        starts = sorted(set(ap[k] for k in ap if k.startswith('r-') or re.fullmatch(r'ch\d+', k) or k == 'ref'))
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
    json.dump(dict(sizes=sizes, blank=blank, partial=partial, odd_serv=odd_serv, chapters={k: [(r['title'], r['slug'], ap[r['slug']]+1) for r in book[k]] for k in ORDER}, chap_pages={k: ap[f'ch{i}']+1 for i,k in enumerate(ORDER,1)}, total=total, toc_page=ap['contents']+1, ref_pages={k: ap[k]+1 for k in ('ref', 'ref-temps', 'ref-oven', 'ref-measure', 'ref-weights')}),
              open('build_meta.json','w'), indent=1)
    print('done', OUT)
