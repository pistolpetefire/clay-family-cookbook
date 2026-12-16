"""US measurements next to metric amounts ("we no speaks grams").

Every g / grams / kg / ml / milliliters / liters amount in a recipe's
ingredients or instructions should be followed by a US amount in
parentheses, e.g. "250 grams (1 cup) fat-free cottage cheese".

  python3 us_units.py          list lines that still lack a US amount
  python3 us_units.py --fix    add US amounts to those lines in place

Amounts inside parentheses ("1 onion (150 g)"), amounts already next to a
US amount ("100 g buffalo sauce (1/2 cup)", "30 g or 6 tsp") and nutrition
figures ("Protein: 47 g", "18 g Fat") are left alone. verify.py runs the
check, so a new recipe with a bare gram amount shows up there.
"""
import glob, json, re, sys
from fractions import Fraction

FILES = ['all_recipes.json', 'aldi_college_recipes.json'] + sorted(glob.glob('extra_chapters/*.json'))

UNIT = (r'g|grams?|gr|gms?|kg|kgs|kilos?|kilograms?|ml|mls|milliliters?|millilitres?'
        r'|l|liters?|litres?')
AMT = re.compile(r"(?<![\w/.])(\d[\d,]*(?:\.\d+)?(?:\s+\d+/\d+)?|\d+/\d+)\s*(" + UNIT + r")\b(?!')", re.I)
US = r'(?:cups?|tbsps?|tablespoons?|tbs|tsps?|teaspoons?|oz|ounces?|lbs?|pounds?|pints?|quarts?|gallons?)\b'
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


def _inparen(s, i):
    return s[:i].count('(') > s[:i].count(')')


def missing(line, instruction=False):
    """Metric amounts in line that have no US amount next to them."""
    if NUTRI_LINE.search(line):
        return []
    out = []
    for m in AMT.finditer(line):
        if _inparen(line, m.start()):
            continue
        after = line[m.end():m.end() + 30]
        if re.match(r'\s*\(', after):
            continue
        if re.match(r'\s*(?:/|or)\s*[\d\s/.]+' + US, after, re.I):
            continue
        if re.search(r'\d\s*' + US + r'\s*(?:or|/)\s*(?:\d+\s*-\s*)?$', line[max(0, m.start() - 25):m.start()], re.I):
            continue
        if NUTRIENT.match(after):
            continue
        # a US amount later in the same item: "100 g buffalo sauce (1/2 cup)"
        seg = re.split(r'[&;]' + ('|,' if instruction else ''), line[m.end():])[0]
        seg = AMT.split(seg)[0]
        if re.search(r'\d\s*' + US, seg, re.I):
            continue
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
    if oz >= 16:
        lb = oz / 16
        return f'{_frac(lb, (0, 1/4, 1/2, 3/4, 1))} lb'
    if oz < 1:
        return f'{_frac(oz, (0, 1/4, 1/2, 3/4, 1))} oz'
    return f'{round(oz)} oz'


def convert(m, rest):
    """US amount for match m; rest = text after it (names the food)."""
    val, unit = _num(m.group(1)), m.group(2).lower()
    food = rest[:60].lower()
    if unit.startswith(('m',)):
        return _volume(val / 240)
    if unit in ('l', 'liter', 'liters', 'litre', 'litres'):
        return _volume(val * 1000 / 240)
    grams = val * 1000 if unit.startswith('k') else val
    for pat, per_cup in PER_CUP:
        if re.search(pat, food):
            return _weight(grams) if per_cup is None else _volume(grams / per_cup)
    return _weight(grams)


def fix_line(line, instruction=False):
    for m in reversed(missing(line, instruction)):
        line = line[:m.end()] + f' ({convert(m, line[m.end():])})' + line[m.end():]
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
