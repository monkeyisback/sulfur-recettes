import json, urllib.request, urllib.parse, sys, os
sys.stdout.reconfigure(encoding='utf-8')
D=sys.argv[1]; OUT=os.path.join(D,"icons"); os.makedirs(OUT,exist_ok=True)
UA={"User-Agent":"RecipeTool/1.0"}
def get(params):
    params["format"]="json"
    return json.load(urllib.request.urlopen(urllib.request.Request("https://sulfur.wiki.gg/api.php?"+urllib.parse.urlencode(params),headers=UA)))
R=json.load(open(os.path.join(D,"recipes.json"),encoding="utf-8"))
names=sorted({r['result'] for r in R}|{o for r in R for s in r['ings'] for o in s['opts']})
urls={}
for i in range(0,len(names),50):
    chunk=names[i:i+50]
    r=get({"action":"query","prop":"imageinfo","iiprop":"url","iiurlwidth":"64","titles":"|".join("File:"+n+".png" for n in chunk),"redirects":"1"})
    q=r["query"]; back={}
    for x in q.get("normalized",[]): back[x["to"]]=x["from"]
    for x in q.get("redirects",[]): back[x["to"]]=back.get(x["from"],x["from"])
    for p in q["pages"].values():
        if "imageinfo" in p:
            src=back.get(p["title"],p["title"])
            ii=p["imageinfo"][0]; urls[src[5:-4]]=ii.get("thumburl") or ii["url"]
missing=[n for n in names if n not in urls]
print(len(urls),"trouvées; manquantes:",missing)
ok=0
for n,u in urls.items():
    try:
        data=urllib.request.urlopen(urllib.request.Request(u,headers=UA)).read()
        if not data.startswith(b"\x89PNG") and not data[:4] in (b"RIFF",) and b"<html" in data[:200].lower(): print("bloqué",n); continue
        open(os.path.join(OUT,n.replace("/","_")+".img"),"wb").write(data); ok+=1
    except Exception as e: print("err",n,e)
print("téléchargées",ok)
json.dump(urls,open(os.path.join(D,"iconurls.json"),"w",encoding="utf-8"),ensure_ascii=False)
