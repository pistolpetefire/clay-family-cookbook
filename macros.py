"""Per-serving macro estimates from ingredient lines (standard per-100g food values)."""
import re

# regex | kcal protein carbs fat per 100g | grams per cup | grams per piece | default grams
# First match wins, so specific entries come before general ones.
T = r"""
(carb balance).*burrito|burrito.*(carb balance) ; 155 14 45 8.5 ; 0 71 213
(curry|simmer|tikka|korma|butter chicken|stir[- ]fry) sauce ; 110 2 9 7 ; 260 425 120
unagi|eel sauce ; 200 3 45 0 ; 280 0 30
seaweed|nori ; 190 30 40 2 ; 20 3 12
tahini ; 595 17 21 54 ; 240 0 15
artichoke ; 45 2.5 9 .3 ; 170 120 400
pomegranate ; 83 1.7 19 1 ; 174 280 87
meatballs ; 260 14 9 18 ; 140 28 454
pierogi ; 190 5 33 4 ; 0 40 454
burrata ; 250 14 1 21 ; 0 113 113
collagen ; 360 90 0 0 ; 110 10 10
marinade|peri peri ; 120 1 10 8 ; 250 0 60
crackers? ; 490 7 62 24 ; 0 3 100
burger patt ; 215 18.5 0 15 ; 0 75 300
apple ?sauce|apple sauce ; 42 .2 11 .1 ; 244 0 120
street taco.*(tortilla|wrap)|(carb balance|carb wise).*street|fajita size ; 170 14 45 6 ; 0 28 224
cooking spray|oil spray|spray oil|pam\b|olive oil spray|avocado spray ; 0 0 0 0 ; 0 0 0
chicken stock powder|bouillon|chicken base|beef base ; 270 17 18 14 ; 200 4 5
broth|chicken stock|beef stock|vegetable stock|\bstock\b|consomm ; 8 1.2 .5 .2 ; 240 400 240
bone broth ; 18 3.8 .3 .2 ; 240 450 240
water|\bice\b|coffee|seltzer|soda water ; 0 0 0 0 ; 240 0 0
zero sugar|sugar[- ]?free (bbq|sauce|syrup|maple)|g hughes|zero calorie syrup|walden ; 30 0 6 0 ; 260 15 60
sugar[- ]?free ketchup|no sugar added ketchup ; 40 1 9 0 ; 240 17 30
sweetener|stevia|monk ?fruit|swerve|erythritol|allulose|splenda ; 0 0 0 0 ; 190 1 0
ranch (seasoning|packet|dip|mix)|hv ranch|dry ranch ; 300 3 65 2 ; 120 28 28
taco (season|packet)|fajita season|chili season|burrito season|enchilada season ; 290 8 55 5 ; 130 28 28
au jus|gravy (mix|packet)|onion soup mix|italian dressing (mix|packet)|season(ing)? packet ; 290 8 55 4 ; 120 28 28
(mac|cheese).*powder|cheese powder|cheese packet ; 430 15 45 22 ; 100 28 28
protein powder|whey|casein|protein scoop|scoops?.*protein(?! pasta) ; 390 78 10 5 ; 110 31 31
peanut butter powder|pb ?fit|powdered peanut ; 430 50 33 13 ; 96 6 12
peanut butter|almond butter|nut butter|sunflower butter|cashew butter ; 600 23 20 50 ; 258 16 32
apple butter ; 170 0 43 0 ; 280 17 30
dry (pinto|black|kidney|navy|great northern|red) beans? ; 347 21 63 1.2 ; 193 454 454
corn ?bread mix|corn muffin mix|jiffy ; 420 5.3 71 12 ; 150 240 240
(canned|pink) salmon|can.*salmon ; 138 23 0 5 ; 140 418 418
butter beans|cannellini|white beans|great northern|navy beans ; 110 7 20 .5 ; 250 250 425
(light|reduced[- ]fat).*butter|butter.*(light|reduced)|i can.t believe|country crock ; 360 1 1 40 ; 225 113 14
buttermilk ; 40 3.3 4.8 1 ; 245 0 120
butternut ; 45 1 12 .1 ; 140 900 300
butter|ghee|margarine ; 717 .9 .1 81 ; 227 113 14
(olive|avocado|sesame|vegetable|canola|coconut|neutral|cooking|frying|grapeseed|peanut) oil|\bevoo\b|\boil\b(?!.*tuna) ; 884 0 0 100 ; 216 0 14
chili (crisp|onion)|chilli oil|chili oil|habanero crisp ; 600 5 15 58 ; 240 0 15
evaporated milk ; 100 7.6 11 2.5 ; 252 354 354
condensed milk ; 320 8 54 9 ; 306 397 200
coconut milk|coconut cream ; 190 2 4 19 ; 240 400 200
almond milk|cashew milk ; 15 .5 .6 1.2 ; 240 0 240
oat milk ; 48 1 7 1.5 ; 240 0 240
fairlife|protein milk|ultra[- ]filtered ; 45 5.5 2.5 1.7 ; 240 0 240
half (and|&|n) half|coffee creamer|creamer ; 130 3 4 12 ; 242 0 120
half[- ](and|&)[- ]half ; 130 3 4.3 11.5 ; 242 0 60
(heavy|whipping|double|thickened) (whipping )?cream|heavy whipping|heavy cream ; 340 2.8 2.8 36 ; 238 0 120
(fat[- ]free|skim|nonfat|non[- ]fat|0%) milk ; 34 3.4 5 .1 ; 245 0 120
\bmilk\b(?!.*chocolate) ; 50 3.4 4.8 2 ; 244 0 120
(fat[- ]free|nonfat|non[- ]fat|0%).*cottage|cottage.*(fat[- ]free|nonfat|0%) ; 70 12 5 .2 ; 226 0 226
cottage cheese ; 84 11 4.5 2.3 ; 226 454 226
(fat[- ]free|nonfat|non[- ]fat|0%).*(yog|skyr|fage)|(yog|skyr|fage).*(fat[- ]free|nonfat|non[- ]fat|0%) ; 59 10.2 3.6 .4 ; 227 170 170
(vanilla|flavou?red|protein).*yog ; 80 10 7 .5 ; 227 170 170
yog(h)?urt|skyr|\bfage\b ; 75 9 4 2.2 ; 227 170 170
(fat[- ]free|nonfat).*sour cream|sour cream.*(fat[- ]free) ; 80 3 15 0 ; 240 0 60
(light|reduced[- ]fat|lite|low[- ]fat).*sour cream|sour cream.*(light|reduced) ; 135 3.5 7 10 ; 240 0 60
creme fraiche|cr[eè]me fra ; 390 2.4 2.9 41 ; 230 0 60
sour cream ; 200 2.4 4.6 19 ; 230 0 60
crema ; 200 3 7 18 ; 240 227 60
(fat[- ]free).*cream cheese|cream cheese.*fat[- ]free ; 105 16 8 1 ; 240 227 112
(light|reduced|1/3|less[- ]fat|neufchatel|lite|whipped).*cream cheese|cream cheese.*(light|reduced|1/3|less fat)|neufchatel|laughing cow|spreadable cheese ; 240 9 7 19 ; 240 227 56
cream cheese|mascarpone|boursin ; 350 6 4 34 ; 232 227 112
(fat[- ]free).*(cheddar|mozz|cheese)|(cheddar|mozz\w*|cheese).*fat[- ]free|ff cheese ; 150 31 7 0 ; 112 227 224
(reduced|light|lite|2%|part[- ]skim|low[- ]fat|50%).*(cheddar|mozz|mexican|cheese|jack|colby)|(cheddar|mozz\w*) .*(reduced|light|part[- ]skim) ; 280 27 4 17 ; 112 227 112
parm|reggiano|romano|pecorino|asiago ; 400 35 4 27 ; 100 0 28
feta|goat cheese|cotija|queso fresco|gorgonzola|blue cheese|brie ; 280 16 3 23 ; 150 170 56
oaxaca|mozz ; 290 22 3 21 ; 112 227 112
ricotta ; 140 10 5 9 ; 246 425 200
velveeta|american cheese|cheese slices?|slices? .*cheese|provolone|cheese sticks?|string cheese ; 320 20 6 24 ; 112 21 42
(queso|cheese) (sauce|dip|soup)|queso(?!.*fresco)|nacho cheese ; 150 5 8 11 ; 250 425 120
soup ; 70 2 7 4 ; 245 298 298
cheddar|jack|colby|swiss|gruy|gouda|havarti|muenster|mexican (blend|style|cheese)|cheese|fiesta blend ; 400 24 2 33 ; 112 227 112
egg whites?|liquid egg ; 52 11 .7 .2 ; 243 33 100
eggplant ; 25 1 6 .2 ; 80 450 225
egg yolks? ; 320 16 3.6 27 ; 243 17 34
egg noodles|egg pasta ; 384 14 71 4.4 ; 80 340 340
(frozen|mini|filled|pork|chicken) wontons?|frozen dumplings|potstickers ; 210 9 26 7.5 ; 0 20 160
egg roll wrap|wonton|dumpling wrap|gyoza ; 290 9 58 1.5 ; 0 20 160
\beggs?\b ; 143 12.6 .7 9.5 ; 243 50 100
egg white wraps? ; 100 20 2 1 ; 0 33 66
(carb balance|carb wise|low[- ]carb|keto|zero net|xtreme).*(tortilla|wrap)|(tortilla|wrap)s?.*(carb balance|carb wise|low[- ]carb) ; 170 14 45 6 ; 0 49 196
corn tortillas?|street taco ; 218 5.7 45 2.9 ; 0 26 156
tortilla (chips|strips)|corn chips|doritos|fritos ; 490 7 63 23 ; 40 28 56
tortillas?|burrito (shell|wrap)|flatbread|lavash|\bwraps?\b|gordita|chalupa ; 310 8.5 50 8 ; 0 64 256
tostada|taco shells? ; 470 7 62 22 ; 0 13 100
naan|pita ; 280 9 52 4 ; 0 90 180
(low[- ]carb|keto|protein) (bread|bun|bagel) ; 200 20 30 4 ; 0 45 180
buns?|brioche|slider rolls?|hawaiian|kaiser|hoagie|sub rolls?|ciabatta|baguette|french bread|dinner rolls?|\brolls?\b(?!ed) ; 290 9 50 5 ; 0 55 220
bagels? ; 270 11 53 1.6 ; 0 95 190
bread ?crumbs|panko|bread crumbs ; 390 13 72 5 ; 108 0 54
croutons ; 420 11 70 10 ; 30 0 30
breads?\b|toast|sourdough|texas ; 265 9 49 3.5 ; 45 36 144
pizza (dough|crust) ; 270 8 50 3.5 ; 0 250 400
(refrigerated|canned) biscuits?|grands biscuit ; 295 7 40 12 ; 0 58 464
(crescent|biscuit)|puff pastry|pie crust|phyllo ; 380 6 40 21 ; 0 60 320
self[- ]rising|flour(?!.*(tortilla|wrap))|bisquick|pancake mix|kodiak ; 364 10 76 1 ; 120 0 60
almond flour|almond meal ; 590 21 20 52 ; 96 0 48
coconut flour|oat flour|protein flour ; 400 20 55 10 ; 112 0 50
corn ?starch|corn ?flour|potato starch|arrowroot|tapioca|slurry ; 360 0 90 0 ; 128 0 12
cornflakes|corn flakes|cereal|rice krispies ; 370 7 84 1 ; 30 0 60
pork rinds|pork panko ; 540 60 0 32 ; 30 0 56
oats|oatmeal ; 380 13 67 6.5 ; 85 0 40
granola ; 470 11 64 20 ; 110 0 55
graham|oreo|cookie|biscoff|wafer|vanilla wafers ; 470 6 71 19 ; 100 14 70
(cooked).*(rice|quinoa)|(rice|quinoa).*cooked|(ready|pouch|microwav|90 second).*rice|leftover.*rice|day[- ]old.*rice ; 130 2.7 28 .4 ; 170 250 500
cauliflower rice|riced cauliflower ; 25 2 5 .3 ; 110 340 340
rice (vinegar|wine) ; 18 0 3 0 ; 240 0 15
rice paper ; 330 6 80 .3 ; 0 9 72
rice noodles|ramen|udon|lo mein|chow mein noodles|yakisoba|soba ; 360 9 75 2 ; 150 85 250
rice cakes? ; 390 8 82 3 ; 0 9 36
rice(?!.*vinegar)|risotto|arborio ; 360 7 80 .7 ; 185 0 185
quinoa ; 368 14 64 6 ; 170 0 170
barley|farro|couscous ; 350 10 73 1.5 ; 180 0 180
(cooked).*(pasta|spaghetti|noodle)|(pasta|spaghetti|noodle)s?.*cooked(?!.*(dry)) ; 158 6 31 1 ; 140 0 400
gnocchi ; 170 4 36 .5 ; 150 454 454
tortellini|ravioli ; 290 12 45 7 ; 110 567 454
(protein|barilla\+|banza|chickpea).*(pasta|penne|rotini|spaghetti|fettuc|elbow|macaroni|noodle|shells|rigatoni|farfalle)|protein pasta|barilla protein|barilla plus ; 360 20 67 2.5 ; 105 411 400
zucchini noodles|zoodles|spaghetti squash|shirataki|konjac ; 25 1 5 .2 ; 150 400 400
spaghetti sauce|pasta sauce|marinara|pizza sauce|red sauce|prego|traditional sauce|tomato basil ; 55 1.7 8 1.8 ; 250 680 500
alfredo ; 140 3 6 12 ; 250 425 425
orzo ; 370 13 75 1.5 ; 160 0 400
pasta|penne|rotini|spaghetti|fettuc|linguine|macaroni|elbow|shells|rigatoni|farfalle|fusilli|orzo|cavatappi|conchiglie|bow ?tie|lasagna (noodle|sheet)|noodles|bucatini|pappardelle|rotelle|cellentani ; 370 13 75 1.5 ; 100 454 400
(chicken|turkey) sausage|turkey smoked|turkey kielbasa ; 150 15 4 8 ; 135 75 340
turkey bacon ; 220 26 3 12 ; 110 15 60
(real )?bacon (bits|pieces|crumbles) ; 470 40 3 32 ; 110 85 85
bacon ; 430 30 1.5 34 ; 110 22 88
turkey pepperoni ; 250 31 2 12 ; 130 2 56
pepperoni ; 500 20 2 45 ; 130 2 56
salami|chorizo|italian sausage|ground sausage|breakfast sausage|\bsausage|bratwurst|hot ?dogs? ; 310 15 3 27 ; 140 75 454
kielbasa ; 300 12 5 26 ; 140 397 397
deli|lunch meat|sliced turkey|sliced ham|prosciutto ; 120 19 3 3 ; 140 28 112
\bham\b ; 145 21 2 6 ; 140 28 224
(chicken|beef|turkey) (seasoning|rub)|steak seasoning|rub\b ; 250 8 45 5 ; 130 0 6
rotisserie|shredded chicken|cooked chicken|canned chicken|chicken chunk|pre[- ]?cooked chicken|grilled chicken(?! (season|marinade)) ; 175 29 0 6 ; 140 140 450
chicken (soup|noodle) ; 40 3 5 1 ; 240 300 300
chicken (nugget|tender strips frozen)|frozen (chicken )?(nuggets|tenders)|popcorn chicken|just bare ; 220 17 14 11 ; 130 20 454
ground chicken|minced chicken|chicken mince ; 143 17.5 0 8 ; 225 454 454
ground turkey|turkey mince|minced turkey|ground white turkey ; 150 19 0 8 ; 225 454 454
chicken thighs?|boneless.*thighs|thighs ; 145 19 0 7.5 ; 140 110 680
chicken (wings?|drumsticks?|legs?) ; 200 18 0 14 ; 140 90 900
whole chicken ; 215 19 0 15 ; 0 1800 1800
(96|97|95)( ?[/ ] ?[345])?.*(beef|mince|ground)|(ground beef|beef|mince).*(96|97|95)( ?/| ?%| lean)|extra[- ]lean (beef|ground|mince) ; 122 21.5 0 4 ; 225 454 454
(93|92|90)( ?/ ?\d+)?.*(beef|ground)|(beef|ground).*(93/|92/|90/|93%|90%)|lean (ground )?beef|lean ground|lean (beef )?mince ; 160 21 0 8 ; 225 454 454
ground beef|beef mince|minced beef|hamburger|beef patt|ground chuck|\bmince\b(?!d) ; 215 18.5 0 15 ; 225 113 454
ground pork|pork mince ; 260 17 0 21 ; 225 454 454
pork (tenderloin|loin|chops?) ; 130 22 0 4 ; 140 170 680
bone[- ]in.*short ribs? ; 120 12.6 0 7.3 ; 0 225 900
pork|carnitas|ribs ; 230 17 0 18 ; 140 170 900
short ribs?|brisket|chuck roast|prime rib|pot roast|roast beef|rump ; 250 18 0 19 ; 140 900 900
steak|sirloin|ribeye|rib[- ]eye|flank|beef|topside|bison|lamb|venison ; 180 21 0 10 ; 140 225 454
chicken|breasts?\b|tenderloins?|tenders|cutlets ; 114 22.5 0 2.2 ; 140 200 680
turkey ; 130 24 0 3 ; 140 454 454
tuna ; 110 25 0 1 ; 150 140 140
salmon ; 190 20 0 12 ; 140 150 450
shrimp|prawns?|scallops?|crab|lobster|calamari ; 85 18 1 1 ; 145 15 454
\bcod\b|tilapia|white fish|halibut|mahi|haddock|pollock|\bfish\b(?! sauce) ; 90 19 0 1 ; 140 140 450
anchov ; 210 29 0 10 ; 0 3 3
tofu|tempeh ; 110 12 3 6 ; 250 396 396
zing zang|bloody mary mix ; 21 .5 4.4 0 ; 245 0 120
stuffing mix|stove top ; 393 10.7 71 5.4 ; 100 0 170
(diced|crushed|fire[- ]roasted|whole peeled|stewed|petite) tomato|canned tomato|rotel|tomatoes (with|and) green|can.*tomatoes(?!.*paste) ; 30 1.3 6 .2 ; 240 283 400
sun[- ]?dried tomato ; 210 5 23 14 ; 110 4 40
tomato paste ; 82 4.3 19 .5 ; 262 170 33
tomato sauce|passata|puree|purée(?!.*garlic) ; 35 1.5 7 .2 ; 245 227 227
tomato soup ; 75 2 15 1 ; 245 298 298
ketchup ; 100 1 27 .1 ; 270 0 34
cherry tomato|grape tomato ; 18 .9 3.9 .2 ; 150 17 150
tomato ; 18 .9 3.9 .2 ; 180 120 180
salsa|pico ; 35 1.5 7 .2 ; 260 450 120
enchilada sauce ; 40 1 6 1.5 ; 245 283 283
(ancho|pasilla|mulato) chil ; 290 11 55 8 ; 0 15 15
guajillo ; 290 11 55 8 ; 0 6 6
(de )?arbol|chiles? de arbol ; 320 12 55 10 ; 0 1 1
green chil|chiles\b|chilies\b ; 25 1 5 .2 ; 150 113 113
chipotle paste|chipotle.*adobo|adobo|chipotle pepper|chipotles ; 90 3 14 3 ; 240 14 50
buffalo sauce|buffalo wing ; 60 0 4 5 ; 240 340 120
hot sauce|frank.?s|red ?hot|tabasco|louisiana|pete|hot pepper sauce ; 15 .5 2 .4 ; 240 0 45
sriracha|siracha|gochujang|sambal|chil+i garlic|chil+i paste|curry paste|harissa ; 120 2.5 24 1.5 ; 260 0 30
sweet chil+i ; 230 .5 56 .3 ; 280 0 45
(sugar[- ]free|reduced sugar).*(bbq|barbecue) ; 45 .5 10 0 ; 280 510 120
bbq|barbecue ; 170 .8 40 .6 ; 280 510 140
teriyaki ; 120 4 25 0 ; 280 300 120
hoisin|oyster sauce|plum sauce|sweet and sour|orange sauce ; 180 3 37 2 ; 280 255 45
soy sauce|tamari|coconut aminos|liquid aminos|\bsoy\b|fish sauce|\bsauce soy ; 60 7 7 0 ; 255 0 30
worcestershire|steak sauce|maggi ; 80 0 19 0 ; 275 0 15
(light|lite|low[- ]fat|reduced|fat[- ]free).*(mayo)|mayo.*(light|lite|low[- ]fat)|avocado mayo light ; 300 1 9 29 ; 230 0 45
mayo|aioli ; 690 1 1 75 ; 220 0 45
(fat[- ]free|light|lite|skinny|greek yogurt).*(ranch|caesar|dressing) ; 110 2 12 6 ; 240 0 60
pesto ; 450 5 6 45 ; 250 190 60
hummus ; 240 8 16 17 ; 240 283 60
ranch|caesar dressing|thousand island|sauce.*dressing ; 430 1 6 44 ; 240 0 60
dressing|vinaigrette|raising cane|chick[- ]fil|big mac sauce|yum yum|special sauce ; 350 1 12 33 ; 240 0 60
(dijon|yellow|whole ?grain|spicy brown|honey)? ?mustard(?! powder) ; 70 4 6 3.5 ; 250 0 15
pickle juice|pickle brine|olive brine ; 5 0 1 0 ; 240 0 60
pickle|relish|sauerkraut|kimchi|capers|pepperoncini|banana pepper ; 20 1 4 .2 ; 150 35 60
olives? ; 145 1 4 15 ; 135 4 35
balsamic (glaze|reduction) ; 240 .5 55 0 ; 280 0 20
vinegar|vinager ; 20 0 1 0 ; 240 0 15
\bwine\b|sherry|mirin|cooking sake ; 90 0 6 0 ; 240 0 60
lemonade|juice (cocktail)? ; 45 .5 11 0 ; 245 0 120
(orange|apple|pineapple|cranberry|pomegranate) juice ; 46 .5 11 .1 ; 248 0 120
(lemon|lime) juice|juice of|juiced|squeeze|juice ; 25 .4 8 .1 ; 245 30 20
zest ; 45 1.5 16 .3 ; 96 4 4
\blemons?\b|\blimes?\b ; 28 .8 9 .2 ; 200 60 40
honey ; 304 .3 82 0 ; 340 0 21
maple|agave|syrup|molasses|date syrup ; 260 0 67 0 ; 320 0 30
brown sugar|sugar|piloncillo ; 385 0 99 0 ; 200 4 12
(preserves|jam|jelly|marmalade) ; 260 .3 65 0 ; 320 0 40
(chocolate|butterscotch|white chocolate) (chips|chunks)|chocolate|cacao nibs ; 500 5 60 30 ; 170 10 40
cocoa|cacao ; 230 20 58 14 ; 86 0 10
pudding (mix|packet)|jell-?o|gelatin ; 360 1 88 0 ; 150 28 28
whipped (topping|cream)|cool whip|reddi ; 250 2 20 18 ; 75 227 30
ice cream|frozen yogurt ; 200 4 24 11 ; 135 66 135
frosting|icing|nutella|hazelnut spread|cookie butter ; 540 6 60 32 ; 290 0 40
sprinkles ; 450 0 85 10 ; 180 0 8
vanilla|extract ; 288 0 13 0 ; 210 0 4
baking (powder|soda)|yeast|xanthan|cream of tartar ; 60 0 28 0 ; 190 0 4
chia|flax|hemp seeds ; 500 18 35 35 ; 170 0 12
sesame seeds?|poppy ; 570 18 23 50 ; 144 0 9
(pumpkin|sunflower) seeds|pepitas ; 570 24 20 47 ; 140 0 20
almonds?|walnuts?|pecans?|cashews?|peanuts?|pistachios?|nuts|pine nut ; 600 17 20 53 ; 120 1.3 30
coconut (flakes|shred)|shredded coconut|coconut ; 550 6 30 48 ; 90 0 28
dates?\b|raisins|craisins|dried (cranberr|fruit|apricot) ; 290 2 75 .4 ; 150 8 50
avocado(?!.*(oil|spray|mayo)) ; 160 2 9 15 ; 150 150 150
guacamole ; 150 2 9 13 ; 230 227 60
banana(?!.*pepper) ; 89 1.1 23 .3 ; 150 118 118
blueberr|strawberr|raspberr|blackberr|berries|berry|cherries ; 45 .9 11 .3 ; 145 12 100
apples?\b(?!.*(sauce|cider)) ; 52 .3 14 .2 ; 125 180 180
applesauce ; 42 .2 11 .1 ; 244 0 120
mango|pineapple|peach|watermelon|melon|grapes|orange|pear\b|kiwi|fruit ; 50 .7 13 .2 ; 160 140 160
pumpkin ; 34 1.1 8 .3 ; 245 425 245
sweet potato ; 86 1.6 20 .1 ; 135 180 450
(potato|little).*(chips) ; 540 6 53 35 ; 30 0 56
tater tots|hash ?browns|fries|wedges frozen|potato waffles ; 170 2 25 7 ; 130 9 450
mashed potato ; 90 2 16 2 ; 210 600 600
potato|little yellows|russets? ; 77 2 17.5 .1 ; 150 170 700
(black|pinto|kidney|red|chili|ranch) beans?|chickpeas|garbanzo|(?<!green )(?<!wax )\bbeans?\b(?!.*(green|sprout|vanilla)) ; 100 6.5 18 .6 ; 200 250 425
refried ; 90 5 15 1.5 ; 240 454 454
lentils ; 350 25 60 1 ; 190 0 190
edamame ; 120 11 9 5 ; 155 0 155
(cream[- ]style|creamed) corn ; 72 1.7 18 .4 ; 256 418 418
\bcorn\b|elote|kernels ; 80 3 17 1.2 ; 165 250 250
peas\b|snap peas|snow peas ; 70 5 12 .4 ; 145 0 145
(mixed|frozen|stir[- ]fry) (veg|vegetable)|veggies|vegetables|stir fry mix ; 55 2.5 11 .3 ; 140 340 340
green beans ; 31 1.8 7 .1 ; 125 340 340
broccoli ; 34 2.8 6.6 .4 ; 90 300 340
cauliflower ; 25 1.9 5 .3 ; 107 600 450
(coleslaw|slaw)|cabbage ; 25 1.3 6 .1 ; 90 900 300
spinach|kale|arugula|greens|spring mix|chard|bok choy ; 23 2.8 3.6 .4 ; 30 300 60
lettuce|romaine|romain ; 15 1.2 3 .2 ; 50 300 100
cucumber|cuke ; 15 .7 3.6 .1 ; 120 250 150
zucchini|courgette|squash ; 17 1.2 3.1 .3 ; 125 200 300
carrots? ; 41 .9 10 .2 ; 120 61 120
celery ; 16 .7 3 .2 ; 100 40 80
mushrooms? ; 22 3 3 .3 ; 70 18 227
asparagus ; 20 2.2 4 .1 ; 134 16 340
brussels ; 43 3.4 9 .3 ; 90 19 340
garlic (powder|granules)|granulated garlic ; 330 17 73 .7 ; 150 0 3
onion powder|onion flakes|dried (minced )?onion ; 340 10 79 1 ; 115 0 3
garlic salt|seasoned salt|onion salt ; 30 1 6 0 ; 240 0 3
(garlic).*(puree|purée|paste)|minced garlic ; 140 6 30 .5 ; 240 0 10
garlic ; 149 6.4 33 .5 ; 136 3 8
ginger(?!.*powder) ; 80 1.8 18 .8 ; 96 15 8
(bell|sweet|red|green|yellow|orange) pepper(?!.*(flake|powder))|bell ?peppers|capsicum|peppers and onions|poblano|peppers\b(?!.*(flake|black|white)) ; 26 1 6 .2 ; 120 120 240
jalap|serrano|habanero ; 30 1 6 .4 ; 90 14 20
green onion|scallion|spring onion|chives ; 32 1.8 7 .2 ; 100 15 20
fried onion|crispy onion ; 590 6 40 45 ; 55 0 28
onions?\b|shallot ; 40 1.1 9 .1 ; 160 150 150
cilantro|coriander|parsley|basil|dill\b|mint|rosemary|thyme|sage\b|herbs ; 30 2 5 .5 ; 40 2 4
msg|methi|horseradish|peprika|salt|pepper|paprika|cumin|chil+i (powder|flake)|oregano|seasoning|spice|cinnamon|turmeric|curry|masala|cayenne|nutmeg|bay lea|tajin|taj|taheen|powder|flakes|garnish|everything bagel|sumac|zaatar|allspice|clove ; 0 0 0 0 ; 0 0 0
"""
# fiber, grams per 100 g; first match wins, anything unlisted has none
F = r"""
broth|stock|bouillon|spray|\boil\b|water|extract|sweetener ; 0
(carb balance|carb wise).*burrito|burrito.*carb balance ; 39
(carb balance|carb wise|low[- ]carb|keto|zero net|xtreme).*(tortilla|wrap)|(tortilla|wrap)s?.*(carb balance|carb wise|low[- ]carb) ; 33
(low[- ]carb|keto) (bread|bun|bagel) ; 20
corn tortillas?|tortilla chips|corn chips|tostada|taco shell ; 6
tortillas?|flatbread|\bwraps?\b|naan|pita ; 3
\bbuns?\b|brioche|slider rolls?|kaiser|hoagie|sub rolls?|ciabatta|baguette|french bread|dinner rolls? ; 2.5
chickpea pasta|banza ; 14
(protein|barilla).*(pasta|spaghetti|penne|noodle|elbow|rotini|shells)|protein pasta|barilla ; 7
(pasta|spaghetti|noodle).*cooked|cooked.*(pasta|spaghetti|noodle) ; 1.8
pasta sauce|spaghetti sauce|marinara|pizza sauce ; 1.8
pasta|penne|rotini|spaghetti|fettuc|linguine|macaroni|elbow|rigatoni|farfalle|orzo|noodles|shells|lasagna noodle ; 3
(cooked|leftover|pouch|microwav).*rice|rice.*cooked ; .4
cauliflower rice ; 2
rice (vinegar|wine|noodle|paper)|vinegar ; 0
brown rice ; 3.5
rice ; 1.3
quinoa.*cooked|cooked.*quinoa ; 2.8
quinoa ; 7
barley|farro ; 12
oats|oatmeal ; 10
granola ; 7
chia ; 34
flax ; 27
sesame seed ; 12
pumpkin seed|sunflower seed|pepitas ; 7
peanut butter powder|pb ?fit ; 8
peanut butter|almond butter|nut butter ; 6
tahini ; 9
almond flour ; 11
coconut flour ; 38
flour ; 2.7
cornflakes|cereal|cracker|graham ; 3
cocoa|cacao ; 33
chocolate chips|chocolate ; 6
peanuts?|almonds?|pecans?|walnuts?|pistachio|nuts|pine nut|cashew ; 8
coconut (flake|shred)|shredded coconut ; 14
stuffing mix|stove top ; 3.6
(green|wax) beans? ; 3
refried ; 4
dry (pinto|black|kidney|navy|great northern|red) beans? ; 15.5
corn ?bread mix|corn muffin mix|jiffy ; 2.6
(black|pinto|kidney|red|white|cannellini|navy|great northern|chili|ranch|butter) beans?|chickpeas|garbanzo|\bbeans\b ; 6
lentils ; 11
edamame ; 5
hummus ; 6
corn(?! ?(starch|flour)) ; 2.4
peas\b ; 4.5
(mixed|frozen|stir[- ]fry) (veg|vegetable)|veggies|vegetables ; 3.5
broccoli ; 2.6
cauliflower ; 2
brussels ; 3.8
cabbage|slaw ; 2.5
spinach|kale|arugula|greens|chard ; 2.5
lettuce|romaine ; 1.8
carrots? ; 2.8
celery ; 1.6
mushroom ; 1
asparagus ; 2.1
zucchini|squash ; 1.1
cucumber ; .7
sweet potato ; 3
pumpkin ; 2.9
tater tots ; 2.2
(frozen|mini|filled|pork|chicken) wontons?|frozen dumplings|potstickers ; 1.2
potato(?! ?starch) ; 2.1
sun[- ]?dried tomato ; 12
guajillo|ancho|pasilla|mulato|arbol ; 22
tomato paste ; 4
tomato sauce|passata|puree ; 1.5
salsa|pico|rotel|diced tomato|crushed tomato|tomato ; 1.2
onion powder|garlic powder ; 9
fried onion ; 2
green onion|scallion|chives ; 2.6
onion|shallot ; 1.7
garlic(?! salt) ; 2.1
ginger ; 2
(bell|sweet|red|green|yellow|orange) pepper(?!.*flake)|bell ?peppers|poblano ; 2
jalap|serrano|green chil ; 2.8
chipotle ; 7
pickle|relish|sauerkraut|kimchi ; 1.5
olives? ; 3.2
avocado(?!.*(oil|spray|mayo)) ; 6.7
guacamole ; 6
banana(?!.*pepper) ; 2.6
raspberr|blackberr ; 6
blueberr|strawberr|berries|berry|cherries ; 2.4
apple(?! ?(cider|juice|sauce|butter)) ; 2.4
pomegranate ; 4
dates?\b|raisins|craisins|dried (cranberr|fruit|apricot) ; 7
mango|pineapple|peach|orange(?! juice)|pear\b|kiwi ; 2
cilantro|parsley|basil|dill ; 2.5
"""
FIB = [(re.compile(a.strip()), float(b)) for a, b in (l.rsplit(';', 1) for l in F.strip().split('\n'))]

