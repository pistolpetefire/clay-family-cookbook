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
        if r['mserv'] and m['cal'] <= 400: tags.append('low-cal')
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
        tag('breakfast', r'breakfast|oats|pancake|omelet', (r['title'] + ' ' + ch).lower())
        tag('dessert', r'cheesecake|cake|cookie|brownie|mousse|cobbler|donut|ice cream|dessert', r['title'].lower())
        if not re.search(MEAT, text): tags.append('meatless')
        data.append(dict(id=r['slug'], t=r['title'], ch=ch, i=ings, s=steps,
                         ih=[is_heading(x) for x in r['ings']], sh=[is_heading(x) for x in r['steps']],
                         m=m, n=r['mserv'], a=r['assumed'], tags=tags, url=r.get('src_url'), src=r.get('src_label'),
                         pg=pages.get(r['slug']),
                         sv=(f"Serves {r['serv']}" if r.get('serv') else r.get('serv_label')),
                         pr=r.get('prep'), ck=r.get('cook'), cost=r.get('cost')))

blob = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
tpl = open('site_template.html').read()
open('index.html', 'w').write(tpl.replace('__DATA__', blob).replace('__COUNT__', str(len(data))).replace('__CHAPTERS__', str(len(ORDER))).replace('__REF__', json.dumps(json.load(open('kitchen_reference.json')), ensure_ascii=False).replace('</', '<\\/')))
print('index.html', len(data), 'recipes')
