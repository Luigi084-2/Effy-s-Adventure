// Socle de l'application : fenêtre, entrées, interface, réglages, écrans empilés.
#pragma once
#include "renderer.h"
#include "creature.h"
#include "data.h"
#include "audio.h"
#include "world.h"
#include <SDL3/SDL.h>
#include <memory>
#include <functional>
enum Act2 { K_UP, K_DOWN, K_LEFT, K_RIGHT, K_OK, K_BACK, K_MENU, K_RUN, K_CAML, K_CAMR, K_PREV, K_NEXT, K_MAP, K_COUNT };
struct Settings {
    int fullscreen = 1, winW = 1280, winH = 720, api = 0, vsync = 1, fpsCap = 0, scale = 100, msaa = 4, shadow = 2, density = 2, detail = 1, bloom = 1, view = 2, showFps = 0, tex = 2, bump = 1, resW = 0, resH = 0, fsr = 0, gen = 0, vrr = 0; /* fsr 0..4 ; gen 0 non 1 ×2 2 ×3 */ // api 0 auto 1 vulkan 2 opengl
    AudioVol vol; int atbActive = 0, difficulty = 0, textSpeed = 1, battleSpeed = 0, invertY = 0, camSens = 5, autoCam = 1, autoUpdate = 1, objective = 1, vibrate = 1, minimap = 1, tutos = 1; std::string skipped; bool fresh = true;
    int key[K_COUNT], pad[K_COUNT]; Settings(); void load(const std::string& f); void save(const std::string& f) const; void preset(int p); int presetOf() const;
};
struct Input { bool down[K_COUNT] = {}, hit[K_COUNT] = {}, rep[K_COUNT] = {}; float hold[K_COUNT] = {}; vec2 move, cam; bool pad = false; vec2 mouse, mouseD; bool click = false, rclick = false, mouseMoved = false, rdown = false; float wheel = 0; int anyKey = 0, anyPad = -1; };
struct UI { // repère virtuel : hauteur 1080
    struct App& a; float W = 1920, H = 1080; struct G { float x0, y0, x1, y1, u0, v0, u1, v1, adv; }; std::map<int, G> gl[2]; float asc[2]; UI(App& x) : a(x) {}
    bool initFonts(const std::string& dir, std::string& err); void quad(float x, float y, float w, float h, vec2 u0, vec2 u1, u32 ct, u32 cb, float mode, vec4 ex);
    void rect(float x, float y, float w, float h, u32 c, float r = 0, u32 c2 = 0); void frame(float x, float y, float w, float h, u32 c, float r, float bw); void panel(float x, float y, float w, float h, float alpha = 1); void bar(float x, float y, float w, float h, float t, u32 c, u32 c2);
    float width(const std::string& s, float sz, int font = 0); void text(float x, float y, const std::string& s, float sz, u32 c = 0xffffffff, int align = 0, int font = 0, float outline = .22f); std::vector<std::string> wrap(const std::string& s, float sz, float w); void image(int cell, float x, float y, float s, float r = 14); void illustration(float x, float y, float s, float r, float al); void tri(vec2 a, vec2 b, vec2 c, u32 col); void arrow(float x, float y, float s, float ang, u32 col); void star(float x, float y, float s, u32 col); void dot(float x, float y, float r, u32 c); void hint(float x, float y, std::vector<std::pair<int, std::string>> h, int align = 2); void glyph(float& x, float y, int act, float s);
    bool hover(float x, float y, float w, float h); void selbar(float x, float y, float w, float h);
};
struct Screen { App& a; bool done = false; Screen(App& x) : a(x) {} virtual ~Screen() = default; virtual void update(float dt) = 0; virtual void draw() = 0; virtual bool is3D() { return false; } virtual void scene(FrameData&) {} virtual void quitte() {} /* avant de fermer : sauvegarde automatique */ };
struct Updater;
struct Carte { // carte du lieu : image dans l'atlas, repères remplis par l'exploration
    struct M { vec2 p; int k; float a = 0, y = 0; }; bool ok = false; vec2 org; float ech = 1; std::vector<M> m; vec2 moi; float cap = 0, vue = 0, h = 0; std::string nom; int coffres = 0, ouverts = 0; static constexpr int T = 512, A = 1792; vec2 uv(vec2 p) const { return {(1280 + (p.x - org.x) * ech) / A, (p.y - org.y) * ech / A}; } }; // k : 0 suite 1 retour 2 repos 3 vaisseau 4 habitant 5 gardien 6 ennemi 7 échelle 8 coffre 9 évènement 10 compagnon
