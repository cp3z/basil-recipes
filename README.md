# basil-recipes
Public Page for Basil's Recipes

Each recipe lives in its own folder (`<recipe-id>/index.html`) with a schema.org `Recipe` JSON-LD block and grams-first ingredients, so nutrition apps can import it by URL. The full cooking cards (timers, mise en place, pro tips) live on the private Kitchen Board.

## Adding a recipe
1. Write `data/<recipe-id>.json` (same fields as the existing files: name, desc, yield, times, macros, `ing` as [grams line, kitchen measure], `steps`).
   Optional: `"anchor": {"g": 1360, "name": "chicken breast"}` (the main protein's weight). Anchored recipes also get scaled copies at `<recipe-id>/w/<grams>/` in 10 g steps (0.5× to 2×), so the Kitchen Board's import link can match the weight Chase actually bought.
2. Run `python3 tools/build.py` (rebuilds every page and the scaled copies from `data/`).
3. Add a link to `index.html` between the `<!-- RECIPES -->` markers, commit and push to `main`.
