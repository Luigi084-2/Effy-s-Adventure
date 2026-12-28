// Fabrication de maillages : formes organiques (champs de distance fondus) et formes simples (boîtes, cylindres…).
#pragma once
#include "renderer.h"
struct MeshData { std::vector<Vtx> v; std::vector<u32> i; };
enum Mat { M_PLAIN, M_GRASS, M_DIRT, M_ROCK, M_WOOD, M_ROOF, M_BRICK, M_PLASTER, M_BARK, M_LEAF, M_FABRIC, M_FUR, M_METAL, M_SCALE, M_SPOTS, M_TABBY, M_SAND, M_PANEL, M_SKIN, M_COBBLE, M_WINDOW, M_HEX, M_CLOUD, M_GLOSS, M_FACE, M_WATER = 30 };

struct Part { int type; vec3 a, b; float r1, r2; vec3 rad; quat q; int bone; vec3 col; bool sub = false; };
struct Blob { // groupe de formes fondues ensemble
    std::vector<Part> p; float k = .03f, cell = .012f, mat = 0, em = 0;
    Blob(float k_, float cell_, float mat_, float em_ = 0) : k(k_), cell(cell_), mat(mat_), em(em_) {}
    Blob& cap(vec3 a, vec3 b, float r1, float r2, int bone, vec3 col) { p.push_back({0, a, b, r1, r2, {}, {}, bone, col}); return *this; }
    Blob& ell(vec3 c, vec3 r, int bone, vec3 col, quat q = {}) { p.push_back({1, c, {}, 0, 0, r, q, bone, col}); return *this; }
    Blob& box(vec3 c, vec3 h, float round, int bone, vec3 col, quat q = {}) { p.push_back({2, c, {}, round, 0, h, q, bone, col}); return *this; }
    Blob& cut(vec3 c, vec3 r, quat q = {}) { p.push_back({1, c, {}, 0, 0, r, q, 0, {}, true}); return *this; }
    void build(MeshData& out, float detail = 1) const;
};
struct Geo { // formes simples à facettes ou lissées
    MeshData& m; mat4 T; int bone = 0; float mat = 0, em = 0, sway = 0; vec3 col{1, 1, 1};
    Geo(MeshData& d) : m(d) {}
    Geo& at(vec3 p, quat q = {}, vec3 s = {1, 1, 1}) { T = trs(p, q, s); return *this; }
    Geo& paint(vec3 c, float mt = 0, float e = 0) { col = c; mat = mt; em = e; return *this; }
    u32 vert(vec3 p, vec3 n) { return vert(p, n, col); }
    u32 vert(vec3 p, vec3 n, vec3 c); void tri(u32 a, u32 b, u32 c) { m.i.insert(m.i.end(), {a, b, c}); }
    void quad(vec3 a, vec3 b, vec3 c, vec3 d); void box(vec3 c, vec3 h);
    void cyl(vec3 a, vec3 b, float r1, float r2, int n = 10, bool caps = true); void sphere(vec3 c, vec3 r, int n = 10);
    void prism(vec3 c, vec3 h); /* toit à deux pans */ void torus(vec3 c, vec3 axis, float R, float r, int n = 16, int k = 6);
    void rock(vec3 c, vec3 r, u32 seed, int n = 7); void leafBall(vec3 c, vec3 r, u32 seed, int n = 8);
};
struct TexSet { int size, layers; std::vector<std::vector<u8>> mips; };
TexSet makeTextures(int size);
