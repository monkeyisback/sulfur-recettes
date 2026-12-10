import json, re, sys, os, html
sys.stdout.reconfigure(encoding='utf-8')
S=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(S,"data")
p=json.load(open(os.path.join(D,"results_pages.json"),encoding="utf-8"))
HEAD=re.compile(r'^(Consumable|.*enchantment|Drag this.*|Type: Throwable)$',re.I)
N=r'([+\-]?[\d.]+)'
def s(x): return x.replace('.',',')
RULES=[
 (rf'^Gives {N} hea?l?th over {N} seconds?\.?$', lambda m:f"Rend {s(m[1]).lstrip('+')} PV en {s(m[2])} s"),
 (rf'^Gives {N} Charisma for {N} seconds\.?$', lambda m:f"Charisme {s(m[1])} pendant {s(m[2])} s"),
 (rf'^Gives {N} (Electric|Fire|Frost|Poison) [Rr]esistance for {N} seconds\.?$', lambda m:f"Résistance {dict(Electric='électrique',Fire='au feu',Frost='au froid',Poison='au poison')[m[2]]} {s(m[1])} pendant {s(m[3])} s"),
 (rf'^Gives {N} Extra Jumps for {N} seconds\.?$', lambda m:f"Sauts supplémentaires {s(m[1])} pendant {s(m[2])} s"),
 (rf'^Gives {N} Luck for {N} seconds\.?$', lambda m:f"Chance {s(m[1])} pendant {s(m[2])} s"),
 (rf'^Gives {N} coyote time for {N} seconds\.?$', lambda m:f"Temps coyote {s(m[1])} pendant {s(m[2])} s (sauter juste après le bord)"),
 (rf'^Gives {N}% Accuracy when moving for {N} seconds\.?$', lambda m:f"Précision en mouvement {s(m[1])} % pendant {s(m[2])} s"),
 (rf'^Gives {N}% Sprint bonus for {N} seconds\.?$', lambda m:f"Bonus de sprint {s(m[1])} % pendant {s(m[2])} s"),
 (rf'^Gives {N}% Jump power for {N} seconds\.?$', lambda m:f"Puissance de saut {s(m[1])} % pendant {s(m[2])} s"),
 (rf'^Gives {N}% Movement speed for {N} seconds\.?$', lambda m:f"Vitesse de déplacement {s(m[1])} % pendant {s(m[2])} s"),
 (rf'^Gives {N}% Slow motion for {N} seconds\.?$', lambda m:f"Ralenti {s(m[1])} % pendant {s(m[2])} s"),
 (rf'^Makes you poisoned for {N} seconds\.?$', lambda m:f"Vous empoisonne pendant {s(m[1])} s"),
 (rf'^Restores {N} durability\.?$', lambda m:f"Restaure {s(m[1])} points de durabilité"),
 (rf'^Lung Capacity: {N}s$', lambda m:f"Capacité pulmonaire {s(m[1])} s"),
 (r'^Removes [Bb]urning\.?$', lambda m:"Soigne la brûlure"),
 (r'^Removes Poisoned$', lambda m:"Soigne l'empoisonnement"),
 (r'^Removes Frozen$', lambda m:"Soigne le gel"),
 (r'^Railgun$', lambda m:"Transforme l'arme en railgun"),
 # statistiques d'arme (parchemins)
 (rf'^Damage:? {N}%$', lambda m:f"Dégâts {s(m[1])} %"),
 (rf'^Damage self {N}%$', lambda m:f"Dégâts sur soi-même {s(m[1])} %"),
 (rf'^Self-damage: {N}$', lambda m:f"Dégâts sur soi-même {s(m[1])}"),
 (rf'^Dark Damage {N}$', lambda m:f"Dégâts des ténèbres {s(m[1])}"),
 (rf'^Chance to increase dark damage up to {N}%\.?$', lambda m:f"Chance d'augmenter les dégâts des ténèbres jusqu'à {s(m[1])} %"),
 (rf'^Headshot damage {N}%$', lambda m:f"Dégâts à la tête {s(m[1])} %"),
 (rf'^Penetration damage multiplier {N}%$', lambda m:f"Multiplicateur de dégâts de pénétration {s(m[1])} %"),
 (rf'^Extra [Dd]amage [Gg]host: {N}%$', lambda m:f"Dégâts supplémentaires contre les fantômes {s(m[1])} %"),
 (rf'^Weapon-based area damage: {N}%$', lambda m:f"Dégâts de zone de l'arme {s(m[1])} %"),
 (rf'^RPM: {N}%$', lambda m:f"Cadence de tir {s(m[1])} %"),
 (rf'^Spread:? {N}%$', lambda m:f"Dispersion {s(m[1])} %"),
 (rf'^Recoil: {N}%$', lambda m:f"Recul {s(m[1])} %"),
 (rf'^Knockback: {N}$', lambda m:f"Recul infligé {s(m[1])}"),
 (rf'^(?:Muzzle Velocity|Bullet [Vv]elocity|Bullet [Ss]peed):? {N}%$', lambda m:f"Vitesse des balles {s(m[1])} %"),
 (rf'^Bullet [Ss]ize: {N}(%?)$', lambda m:f"Taille des balles {s(m[1])}{' %' if m[2] else ''}"),
 (rf'^Bullet [Ww]eight: (?:×|&times;){N}$', lambda m:f"Poids des balles ×{s(m[1])}"),
 (rf'^(?:Bullet [Bb]ounces?:?|Bullets bounce) {N}$', lambda m:f"Rebonds des balles {s(m[1])}"),
 (rf'^Bullets penetrate {N}$', lambda m:f"Pénétration des balles {s(m[1])}"),
 (rf'^Ammo consume chance: {N}%$', lambda m:f"Chance de consommer des munitions {s(m[1])} %"),
 (rf'^Durability [Ll]oss:? {N}(%?)$', lambda m:f"Perte de durabilité {s(m[1])}{' %' if m[2] else ''}"),
 (rf'^Chance to solid freeze {N}%$', lambda m:f"Chance de geler complètement {s(m[1])} %"),
 (rf'^Gives {N}% Melee damage for {N} seconds\.?$', lambda m:f"Dégâts au corps à corps {s(m[1])} % pendant {s(m[2])} s"),
 (r'^More drag$', lambda m:"Balles plus freinées"),
]
FIXED={
"Adds a chance to fear target on hit.":"Chance d'effrayer la cible à l'impact",
"Adds chance to shock the area on hit, stunning nearby units.":"Chance d'électrocuter la zone à l'impact, étourdissant les unités proches",
"Always drop organs on hit":"Les ennemis touchés lâchent toujours des organes",
"Applies oil to target":"Couvre la cible d'huile","Drenches the target in oil":"Couvre la cible d'huile",
"Blinds surrounding enemies as well as yourself":"Aveugle les ennemis alentour… et vous aussi",
"Chance to stun target":"Chance d'étourdir la cible",
"Converts into Flamethrower":"Transforme l'arme en lance-flammes","Converts into poison sprayer":"Transforme l'arme en pulvérisateur de poison",
"Converts gun into a steam sprayer that does Knockback.":"Transforme l'arme en pulvérisateur de vapeur qui repousse",
"Creates a cloud of deadly poison on hit.":"Crée un nuage de poison mortel à l'impact",
"Creates a deadly discharge of electricity on hit that can damage multiple targets.":"Crée une décharge électrique mortelle à l'impact, qui touche plusieurs cibles",
"Creates zones of fear where no enemy dares enter.":"Crée des zones de peur où aucun ennemi n'ose entrer",
"Dead enemies explode with poison after a small delay. The explosion power is increased with each subsequent hit after death.":"Les ennemis morts explosent en poison après un court délai ; chaque tir sur le cadavre renforce l'explosion",
"Dying enemies are raised to fight for you. The minion lasts longer with each extra hit before the corpse comes to a halt.":"Les ennemis tués se relèvent pour combattre pour vous ; chaque tir supplémentaire sur le corps prolonge leur durée",
"Electrocutes targets":"Électrocute les cibles","Electrocution arcs between enemies.":"L'électrocution se propage entre les ennemis",
"Freeze target":"Gèle la cible","Freezes Target":"Gèle la cible","Freezes target":"Gèle la cible",
"Gives a chance to the scare the enemy, making it sneeze poison along its path.":"Chance d'effrayer l'ennemi, qui éternue du poison sur son passage",
"Makes enemies blood poison.":"Empoisonne le sang des ennemis","Makes target wet":"Mouille la cible",
"Random elemental effect":"Effet élémentaire aléatoire","Spawn frost puddles":"Crée des flaques de givre",
"Spawns lava on hit that burns targets.":"Fait apparaître de la lave à l'impact, qui brûle les cibles",
"Swap places with target":"Échange votre place avec la cible",
"Drag onto an item to repair it.":"Glisser sur un objet pour le réparer",
"Bullets become ice rockets that freezes targets in an area.":"Les balles deviennent des roquettes de glace qui gèlent les cibles dans une zone",
"Bullets have a chance to summon Cryo Snakes to fight for you. The snakes deal 50% of the weapon damage as poison damage. The snakes cryo-explode when their timer runs out, or from taking damage.":"Chance d'invoquer des cryo-serpents qui combattent pour vous (50 % des dégâts de l'arme en poison) ; ils explosent en gel à la fin de leur durée ou s'ils sont touchés",
"Bullets will spiral around you in a vortex, fearing enemies it hits.":"Les balles tournoient autour de vous en vortex et effraient les ennemis touchés",
"Bullets explode on impact":"Les balles explosent à l'impact",
"Turns the weapon into a Ice Beam Gun, which will drain ammo while applying freeze and damage continously to the target.":"Transforme l'arme en fusil à rayon de glace : gel et dégâts continus sur la cible, en consommant des munitions",
"Bullets have a chance to metamorph the target into another unit... or item.":"Chance de métamorphoser la cible en une autre unité… ou en objet",
"Bullets become rockets that explode on impact":"Les balles deviennent des roquettes qui explosent à l'impact",
"Bullets summon an electric ice crystal. The crystal creates cold pulses in intervals, as well as create a constant electricity arc between itself and other crystals.":"Les balles invoquent un cristal de glace électrique qui émet des pulsations de froid et forme un arc électrique avec les autres cristaux",
"Bullets have a chance to summon bodies of water that allow swimming. Enemies inside will be considered underwater, become wet and cold... Brrrrr.":"Chance de faire apparaître des étendues d'eau où l'on peut nager ; les ennemis dedans sont sous l'eau, mouillés et gelés. Brrrr.",
"Homing bullets":"Balles à tête chercheuse","Increases damage on target for every bullet hit.":"Augmente les dégâts sur la cible à chaque balle qui touche",
"No damage to non-ghost units":"Aucun dégât aux unités non fantômes",
"Adds a chance to petrify a unit, turning it into stone. Petrified units cannot take damage, and deflect incoming bullets.":"Chance de pétrifier une unité ; pétrifiée, elle ne subit plus de dégâts et dévie les balles",
"Bullets become snowballs, with a chance to shoot snowman heads that will increase in size as it travels. Does knockback, damage and area freeze effect on hit based on it's size. Also increases the Bullet Weight.":"Les balles deviennent des boules de neige, avec une chance de tirer des têtes de bonhomme de neige qui grossissent en vol (recul, dégâts et gel de zone selon la taille). Augmente aussi le poids des balles",
"Bullets get a chance to charm the target, making them fight for you.":"Chance de charmer la cible, qui combat alors pour vous",
"Bullets have a chance to metamorph the target into another unit. or item.":"Chance de métamorphoser la cible en une autre unité ou un objet",
"Bullets have a chance to summon bodies of water that allow swimming. Enemies inside will be considered underwater, become wet and cold. Brrrrr.":"Chance de faire apparaître des étendues d'eau où l'on peut nager ; les ennemis dedans sont sous l'eau, mouillés et gelés. Brrrr.",
"Bullets heal allied units.":"Les balles soignent les unités alliées",
"Bullets link targets together. Linked targets share a percentage of their damage taken.":"Les balles relient les cibles entre elles ; elles partagent une partie des dégâts subis",
"Bullets spawn a vine on terrain that slows enemies. Direct hits roots enemies.":"Les balles font pousser des lianes qui ralentissent les ennemis ; un tir direct les immobilise",
"Turns the weapon into a Beam Gun, which will drain ammo while doing damage continuously to the target.":"Transforme l'arme en fusil à rayon : dégâts continus sur la cible, en consommant des munitions",
}
def tr(l):
    l=html.unescape(l).strip()
    if l in FIXED: return FIXED[l]
    for pat,f in RULES:
        m=re.match(pat,l)
        if m: return f(m)
    return None
