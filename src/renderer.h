// Interface de rendu commune à Vulkan et OpenGL. Le jeu remplit un FrameData, le moteur choisi le dessine.
#pragma once
#include "mathx.h"
#include <vector>
#include <string>
#include <memory>
#include <unordered_map>
struct SDL_Window;

struct Vtx { vec3 p, n; u32 col = 0xffffff; u8 b[4] = {}; u8 w[4] = {}; float mat = 0; vec2 uv{-1, -1}; }; // maillages ; uv < 0 : texture projetée (w[0] = sensibilité au vent si non animé)
struct DVtx { vec3 p; vec2 uv; u32 col; float mode; vec4 ex; };             // interface et effets
inline u32 rgba(float r, float g, float b, float a = 1) { auto c = [](float v) { return u32(clampf(v, 0, 1) * 255 + .5f); }; return c(r) | c(g) << 8 | c(b) << 16 | c(a) << 24; }
inline u32 rgba(vec3 c, float a = 1) { return rgba(c.x, c.y, c.z, a); }
inline vec3 hex(u32 h) { return {((h >> 16) & 255) / 255.f, ((h >> 8) & 255) / 255.f, (h & 255) / 255.f}; }

struct FrameU {                       // std140, identique au bloc GLSL
    mat4 vp, lvp, ivp;
    vec4 cam, sunDir, sunCol, ambUp, ambDn, fog, skyTop, skyHor, misc, misc2, mount;
    vec4 lpos[6], lcol[6]; mat4 pvp;
};
enum { DF_NOSHADOW = 1, DF_BLEND = 2, DF_SHADOWONLY = 4 };
struct DrawCmd { int mesh; mat4 model; vec4 tint{1, 1, 1, 0}; vec4 extra{0, 0, 0, 1}; int bone = -1; int flags = 0; int tex = 0; }; // extra : animé, visage, éclat, opacité
struct FrameData {
    FrameU u; std::vector<DrawCmd> draws; std::vector<vec4> bones; // 3 vec4 par os, BONES os par personnage
    std::vector<DVtx> fx, fxAdd, ui;                               // triangles
    vec4 fade{0, 0, 0, 0}, post{0, 0, 1, 0};                       // couleur de fondu ; tourbillon, temps, halo, vignette
    bool sky = true, present = true; std::vector<u8>* capture = nullptr; bool capGen = false; /* capture l'image générée */ int capW = 0, capH = 0;
    void clear() { draws.clear(); bones.clear(); fx.clear(); fxAdd.clear(); ui.clear(); }
};
constexpr int BONES = 40;
struct GfxOpts { bool vsync = true; int msaa = 4; int shadow = 2048; float scale = 1; bool bloom = true; bool bump = true; bool fsr = false; int gen = 1; /* images affichées par image calculée */ };

// Mouvement entre deux images : retrouve chaque objet dans l'image précédente (même maillage, le plus proche).
struct Motion {
    struct D { mat4 m; int bone; }; std::unordered_map<int, std::vector<D>> last; std::vector<vec4> lastBones, oldBones; mat4 vp; vec3 eye, dir; float t = 0, dt = 0; bool ok = false;
    std::vector<mat4> prev; std::vector<int> prevBone; // par objet, par personnage (-1 : inconnu)
    bool update(FrameData& f);                          // vrai si l'image précédente se raccorde à celle-ci
    static void rows(float* d, const mat4& a, const mat4& b) { for (int i = 0; i < 3; i++) for (int k = 0; k < 4; k++) { d[i * 4 + k] = a.m[k * 4 + i]; d[12 + i * 4 + k] = b.m[k * 4 + i]; } }
    static bool moves(const DrawCmd& d) { return !(d.flags & (DF_SHADOWONLY | DF_BLEND)) && d.extra.w >= 0; }
};
struct Pace { uint64_t last = 0, first = 0; double avg = 16e6; void begin(); void wait(int k, int n); }; // répartit les images dans le temps

struct Renderer {
    int shown = 1; Motion mo; Pace pace; // images affichées au dernier rendu
    std::string api, device; bool integrated = false; std::vector<int> tris; // triangles par maillage (statistiques)
    int note(int id, size_t idx) { if (id >= int(tris.size())) tris.resize(id + 1); tris[id] = int(idx / 3); return id; }
    virtual ~Renderer() = default;
    virtual bool init(SDL_Window* w, const GfxOpts& o, std::string& err) = 0;
    virtual void setOptions(const GfxOpts& o) = 0;
    virtual int createMesh(const std::vector<Vtx>& v, const std::vector<u32>& i) = 0;
    virtual void destroyMesh(int id) = 0;
    virtual void setTexArray(int size, int layers, const std::vector<std::vector<u8>>& mips) = 0; // un bloc par niveau, toutes couches
    virtual int createMaterial(int w, int h, const std::vector<std::vector<u8>>& albedo, const std::vector<std::vector<u8>>& normal) = 0; // niveaux RGBA ; rend un identifiant (0 = aucun)
    virtual void setNormalArray(int size, int layers, const std::vector<std::vector<u8>>& mips) = 0;
    virtual void setUITex(int slot, int w, int h, const u8* rgbaData) = 0;                         // 0 = police, 1 = images
    virtual void render(FrameData& f, int w, int h) = 0;
    static constexpr int kFrameBuf = 12 << 20;
};
std::unique_ptr<Renderer> createVulkan();
std::unique_ptr<Renderer> createOpenGL();
