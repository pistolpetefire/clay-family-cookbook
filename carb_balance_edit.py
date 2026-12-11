import json, copy
BUR = "Mission Carb Balance Burrito Flour Tortillas"
SOFT = "Mission Carb Balance Soft Taco Flour Tortillas"
FAJ = "Mission Carb Balance Fajita Flour Tortillas"
STREET = "Mission Carb Balance Street Taco Whole Wheat Tortillas"
ALDI = "L'oven Fresh Carb Wise Flour Tortilla Wraps"

# slug -> list of (field, old exact string, new string)
E = {
 'r-7c560c63': [('ingredients','10 extreme wellness wraps', f'10 {BUR}'),
                ('instructions','Mix and disperse equally onto 10 extreme wellness wraps', f'Mix and disperse equally onto 10 {BUR}')],
 'r-fad170fd': [('ingredients','* 5 Xtreme Wellness Wraps', f'* 5 {BUR}')],
 'r-9b23852d': [('ingredients','8 Ole Xtreme Wellness 10” wraps', f'8 {BUR} (10")')],
 'r-cd71805d': [('ingredients','6 Low Cal Burrito Tortillas (Xtreme Wellness)', f'6 {BUR}')],
 'r-d88032c9': [('ingredients','6 burrito size flour tortillas', f'6 {BUR}')],
 'r-ad0620f0': [('ingredients','10 mission burrito sized tortillas', f'10 {BUR}')],
 'r-16659bfd': [('ingredients','4 burrito-sized tortillas (280 g)', f'4 {BUR}')],
 'r-1894a9e5': [('ingredients','-12 Low Carb Burrito Tortillas', f'12 {BUR}')],
 'r-d35ea1b4': [('ingredients','10 Tortillas (Simsons Pantry Large Low Carb Protein Tortillas)', f'10 {BUR} (large)')],
 'r-41286343': [('ingredients','10 Tortillas (Simsons Pantry Low Carb Protein Tortillas)', f'10 {BUR}')],
 'r-3b200102': [('ingredients','10 Warm Tortillas (Simsons Pantry Low Carb Protein Tortillas)', f'10 Warm {BUR}')],
 'r-04211a90': [('ingredients','10 Warm Tortillas (Simsons Pantry Large Low Carb Tortillas)', f'10 Warm {BUR} (large)')],
 'r-e1e9b77f': [('ingredients','13 Low Carb Tortillas', f'13 {BUR}')],
 'r-e7e524fe': [('ingredients','low calorie tortilla wraps', f'{BUR}'),
                ('instructions','Add the mixture onto eight low calorie tortilla wraps along with some cheddar cheese, rolling them into burritos.', f'Add the mixture onto eight {BUR} along with some cheddar cheese, rolling them into burritos.')],
 'r-3f1bc884': [('ingredients','low calorie tortilla', f'1 {BUR[:-1]}'),
                ('instructions','Wrap everything in a low-calorie tortilla.', f'Wrap everything in a {BUR[:-1]}.')],
 'r-964b0586': [('ingredients','low calorie carb balance tortilla', f'1 {BUR[:-1]}'),
                ('instructions','Make your burrito using a low calorie carb balance tortilla.', f'Make your burrito using a {BUR[:-1]}.')],
 'r-b4086035': [('ingredients','6 carb-balanced tortillas', f'6 {BUR}'),
                ('instructions','Take six carb-balanced tortillas.', f'Take six {BUR}.')],
 'r-b23f51c4': [('ingredients','oil balance tortillas', f'{BUR}'),
                ('instructions','7 Once the mixture cools down, take oil balance tortillas and fill them with the meat mixture.', f'7 Once the mixture cools down, take {BUR} and fill them with the meat mixture.')],
 'r-4c3e1443': [('ingredients','three packs of carb balance tortillas', f'three packs of {BUR}')],
 'r-3eae0938': [('ingredients','large flour tortillas - 2 pcs', f'large {BUR} - 2 pcs')],
 'r-a358f7dd': [('ingredients','15 Small/Medium Warm Tortillas (Mission Low Carb Tortillas - or any low calorie/carb tortilla)', f'15 Small/Medium Warm {SOFT}')],
 'r-b0a72c0c': [('ingredients','15 Small/Medium Tortillas (Mission Carb Balance Tortillas)', f'15 Small/Medium {SOFT}')],
 'r-9d9a7a88': [('ingredients','12 Small/Medium Tortillas (Missions Carb Balance Tortillas)', f'12 Small/Medium {SOFT}')],
 'r-81353011': [('ingredients','12 Warm Small/Medium Tortillas (Missions Carb Balance Tortillas)', f'12 Warm Small/Medium {SOFT}')],
 'r-16f05c5c': [('ingredients','3–4 medium flour tortillas', f'3–4 medium {SOFT}')],
 'r-07b74120': [('ingredients','8 zero carb tortillas', f'8 {SOFT}')],
 'r-68bd4a51': [('ingredients','2 low-carb tortillas (e.g., from @missionfoodsus)', f'2 {SOFT}')],
 'r-5c934be7': [('ingredients','High-fiber tortillas', f'{SOFT}'),
                ('instructions','Use high-fiber tortillas and lay down the ground beef on one side.', f'Use {SOFT} and lay down the ground beef on one side.')],
 'r-7cf2af60': [('ingredients','3 - 4 small low carb tortillas', f'3 - 4 small {FAJ}'),
                ('instructions','Add to a low carb tortillas with a half slice of cheddar and homemade spread (recipe below).', f'Add to a {FAJ[:-1]} with a half slice of cheddar and homemade spread (recipe below).')],
 'r-8f61f784': [('ingredients','16 Small La Banderita Carb Counter Tortillas', f'16 Small {FAJ}')],
 'r-0b926147': [('ingredients','8 (4 inch) flour tortillas', f'8 {STREET} (4.5 inch)')],
 'r-020ff793': [('ingredients','1 Large Burrito Tortilla (Mine wasn’t low carb, had 34 g carbs)', f'1 Large {BUR[:-1]}')],
 'r-068b9c05': [('ingredients','Great Value Corn Tortillas (30 ct) use 16 tortillas', f'{STREET} (30 ct) use 16 tortillas')],
}
# steps-only: insert a tortilla ingredient line (after index) and update step wording
ADD = {
 'r-67fb4050': (None, BUR, [('Roll up the tortilla with the filling.', f'Roll up the {BUR[:-1]} with the filling.')]),
 'r-aca921fc': (None, f'9 {BUR}', []),
 'r-3ad8e1d9': (None, f'1 {BUR[:-1]}', []),
 'r-e6196d6c': (None, f'8 {BUR}', [('Divide mixture evenly into 8 wraps, roll tight like burritos, then place seam side down in a lightly oiled pan to seal the wrap closed.', f'Divide mixture evenly into 8 {BUR}, roll tight like burritos, then place seam side down in a lightly oiled pan to seal the wrap closed.')]),
 'r-994d22b0': (None, f'8 {BUR}', []),
 'r-e6ac0bd9': (None, BUR, [('Take a low-calorie tortilla, spread fat-free mozzarella on it, add the diced chicken, and top with more cheese.', f'Take a {BUR[:-1]}, spread fat-free mozzarella on it, add the diced chicken, and top with more cheese.')]),
 'r-dbfb1a6f': (None, SOFT, [('Warm the low-carb tortillas in the same pan.', f'Warm the {SOFT} in the same pan.')]),
 'r-539754c3': (None, SOFT, []),
 'r-776c2694': (None, STREET, []),
}
ALDI_E = {
 'aldi-01': [('ingredients','20 flour tortillas (1 package)', f'20 {ALDI}')],
 'aldi-12': [('ingredients','10 Pueblo Lindo flour tortillas (17.5 oz pack)', f'10 {ALDI}')],
 'aldi-47': [('ingredients','1 package fajita-size flour tortillas (optional)', f'1 package {ALDI} (optional)'),
             ('instructions','Top the rice with the chicken and pour the white queso over; garnish with cilantro and serve as is or in flour tortillas.', f'Top the rice with the chicken and pour the white queso over; garnish with cilantro and serve as is or in {ALDI}.')],
 'aldi-36': [('ingredients','1 bag corn tortillas (30 count)', f'2 packages {ALDI}')],
}

