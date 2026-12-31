"""Writes nutrition.json: per-serving calories and macros for every recipe, for apps that log meals
(Plate and Garage Session's food tab). Reads the data make_site.py puts in index.html, so it always
matches the search page. make_site.py runs it at the end; the GitHub Action runs it on every push."""
import json, re

src = open('index.html', encoding='utf-8').read()
m = re.search(r'^const R=(\[.*\]);$', src, re.M)
recipes = json.loads(m.group(1))
try:
    rev = json.load(open('revision.json'))
except OSError:
    rev = {}
out = {
    'book': "Kev's Collection of Recipes",
    'revision': rev.get('revision'),
    'date': rev.get('date'),
    'count': len(recipes),
    # per serving: cal, p (protein g), c (carbs g), f (fat g), fb (fiber g); n = servings the recipe makes;
    # a = true when the recipe gives no servings count and the book guessed n
    'recipes': [dict(id=r['id'], t=r['t'], ch=r['ch'], cal=(r.get('m') or {}).get('cal', 0), p=(r.get('m') or {}).get('p', 0),
                     c=(r.get('m') or {}).get('c', 0), f=(r.get('m') or {}).get('f', 0), fb=(r.get('m') or {}).get('fb', 0),
                     n=r.get('n') or 0, a=bool(r.get('a'))) for r in recipes],
}
new = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
try:
    old = open('nutrition.json', encoding='utf-8').read()
except OSError:
    old = ''
if new != old:
    open('nutrition.json', 'w', encoding='utf-8').write(new)
print('nutrition.json', len(recipes), 'recipes', '(updated)' if new != old else '(no change)')
