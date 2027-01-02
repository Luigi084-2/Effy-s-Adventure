# Modifier ou agrandir l'aventure

Tout est dans `data/`. Il suffit de modifier un fichier et de relancer le jeu : pas besoin de recompiler.

| Dossier ou fichier | Contenu |
|---|---|
| `histoire.txt`, `zones.txt` | Dialogues, scènes et description des lieux |
| `modeles/heros`, `habitants`, `ennemis` | Personnages animés (GLB, avec squelette et textures) |
| `modeles/decor`, `modeles/objets` | Arbres, maisons, coffres, armes… (GLB) |
| `textures` | Matières (`herbe.jpg`), leur relief (`herbe_relief.jpg`), visages et portraits |
| `musique`, `sons` | Musiques (OGG) et bruitages (WAV ou OGG) |
| `zones` | Terrain, décor et chemins préparés pour chaque zone |

## Remplacer un modèle, une texture ou une musique

Garde le même nom de fichier.

- **Modèles** : les GLB s'ouvrent dans Blender. Pour un personnage, garde les os `os_00`, `os_01`… et les propriétés du maillage : les animations s'en servent. Le maillage qui finit par `_leger` est la version affichée de loin.
- **Décors** : le nom du matériau choisit la texture (`bois`, `roche`, `tuile`, `herbe`…). Le modèle est posé sur le sol, à l'origine.
- **Textures** : carrées, 1024 × 1024.
- **Musiques** : le fichier entier tourne en boucle. Pour garder une introduction, note dans `musique/boucles.txt` la seconde où reprendre.

## `data/histoire.txt` : dialogues et scènes

```
@ma_scene
effy: Bonjour !
belle(joie): Miaou.
*: Une phrase du narrateur.
wen|Voix lointaine: Le nom affiché peut être changé après la barre.
> donne sante 3
```

- `@nom` commence une scène.
- `qui: texte` fait parler quelqu'un. `(joie)` et `(peur)` changent son attitude.
- `> commande` agit sur le jeu.