struct App {
    SDL_Window* win = nullptr; std::unique_ptr<Renderer> R; Settings set; Input in; UI ui{*this}; Save sv; std::vector<std::unique_ptr<Screen>> stack, pending; std::string dataDir, prefDir; FrameData fr; std::string joue; int ligne = 0; bool enScene = false; /* démo : scène à jouer, répliques affichées, scène en cours */ bool gagne = false /* démo : victoire immédiate */, paix = false, fiches = false; bool quit = false, dry = false, headless = false, bot = false; float time = 0, fade = 0, fadeT = 0, fadeSpeed = 2; vec3 fadeCol; float fps = 60; std::unique_ptr<Updater> upd; std::string toast; float toastT = 0; SDL_Gamepad* pad = nullptr; double simWalk = 0; int slot = -1; std::vector<u8>* shot = nullptr; int pixW = 1280, pixH = 720;
    std::map<std::string, std::unique_ptr<Model>> models; std::map<std::string, int> weaponMesh; int crystalMesh = -1, chestMesh = -1, lidMesh = -1, bladesMesh = -1, arrowMesh = -1, iceMesh = -1, rockMesh = -1, sphMesh = -1, cageMesh = -1;
    bool rappel = false; /* « Précédemment… » au prochain chargement */
    float objectif(float x, float y, float w, bool grand, bool dessine = true); /* fiche de l'objectif en cours ; renvoie sa hauteur */
    Model* model(const std::string& id); int weapon(const std::string& id); int objet(const std::string& nom); void loadTextures(); std::vector<vec2> resolutions(); void push(Screen* s) { pending.emplace_back(s); } bool initGfx(std::string& err); float hertz() const; float cap() const; void applyGfx(bool window = true); void applyAudio(); bool portraits(const std::string& sortie); void pump(float dt); void frame(float dt); void say(const std::string& s) { toast = s; toastT = 3; }
    Carte carte; Image atlas; std::vector<std::string> didacQ; void didac(const std::string& id, bool now = false); void gain(const std::string& id); void chargeCarte(const std::vector<u8>& px); void icone(const Carte::M& m, float x, float y, float s, float rot); std::string touches(std::string t); void fadeTo(float v, float speed = 2.5f, vec3 c = {}) { fadeT = v; fadeSpeed = speed; fadeCol = c; } bool fadeDone() const { return std::fabs(fade - fadeT) < .01f; } std::string saveFile(int i) const { return prefDir + "sauvegarde" + (i == AUTO ? "_auto" : i == AUTO + 1 ? "_auto_precedente" : std::to_string(i + 1)) + ".sav"; } static constexpr int AUTO = 4, NS = 6; /* 0 à 3 : emplacements du joueur, 4 : sauvegarde automatique, 5 : celle de la partie d'avant */ bool autoOK = false; void autosave(); int recente(bool memePartie); void charge(int i, const Save& s); void quitteTout() { for (auto& s : stack) s->quitte(); } std::string rapide, vign; bool vignette(const std::string& nom); /* prépare l'illustration d'une bulle */ bool saveTo(int i); bool loadFrom(int i, Save& s); void rumble(float s, int ms); void newGame(); void startField(); void drawCreature(FrameData& f, const Model& m, const Anim& an, mat4 w, PoseOut& po, const std::string& weapon = "", vec4 tint = {1, 1, 1, 0}, float flash = 0, float alpha = 1); void loadCommon(); GfxOpts opts() const;
};
std::string keyName(int sc); std::string padName(int b); std::string fmtTime(double s); std::string num(int n);
struct List { // liste navigable (clavier, manette, souris)
    int sel = 0, top = 0; bool upd(App& a, int n, int vis, float x, float y, float w, float rowH, int cols = 1); };
Screen* newTitle(App&); Screen* newStudio(App&); Screen* newField(App&); Screen* newResume(App&); Screen* newMenu(App&, bool canSave); Screen* newMenuAt(App&, const std::string& page); Screen* newDidac(App&, const std::string& id); Screen* newOptions(App&); Screen* newShop(App&, const std::string&); Screen* newSaveMenu(App&, bool load); Screen* newGameOver(App&); Screen* newCredits(App&); Screen* newTravel(App&, std::function<void(std::string)>);
struct BattleResult { bool over = false, win = false, fled = false; }; Screen* newBattle(App&, const std::vector<std::string>& foes, int level, const ZoneDef& zone, bool boss, std::shared_ptr<BattleResult> res);
struct Cam { vec3 eye, at; float fov = .85f; }; void setView(App& a, FrameData& f, const Cam& c, const Sky& s, float shadowR, vec3 focus); vec2 toScreen(App& a, const FrameData& f, vec3 p, bool* vis = nullptr);
struct Particles { struct P { vec3 p, v; float life, max, s0, s1; vec3 c; float a, grav, drag; int mode; bool add; float rot; }; std::vector<P> v; Rng r; void add(P p) { if (v.size() < 1800) v.push_back(p); } void update(float dt); void draw(FrameData& f, const Cam& c); void burst(vec3 p, vec3 col, int n, float speed, float size, float life, int mode = 3, float grav = 0, bool additive = true); }; void billboard(std::vector<DVtx>& o, vec3 p, vec3 right, vec3 up, float s, vec3 c, float a, int mode, float pw = 1.5f); void ribbon(std::vector<DVtx>& o, vec3 a, vec3 b, vec3 eye, float w, vec3 c, float al);
