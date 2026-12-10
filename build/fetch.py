import json, urllib.request, urllib.parse, sys, re, os
D = sys.argv[1]
UA = {"User-Agent": "RecipeTool/1.0"}
def get(params):
    params["format"]="json"
    url="https://sulfur.wiki.gg/api.php?"+urllib.parse.urlencode(params)
    return json.load(urllib.request.urlopen(urllib.request.Request(url,headers=UA)))
titles=[m["title"] for m in get({"action":"query","list":"categorymembers","cmtitle":"Category:Cookables","cmlimit":"500"})["query"]["categorymembers"]]
pages={}
for i in range(0,len(titles),50):
    r=get({"action":"query","prop":"revisions","rvprop":"content","rvslots":"main","titles":"|".join(titles[i:i+50])})
    for p in r["query"]["pages"].values():
        pages[p["title"]]=p["revisions"][0]["slots"]["main"]["*"]
tpl=get({"action":"query","prop":"revisions","rvprop":"content","rvslots":"main","titles":"Template:Recipe row"})
for p in tpl["query"]["pages"].values(): pages["__TEMPLATE__"]=p["revisions"][0]["slots"]["main"]["*"]
json.dump(pages,open(os.path.join(D,"pages.json"),"w",encoding="utf-8"),ensure_ascii=False)
print(len(pages))
