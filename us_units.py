"""US measurements next to metric amounts ("we no speaks grams").

Every g / grams / kg / ml / milliliters / liters amount in a recipe's
ingredients or instructions should be followed by a US amount in
parentheses, e.g. "250 grams (1 cup) fat-free cottage cheese".

  python3 us_units.py          list lines that still lack a US amount
  python3 us_units.py --fix    add US amounts to those lines in place

Amounts inside parentheses ("1 onion (150 g)"), amounts already next to a
US amount ("100 g buffalo sauce (1/2 cup)", "30 g or 6 tsp") and nutrition
figures ("Protein: 47 g", "18 g Fat") are left alone. Amounts in parentheses count
too: "4 cod fillets (600g)" becomes "4 cod fillets (600g / 1 1/4 lb)". An amount is
fine when a US amount sits right next to it ("2 tbsp (30 ml) olive oil").

verify.py runs scan() on the recipe JSON files AND rendered() on the built site data
(index.html) and the PDF text, and fails (exit 1) if either finds a metric amount
with no US amount next to it.
"""
import glob, json, re, sys
from fractions import Fraction

FILES = ['all_recipes.json', 'aldi_college_recipes.json'] + sorted(glob.glob('extra_chapters/*.json'))

UNIT = (r'g|grams?|gr|gms?|kg|kgs|kilos?|kilograms?|ml|mls|milliliters?|millilitres?'
        r'|l|liters?|litres?')
AMT = re.compile(r"(?<![\w/.])(\d[\d,]*(?:\.\d+)?(?:\s+\d+/\d+)?|\d+/\d+)\s*(" + UNIT + r")\b(?!')", re.I)
US = r'(?:fl\.?\s*oz|cups?|tbsps?|tablespoons?|tbs|tsps?|teaspoons?|oz|ounces?|lbs?|pounds?|pints?|quarts?|gallons?)\b'
NUTRIENT = re.compile(r'\s*(?:of\s+)?(?:protein|carbs?|fat|fiber|sugars?|p|c|f)\b(?!\s*-?\s*free)', re.I)
NUTRI_LINE = re.compile(r'^\s*(?:protein|carbs?|fat|fiber|calories|cals?|macros?)\s*:'
                        r'|\d\s*(?:cals?|calories|kcal)\b.*\bprotein\b', re.I)

# grams per US cup, matched against the words after the amount (first hit wins)
PER_CUP = [
    (r'cottage cheese', 225), (r'ricotta', 245), (r'yog(h)?urt|skyr|sour cream', 240),
    (r'cream cheese', None),  # by weight: oz
    (r'parmesan|parm\b', 100),
    (r'mozzarella|cheddar|cheese|monterey|colby|gruy', 112),
    (r'egg whites?', 243), (r'evaporated milk', 255), (r'milk|broth|stock|water|juice|cream\b', 240),
    (r'mayo', 230), (r'bbq|barbecue|ketchup|marinara|salsa|sauce|syrup|honey', 280),
    (r'rice|quinoa|oats|orzo', 185), (r'flour', 120), (r'sugar', 200),
    (r'sun.?dried tomato', 120), (r'spinach', 30),
]
# looked up before PER_CUP: small amounts of herbs, spices, oils (grams per cup)
PER_CUP_FIRST = [
    (r'garlic (?:bulb|head)|head of garlic|bulb|\bhead\b', None), (r'starch', 128), (r'zest', 96),
    (r'garlic powder|onion powder|paprika|cumin|chili powder|chilli powder|cinnamon|nutmeg|turmeric|ginger powder|ground ginger'
     r'|cayenne|seasoning|curry powder|pepper flakes|red pepper|black pepper|white pepper|allspice|cloves? ground|baking powder|baking soda', 120),
    (r'\bsalt\b', 288), (r'dried (?:oregano|basil|thyme|parsley|dill|rosemary|herbs?)|italian herbs|oregano|thyme|rosemary', 48),
    (r'cilantro|parsley|basil|dill|chives|mint|green onion|scallion', 60),
    (r'garlic|ginger', 144), (r'\boil\b', 216), (r'butter', 227),
    (r'soy sauce|vinegar|lemon juice|lime juice|juice|hot sauce|sriracha|mustard|gochujang|paste', 250),
    (r'chia|seeds', 160), (r'cocoa', 85), (r'protein powder|whey', 100),
    # whole foods: always by weight
    (r'chicken|beef|pork|turkey|salmon|fish|cod\b|shrimp|steak|thigh|breast|tenderloin|chops?\b|potato|apple|banana|onion'
     r'|bell pepper|peppers\b|jalape|chipotle|avocado|shallot|eggs?\b|tomato|zucchini|squash|carrot|celery|mango|pear\b|buns?\b'
     r'|bread|bagel|bacon|pepperoni|sausage|tempeh|tofu|anchov|fillets?|seaweed|tuna|pasta|linguine|block|slices?\b|pieces\b|strips\b|can\b|cans\b|tin\b|box\b', None),
]


