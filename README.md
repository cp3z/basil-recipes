# basil-recipes
Public Page for Basil's Recipes

Each recipe lives in its own folder (`<recipe-id>/index.html`) with a schema.org `Recipe` JSON-LD block and grams-first ingredients, so nutrition apps can import it by URL. The full cooking cards (timers, mise en place, pro tips) live on the private Kitchen Board.

## Adding a recipe
1. Write `data/<recipe-id>.json` (same fields as the existing files: name, desc, yield, times, macros, `ing` as [grams line, kitchen measure], `steps`).
2. Run `python3 tools/make.py data/<recipe-id>.json <recipe-id>/index.html`.
3. Add a link to `index.html` between the `<!-- RECIPES -->` markers, commit and push to `main`.