| Commande | Effet |
|---|---|
| `si condition` … `sinon` … `fin` | Choix selon l'avancement (voir plus bas) |
| `drapeau a b`, `efface a` | Note ou oublie un évènement |
| `donne objet nombre`, `retire objet nombre` | Objets, armes, sphères ou `sous` |
| `rejoint personnage` | Ajoute un héros à l'équipe |
| `combat ennemi1 ennemi2` | Lance un combat ; la scène continue après la victoire |
| `boutique nom`, `voyage` | Ouvre une boutique, ou la carte du vaisseau |
| `quete id Titre`, `quete_finie id` | Quêtes |
| `objectif texte` | Texte affiché en haut de l'écran. Sa fiche (lieu, étapes à cocher) est dans `data/objectifs.txt` |
| `soin` | Rend les PV et les PM |
| `aller zone x,z;angle` | Change de zone |
| `choix Oui \| Non` | Pose une question (`si choix=1`, `si choix=2`) |
| `musique nom`, `son nom`, `attendre 1.5` | Ambiance |
| `noir`, `blanc`, `clair`, `tremble` | Effets d'écran |
| `anim qui victoire` | Animation : `victoire`, `magie`, `coup`, `attaque`, `donne` |
| `scene nom` | Passe à une autre scène |
| `acte Acte I \| Titre`, `chapitre 3 Titre` | Affiche un grand carton de titre |
| `evolue` | Fait passer l'épée d'Effy à sa forme suivante |
| `quitte personnage` | Retire un héros de l'équipe |
| `cache id` | Fait disparaître un personnage, un objet ou le gardien du lieu |
| `apparait id modèle lieu …` | Fait entrer un figurant pour la scène. Options : `holo`, `rouge`, `bleu` (hologramme), `ech 0.6`, `haut 0.9`, `cap 90`, `assis`, `ko` |
| `disparait id`, `devient id modèle éch` | Le fait partir en fondu ; le transforme |
| `va qui lieu`, `place qui lieu`, `accourt a b c` | Marche jusqu'au lieu ; s'y trouve d'un coup ; plusieurs habitants viennent autour d'Effy |
| `regarde quoi distance hauteur` | Toute la scène regarde un point, et la caméra aussi pendant la narration |
| `tourne qui vers`, `pose qui assis` | Oriente quelqu'un ; poses : `assis`, `debout`, `fauteuil`, `ko`, `danse` |
| `glisse id mètres secondes` | Un objet posé comme un personnage s'écarte de côté |
| `suit id` | Un personnage accompagne l'équipe sans se battre, jusqu'à `rejoint` |
| `eclat lieu couleur n`, `rayon a b couleur` | Gerbe d'étincelles ; rayon de lumière |
| `lueur id lieu hauteur couleur taille …`, `lueur non` | Allume une lumière. Options : `delai 1.5`, `clignote`, `doux`, `plein`, et un nom de son |
| `sombre 0.8 durée` | Plonge le lieu dans la pénombre ; `sombre 0` rallume |
| `filme lieu hauteur lieu hauteur [coupe]`, `filme non` | Pose la caméra : ce qu'elle regarde, puis où elle se tient. `coupe` : sans glisser |
| `porte ferme`, `porte ouvre` | Tient les portes fermées pendant la scène |
| `ouvre n`, `claque n force` | Tient ouverte, puis claque la porte n du lieu (`-1` : la sortie) |
| `onde lieu hauteur couleur taille n` | Des ronds qui s'élargissent, comme un son |
| `travelling lieuVisé h lieuCaméra h durée` | Après `filme` : la caméra glisse jusqu'à ce cadrage en tant de secondes |
| `grandit id taille durée` | Un objet de la scène grandit ou rapetisse peu à peu |
| `leve id degrés` | Un personnage lève la tête (0 pour la baisser) |
| `vague lieu couleur rayon durée [hauteur]` | Une grande onde de lumière qui court au ras du sol |
| `essaim lieu objet n rayon durée [hauteur]` | Des objets qui volent de partout pour s'assembler en un point (`disparait essaim` pour finir) |
| `vole id lieu durée hauteur` | Déplace un figurant en ligne droite, sans marcher |
| `enfouit id profondeur`, `surgit id` | Le gardien disparaît sous le sol, puis en sort |
| `eteint id` | Éteint une lueur |
| `mur 1`, `mur 2`, `mur lettres`, `feuilles lieu hauteur n [objet]` | Le mur de la vieille forêt : lierre arraché par moitié, lettres ; feuilles qui tombent |
| `image nom`, `image non` | Ouvre une bulle avec `textures/objets/nom.jpg` (512 × 512) ; la referme. Les objets reçus avec `donne` s'illustrent tout seuls |
| `ombre`, `feux s`, `etoiles s`, `nuit`, `jour`, `ciel 0.5` | Ombre qui passe, feu d'artifice, étoiles, ambiance |
| `meteores s`, `alerte`, `alerte non` | Météorites derrière le hublot du vaisseau ; lumière rouge qui clignote |

Un *lieu* s'écrit `x,z`, `facade:2:1` (devant la porte de sortie : distance, côté), `cloison:2:1` (devant la première porte intérieure), `carte+1+2` (décalé de x et z), `p:0.5`, `p:0.5:3` (trois mètres sur le côté), `sortie:2:1` (avant la sortie, et de côté), `devant:2:30` (distance et angle devant Effy) ou `id:1.5:60` (autour de quelqu'un). Celui qui parle et ceux qui l'écoutent se tournent d'eux-mêmes. `--automate` signale les répliques dites par quelqu'un qu'on ne voit pas.
| `stop` | Termine la scène |