TAB = []
for line in T.strip().split('\n'):
    pat, m, g = [x.strip() for x in line.rsplit(';', 2)]
    TAB.append((re.compile(pat), [float(x) for x in m.split()], [float(x) for x in g.split()]))

FR = {'½':.5,'⅓':1/3,'⅔':2/3,'¼':.25,'¾':.75,'⅛':.125,'⅕':.2,'⅙':1/6,'⅜':.375}
WORDS = {'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'eight':8,'ten':10,'half':.5,'quarter':.25,'a':1,'an':1}
MASS = {'kg':1000,'g':1,'gm':1,'gr':1,'gram':1,'grams':1,'lb':453.6,'lbs':453.6,'pound':453.6,'pounds':453.6,
        'oz':28.35,'ounce':28.35,'ounces':28.35,'ml':1,'milliliter':1,'l':1000,'liter':1000,'litre':1000}
VOL = {'cup':1,'cups':1,'c':1,'tbsp':1/16,'tbsps':1/16,'tbs':1/16,'tablespoon':1/16,'tablespoons':1/16,'tb':1/16,
       'tsp':1/48,'tsps':1/48,'teaspoon':1/48,'teaspoons':1/48,'pint':2,'quart':4}
NUM = r'(\d+(?:\.\d+)?(?:\s+\d+/\d+)?|\d+/\d+)'

def num(s):
    return sum(float(a)/float(b) if b else float(a) for a, b in (re.match(r'([\d.]+)(?:/(\d+))?', x).groups() for x in s.split()))

def unesc(s):
    s = re.sub(r'\\u00\s?([0-9a-fA-F]{2})\s?', lambda m: chr(int(m.group(1), 16)), s)
    return re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1), 16)), s)

