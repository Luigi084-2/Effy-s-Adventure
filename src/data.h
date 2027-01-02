// Règles et contenus : objets, armes, sphères magiques, ennemis, zones, histoire.
#pragma once
#include <string>
#include <vector>
#include <map>
#include <set>
#include "mathx.h"
enum Elem { E_NONE, E_FEU, E_GLACE, E_FOUDRE, E_VENT, E_TERRE, E_POISON, E_SOIN };
const char* elemName(int e);
enum class Kind { Heal, HealMp, Revive, Cure, Key, Full };
struct ItemDef { std::string id, name, desc; Kind kind; int power, price; };
struct Phase { float hp; int kind; std::string text, what; int n; }; // kind : 0 rage 1 bouclier 2 renforts 3 change de faiblesse 4 se soigne
const std::vector<Phase>& phases(const std::string& enemy);
struct WeaponDef { std::string id, name, desc; int who, atk, mag, slots, price; u32 c1, c2; };
struct Spell { std::string name; int elem = 0; float power = 0; int mp = 0; bool all = false; int kind = 0; }; // kind : 0 attaque 1 soin 2 réveil 3 barrière 4 hâte 5 poison 6 drain 7 purge
struct SphereDef { std::string id, name, desc; int elem, price; std::vector<int> ap; std::vector<Spell> spells; int passive; u32 col; }; // passive : 0 non 1 PV 2 PM 3 force 4 fortune 5 écho 6 vitesse 7 magie 8 garde
struct EnemyDef { std::string id, name, shape; float hp, atk, def, spd, mag; int weak, resist; std::string special; int spElem; float xp, sous; std::string drop; float dropP; bool boss; int actions; };
struct CharDef { std::string id, name, limit, limitDesc; float hp, mp, atk, def, mag, spd; };
struct Tech { std::string name, desc; int level = 0, mp = 0; float power = 0; int kind = 0, hits = 0, elem = 0; bool all = false; }; // kind : 0 coups 1 contre 2 protège 3 intimide 4 esquive 5 vole 6 bouclier 7 purifie 8 étourdit 9 rayon magique 10 soin 11 perce-défense 12 critique ; Effy : level = forme de l'épée
constexpr int NCHAR = 7;
extern const CharDef CHARS[NCHAR]; const std::vector<Tech>& techs(int who); inline int cellule(int who) { return who < 5 ? who : who + 16; } // portrait
const std::vector<ItemDef>& items(); const std::vector<WeaponDef>& weapons(); const std::vector<SphereDef>& spheres(); const std::vector<EnemyDef>& enemies();
const ItemDef* item(const std::string&); const WeaponDef* weapon(const std::string&); const SphereDef* sphere(const std::string&); const EnemyDef* enemy(const std::string&);
int xpFor(int level); // expérience à gagner pour passer de level à level+1

