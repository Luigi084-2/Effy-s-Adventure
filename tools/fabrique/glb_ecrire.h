#pragma once
#include "mesh.h"
struct GlbOut { const MeshData* m; const std::vector<u32>* lod = nullptr; std::vector<GlbNode> joints; std::string extras; std::vector<u8> albedo, normal; /* fichiers jpg/png */ bool skinned = false, wind = false; std::string name; };
bool ecrireGlb(const std::string& path, const GlbOut& g);
