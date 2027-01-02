// Personnages et ennemis : squelette, maillage généré, animations procédurales (pieds posés au sol).
#pragma once
#include "mesh.h"
#include <string>
#include <functional>
enum class Rig { Biped, Quad, Insect, Serpent };
enum class Act { None, Attack, Shoot, Cast, Hit, KO, Victory, Defend, Talk, Item, Rise };
struct Model {
    std::string id; Rig rig = Rig::Biped; int mesh = -1, n = 0; int parent[BONES]; vec3 rest[BONES]; float height = 1.3f, radius = .35f, scale = 1;
    float l1 = 0, l2 = 0, hipY = 0, ankle = 0; bool sword = false, gun = false, ape = false, wings = false, cobra = false, tailSting = false, claws = false; float legSpan = 0, segLen = 0; int nseg = 0; vec3 headC; MeshData cpu; std::vector<u32> lod; int tex = 0, meshLow = -1; // lod : triangles allégés
};
struct Anim {
    float assis = 0, assisV = 0, leve = 0, leveV = 0; /* tête levée vers le ciel */ /* demandé, atteint */ bool siege = false; /* dans un fauteuil, et non par terre */ float t = 0, phase = 0, speed = 0, spd = 0, walk = 0, blink = 0, nextBlink = 2; Act act = Act::None; float actT = 0, actLen = 1; float look = 0, lagX = 0, lagZ = 0, turn = 0, prevYaw = 0; bool armed = false, ready = false, talking = false, happy = false; int variant = 0; float hurt = 0; vec3 hop; bool hold = false; float climbSp = .27f, climbY = 1.17f; float climb = 0, climbPh = 0, still = 0, lookT = 0, nextLook = 1; int fid = 0; float fidT = -1, nextFid = 3;
    void play(Act a, float len, int var = 0) { act = a; actT = 0; actLen = len; variant = var; hold = false; }
    void update(const Model& m, float dt, float yaw);
};
struct PoseOut { mat4 weapon; vec3 head, center; int face = 0; };
void poseModel(const Model& m, const Anim& a, mat4 world, std::vector<vec4>& bones, PoseOut& out); // ajoute BONES*3 vec4
bool loadModel(Model& m, const std::string& glb, Images* img, std::string& err); // lit un modèle GLB et son squelette
Model makeModel(const std::string& id, float detail); // (outil fabrique) ids : effy belle maurice vicky fox crados, pnj:*, monstre:*