struct SphereInst { std::string id; int ap = 0; int owner = -1, slot = -1; int level() const; };
struct Member { bool in = false; int level = 1, xp = 0, hp = 1, mp = 1; std::string weapon; float elan = 0; };
struct Stats { int hp, mp, atk, def, mag, spd; float fortune = 1; bool echo = false; };
struct Quest { std::string id, title; int state = 0; }; // 1 en cours, 2 terminée
struct Save {
    std::string zone = "chambre", entry = "debut", place, objective; Member m[NCHAR]; std::vector<int> party{0}; int sous = 60; std::map<std::string, int> inv; std::vector<std::string> arms; std::vector<SphereInst> sph; std::set<std::string> flags; std::map<std::string, int> kills, vars; std::vector<Quest> quests; double time = 0; int tower = 0; int battles = 0; std::string savedAt;
    Stats stats(int who) const; bool has(const std::string& f) const { return flags.count(f) > 0; }
    void give(const std::string& id, int n); void addSphere(const std::string& id); int slots(int who) const; int forge(const std::string& w) const { auto i = vars.find("forge:" + w); return i == vars.end() ? 0 : i->second; } int wAtk(const std::string& w) const; int wMag(const std::string& w) const; int wSlots(const std::string& w) const; std::string wName(const std::string& w) const; int forgePrix(const std::string& w) const; int inSlot(int who, int slot) const; void equipWeapon(int who, const std::string& id); void setSphere(int inst, int who, int slot); std::vector<Spell> spellsOf(int who) const; int join(const std::string& id, int level); void leave(const std::string& id); int tier(const std::string& w) const; std::vector<Tech> techsOf(int who) const; void evolve(const std::string& w); int maxLevel() const; bool gainXp(int who, int xp); void healAll();
    std::string serialize() const; bool parse(const std::string& s);
};
struct NpcDef { std::string id, model, at, name, script, cond; float yaw = 0; bool sit = false; };
int kiosqueDe(const std::string& zone, const NpcDef& n); // style du kiosque d'un marchand (1 à 4 : SHOP, 5 : FORGE), 0 si ce n'est pas un marchand
struct ChestDef { std::string what; int n = 1; };
struct TrigDef { std::string at, script, cond; float r = 4; };
struct ZoneDef {
    std::string id, name, biome, music, region, clos, type = "donjon", prev, next, nextCond, prevCond, boss, bossScript; int level = 1, seed = 1, nodes = 8, branches = 3, groups = 8; float size = 24; std::vector<std::string> foes; std::vector<ChestDef> chests; std::vector<NpcDef> npcs; std::vector<TrigDef> trigs; bool save = true; std::string enter, sortie, repos, traces; /* traces de pattes : de p:x à p:y */ struct Maison { float x, y; int style; }; std::vector<Maison> maisons; /* maisons posées à la main */
};
struct ShopDef { std::string id, name; std::vector<std::string> goods; };
struct Line { int type; std::string a, b; int jump = -1; }; // 0 réplique (a = qui, b = texte), 1 commande (a = nom, b = suite)
using Script = std::vector<Line>;
struct Didac { std::string id, title, page; std::vector<std::string> lines; };
struct Case { std::string cond, txt, zone; }; struct Fiche { std::string titre, lieu, fait; std::vector<Case> etapes; }; // fiche d'un objectif (objectifs.txt)
struct SceneRevue { std::string id, titre, quand, zone, place, scene; int version = 0; std::vector<std::string> equipe, drapeaux; }; // Menu > Revoir
int coffresOuverts(const Save& s, const std::string& zone); bool visite(const Save& s, const std::string& zone); // coffres trouvés et lieux déjà vus
struct GameData { std::vector<SceneRevue> revues; std::map<std::string, std::string> avis; /* ce que Belle pense de chaque créature */ std::map<int, std::string> resumes, chapitres; std::vector<Fiche> fiches; std::map<std::string, size_t> objectifs; const Fiche* fiche(const std::string& o) const { auto i = objectifs.find(o); return i == objectifs.end() ? nullptr : &fiches[i->second]; } std::vector<Didac> didac; std::map<std::string, ZoneDef> zones; std::vector<std::string> zoneOrder; std::map<std::string, ShopDef> shops; std::map<std::string, Script> scripts; bool load(const std::string& dir, std::string& err); };
extern GameData GD;
struct Suivi { const char *quete, *cle; int n; const char *qui, *pnj; }; const Suivi* suivi(const std::string& quete); int avance(const Save& s, const Suivi& q); /* où en est une quête */ bool prete(const Save& s, const Quest& q);
struct Etape { std::string zone, nom, detail; bool gardien; bool apied = false; }; std::vector<Etape> voyages(const Save& s, std::string& refus); // accès rapides permis depuis le lieu actuel
bool evalCond(const Save& s, const std::string& c, int choice = 0);
ZoneDef towerZone(int floor);
std::string modelFile(const std::string& id); // identifiant interne -> fichier dans data/modeles
