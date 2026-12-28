// Outil « fabrique » : produit tous les fichiers de data/ (modèles, textures, décors, zones, sons).
#pragma once
#include "meshgen.h"
#include "glb_ecrire.h"
#include "creature.h"
#include "data.h"
#include "world.h"
extern TexSet gTex; vec4 triTex(int layer, vec3 p, vec3 n);
bool cuire(Model& m, const std::string& path, int texSize, int tris, std::string& info);
MeshData makeWeapon(int style, vec3 blade, vec3 guard);
void fabriquerDecor(const std::string& dir); bool fabriquerZones(const std::string& dir, const std::string& seule, bool verif); void fabriquerSons(const std::string& dir); void fabriquerTextures(const std::string& dir); void fabriquerObjets(const std::string& dir);
std::string fichierModele(const std::string& id); // « pnj:a » -> « pnj_a »
void fabriquerLogo(const std::string& stl, const std::string& data);
