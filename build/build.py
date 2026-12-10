import json, urllib.request, urllib.parse, sys, os, re, html
sys.stdout.reconfigure(encoding='utf-8')
D=sys.argv[1]
UA={"User-Agent":"RecipeTool/1.0"}
def get(params):
    params["format"]="json"
    return json.load(urllib.request.urlopen(urllib.request.Request("https://sulfur.wiki.gg/api.php?"+urllib.parse.urlencode(params),headers=UA)))
pages=json.load(open(os.path.join(D,"pages.json"),encoding="utf-8")); pages.pop("__TEMPLATE__",None)
cats=json.load(open(os.path.join(D,"cats.json"),encoding="utf-8"))
extra=[t for t in cats["__emb__"] if t not in pages and not t.startswith("Template:")]
xp={}
for i in range(0,len(extra),50):
    r=get({"action":"query","prop":"revisions","rvprop":"content","rvslots":"main","titles":"|".join(extra[i:i+50])})
    for p in r["query"]["pages"].values(): xp[p["title"]]=p["revisions"][0]["slots"]["main"]["*"]
CAT={k:cats[k] for k in ["Water","Milk","Skins","Flesh","Mushrooms","Nuts","Beverages"]}
CAT["Seasoning"]=["Salt","Black Pepper","Herbs","Spice Mix"]
def clean(s): return html.unescape(re.sub(r"'''?|<br\s*/?>"," ",s)).replace("  "," ").strip()
def slot(name,label,fn,qty):
    label=clean(label or "")
    if name=="(blank)": return None
    opts=None
    m=re.match(r":?Category:(.+)",name or "")
    if m: opts=list(CAT[m.group(1).strip()])
    elif label.startswith("Any Beverage"): opts=list(CAT["Beverages"])
    elif label.startswith("Any Seasoning"): opts=list(CAT["Seasoning"])
    elif name: opts=[name]
    else: raise Exception((name,label,fn))
    if label:
        L=label.lower()
        both=re.match(r"(.+?)\s*(?: or |/)\s*(.+)$",label)
        if both and both.group(1) in opts and both.group(2) in opts: opts=[both.group(1),both.group(2)]
        if "1×1" in label or "1x1" in L: opts=[o for o in opts if o!="False Sulfcap"]
        ex=re.search(r"except(?: for)? (.+?)\)?$",L)
        if ex:
            e=ex.group(1).strip()
            opts=[o for o in opts if not (o.lower()==e or o.lower().startswith(e+" ") or o.lower()==e)]
    return {"opts":opts,"qty":(qty or "1").strip(),"label":label if (label and len(opts)>1 or (label and label!=name)) else ""}
recipes=[]
def parse(t,w,src):
    for m in re.finditer(r"\{\{\s*Recipe row(.*?)\}\}",w,re.S):
        d=dict((k.strip(),v.strip()) for k,v in re.findall(r"\|\s*(\w+)\s*=([^|]*)",m.group(1)))
        ings=[]
        for k in range(1,9):
            n=d.get(f"i{k}"); L=d.get(f"i{k}Label")
            if n is None and not L: continue
            if n=="" and not L: continue
            s=slot(n,L,d.get(f"i{k}Filename"),d.get(f"i{k}Qty"))
            if s: ings.append(s)
        if ings: recipes.append({"result":d.get("result") or t,"qty":d.get("resultQty") or "1","ings":ings,"src":src})
for t,w in pages.items(): parse(t,w,"cook")
for t,w in xp.items(): parse(t,w,"other")
# manual tables (Metal Scrap, Sawdust)
for t in ["Metal Scrap","Sawdust"]:
    w=pages[t]; sec=w[w.find("== Recipes"):]; sec=sec[:sec.find("|}")]
    for row in sec.split("|-")[1:]:
        names=re.findall(r"(?<!File:)\[\[([^\]|:]+)\]\](?:\s*x(\d+))?",re.sub(r"\[\[File:[^\]]*\]\]","",row))
        if len(names)>=2:
            ings=[{"opts":[n],"qty":q or "1","label":""} for n,q in names[:-1]]
            recipes.append({"result":names[-1][0],"qty":names[-1][1] or "1","ings":ings,"src":"cook"})
for r in recipes:
    for s in r["ings"]: s["opts"]=["Sugar" if o=="sugar" else o for o in s["opts"]]
# dedupe
seen=set(); R=[]
for r in recipes:
    k=json.dumps(r,sort_keys=True)
    if k not in seen: seen.add(k); R.append(r)
print(len(R),"recettes,",len({r['result'] for r in R}),"résultats,", sum(r['src']=='other' for r in R),"hors cuisine")
json.dump(R,open(os.path.join(D,"recipes.json"),"w",encoding="utf-8"),ensure_ascii=False)
labs={(r['result'],s['label'],tuple(s['opts'])) for r in R for s in r['ings'] if s['label']}
for l in sorted(labs): print(l)
