# SULFUR – Que puis-je cuisiner ?

Petit outil web pour le jeu **SULFUR** : indiquez les ingrédients que vous avez dans votre inventaire, et il vous montre toutes les recettes que vous pouvez cuisiner.

### 👉 [Ouvrir l'outil](https://monkeyisback.github.io/sulfur-recettes/)

Tout tient dans un seul fichier HTML (`index.html`), sans dépendance ni serveur. Vous pouvez aussi le télécharger et l'ouvrir hors ligne.

## Fonctionnalités

- **Inventaire en icônes** : cliquez sur un ingrédient pour en ajouter un, et sur le **−** (ou clic droit) pour en retirer un.
- **Filtres** : Tous / Organes / Ingrédients de base / Ingrédients intermédiaires, plus une recherche en français ou en anglais (avec ou sans accents).
- **Trois vues** :
  - **Réalisables** : ce que vous pouvez cuisiner tout de suite ;
  - **Il manque 1 ingrédient** : l'ingrédient manquant est mis en évidence ;
  - **Toutes les recettes**.
- **Quantités** : elles sont prises en compte, mais vous pouvez désactiver cette vérification.
- **Ingrédients génériques** : « n'importe quelle chair », « n'importe quel lait sauf le babeurre », « un AUTRE champignon 1×1 »… sont gérés.
- **Infobulles** : les effets de chaque plat (soin, charisme, résistances, sprint…) s'affichent au survol, avec le prix de vente.
- **Noms en français**, avec un bouton pour repasser en anglais.
- **Sauvegarde** : votre inventaire est gardé dans le navigateur (localStorage).
- **Parchemins** : les parchemins et autres fabrications absentes de la page « Recipes » du wiki peuvent être affichés en option.

## Données

Les recettes, les effets et les icônes viennent du **[wiki SULFUR](https://sulfur.wiki.gg/wiki/Recipes)** (sulfur.wiki.gg) : 922 variantes de recettes pour environ 200 objets.

Le wiki n'a pas de noms français. Les traductions sont donc faites à la main, et une partie a été corrigée pour correspondre aux noms du jeu. Les corrections sont les bienvenues : il suffit de modifier [`build/fr.py`](build/fr.py).

## Régénérer l'outil

Pour mettre à jour les données depuis le wiki (Python 3, sans dépendance externe) :

```bash
cd build
python build_all.py
```

Le script télécharge les pages du wiki dans `build/data/`, extrait les recettes, les icônes et les effets, puis regénère `index.html` à partir de `build/template.html`.

| Fichier | Rôle |
|---|---|
| `fetch.py` | pages des objets cuisinables |
| `cats.py` | catégories (laits, chairs, champignons, organes…) |
| `build.py` | extraction et normalisation des recettes |
| `icons.py` | icônes des objets |
| `fetch_effects.py` / `fx.py` | effets des objets et traduction |
| `fr.py` | traductions des noms |
| `gen.py` | assemblage de `index.html` |

## Licence et crédits

- Le contenu (recettes, effets, icônes) vient du [wiki SULFUR](https://sulfur.wiki.gg), sous licence [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Les données de ce dépôt sont redistribuées sous la même licence.
- SULFUR et ses visuels appartiennent à leurs ayants droit (Perfect Random / Difficult Games). Ce projet est un outil de fan, non officiel.