def _inparen(s, i):
    return s[:i].count('(') > s[:i].count(')')


USAMT = re.compile(r"(?:\d|[\u00bc-\u00be\u2150-\u215e])[\d\s/.,\u00bc-\u00be\u2150-\u215e-]*\s*" + US, re.I)
NEAR = 45   # a US amount this close (with no other metric amount between) counts as "next to it"


def _metric(line):
    """Metric amounts in line, skipping nutrition figures ("Protein: 47 g", "18 g fat")."""
    if NUTRI_LINE.search(line):
        return []
    return [m for m in AMT.finditer(line) if not NUTRIENT.match(line[m.end():m.end() + 30])]


def missing(line, instruction=False):
    """Metric amounts in line with no US amount next to them.

    A metric amount is covered when a US amount sits close by, before or after it, with no
    other metric amount between them: "2 tbsp (30 ml) olive oil", "11 oz (320 g) rigatoni",
    "4 oz cream cheese (113 g)", "100 g buffalo sauce (1/2 cup)", "600 g (1 1/4 lb)".
    That includes amounts in parentheses: "4 cod fillets (600g)" is NOT covered.
    """
    mets = _metric(line)
    if not mets:
        return []
    # instructions: only look inside the same sentence
    bounds = [0] + [m.end() for m in re.finditer(r'[.!?;]\s+(?=[A-Z])', line)] + [len(line)] if instruction else [0, len(line)]
    def sent(i):
        return max(b for b in bounds if b <= i)
    us = list(USAMT.finditer(line))
    if not instruction and len(mets) == 1 and us:
        return []
    out = []
    for m in mets:
        ok = False
        for u in us:
            if sent(u.start()) != sent(m.start()):
                continue
            a, b = (u.end(), m.start()) if u.end() <= m.start() else (m.end(), u.start())
            if b < a:   # overlapping (e.g. "1,134 g" inside a fraction run) - treat as covered
                ok = True; break
            if b - a > NEAR:
                continue
            if any(a <= o.start() < b for o in mets if o is not m):
                continue
            ok = True; break
        if not ok:
            out.append(m)
    return out


def _num(s):
    s = s.replace(',', '').split()
    return float(sum(Fraction(x) for x in s))


def _frac(x, steps=(0, 1/4, 1/3, 1/2, 2/3, 3/4, 1)):
    w = int(x)
    f = min(steps, key=lambda s: abs(x - w - s))
    if f == 1:
        w, f = w + 1, 0
    names = {1/4: '1/4', 1/3: '1/3', 1/2: '1/2', 2/3: '2/3', 3/4: '3/4'}
    return ' '.join(p for p in (str(w) if w else '', names.get(f, '')) if p) or '0'


def _volume(cups):
    if cups >= 0.23:
        c = _frac(cups)
        return f'{c} cup' + ('s' if c not in ('1', '1/4', '1/3', '1/2', '2/3', '3/4') else '')
    tbsp = cups * 16
    if tbsp >= 1:
        return f'{_frac(tbsp, (0, 1/2, 1))} tbsp'
    return f'{_frac(tbsp * 3, (0, 1/4, 1/2, 3/4, 1))} tsp'


def _weight(grams):
    oz = grams / 28.35
    if oz >= 15.5:
        lb = oz / 16
        return f'{_frac(lb, (0, 1/4, 1/2, 3/4, 1))} lb'
    if oz < 0.2:
        return _volume(grams / 240)
    if oz < 1:
        return f'{_frac(oz, (0, 1/4, 1/2, 3/4, 1))} oz'
    return f'{round(oz)} oz'