# repli sur l'infobox pour les objets sans ligne d'effet
IB={"Heal":lambda v:tr("Gives "+re.sub(r"(?i)health","health",v.lstrip("+ "))+"."),
    "Damage":lambda v:f"Dégâts : {v}","Explosion":lambda v:"Explose","Frag":lambda v:"Fragmentation","Fire":lambda v:"Met le feu",
    "PsnCloud":lambda v:"Nuage de poison","Sticky":lambda v:"Collant","Stun":lambda v:"Étourdit",
    "JumpPwr":lambda v:f"Puissance de saut {v}","Armor":lambda v:f"Armure {v}","Durability":lambda v:f"Durabilité {v}"}
fx={}; unk={}
for t,w in p.items():
    m=re.search(r'== ?Description ?==(.*?)(\n==[^=]|\[\[Category|\Z)',w,re.S); d=m.group(1) if m else ''
    lines=[l.strip() for l in re.findall(r"'''(.*?)'''",d)]
    lines=[l for l in lines if l and not HEAD.match(html.unescape(l))]
    out=[]
    for l in lines:
        r=tr(l)
        if r: out.append(r)
        else: unk.setdefault(l,[]).append(t)
    if not out:
        ib=re.search(r"\{\{\s*Item[ _]Infobox(.*?)\n\}\}",w,re.S)
        if ib:
            for k,v in re.findall(r"^\s*\|\s*(\w+)\s*=\s*(.*)$",ib.group(1),re.M):
                v=html.unescape(v.replace("}}","")).strip()
                if k in IB and v and v!="???":
                    r=IB[k](v)
                    if r: out.append(r)
    ib=re.search(r"\|\s*SellVal\s*=\s*([\d ]+)",w)
    fx[t]={"fx":out,"sell":ib.group(1).strip() if ib else ""}
print("non traduits:",unk)
print("sans effet:",[t for t,v in fx.items() if not v["fx"]])
for t in ["Spaghetti","Cocktail","Dynamite","Springcoil Boot","Scroll of Water","Power Bar","Holy Toast"]: print(t,fx.get(t))
json.dump(fx,open(os.path.join(D,"effects.json"),"w",encoding="utf-8"),ensure_ascii=False)