Menu > Revoir : `data/scenes.txt`, une fiche par scène. Quand une scène est refaite, changer son numéro de `version` (0.6.3 s'écrit `603`) : l'étoile « Nouveau » revient. Essai : `--automate --revoir`.

Résumés « Précédemment… » : `data/resumes.txt`, une ligne par chapitre (`numéro texte`). Souvenirs de la chambre : la scène `@etagere`, et les objets `deco_s_…` de la zone `chambre`.

Avis de Belle sur les créatures : `data/bestiaire.txt` (`identifiant texte`). Commandes `ecran analyse`, `ecran avis`, `ecran peche` et `the 1` (force, 2 défense, 3 vitesse).

Maisons (`zones.txt`) : biomes `cuisine`, `salon`, `sejour`, `labovesta`, `atelierlan` et `bureaurosa`. `repos x,z` y pose un cristal de repos, et le modèle `objet:invisible` rend un meuble examinable.

Scènes appelées toutes seules : `feu:01_nom` au repos près d'un cristal, et `apres_combat:mars` (ou une autre région) après certains combats. Leur première ligne peut être `> quand condition`.

Conditions : `equipe:timeo`, `drapeau`, `!drapeau`, `tue:zonzonne>=10`, `objet:the>=3` (ou `objet:pelote` : au moins un), `niveau>=20`, `sous>=500`, `tour>=50`. Plusieurs conditions sur la même ligne doivent toutes être vraies.

## `data/zones.txt` : lieux

```
zone ma_foret
nom Ma forêt à moi
biome foret
niveau 12
graine 77
longueur 10
branches 4
groupes 12
ennemis zonzonne gribouillon
coffres sante*3 feu effy4
avant bois
apres collines
```

Après avoir ajouté une zone, ou changé son `biome`, sa `graine`, sa `longueur`, sa `taille` ou ses `branches`, il faut préparer son terrain avec l'outil « fabrique » :

```
cmake -S . -B build -DEFFY_FABRIQUE=ON
cmake --build build
./build/fabrique zones data ma_foret
```

L'outil trace les chemins, les escaliers, les échelles et les ponts, puis vérifie que tout est accessible. `fabrique verif data` contrôle toutes les zones. Il refait aussi le reste : `modeles`, `textures`, `decor`, `objets`, `sons`. Les musiques viennent de `tools/fabrique/musique.py` : les mélodies et accords sont dans `partitions.json`, l'orchestration de chaque passage dans `ORCH`. Il faut fluidsynth, ffmpeg, et les modules Python mido, numpy et scipy.

- `graine` : un nombre au hasard ; le changer donne un autre tracé.
- `biome` : campagne, foret, collines, marais, chateau, grotte, clairiere, mars, marsville, serre, glace, cristal, ruines, volcan, ruche, chineville, bambou, riziere, fleuve, lanternes, montagne, neige, muraille, racines, relique, labo, marsnuit, hangar, station, jardin, temple, nevadaville, sel, fantome, canyon, mine, nuit, base, memoire, vide, tour.
- `interieur style` : ferme le lieu, avec murs, plafond, portes et mobilier, sans refaire son terrain. Styles : relique, chateau, serre, usine, labo, temple, base, prison, energie, hangar, caserne, sombre, espace ; souterrains : grotte, cristaux, mine, lanternes, racines (voir `src/interieur.cpp`).
- `pnj id modele endroit angle scene Nom affiché si condition`
- Modèles des personnages : `pnj:a` à `pnj:o`, `alien:1`, un héros, `bete:chat` (panda, coyote, blaireau, écureuil sans accent), ou un décor à examiner comme `objet:levier`.
- `declencheur endroit rayon scene si condition`
- `traces 0.02 0.14 [objet]` : traces de pattes en métal le long du chemin, ou une autre empreinte ; `rail` pose une voie ferrée continue sur le côté
- Un objet posé comme un personnage peut être en hauteur : `objet:nid^2.6`. Les modèles de `modeles/decor` s'écrivent `objet:@dome_1`
- `--automate --chemin` vérifie que la flèche de la carte mène partout à la sortie
- `maison x,z style` : place une maison à un endroit précis (style 1 à 4). `sortie x,z;angle` : où l'on arrive dans la zone suivante.
- `endroit` : `x,z`, `p:0.5` (au milieu du chemin), `b:0` (bout d'une branche) ou `fin`.

Un habitant dont la scène commence par `boutique_` reçoit un kiosque SHOP dans les villages : il se tient derrière le comptoir, tourné selon son angle.

Une `boutique` sans aucun article devient une forge : on n'y fait qu'améliorer ses armes.

## `data/didacticiels.txt` : fiches d'aide

Chaque fiche commence par `[identifiant] Titre`, suivie de ses lignes de texte. `page carte` (ou `equipement`, `spheres`, `equipe`, `quetes`) ajoute le bouton « Montre-moi ». `{ok}`, `{menu}`, `{carte}` et les autres touches entre accolades affichent la touche réglée par le joueur.

Le logo d'ouverture vient de `tools/fabrique/logo/RezoPC_Logo.stl` : `fabrique logo data` refait le modèle après une modification.

Les armes, objets, sphères et ennemis sont dans `src/data.cpp`, avec le suivi des quêtes (`suivi`). Les images des bulles viennent de `tools/fabrique/images_objets.py`.

## Vérifier

`fabrique verif data` parcourt chaque escalier et chaque pont dans les deux sens, et vérifie que les falaises ne se franchissent que par les échelles.

`effys-adventure --automate` fait jouer toute l'histoire par un automate, sans image, en quelques secondes. Il signale l'endroit où l'histoire se bloque, ainsi que la durée et le niveau dans chaque zone. `--automate --tour` fait de même pour la Tour des Étoiles, et `--difficulte 0`, `1` ou `2` change la difficulté.
