"""Régénère ../index.html à partir du wiki SULFUR (sulfur.wiki.gg).

Usage : python build_all.py
Les données téléchargées sont placées dans build/data/ (ignoré par git).
"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
os.makedirs(DATA, exist_ok=True)
def run(script, *args):
    print(">>", script)
    subprocess.run([sys.executable, os.path.join(HERE, script), *args], check=True)
run("fetch.py", DATA)          # pages des objets cuisinables
run("cats.py", DATA)           # catégories (laits, chairs, champignons, organes…)
run("build.py", DATA)          # extraction des recettes -> recipes.json
run("icons.py", DATA)          # icônes 64 px
run("fetch_effects.py", DATA)  # fiches des résultats (effets)
run("fx.py")                   # traduction des effets -> effects.json
run("gen.py")                  # génération de ../index.html
print("OK ->", os.path.normpath(os.path.join(HERE, "..", "index.html")))