log = []
def apply(path, edits, adds, prefix):
    data = json.load(open(path))
    byid = {}
    for r in data:
        key = r['id'] if prefix == 'aldi' else 'r-' + r['id'][:8]
        byid.setdefault(key, []).append(r)
    changed = set()
    for slug, ops in edits.items():
        for r in byid[slug]:
            for field, old, new in ops:
                n = r[field].count(old)
                assert n >= 1, (slug, field, old)
                r[field] = [new if x == old else x for x in r[field]]
                log.append((slug, r['title'], field, old, new, n))
            changed.add(slug)
    for slug, (_, newline, steps) in adds.items():
        for r in byid[slug]:
            r['ingredients'].append(newline)
            log.append((slug, r['title'], 'ingredients', '(added)', newline, 1))
            for old, new in steps:
                assert old in r['instructions'], (slug, old)
                r['instructions'] = [new if x == old else x for x in r['instructions']]
                log.append((slug, r['title'], 'instructions', old, new, 1))
            changed.add(slug)
    json.dump(data, open(path, 'w'), indent=1, ensure_ascii=False)
    return changed

c1 = apply('/workspace/recime-cookbook/all_recipes.json', E, ADD, 'main')
c2 = apply('/workspace/recime-cookbook/aldi_college_recipes.json', ALDI_E, {}, 'aldi')
json.dump(dict(main=sorted(c1), aldi=sorted(c2), log=log), open('/workspace/recime-cookbook/carb_balance_changes.json','w'), indent=1, ensure_ascii=False)
print('changed main', len(c1), 'aldi', len(c2), 'edits', len(log))