def convert(m, rest, before=''):
    """US amount for match m; rest = text after it (names the food), before = text ahead of it."""
    val, unit = _num(m.group(1)), m.group(2).lower()
    food = rest[:60].lower()
    if unit.startswith(('m',)):
        return _volume(val / 240)
    if unit in ('l', 'liter', 'liters', 'litre', 'litres'):
        return _volume(val * 1000 / 240)
    grams = val * 1000 if unit.startswith('k') else val
    # the food word nearest the amount decides (list order breaks ties)
    best = None
    rest_l, before_l = rest.lower(), before.lower()
    for rank, (pat, per_cup) in enumerate(PER_CUP_FIRST + PER_CUP):
        for f in re.finditer(pat, rest_l):
            key = (f.start(), rank); best = min(best or (key, per_cup), (key, per_cup), key=lambda x: x[0])
        for f in re.finditer(pat, before_l):
            key = (len(before_l) - f.end(), rank); best = min(best or (key, per_cup), (key, per_cup), key=lambda x: x[0])
    if best and best[1]:
        return _volume(grams / best[1])
    return _weight(grams)


def fix_line(line, instruction=False):
    for m in reversed(missing(line, instruction)):
        us = convert(m, line[m.end():], line[:m.start()])
        if _inparen(line, m.start()):     # "4 cod fillets (600g)" -> "4 cod fillets (600g / 1 1/4 lb)"
            line = line[:m.end()] + f' / {us}' + line[m.end():]
        else:
            line = line[:m.end()] + f' ({us})' + line[m.end():]
    return line


def _recipes(path):
    d = json.load(open(path))
    return d, (d if isinstance(d, list) else d.get('recipes', []))


def scan(fix=False):
    found = []
    for path in FILES:
        d, recs = _recipes(path)
        changed = False
        for r in recs:
            for key in ('ingredients', 'instructions'):
                lines = r.get(key) or []
                for i, line in enumerate(lines):
                    inst = key == 'instructions'
                    if isinstance(line, str) and missing(line, inst):
                        new = fix_line(line, inst)
                        found.append((path, r.get('title'), key, line, new))
                        if fix:
                            lines[i] = new
                            changed = True
        if fix and changed:
            ascii_only = path == 'all_recipes.json'
            with open(path, 'w') as f:
                f.write(json.dumps(d, indent=1, ensure_ascii=ascii_only))
    return found


if __name__ == '__main__':
    rows = scan(fix='--fix' in sys.argv)
    for path, title, key, old, new in rows:
        print(f'{title} [{key}]\n  - {old}\n  + {new}')
    print(len(rows), 'lines', 'fixed' if '--fix' in sys.argv else 'missing US amounts')


def rendered(pdf='Clay-Family-Cookbook.pdf', site='index.html', meta='build_meta.json'):
    """Check what readers actually see: every ingredient/step in the site data (index.html)
    and every text block on the PDF's recipe pages. Returns [(where, text)] for metric
    amounts with no US amount next to them."""
    bad = []
    html = open(site).read()
    m = re.search(r'const R=(\[.*?\]);\n', html, re.S)
    for r in json.loads(m.group(1)):
        for key, inst in (('i', False), ('s', True)):
            for line in r.get(key) or []:
                if missing(line, inst):
                    bad.append((f"site: {r['t']}", line))
    import fitz
    md = json.load(open(meta))
    skip = set(md.get('ref_pages', {}).values())
    skip = set(range(min(skip), 10**6)) if skip else set()   # Kitchen Reference (gram charts) at the back
    doc = fitz.open(pdf)
    for i in range(doc.page_count):
        if i + 1 in skip or i + 1 < min(md['chap_pages'].values()):
            continue
        for b in doc[i].get_text('blocks'):
            text = re.sub(r'\s+', ' ', b[4]).strip()
            if re.fullmatch(r'[\d.]+\s*g', text):     # a macro tile ("29g" over PROTEIN)
                continue
            if missing(text, True):
                bad.append((f'PDF page {i + 1}', text))
    return bad
