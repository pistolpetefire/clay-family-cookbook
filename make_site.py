"""Writes index.html: the searchable version of the book. Run after build_book.py."""
import json, re, runpy
ns = runpy.run_path('build_book.py', run_name='site')
book, ORDER, is_heading = ns['book'], ns['ORDER'], ns['is_heading']
pages = {}
try:
    for lst in json.load(open('build_meta.json'))['chapters'].values():
        for _, slug, p in lst: pages[slug] = p
except OSError:
    pass

MEAT = r'chicken(?!\s*(broth|stock|bouillon|base|season))|beef(?!\s*(broth|stock|bouillon|base|season))|turkey|pork|bacon|sausage|ham\b|steak|ribeye|pepperoni|salami|chorizo|kielbasa|meatball|salmon|shrimp|tuna|\bcod\b|fish|crab|scallop|lamb|brisket|prosciutto|carnitas'
data = []
for ci, ch in enumerate(ORDER, 1):
    for r in book[ch]:
        ings = [i.replace('@@H@@', '') for i in r['ings']]
        steps = [s.replace('@@H@@', '') for s in r['steps']]
        text = (r['title'] + ' ' + ' '.join(ings)).lower()
        tags = []
        def tag(name, pat, where=text):
            if re.search(pat, where): tags.append(name)
        m = r['mac']
        if m['p'] >= 30: tags.append('high-protein')
        if r['mserv'] and m['cal'] <= 550 and m['p'] >= 25 and m['f'] <= 20: tags.append('healthy')
        if r['mserv'] and m['c'] <= 20: tags.append('low-carb')
        if r['mserv'] and m['cal'] <= 500: tags.append('low-cal')
        tag('chicken', r'chicken(?!\s*(broth|stock|bouillon|base|season))')
        tag('beef', r'(beef(?!\s*(broth|stock|bouillon|base|season|bacon))|steak(?!\s*sauce)|ribeye|brisket)')
        tag('turkey', r'turkey')
        tag('pork', r'pork(?!\s*rind)|carnitas|\bham\b|(?<!turkey )(?<!beef )bacon|(?<!chicken )(?<!turkey )sausage')
        tag('seafood', r'salmon|shrimp|tuna|\bcod\b|\bfish\b(?! sauce)|crab|scallop|tilapia')
        tag('eggs', r'\beggs?\b(?! noodle)')
        tag('pasta', r'pasta(?! sauce)|spaghetti|penne|noodle|macaroni|orzo|rigatoni|shells|linguine|fettuc|gnocchi')
        tag('rice', r'\brice\b(?! (vinegar|wine|paper|cake))')
        tag('potatoes', r'potato(?! starch)')
        tag('crockpot', r'crock ?-?pot|slow[- ]?cook', (text + ' ' + ch + ' ' + ' '.join(steps)).lower())
        tag('air-fryer', r'air[- ]?fr(y|ie)', (text + ' ' + ch + ' ' + ' '.join(steps)).lower())
        tag('breakfast', r'breakfast|oats|pancake|omelet', (r['title'] + ' ' + ch).lower())
        tag('dessert', r'cheesecake|cake|cookie|brownie|mousse|cobbler|donut|ice cream|dessert', r['title'].lower())
        if not re.search(MEAT, text): tags.append('meatless')
        data.append(dict(id=r['slug'], t=r['title'], ch=ch, i=ings, s=steps,
                         ih=[is_heading(x) for x in r['ings']], sh=[is_heading(x) for x in r['steps']],
                         m=m, n=r['mserv'], a=r['assumed'], tags=tags, url=r.get('src_url'), src=r.get('src_label'),
                         pg=pages.get(r['slug']),
                         sv=(f"Serves {r['serv']}" if r.get('serv') else r.get('serv_label')),
                         pr=r.get('prep'), ck=r.get('cook'), cost=r.get('cost'), **({'mg': r['mgroups']} if r.get('mgroups') else {})))

# ---------- "New adds" on the home page ----------
# Fully automatic: the committed index.html already lists every recipe id, so any id that isn't in it
# yet is a new add and gets stamped with the build time. The newest NEW_KEEP stay in index.html (const NEW).
# If index.html has no NEW list (first run, or it was deleted), it's rebuilt from the git history of index.html.
import datetime, subprocess
NEW_KEEP = 20
def _ids(txt):
    m = re.search(r'^const R=(\[.*\]);$', txt, re.M)
    return [x['id'] for x in json.loads(m.group(1))] if m else None
def _from_git():
    seen, first = {}, True
    try:
        revs = subprocess.check_output(['git', 'log', '--reverse', '--format=%H %cI', '--', 'index.html'], text=True).split()
    except (OSError, subprocess.CalledProcessError):
        return []
    for h, d in zip(revs[::2], revs[1::2]):
        try:
            ids = _ids(subprocess.check_output(['git', 'show', f'{h}:index.html'], text=True))
        except subprocess.CalledProcessError:
            continue
        if ids is None: continue
        for i in ids: seen.setdefault(i, None if first else d)
        first = False
    return sorted(([i, d] for i, d in seen.items() if d), key=lambda x: x[1], reverse=True)
try:
    prev = open('index.html').read()
except OSError:
    prev = ''
m = re.search(r'^const NEW=(\[.*\]);$', prev, re.M)
old_ids = _ids(prev)
if m and old_ids is not None:
    adds = json.loads(m.group(1))
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()
    adds = [[d['id'], now] for d in data if d['id'] not in set(old_ids)][::-1] + adds
else:
    adds = _from_git()
have = {d['id'] for d in data}
adds = [a for a in adds if a[0] in have][:NEW_KEEP]

blob = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
tpl = open('site_template.html').read()
open('index.html', 'w').write(tpl.replace('__DATA__', blob).replace('__NEW__', json.dumps(adds)).replace('__COUNT__', str(len(data))).replace('__CHAPTERS__', str(len(ORDER))).replace('__REF__', json.dumps(json.load(open('kitchen_reference.json')), ensure_ascii=False).replace('</', '<\\/')))
print('index.html', len(data), 'recipes; newest:', ', '.join(next(d['t'] for d in data if d['id'] == a[0]) for a in adds[:3]))

# Keep nutrition.json (used by the calorie apps) in step with the search page.
runpy.run_path('export_nutrition.py')
