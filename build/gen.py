import json,sys,os,base64
S=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,S); from fr import FR,LABELS
D=os.path.join(S,"data")
d=json.load(open(os.path.join(D,"recipes.json"),encoding="utf-8"))
org=[o for o in json.load(open(os.path.join(D,"organs.json"),encoding="utf-8")) if not o.startswith("Category:")]
cats=json.load(open(os.path.join(D,"cats.json"),encoding="utf-8")); org+=cats["Flesh"]+cats["Skins"]
idir=os.path.join(D,"icons")
ICONS={f[:-4]:base64.b64encode(open(os.path.join(idir,f),"rb").read()).decode() for f in os.listdir(idir)}
J=lambda o: json.dumps(o,ensure_ascii=False).replace("</","<"+chr(92)+"/")
t=open(os.path.join(S,"template.html"),encoding="utf-8").read()
for k,v in {"__ICONS__":J(ICONS),"__DATA__":J(d),"__FR__":J(FR),"__LABELS__":J(LABELS),"__EFFECTS__":J(json.load(open(os.path.join(D,"effects.json"),encoding="utf-8"))),"__ORGANS__":J(sorted(set(org))),"__DATE__":__import__("datetime").date.today().strftime("%d/%m/%Y"),"__NREC__":str(len(d))}.items(): t=t.replace(k,v)
open(os.path.join(S,"..","index.html"),"w",encoding="utf-8",newline="\n").write(t)
