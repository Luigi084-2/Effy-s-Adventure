// Zones : relief, décor, collisions, échelles, escaliers et ponts. Tout est lu dans data/zones/*.zone (préparé par l'outil « fabrique »).
#pragma once
#include "mesh.h"
#include "data.h"
struct Capsule { vec2 a, b; float r, ea = 0, eb = 0; int kind = 0; float s0 = 0, s1 = 0; }; // 0 chemin, 1 escalier, 2 échelle, 3 pont ; s0..s1 : tronçon particulier (m depuis a)
struct Collider { float x, z, r; };
struct Plate { vec2 c; float yaw, hl, hw, y0, y1; int kind; };  // tablier : pont, volée de marches
struct Ladder { vec3 bot, top; float yaw, foot, head; }; // foot, head : distance horizontale du pied et du haut de l'échelle depuis bot
struct Light { vec3 p; float r; vec3 c; };
struct Sky { vec3 sunDir, sunCol, ambUp, ambDn, fog, top, hor, mount; float fogD, clouds, stars, mountH, windows; };
struct Inst { int model; vec3 p; float yaw, s, tilt; u32 tint; bool deco; };
struct Prop { int mesh = -1, low = -1; vec3 lo, hi; float rad = 0; MeshData cpu; bool ok = false; }; // modèle de décor chargé
struct Chunk { int mesh; vec3 lo, hi; bool deco; bool mur = false; }; // mur : ne se voit que de face, pour ne jamais cacher l'équipe
struct Porte { vec3 p; float yaw, g, h, larg; std::string style; bool cloison; float ht; int sens = 0; float ouv = 0; }; // porte : demi-largeur, hauteur, demi-largeur du mur percé, « bois » ou « metal » ; sens 1 : retour, 2 : suite du chemin
struct ZoneFile { // contenu d'un fichier .zone
    int sky = 0; u32 water = 0; float waterY = -1.15f, waterGlow = 0; std::vector<Capsule> path; std::vector<vec2> mainNodes, branchEnds, freeSpots; std::vector<Collider> col; std::vector<Plate> plates; std::vector<Ladder> ladders; std::vector<Light> lights; std::vector<vec3> spinners; std::vector<std::string> names; std::vector<Inst> insts; MeshData st;
    vec2 entryPos, exitPos, shipPos; float entryYaw = 0, exitYaw = 0; bool hasShip = false, interior = false; int gx = 0, gz = 0; float ox = 0, oz = 0, cs = 1; std::vector<float> hg; std::vector<u32> gc; std::vector<u8> gm; // hauteurs, couleurs, matières
    std::vector<u8> pack() const; bool unpack(const u8* d, size_t n);
};
struct World : ZoneFile {
    ZoneDef def; Sky look; std::vector<Chunk> chunks; bool sky3d = true, arena = false, clos = false; std::vector<Porte> portes; u32 seed = 1; std::string err;
    bool load(Renderer* r, const std::string& data, const ZoneDef& z, const std::string& file, float density); void destroy(Renderer* r);
    void draw(FrameData& f, vec3 eye, vec3 focus, float viewD, float shadowR, int detail) const;
    float dist(float x, float z) const; // <0 : à l'intérieur de la zone praticable
    float ground0(float x, float z) const; float height(float x, float z) const; vec3 ground(float x, float z) const { return {x, height(x, z), z}; }
    void collide(vec3& p, float rad) const; float slope(float x, float z) const; bool canStep(vec3 a, vec3 b) const; void carte(int S, std::vector<u8>& px, vec2& org, float& ech) const; float walk(vec3& p, vec3 d, float rad) const; // déplacement au sol : pentes raides et vides infranchissables
    vec2 locate(const std::string& at) const; struct Guide { int nx = 0, nz = 0; float x0 = 0, z0 = 0; std::vector<int> suite; /* case suivante vers le but, -1 : hors d'atteinte */ bool vers(vec3 p, float loin, vec2& r) const; }; Guide guide(vec3 but) const; std::vector<u8> flood(vec3 from, int& nx, int& nz, float& x0, float& z0) const; bool reach(const std::vector<u8>& f, int nx, int nz, float x0, float z0, vec3 p, float r = 1.3f) const;
};
std::string zoneFile(const ZoneDef& z, int floor, bool arena); const Prop& decor(Renderer* r, const std::string& data, const std::string& name); void decorClear(Renderer* r);
Sky skyOf(int k); void fermerLieu(World& w, std::vector<MeshData>& murs); // lieux fermés (interieur.cpp)
