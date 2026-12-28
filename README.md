<p align="center"><img src="docs/icone.png" width="180" alt="Effy's Adventure"></p>
<h1 align="center">Effy's Adventure</h1>
<p align="center"><b>Une petite fille, une épée, et tout l'univers à sauver.</b><br>Jeu de rôle 3D libre pour Windows et Linux — un jeu de <b>Luigi LAPLACE</b>, pour Effy<br>Scénario : <b>Justine Francart</b> — Studio <b>RezoPC</b></p>
<p align="center"><a href="../../releases/latest"><b>Télécharger le jeu</b></a> · <a href="README.en.md">English</a></p>

![Écran-titre](docs/captures/titre.jpg)

Un matin, l'ordinateur d'Effy reçoit un message de Mars. Crados, un gorille géant, veut éteindre toutes les étoiles. Effy décroche l'épée de son arrière-grand-mère et part à l'aventure avec sa chatte Belle, Maurice l'extraterrestre, Vicky le yack-terrier, Fox le renard, son copain Timéo et sa cousine Aurora.

| | |
|---|---|
| ![La famille d'Effy](docs/captures/famille.jpg) | ![Une échelle à Valclair](docs/captures/echelle.jpg) |
| ![La Grande Muraille](docs/captures/escalier.jpg) | ![Crados](docs/captures/crados.jpg) |
| ![Combat](docs/captures/combat.jpg) | ![Luméria, sur Mars](docs/captures/mars.jpg) |
| ![La carte du niveau](docs/captures/carte.jpg) | ![La forge](docs/captures/forge.jpg) |
| ![Un kiosque de Longyun](docs/captures/kiosque.jpg) | ![Les casernes de Crados](docs/captures/casernes.jpg) |
| ![Victoire](docs/captures/victoire.jpg) | ![Belle explique](docs/captures/didacticiel.jpg) |
| ![Forêt de Bambous](docs/captures/chine.jpg) | ![Fleuve des Lucioles](docs/captures/fleuve.jpg) |

## Le jeu

- **Une grande histoire** en cinq actes et quarante chapitres, avec des quêtes secondaires et des conversations facultatives. Plus de vingt heures de jeu.
- **Sept héros** : Effy, Belle, Maurice, Vicky, Fox, Timéo et Aurora, chacun avec ses armes, ses techniques et son attaque spéciale.
- **Cinq régions** : la campagne, Mars, la Chine, le désert du Nevada et la forteresse de Crados. 57 lieux, plus une tour de 50 étages.
- **Des lieux en relief** : escaliers, échelles, ponts suspendus, terrasses et ravins. Les plus beaux coffres sont souvent en hauteur.
- **Combats au tour par tour** à jauges de temps. Les ennemis se voient sur la carte et peuvent être évités.
- **Mini-carte ronde** à l'écran, et carte complète du niveau dans le menu.
- **Forge** : les armes de toute l'équipe s'améliorent cinq fois.
- **Sphères magiques** à donner à chaque personnage. Elles grandissent au combat et apprennent de nouveaux sorts.
- **Boutiques, coffres, quêtes, bestiaire**, et des niveaux jusqu'à 99.
- **Dialogues en français** et treize musiques orchestrées, dont une par région.
- **Fiches d'aide** la première fois que l'on croise un objet, une arme ou une sphère, à relire dans le menu.
- **Image** : Vulkan ou OpenGL, FSR, génération d'images ×2 ou ×3, écrans à fréquence variable et ultra-larges.
- **Trois difficultés**, de facile à relevée, modifiables à tout moment.

## Installer

| Système | Fichier |
|---|---|
| Windows 10 et 11 | `Effys-Adventure-Setup-….exe` |
| Fedora, openSUSE | `sudo dnf install ./effys-adventure-….rpm` |
| Ubuntu, Debian | `sudo apt install ./effys-adventure_….deb` |

Le jeu cherche les nouvelles versions à chaque lancement et propose de les installer.

**Matériel** : une carte ou une puce graphique compatible Vulkan ou OpenGL 3.3. La qualité est choisie au premier lancement ; la qualité « Basse » vise les portables avec puce Intel intégrée.

## Commandes

| Action | Manette Xbox | Clavier et souris |
|---|---|---|
| Bouger | Stick gauche | ZQSD ou flèches |
| Caméra | Stick droit, LT / RT | Clic droit maintenu, A / E |
| Valider, parler | A | Entrée, Espace ou clic |
| Retour | B | Échap |
| Menu | Y ou Menu | Tab |
| Carte du niveau | View | C |
| Courir | X | Maj |

Tout se règle dans les options. F11 : plein écran.

## Compiler

```
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
./build/effys-adventure
```

Sous Linux, il faut les paquets de développement de X11, Wayland et OpenGL (liste dans `.github/workflows/build.yml`). La version Windows est compilée depuis Linux avec MinGW.

## Participer

Les dialogues et les zones sont de simples fichiers texte. Les modèles (GLB), textures (JPG, PNG), musiques (OGG) et bruitages (WAV) se remplacent sans recompiler : voir [docs/CREER.md](docs/CREER.md). Traductions, corrections et nouvelles régions sont les bienvenues.

## Crédits

<p align="center"><img src="docs/studio.jpg" width="420" alt="Studio RezoPC"></p>

Un jeu de **Luigi LAPLACE**. Scénario : **Justine Francart**. Studio : **RezoPC**. D'après et pour **Effy**.
Programmation, modèles, musiques et décors réalisés avec Claude. Instruments : banque de sons FluidR3.
Licence [GPL-3.0](LICENSE). Composants tiers : [THIRD_PARTY.md](THIRD_PARTY.md).
