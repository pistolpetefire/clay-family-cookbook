# Kev's Collection of Recipes

A living recipe book for the Clay family. New recipes are added from time to time, and each update is published as a new revision.

**Latest PDF (direct link, always the newest revision):** https://pistolpetefire.github.io/clay-family-cookbook/Clay-Family-Cookbook.pdf

The file name stays Clay-Family-Cookbook.pdf for every revision; the revision number is printed on the cover page. Also available in the repo: [Clay-Family-Cookbook.pdf](Clay-Family-Cookbook.pdf) · [Revision 3 release](https://github.com/pistolpetefire/clay-family-cookbook/releases/tag/rev3)

**Search page:** https://pistolpetefire.github.io/clay-family-cookbook/

**Nutrition data for apps:** https://pistolpetefire.github.io/clay-family-cookbook/nutrition.json (calories, protein, carbs, fat and fiber per serving for every recipe). make_site.py rewrites it on every rebuild, and a GitHub Action refreshes it whenever index.html changes, so it always matches the search page.

## Chapters (595 recipes, 19 chapters)

1. Appetizers - 6 recipes
2. Burritos & Wraps - 28 recipes
3. Crockpot & Slow Cooker - 36 recipes
4. Air Fryer - 17 recipes
5. High-Protein Meals - 38 recipes
6. Chicken - 73 recipes
7. Beef & Turkey - 35 recipes
8. Pork - 7 recipes
9. Seafood - 14 recipes
10. Tacos, Bowls & Tex-Mex - 21 recipes
11. Pasta & Noodles - 45 recipes
12. Pizza, Sandwiches & Handhelds - 17 recipes
13. Salads - 13 recipes
14. Soups, Stews & Chili - 12 recipes
15. Sides & Veggies - 7 recipes
16. Sauces, Dressings & Marinades - 13 recipes
17. Breakfast, Baking & Sweets - 9 recipes
18. Poor College Kid Recipes (Aldi's) - 52 recipes
19. Shredz Macro Masterpiece - 152 recipes

**Kitchen Reference** (back of the book and on the search page): safe internal temperatures for meats, poultry, fish and eggs, and an oven temperature and time chart, from USDA / FoodSafety.gov. Data lives in kitchen_reference.json.

## Revision log

- **Revision 1:** First edition, 404 recipes.
- **Revision 2 (Dec 11, 2026):** Added the 50-recipe *Poor College Kid Recipes (Aldi's)* chapter and switched tortillas to Mission Carb Balance (or Aldi L'oven Fresh Carb Wise in the Aldi chapter). 454 recipes, 16 chapters.
- **Revision 3 (Dec 11, 2026):** Added the 151-recipe *Shredz Macro Masterpiece* chapter by Hunter Micheletto (@hunt4shredz), including 10 sauces. 605 recipes, 17 chapters.

- **Revision 4 (Dec 12, 2026):** Renamed to *Kev's Collection of Recipes* with a new chef-dog cover; Home and Search buttons on every page; added a search page; added estimated macros to every recipe; removed recipes with missing or broken instructions and exact duplicates; fixed typos. 546 recipes.
- **Revision 5 (Dec 15, 2026):** Appetizers and Air Fryer chapters; Kitchen Reference pages (safe temperatures, oven times, measurements, grams to ounces); US amounts next to grams; new site design with "What can I make" and New adds; new recipes. From here on the cover's revision and date update automatically.

## Building a new revision

1. Update the recipe data (all_recipes.json, aldi_college_recipes.json). A new standalone chapter goes in its own JSON file in extra_chapters/ (e.g. 17.json), named by chapter number so it loads last.
2. Rebuild: python3 build_book.py --reuse (keeps existing page sizing; omit --reuse for a full re-fit). Add --refit to re-fit pages changed by edits.
3. Run python3 make_site.py to regenerate the search page, then check with python3 verify.py. Book fonts (Playfair Display, Lato, Lora, Great Vibes) must be installed.
4. Commit, including revision.json. The cover's revision number and date are automatic: the first build on a new day (US Central time) bumps the revision in revision.json and stamps that date; more builds the same day keep it. The recipe count on the cover is always the live total.
