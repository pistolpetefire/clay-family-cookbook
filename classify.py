import json, re
recs = json.load(open('all_recipes.json'))

def T(r): return r['title'].lower()
def ING(r): return ' '.join(r['ingredients']).lower()
def ALL(r): return (r['title']+' '+' '.join(r['ingredients'])+' '+' '.join(r['instructions'])).lower()

# manual overrides by title substring (lowercase) -> chapter
OVR = {
 'short rib bread boat':'Pizza, Sandwiches & Handhelds',
'chicken pot pie biscuit bake':'Chicken',
 'ground chicken nuggets':'Chicken',
 'tandoori chicken':'Chicken',
 'spatchcocked chicken':'Chicken',
 'chicken breast with brie':'Chicken',
 'chicken thighs with creamy mustard':'Chicken',
 'cheesy keto snack':'Appetizers',
 '1 ingredient pasta':'Pasta & Noodles',
 'healthy sauce recipes':'Sauces, Dressings & Marinades',
 'i made a couple changes':'Chicken',
 'wet, wet sauce':'Sauces, Dressings & Marinades',
 'cabbage cooking trick':'Sides & Veggies',
 'shredded chicken meal prep':'Chicken',
 'summer salt, sea breeze':'Salads',
 'cabbage bread sandwich':'Pizza, Sandwiches & Handhelds',
 'muscle building dinner':'Beef & Turkey',
 'flying dutchman':'Pizza, Sandwiches & Handhelds',
 'copycat in-n-out dutchman':'Pizza, Sandwiches & Handhelds',
 'fresh pasta, ready fast':'Pasta & Noodles',
 'make this once per week':'Chicken',
 'secret diet meal':'Tacos, Bowls & Tex-Mex',
 'in-n-out':'Beef & Turkey',
 '51g of protein':'Tacos, Bowls & Tex-Mex',
 'firecracker chicken cottage cheese tortilla':'Tacos, Bowls & Tex-Mex',
 'easy greek style gyros':'Pizza, Sandwiches & Handhelds',
 'mississippi muscle bowls':'Beef & Turkey',
 'big kahuna wrap':'Burritos & Wraps',
 'cottage cheese wrap recipe':'Burritos & Wraps',
 'chicken burrito bowls':'Burritos & Wraps',
 'pizza quesadilla':'Pizza, Sandwiches & Handhelds',
 'fluffy bodybuilders':'Breakfast, Baking & Sweets',
 'cranberry orange relish':'Appetizers',
 'cranberry brie bites':'Appetizers',
 'garlic parmesan pull-apart':'Sides & Veggies',
 'cheesy garlic cloud bread':'Sides & Veggies',
 'chicken salad with 29g':'Salads',
 'chicken salad bowl':'Salads',
 'fresh avocado chicken salad':'Salads',
 'chipotle chicken dense bean salad':'Salads',
 'big mac salad':'Salads',
 'street taco chicken salad':'Salads',
 'mexican chicken corn salad':'Salads',
 'airfried salmon + cucumber':'Salads',
 'slow cooker cabbage':'Sides & Veggies',
 'chicken lettuce wraps':'Burritos & Wraps',
 'chicken caesar wrap':'Burritos & Wraps',
 'big mac sheet pan crunch':'Burritos & Wraps',
 'big mac\u2013style beef wrap':'Burritos & Wraps',
 'barbecue bacon chicken wraps':'Burritos & Wraps',
 'simple seasoning blend':'Sauces, Dressings & Marinades',
 'cowboy butter ranch':'Sauces, Dressings & Marinades',
 'hot honey ranch':'Sauces, Dressings & Marinades',
 'honey chipotle alfredo':'Pasta & Noodles',
 'orange sauce':'Sauces, Dressings & Marinades',
 'tzatziki':'Sauces, Dressings & Marinades',
 'viral brazilian lemonade':'Breakfast, Baking & Sweets',
 'low carb dumplings':'Sides & Veggies',
 'cottage cheese crisps':'Sides & Veggies',
 'high protein ranch dip':'Appetizers',
 'cottage cheese taco dip':'Appetizers',
 'keto zucchini casserole':'Sides & Veggies',
 'baked cauliflower gruy':'Sides & Veggies',
 'loaded taco cabbage steaks':'Tacos, Bowls & Tex-Mex',
 'deconstructed wonton soup':'Soups, Stews & Chili',
 'chilli lime chicken marinade':'Sauces, Dressings & Marinades',
 'crack chicken marinade':'Sauces, Dressings & Marinades',
 'grilled chicken marinade':'Sauces, Dressings & Marinades',
 'healthy chicken marinades':'Sauces, Dressings & Marinades',
 'creamy rustic chicken stroganoff':'Chicken',
 'slow cooker creamy chicken stroganoff':'Chicken',
 'turkey korean ish bowls':'Beef & Turkey',
 'high protein turkey bake':'Beef & Turkey',
 'mediterranean eggplant pocket bake':'Beef & Turkey',
 'chicken pesto bakes':'Chicken',
 'bang bang chicken bakes':'Chicken',
 'cheesy garlic chicken rolls':'Chicken',
 'tuscan chicken rolls':'Chicken',
 'cheese steak pizza bowls':'Beef & Turkey',
 'big mac casserole':'Beef & Turkey',
 'bbq bacon potato bowls':'Beef & Turkey',
 'chicken philly cheesesteak':'Chicken',
 'lemony boursin chicken meatballs':'Chicken',
 'chicken cabbage stir-fry':'Chicken',
 'one pan chicken parmesan cauliflower':'Chicken',
 'chili cheese pasta':'Pasta & Noodles',
 'chili crisp honey chicken':'Chicken',
 'crockpot pork carnitas':'Pork',
 'salsa verde pork tacos':'Pork',
 'pepperoni pizza pasta':'Pasta & Noodles',
 'protein pasta with shaved ribeye':'Pasta & Noodles',
 'southern hash browns':'Sides & Veggies',
 'chicken bacon ranch pockets':'Pizza, Sandwiches & Handhelds',
 'kielbasa puff pastry roll-ups':'Appetizers',
 'creamy chicken & dumplings':'Soups, Stews & Chili',
 'bolognese potato bake':'Beef & Turkey',
 'bacon haluski':'Pasta & Noodles',
 'ham, beans & cornbread':'Pork',
 'cheesy beef & biscuit pot pie':'Beef & Turkey',
 'thanksgiving gravy':'Sauces, Dressings & Marinades',
}
def ov(r):
    t=T(r)
    for k,v in OVR.items():
        if t.startswith(k) or (len(k)>12 and k in t): return v
    return None

