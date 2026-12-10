import json, urllib.request, urllib.parse, sys, os, re
sys.stdout.reconfigure(encoding='utf-8')
D=sys.argv[1]; UA={"User-Agent":"RecipeTool/1.0"}
def get(p):
    p["format"]="json"; return json.load(urllib.request.urlopen(urllib.request.Request("https://sulfur.wiki.gg/api.php?"+urllib.parse.urlencode(p),headers=UA)))
R=json.load(open(os.path.join(D,"recipes.json"),encoding="utf-8"))
names=sorted({r["result"] for r in R})
pages={}
for i in range(0,len(names),50):
    r=get({"action":"query","prop":"revisions","rvprop":"content","rvslots":"main","titles":"|".join(names[i:i+50])})
    for p in r["query"]["pages"].values():
        if "revisions" in p: pages[p["title"]]=p["revisions"][0]["slots"]["main"]["*"]
json.dump(pages,open(os.path.join(D,"results_pages.json"),"w",encoding="utf-8"),ensure_ascii=False)
SKIP={"kind","GridSize","SubType","SellVal","BuyVal","SoldBy","image","title","Type","Theme"}
vals={}
for t,w in pages.items():
    m=re.search(r"\{\{\s*Item[ _]Infobox(.*?)\n\}\}",w,re.S)
    if not m: print("PAS D'INFOBOX",t); continue
    for k,v in re.findall(r"^\s*\|\s*(\w+)\s*=\s*(.*)$",m.group(1),re.M):
        if k not in SKIP and v.strip(): vals.setdefault(k,set()).add(v.strip())
for k,v in sorted(vals.items()): print(k, "::", sorted(v))
