"""Turn a Kitchen Board recipe card (the JSON stored at recipes/<id>) into data/<id>.json for this repo.

Usage: python3 tools/from_card.py card.json [card2.json ...]
Each file is either the card itself or a db_get/db_query line ({"id": ..., "data": {...}}).
Uses the card's default version (defaultVer "enh" or "full" when set, else the card's own fields),
so the import page matches what the Cook tab shows first. Then run tools/build.py and add the
recipe to index.html between the <!-- RECIPES --> markers (this script does that too).
"""
import json, os, re, sys, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AMT = re.compile(r'^\s*(~?\s*\d[\d,]*(?:\.\d+)?\s?(?:kg|g|ml))\s*(?:\(([^)]*)\))?\s*(.*)$', re.I)


def ing_line(t):
    t = str(t).strip()
    m = AMT.match(t)
    if not m:
        return [t, ""]
    amt = m.group(1).replace(',', '').replace('~ ', '~')
    rest = m.group(3).strip()
    return [f"{amt} {rest}".strip(), (m.group(2) or "").strip()]


def iso(mins):
    mins = max(5, int(round(mins / 5.0) * 5))
    h, m = divmod(mins, 60)
    return "PT" + (f"{h}H" if h else "") + (f"{m}M" if m else "")


def convert(rid, c):
    ver = c.get('defaultVer')
    v = c.get(ver) if ver in ('enh', 'full') and isinstance(c.get(ver), dict) else {}
    pick = lambda k: v.get(k, c.get(k))
    ps = pick('perServing') or {}
    servings = int(pick('servings') or 4)
    groups = pick('ingredients') or []
    ing = []
    for g in groups:
        if g.get('only'):
            continue  # method-only groups (e.g. charcoal) are not food
        for it in g.get('items', []):
            line = ing_line(it)
            if re.search(r'not in macros', g.get('g', ''), re.I):
                line[1] = (line[1] + '; ' if line[1] else '') + 'optional, not in macros'
            ing.append(line)
    steps = []
    for s in (v.get('steps') or c.get('steps') or []):
        if s.get('only'):
            continue
        t, d = str(s.get('t', '')).strip(), str(s.get('d', '')).strip()
        steps.append((t.rstrip('.') + '. ' + d).strip() if d else t)
    cook = sum(sum(int(x.get('s', 0)) for x in (s.get('timers') or [])) for s in (c.get('steps') or [])) / 60.0
    prep = 15
    tags = [str(x) for x in (c.get('tags') or [])]
    note = re.sub(r'\s+', ' ', str(pick('note') or '')).strip()
    desc = (re.split(r'(?<=[.!?])\s', note)[0] if note else c.get('name', ''))[:300]
    a = pick('anchor')
    out = {
        "name": c.get('name', rid),
        "desc": desc,
        "yield": servings,
        "prep": iso(prep), "cook": iso(cook or 20), "total": iso(prep + (cook or 20)),
        "cat": c.get('cat') or 'Dinner',
        "cuisine": tags[0] if tags else "",
        "keywords": ", ".join(tags),
        "serving": f"1 of {servings} servings",
        "kcal": ps.get('kcal', 0), "p": ps.get('p', 0), "fat": ps.get('fat', 0), "fiber": ps.get('fiber', 0),
        "timeText": str(c.get('time', '')),
        "macroNote": "Basil's estimate per serving for the version the board shows first.",
        "ing": ing,
        "steps": steps,
    }
    if a and a.get('g'):
        out["anchor"] = {"g": int(a['g']), "name": a.get('name', 'main protein')}
    return out


def add_to_index(rid, d):
    p = os.path.join(ROOT, 'index.html')
    s = open(p, encoding='utf8').read()
    if f'href="{rid}/"' in s:
        return
    e = html.escape
    meta = " · ".join(x for x in [d.get('cuisine'), d.get('cat'), f"{d['yield']} servings", f"~{d['kcal']} kcal", f"{d['p']} g protein"] if x)
    link = f'<a class="r" href="{rid}/"><b>{e(d["name"])}</b><span>{e(meta)}</span></a>\n'
    s = s.replace('<!-- RECIPES -->\n', '<!-- RECIPES -->\n' + link, 1)
    open(p, 'w', encoding='utf8').write(s)


if __name__ == '__main__':
    for f in sys.argv[1:]:
        raw = json.load(open(f, encoding='utf8'))
        rid = raw.get('id') or os.path.basename(f).rsplit('.', 1)[0]
        card = raw.get('data', raw)
        d = convert(rid, card)
        json.dump(d, open(os.path.join(ROOT, 'data', rid + '.json'), 'w', encoding='utf8'), ensure_ascii=False)
        add_to_index(rid, d)
        print(rid, '·', len(d['ing']), 'ingredients ·', len(d['steps']), 'steps ·', 'anchored' if 'anchor' in d else 'no anchor')
