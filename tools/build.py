"""Rebuild every recipe page from data/*.json.
Recipes with an "anchor" also get scaled copies at <id>/w/<grams>/ (10 g steps, 0.5x to 2x),
so the Kitchen Board can link straight to the version that matches the meat Chase bought."""
import json, glob, os, shutil, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from make import page, scaled
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for f in sorted(glob.glob(os.path.join(root,'data','*.json'))):
    rid=os.path.basename(f)[:-5]; r=json.load(open(f,encoding='utf8'))
    os.makedirs(os.path.join(root,rid),exist_ok=True)
    open(os.path.join(root,rid,'index.html'),'w',encoding='utf8').write(page(r))
    a=r.get('anchor'); wd=os.path.join(root,rid,'w')
    if os.path.isdir(wd): shutil.rmtree(wd)
    n=0
    if a:
        lo=int(round(a['g']*0.5/10)*10); hi=int(round(a['g']*2/10)*10)
        for w in range(lo,hi+1,10):
            s=scaled(r,w); s['home']='../../../'
            d=os.path.join(wd,str(w)); os.makedirs(d,exist_ok=True)
            open(os.path.join(d,'index.html'),'w',encoding='utf8').write(page(s)); n+=1
    print(rid,'+',n,'scaled pages' if a else '')