def norm(s):
    s = unesc(s).lower().replace('⁄', '/').replace('–', '-').replace('—', '-')
    for k, v in FR.items():
        s = re.sub(r'(\d)\s*' + k, lambda m: str(int(m.group(1)) + v), s)
        s = s.replace(k, str(round(v, 3)))
    s = re.sub(r'\bmils?\b', 'ml', s)
    s = re.sub(r'\(?\bfrom [^)]*?\b(bag|jar|box|block|container)\)?', '', s)
    s = re.sub(r'(\d),(\d{3})', r'\1\2', s)
    s = re.sub(r'(\d+)\s+and\s+(\d+/\d+)', r'\1 \2', s)
    s = re.sub(r'^\s*[-*•]\s*', '', s)
    s = re.sub(r'^(\w+)\b', lambda m: str(WORDS[m.group(1)]) if m.group(1) in WORDS else m.group(1), s)
    s = re.sub(r'(\d+)\s*/\s*(\d+)\s+(lean|fat)?\s*(?=(ground|beef|mince))', r'\1pct ', s)
    return s

SKIP = re.compile(r'^(for |ingredients?\b|sauce:?$|toppings?:?$|seasonings?:?$|stage \d|grocery|optional:?$|pro tip|makes? |note|calories|protein:|fat:|carbs:|\d+(\.\d+)?\s*g\s*(of )?(fat|protein|carb)\b|macros|serving)')

