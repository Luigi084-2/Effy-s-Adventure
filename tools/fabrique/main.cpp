#include "fabrique.h"
#include <SDL3/SDL.h>
#include <cstdio>
#include <set>
#include <filesystem>
#define STB_IMAGE_WRITE_IMPLEMENTATION
#include "../../third_party/stb_image_write.h"
namespace fs = std::filesystem;
static void modeles(const std::string& data, const std::string& filtre) {
    std::vector<std::pair<std::string, int>> l; for (auto& c : CHARS) l.push_back({c.id, 0}); l.push_back({"crados", 1}); std::set<std::string> vu; for (auto& z : GD.zones) for (auto& n : z.second.npcs) if (vu.insert(n.model).second && modelFile(n.model).rfind("habitants", 0) == 0) l.push_back({n.model, 2}); for (auto c : {"pnj:a", "pnj:b", "pnj:c", "pnj:d", "pnj:e", "pnj:f", "pnj:g", "pnj:h", "pnj:k", "pnj:l", "pnj:m", "pnj:n", "pnj:o", "pnj:q", "alien:1", "bete:lapin", "bete:sanglier", "bete:oiseau", "crados:sans"}) if (vu.insert(c).second) l.push_back({c, 2}); vu.insert("crados"); for (auto& e : enemies()) if (vu.insert(e.shape).second) l.push_back({e.shape, e.boss ? 1 : 3});
    size_t tot = 0; for (auto& e : l) { std::string f = modelFile(e.first); if (filtre == "nouveaux" ? fs::exists(data + "/modeles/" + f) : !filtre.empty() && f.find(filtre) == std::string::npos) continue; auto t0 = SDL_GetTicks(); gBlobs.clear(); gGroup.clear(); static const float D[4] = {.62f, .85f, .75f, .8f}; static const int TS[4] = {2048, 2048, 1024, 1024}, TR[4] = {17000, 15000, 9000, 7500}; Model m = makeModel(e.first, D[e.second]); std::string p = data + "/modeles/" + f, info; fs::create_directories(fs::path(p).parent_path()); bool ok = cuire(m, p, TS[e.second], TR[e.second], info); printf("%-30s %s  %.1f s%s\n", f.c_str(), info.c_str(), (SDL_GetTicks() - t0) / 1000., ok ? "" : "  ÉCHEC"); fflush(stdout); if (ok) tot += fs::file_size(p); } printf("modèles : %.1f Mo\n", tot / 1e6);
}
int main(int c, char** v) {
    std::string quoi = c > 1 ? v[1] : "tout", data = c > 2 ? v[2] : "data", f = c > 3 ? v[3] : "", err; if (!GD.load(data, err)) { fprintf(stderr, "%s\n", err.c_str()); return 1; } bool t = quoi == "tout"; if (t || quoi == "modeles" || quoi == "textures" || quoi == "decor") gTex = makeTextures(1024);
    if (t || quoi == "textures") fabriquerTextures(data); if (t || quoi == "modeles") modeles(data, f); if (t || quoi == "objets") fabriquerObjets(data); if (quoi == "logo") fabriquerLogo(f.empty() ? "tools/fabrique/logo/RezoPC_Logo.stl" : f, data); if (t || quoi == "decor") fabriquerDecor(data); if (t || quoi == "sons") fabriquerSons(data); if (t || quoi == "zones" || quoi == "verif") if (!fabriquerZones(data, f, quoi == "verif")) return 2; return 0;
}
