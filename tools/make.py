import json, html, sys, os, copy
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scale import scale_text
CSS=""":root{color-scheme:light dark;--bg:light-dark(#fbfcf8,#0e1711);--card:light-dark(#fff,#16231a);--ink:light-dark(#16241a,#e8f0e6);--mute:light-dark(#5d6d60,#9fb3a2);--line:light-dark(#e2e8df,#25382a);--basil:light-dark(#2e6b3b,#6cc37f)}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,sans-serif}
main{max-width:680px;margin:0 auto;padding:24px 16px 48px}
h1,h2{font-family:Georgia,serif;line-height:1.1;margin:0 0 8px}
h1{font-size:clamp(28px,6vw,38px)}
h2{font-size:22px;margin-top:22px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px;margin-top:14px}
.meta{color:var(--mute);font-size:15px}
.macros{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.macros span{background:var(--basil);color:#fff;border-radius:99px;padding:4px 12px;font-weight:600;font-size:14px}
ul,ol{padding-left:22px}li{margin:4px 0}"""
def scaled(r,w):
    """Copy of recipe r rescaled so its anchor protein weighs w grams."""
    a=r["anchor"]; f=w/a["g"]; r=copy.deepcopy(r)
    r["ing"]=[[scale_text(i[0],f)]+[scale_text(x,f) for x in i[1:]] for i in r["ing"]]
    r["steps"]=[scale_text(s,f) for s in r["steps"]]
    r["yield"]=max(1,round(r["yield"]*f))
    r["name"]=f'{r["name"]} · {w} g {a["name"]}'
    r["scaleNote"]=f'Scaled for {w} g of {a["name"]} (the card is built for {a["g"]} g). Same flavor ratios; servings are the same size.'
    return r
def page(r):
    ld={"@context":"https://schema.org","@type":"Recipe","name":r["name"],"description":r["desc"],
        "author":{"@type":"Person","name":"Basil (Chase's Kitchen Board)"},"recipeYield":f'{r["yield"]} servings',
        "prepTime":r["prep"],"cookTime":r["cook"],"totalTime":r["total"],"recipeCategory":r["cat"],"recipeCuisine":r["cuisine"],
        "keywords":r["keywords"],
        "nutrition":{"@type":"NutritionInformation","servingSize":r["serving"],"calories":f'{r["kcal"]} kcal',
                     "proteinContent":f'{r["p"]} g',"fatContent":f'{r["fat"]} g',"fiberContent":f'{r["fiber"]} g'},
        "recipeIngredient":[i[0] for i in r["ing"]],
        "recipeInstructions":[{"@type":"HowToStep","text":s} for s in r["steps"]]}
    e=html.escape
    lis="\n".join(f"<li>{e(i[0])}{(' <span class=\"meta\">('+e(i[1])+')</span>') if len(i)>1 and i[1] else ''}</li>" for i in r["ing"])
    ols="\n".join(f"<li>{e(s)}</li>" for s in r["steps"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(r['name'])}</title>
<meta name="description" content="{e(r['desc'])}">
<script type="application/ld+json">
{json.dumps(ld,indent=2,ensure_ascii=False)}
</script>
<style>
{CSS}
</style>
</head>
<body>
<main>
<h1>{e(r['name'])}</h1>
<p class="meta">{e(r['cuisine'])} · {e(r['cat'])} · {r['yield']} servings · {e(r['timeText'])}</p>
<div class="macros"><span>{r['kcal']} kcal</span><span>{r['p']} g protein</span><span>{r['fat']} g fat</span><span>{r['fiber']} g fiber</span></div>
<p class="meta">Per serving, estimated. {e(r.get('macroNote',''))}</p>{('\n<p class="meta"><b>'+e(r['scaleNote'])+'</b></p>') if r.get('scaleNote') else ''}
<div class="card">
<h2>Ingredients (grams)</h2>
<ul>
{lis}
</ul>
</div>
<div class="card">
<h2>Method (short)</h2>
<ol>
{ols}
</ol>
<p class="meta">Full step-by-step card with timers, mise en place and pro tips lives on the Kitchen Board. <a href="{e(r.get('home','../'))}">All recipes</a></p>
</div>
</main>
</body>
</html>
"""
if __name__=="__main__":
    r=json.load(open(sys.argv[1])); out=sys.argv[2]
    os.makedirs(os.path.dirname(out),exist_ok=True); open(out,"w").write(page(r)); print("wrote",out)