RULES = [
 ('Appetizers', r'appetizer|roll-ups|pigs in a blanket|\bdip\b'),
 ('Burritos & Wraps', r'burrito|crunch ?wrap|\bwraps?\b'),
 ('Breakfast, Baking & Sweets', r'cheesecake|mousse|cobbler|banana bread|\bcake\b|cookie|dessert|lemonade|protein donuts|eclair'),
 ('Breakfast, Baking & Sweets', r'breakfast|biscuit|hash brown'),
 ('Salads', r'salad'),
 ('Soups, Stews & Chili', r'soup|\bchili\b|stew\b'),
 ('Sauces, Dressings & Marinades', r'dressing$|sauce$|sauce recipes|seasoning blend|vinaigrette$'),
 ('Pizza, Sandwiches & Handhelds', r'pizza|calzone|hot pocket|pockets|slider|sandwich|grilled cheese|reuben|pizza rolls|cheesesteak rolls|chicken rolls|wellington'),
 ('Tacos, Bowls & Tex-Mex', r'taco|enchilada|nacho|fajita|quesadilla|taquito|mexican|carnitas|southwest|street corn|burrito bowl|chipotle.*bowl|salsa verde'),
 ('Pasta & Noodles', r'pasta|spaghetti|lasagna|gnocchi|orzo|(?<!big )\bmac\b|noodle|tortellini|farfalle|rigatoni|shells|alfredo|bolognese|chow mein|hamburger helper'),
 ('Seafood', r'salmon|\bcod\b|shrimp|scallop|tuna|seafood|fish|surf'),
 ('Pork', r'pork|carnitas'),
 ('Sides & Veggies', r'cabbage|cauliflower|carrot|zucchini sticks|onion rings|\bbread\b|brie|crisps|snack'),
 ('Beef & Turkey', r'beef|steak|ribeye|burger|big mac|meatloaf|prime rib|chuck roast|short rib|philly|cheesesteak|gyro|kebab|mongolian|shepherd|meatball|turkey'),
 ('Chicken', r'chicken|pollo'),
]
def classify_base(r):
    o=ov(r)
    if o: return o
    t=T(r)
    for ch,pat in RULES:
        if re.search(pat,t): return ch
    a=ING(r)
    for ch,pat in [('Seafood',r'salmon|\bcod\b|shrimp|scallop|tuna'),('Chicken',r'chicken'),('Beef & Turkey',r'beef|steak|turkey|ribeye'),('Pork',r'pork|ham\b')]:
        if re.search(pat,a): return ch
    return 'UNASSIGNED'


# Air Fryer chapter (Kev, 2026-12-16): recipes whose main item is cooked in the air fryer.
# Title says air fry, or the title starts with one of AIR_FRYER. Side-only uses (crispy potatoes
# for a bowl, reheating, "oven bake or air fry" with oven first) stay in their normal chapter.
AF = r'air[- ]?fr(y|ie)'
AIR_FRYER = [
 'garlic parmesan chicken bites', 'ground chicken nuggets', 'crispy broccoli cheddar stuffed',
 'chicken crust calzone', 'chicken bacon ranch pockets', 'hot honey chicken tenders',
 'crispy lemon chicken', 'parmesan chicken donuts', 'bacon-wrapped pickle chicken',
 'high protein calzone', 'high protein chicken tenders', 'pizza rolls',
 'creamy garlic butter salmon', 'philly cheesesteak rolls', 'crispy in-n-out taquitos',
 'bang bang chicken sliders', 'cheesy garlic cloud bread',
]
def is_air_fryer(r):
    t = T(r)
    return bool(re.search(AF, t)) or any(t.startswith(k) for k in AIR_FRYER)

CP = r'crock ?-?pot|slow[- ]?cook'
HP = r'high[- ]?protein|\bprotein\b|macro|muscle|\d+ ?g (of )?protein|bodybuilder|cottage cheese'
def classify(r):
    base = classify_base(r)
    if base == 'Burritos & Wraps': return base
    if re.search(CP, ALL(r)): return 'Crockpot & Slow Cooker'
    if is_air_fryer(r): return 'Air Fryer'
    if re.search(HP, T(r)) and base not in ('Sauces, Dressings & Marinades',) and not re.search(r'\bdip\b|dressing', T(r)):
        return 'High-Protein Meals'
    return base
ORDER = ['Appetizers','Burritos & Wraps','Crockpot & Slow Cooker','Air Fryer','High-Protein Meals','Chicken','Beef & Turkey','Pork','Seafood','Tacos, Bowls & Tex-Mex','Pasta & Noodles','Pizza, Sandwiches & Handhelds','Salads','Soups, Stews & Chili','Sides & Veggies','Sauces, Dressings & Marinades','Breakfast, Baking & Sweets',"Poor College Kid Recipes (Aldi's)"]