def line(raw):
    """return (kcal,p,c,f, matched) for one ingredient line"""
    s = norm(raw)
    if s.startswith('@@h@@') or SKIP.match(s) or s.rstrip().endswith(('!', '?')) or s.rstrip().endswith(':') or re.search(r'\b(cals?|calories)\b.*\bprotein\b', s):
        return None
    whole = s
    # alternatives: keep the first choice
    head = re.split(r'\s+or\s+(?=[a-z])', re.sub(r'\([^)]*\)', ' ', s))[0]
    name = re.sub(r'\b(plus more|for (serving|garnish|topping|frying|greasing))\b.*', '', head)
    ent = None
    probe = re.sub(r'\b(salt and pepper|salt & pepper|to taste)\b', ' ', name)
    for pat, m, g in TAB:
        if pat.search(probe):
            ent = (pat, m, g); break
    if not ent:
        for pat, m, g in TAB:
            if pat.search(whole):
                ent = (pat, m, g); break
    if not ent:
        return (0, 0, 0, 0, 0, not re.search(r'\d', s))
    _, mac, (cupg, eachg, dflt) = ent
    if not any(mac):
        sp = re.match(r'\s*([\d.]+)\s*(tbsp|tablespoons?|tsp|teaspoons?)\b', head)
        if sp and re.search(r'paprika|cumin|chil+i powder|cinnamon|italian seasoning|oregano|curry powder', probe):
            g = float(sp.group(1)) * (7 if sp.group(2).startswith('tb') else 2.3)
            return (0, 0, 0, 0, .3 * g, True)
        return (0, 0, 0, 0, 0, True)
    grams = None
    can = re.search(r'\b(cans?|jars?|bags?|blocks?|box(es)?|packs?|packets?|packages?|pkg|containers?|cartons?|tubs?|bottles?|rolls?(?= of))\b', whole)
    count = re.match(r'\s*' + NUM + r'(?:\s*(?:-|to)\s*' + NUM + r')?', head)
    n = None
    if count:
        n = num(count.group(1))
        if count.group(2): n = (n + num(count.group(2))) / 2
    # explicit unit anywhere (weight wins over volume)
    mm = re.search(NUM + r'\s*(?:-\s*' + NUM + r'\s*)?-?(kg|grams?|gm|g|gr|lbs?|pounds?|ounces?|oz|ml|milliliter|liter|litre)\b', whole)
    vm = re.search(NUM + r'\s*(?:-\s*' + NUM + r'\s*)?-?(cups?|c|tbsps?|tbs|tablespoons?|tb|tsps?|teaspoons?|pint|quart)\b', whole)
    if mm and vm and vm.start() < mm.start() and re.search(r'\bor\b|/', whole[vm.end():mm.start()]):
        mm = None
    if mm:
        q = num(mm.group(1))
        if mm.group(2): q = (q + num(mm.group(2))) / 2
        grams = q * MASS[mm.group(3)]
        # "2 cans (15 oz)" / "2 (8 oz) blocks" -> multiply by the count
        if n and n <= 12 and mm.start() > count.end() and can and ('(' in whole[:mm.end()] or re.search(r'-?\s*(oz|ounce|g)\b\s*(cans?|jars?|bags?|blocks?|box)', whole)) \
           and grams < 1200 and not re.match(r'\s*' + NUM + r'\s*(cups?|tbsp|tsp|g\b|oz|lb)', head):
            grams *= n
    elif vm:
        q = num(vm.group(1))
        if vm.group(2): q = (q + num(vm.group(2))) / 2
        grams = q * VOL[vm.group(3)] * (cupg or 240)
    elif n is not None:
        if can:
            grams = n * (dflt if can.group(1).startswith(('can', 'jar', 'box')) else (dflt or eachg))
            if can.group(1).startswith('packet') and dflt <= 40: grams = n * 28
        elif re.search(r'\bscoops?\b', whole): grams = n * 31
        elif re.search(r'\b(cloves?)\b', whole): grams = n * 3
        elif re.search(r'\b(slices?|strips?|pieces)\b', whole): grams = n * (min(eachg, 30) if eachg else 25)
        elif re.search(r'\b(pinch|dash|drizzle|splash)\b', whole): grams = n * 3
        elif re.search(r'\bhandful', whole): grams = n * (cupg or 60)
        elif re.search(r'\b(sticks?)\b', whole) and mac[0] > 700: grams = n * 113
        elif re.search(r'\bbunch', whole): grams = n * 60
        elif re.search(r'\bheads?\b', whole): grams = n * max(dflt, eachg)
        else: grams = n * (eachg or dflt)
    else:
        if re.search(r'to taste|as needed|pinch|garnish|optional|for serving|to serve', whole): grams = 0
        elif re.search(r'\b(drizzle|splash|squeeze|dash)\b', whole): grams = 8
        else: grams = dflt
    if re.search(r'not all of (this|it)|for (deep )?frying', whole): grams *= .35
    if re.search(r'\bdry\b|uncooked', whole) and re.search(r'rice|pasta', whole) and mac[0] < 200:
        mac = [360, 9, 78, 1]
    grams = min(grams, 4000)
    fib = next((v for pat, v in FIB if pat.search(probe)), 0)
    fib = min(fib, mac[2])
    return tuple(v * grams / 100 for v in mac) + (fib * grams / 100, True)

