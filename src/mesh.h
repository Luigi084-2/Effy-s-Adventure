// Maillages et fichiers GLB (glTF binaire, ouvrables dans Blender).
#pragma once
#include "renderer.h"
#include <string>
#include <map>
struct MeshData { std::vector<Vtx> v; std::vector<u32> i; };
enum Mat { M_PLAIN, M_GRASS, M_DIRT, M_ROCK, M_WOOD, M_ROOF, M_BRICK, M_PLASTER, M_BARK, M_LEAF, M_FABRIC, M_FUR, M_METAL, M_SCALE, M_SPOTS, M_TABBY, M_SAND, M_PANEL, M_SKIN, M_COBBLE, M_WINDOW, M_HEX, M_CLOUD, M_GLOSS, M_FACE, M_WATER = 40, M_TEX = 41 };
extern const char* const MAT_NAMES[24]; // noms des matériaux et des fichiers de data/textures
std::string matName(int m); int matFromName(const std::string& n);
struct Image { int w = 0, h = 0; std::vector<u8> px; }; // RGBA
struct Images { Image albedo, normal; };
struct GlbNode { std::string name; int parent = -1; vec3 pos; }; // articulations, positions au repos dans le repère du modèle
struct Glb { MeshData mesh; std::vector<u32> lod; std::vector<GlbNode> joints; std::string extras; Images img; };
bool loadGlb(const std::string& path, Glb& g, bool images, std::string& err);
bool loadImage(const std::string& path, Image& im);
std::vector<std::vector<u8>> mipChain(const Image& im, int maxSize, bool alphaWeighted = false);
