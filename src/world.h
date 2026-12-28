// Zones : terrain, décor, collisions, lieux (portes, coffres, points de passage).
#pragma once
#include "renderer.h"
#include "meshgen.h"
#include "data.h"
struct Capsule { vec2 a, b; float r; };
struct Collider { float x, z, r; };
struct Chunk { int mesh; vec3 lo, hi; bool noShadow; };
struct Light { vec3 p; float r; vec3 c; };
struct Sky { vec3 sunDir, sunCol, ambUp, ambDn, fog, top, hor, mount; float fogD, clouds, stars, mountH, windows; };
struct World {
    ZoneDef def; Sky sky; std::vector<Capsule> path; std::vector<vec2> mainNodes, branchEnds, freeSpots; std::vector<Collider> col; std::vector<Chunk> chunks; std::vector<Light> lights; bool sky3d = true; int arenaFloor = 0;
    vec2 entryPos, exitPos; float entryYaw = 0, exitYaw = 0; vec2 shipPos; bool hasShip = false; std::vector<vec3> spinners; float detail = 1, dens = 1; bool interior = false; bool arena = false;
    void build(Renderer& r, const ZoneDef& z, float density, bool arenaOnly); void destroy(Renderer& r);
    float dist(float x, float z) const; // <0 : à l'intérieur de la zone praticable
    float height(float x, float z) const; vec3 ground(float x, float z) const { return {x, height(x, z), z}; }
    void collide(vec3& p, float rad) const; vec2 locate(const std::string& at) const; float baseH(float x, float z) const;
    uint32_t seed = 1; std::vector<float> hg; int gx = 0, gz = 0; float ox = 0, oz = 0, cs = 1;
};
