import json
P = '/workspace/recime-cookbook/extra_chapters/17.json'
d = json.load(open('/workspace/recime-cookbook/backups/17_original.json'))
R = {r['id']: r for r in d['recipes']}
log = []
def join(rid, field, a, b, sep=' '):
    L = R[rid][field]
    for i in range(len(L) - 1):
        if L[i] == a and L[i+1] == b:
            L[i] = (a.rstrip() + sep + b.lstrip()).replace('  ', ' ')
            del L[i+1]; log.append(f'{rid} {field}: joined "{a}" + "{b}"'); return
    raise SystemExit(f'not found {rid} {field} {a!r} {b!r}')
def rep(rid, field, old, new):
    L = R[rid][field]
    assert old in L, (rid, old)
    R[rid][field] = [new if x == old else x for x in L]; log.append(f'{rid} {field}: "{old}" -> "{new}"')

# split ingredient lines (obvious continuations)
join('c17-011','ingredients','½ cup (60g) chocolate whey protein powder (I use','@legion supplements code:shredz)')
join('c17-019','ingredients','BREAKFAST SEASONING MIX (FOR 1','LB OF MEAT):')
join('c17-055','ingredients','3 lb (1,456g) bag frozen stir fry mix with sauce (available at','Walmart)')
join('c17-066','ingredients','FOR THE CREAMY AVOCADO','YOGURT SAUCE:')
join('c17-074','ingredients','FOR THE HIGH-PROTEIN RANCH','BLEND (OPTIONAL):')
join('c17-017','ingredients','FOR THE BREAKFAST BLEND','SEASONING:')
join('c17-018','ingredients','FOR THE BREAKFAST BLEND','SEASONING (STEAK):')
join('c17-067','ingredients','1/4 cup (30g) Fit Flour (use code',':shredz)  or all-purpose flour')
join('c17-076','ingredients','4 medium sweet potatoes (about','200g each)')
join('c17-079','ingredients','2 medium sweet potatoes (about','400g), peeled and cubed')
join('c17-083','ingredients','1 cup (120g) Fit Flour (use code','“shredz” for a discount)')
join('c17-118','ingredients','1/4 cup (30g) Fit Flour (use code','“shredz” for a discount)')
join('c17-085','ingredients','1 tablespoon (8g) fresh dill, chopped (or','1 teaspoon dried dill)')
join('c17-115','ingredients','6 medium apples (about 900g), choose a sweet variety like Gala or','Honey crisp')
join('c17-121','ingredients','8 oz (227g) high-protein pasta (such as Banza, Barilla Protein+, or Carbe','Diem)')
join('c17-127','ingredients','Optional: dash of balsamic vinegar or','Worcestershire sauce')
join('c17-132','ingredients','6 oz (170g) high-protein pasta (e.g., Barilla','Protein+ or chickpea pasta)')
join('c17-137','ingredients','1 lb (454g) cooked shredded chicken breast (Crockpot: 4 hrs on high with chicken broth +','Cajun seasoning)')
join('c17-142','ingredients','1/2 avocado (or 1/2 cup non-dairy','Greek yogurt)')
join('c17-146','ingredients','1/4 cup (60 g) light mayonnaise or','Greek yogurt')
join('c17-111','ingredients','1/2 cup (90g) Lily’s','Chocolate Chips')
join('c17-035','ingredients','1.5 cups ( 225g) Uncooked Macaroni','Pasta')
join('c17-035','ingredients','Just under ½ cup ( 40g) Fat free','Cheddar Cheese')
join('c17-038','ingredients','1.5 cups (225g) Uncooked protein','Macaroni Pasta (banza brand)')
join('c17-038','ingredients','1 cup (90g) Fat-Free cheddar','Cheese, shredded')
join('c17-122','ingredients','½ cup (56g) reduced-fat shredded','Mexican cheese')
join('c17-122','ingredients','⅓ cup (40g) reduced-fat shredded','Mexican cheese (for topping)')
# split steps (continuations)
join('c17-086','instructions','Divide into 4 servings and enjoy immediately, or store in an airtight container in the refrigerator','for up to 3 days.')
join('c17-012','instructions','In a blender, combine the vanilla whey protein powder,','almond milk, frozen strawberries, frozen blueberries, frozen raspberries, banana, and almond butter.')
for k in ['c17-013','c17-014']:
    L = R[k]['instructions']
    if L[0].endswith(',') and L[1][:1].islower():
        join(k,'instructions',L[0],L[1])
join('c17-021','instructions','Dip each piece of chicken into the breadcrumb mixture,','ensuring they are evenly coated.')
join('c17-009','instructions','While the potatoes are roasting, prepare the remaining','components. In a skillet, warm the black beans, cherry tomatoes, corn, and diced bell pepper over medium heat.')
for k in ['c17-031','c17-037','c17-039','c17-049']:
    L = R[k]['instructions']
    for i in range(len(L)-1):
        if L[i+1][:1].islower() and not L[i].rstrip().endswith(('.', '!', '?')):
            join(k,'instructions',L[i],L[i+1]); break

# tortilla wording in steps
rep('c17-039','instructions','Lay out each low-calorie wrap on a clean surface.','Lay out each Carb Balance tortilla on a clean surface.')
rep('c17-056','instructions','Place one extreme wellness wrap flat on the skillet.','Place one Carb Balance tortilla flat on the skillet.')
rep('c17-062','instructions','Assemble the Wraps: Lay each Ole Extreme Wellness wrap flat. Spread an even portion of the shredded chicken, sautéed veggies, lime-cilantro rice, and a spoonful of salsa onto each wrap.',
    'Assemble the Wraps: Lay each Carb Balance tortilla flat. Spread an even portion of the shredded chicken, sautéed veggies, lime-cilantro rice, and a spoonful of salsa onto each wrap.')
rep('c17-064','instructions','Place an Ole Extreme Wellness wrap on a flat surface. Add an equal portion of the ground beef filling to the center of each wrap.',
    'Place a Carb Balance tortilla on a flat surface. Add an equal portion of the ground beef filling to the center of each wrap.')
rep('c17-046','instructions','Warm corn tortillas in a skillet or microwave.','Warm the Carb Balance tortillas in a skillet or microwave.')
rep('c17-057','instructions','Lay the whole wheat wraps flat on a clean surface.','Lay the Carb Balance tortillas flat on a clean surface.')

# section labels -> mark with a leading marker the loader turns into a subheading
LABELS = {}
for r in d['recipes']:
    for x in r['ingredients']:
        xs = x.strip()
        if xs.endswith(':') and not any(ch.isdigit() for ch in xs):
            LABELS.setdefault(r['id'], set()).add(x)
extra = {
 'c17-023': ['For the Chicken','For the Rice','For the Guacamole','For the Pico de Gallo'],
 'c17-120': ['Chicken Tenders','High-Protein Bang Bang Sauce'],
 'c17-121': ['Chicken & Pasta','Creamy Alfredo Sauce'],
 'c17-122': ['Filling','Wraps & Toppings'],
 'c17-123': ['Main Bowl','Garlic Herb Sauce'],
 'c17-124': ['Base','Chipotle Yogurt Sauce'],
}
for k, v in extra.items(): LABELS.setdefault(k, set()).update(v)
nl = 0
for r in d['recipes']:
    labs = LABELS.get(r['id'], set())
    out = []
    for x in r['ingredients']:
        if x in labs: out.append('@@H@@' + x); nl += 1
        else: out.append(x)
    r['ingredients'] = out
print('labels marked', nl)
json.dump(d, open(P, 'w'), indent=1, ensure_ascii=False)
print('\n'.join(log)); print(len(log), 'edits')
