import json, urllib.request, urllib.parse, sys, os
sys.stdout.reconfigure(encoding='utf-8')
D=sys.argv[1]
UA={"User-Agent":"RecipeTool/1.0"}
def get(params):
    params["format"]="json"
    return json.load(urllib.request.urlopen(urllib.request.Request("https://sulfur.wiki.gg/api.php?"+urllib.parse.urlencode(params),headers=UA)))
out={}
for c in ["Water","Milk","Skins","Flesh","Mushrooms","Nuts","Beverages","Seasonings","Seasoning","Spices","Ingredients"]:
    r=get({"action":"query","list":"categorymembers","cmtitle":"Category:"+c,"cmlimit":"500"})
    out[c]=[m["title"] for m in r["query"]["categorymembers"]]
    print(c, len(out[c]), out[c] if c!="Ingredients" else "")
emb=get({"action":"query","list":"embeddedin","eititle":"Template:Recipe row","eilimit":"500"})
out["__emb__"]=[m["title"] for m in emb["query"]["embeddedin"]]
# mushroom pages for grid size
r=get({"action":"query","prop":"revisions","rvprop":"content","rvslots":"main","titles":"|".join(out["Mushrooms"][:50])})
out["__mush__"]={p["title"]:p["revisions"][0]["slots"]["main"]["*"][:400] for p in r["query"]["pages"].values() if "revisions" in p}
org=get({"action":"query","list":"categorymembers","cmtitle":"Category:Organs","cmlimit":"500"})
json.dump([m["title"] for m in org["query"]["categorymembers"]],open(os.path.join(D,"organs.json"),"w",encoding="utf-8"),ensure_ascii=False)
json.dump(out,open(os.path.join(D,"cats.json"),"w",encoding="utf-8"),ensure_ascii=False)
cook=set(json.load(open(os.path.join(D,"pages.json"),encoding="utf-8")))
print("embedded not in cookables:",[t for t in out["__emb__"] if t not in cook])
import re
for t,w in out["__mush__"].items(): print(t, re.search(r"GridSize\s*=\s*([^\n]*)",w).group(1) if "GridSize" in w else "?")