def recipe(ings):
    tot = [0, 0, 0, 0, 0]; miss = []; seen = set()
    measured = ' '.join(norm(i) for i in ings if re.search(r'\d', i))
    for i in ings:
        key = norm(i)
        if not re.search(r'\d', key):
            words = [w.rstrip('s') for w in re.findall(r'[a-z]{4,}', key)]
            if words and len(words) <= 2 and all(w in measured for w in words):
                continue
        if re.search(r'\d', key) and len(key) > 6:
            if key in seen: continue
            seen.add(key)
        r = line(i)
        if r is None: continue
        if measured and not re.search(r'\d', key) and len(key.split()) <= 2 and r[0] > 150 \
           and sum(bool(re.search(r'\d', x)) for x in ings) > .6 * len(ings):
            continue
        if not r[5]: miss.append(i)
        tot = [a + b for a, b in zip(tot, r[:5])]
    return tot, miss

def per_serving(ings, stated, hint_text, sauce=False, trust=False):
    """-> (dict, servings, assumed?)"""
    tot, _ = recipe(ings)
    n, assumed = stated, False
    if not n:
        m = (re.search(r'(?:into|onto)\s+(\d+)\b[^.]{0,30}?(meal|container|prep|bowl|serving|tortilla)', hint_text, re.I)
             or re.search(r'\b(\d+)\s+(?:mission\b[^.]{0,40}?)?(?:burrito )?(?:flour )?tortillas\b', hint_text, re.I))
        if m and 1 < int(m.group(1)) <= 30: n = int(m.group(1))
    if not n and sauce:
        n, assumed = 0, False            # whole batch
    elif not n or (not trust and n <= 4 and tot[0] / n > 900):
        n, assumed = max(2, round(tot[0] / 550)), True
    k = n or 1
    cal = tot[0] / k
    return (dict(cal=int(round(cal / 10.0) * 10), p=round(tot[1] / k), c=round(tot[2] / k), f=round(tot[3] / k), fb=round(tot[4] / k)), n, assumed)
