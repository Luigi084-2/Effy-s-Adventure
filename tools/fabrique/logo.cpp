// Logo du studio RezoPC : le fichier STL devient un modèle du jeu, centré, 5 unités de large, lettres violettes et manchot blanc.
#include "fabrique.h"
#include "glb_ecrire.h"
#include <cstdio>
#include <cstring>
#include <map>
void fabriquerLogo(const std::string& stl, const std::string& data) {
    FILE* f = fopen(stl.c_str(), "rb"); if (!f) { fprintf(stderr, "logo introuvable : %s\n", stl.c_str()); return; }
    char tete[80]; u32 n = 0; std::vector<vec3> P; if (fread(tete, 1, 80, f) == 80 && fread(&n, 4, 1, f) == 1) for (u32 i = 0; i < n; i++) { float t[12]; unsigned short a; if (fread(t, 4, 12, f) != 12 || fread(&a, 2, 1, f) != 1) break; for (int k = 1; k < 4; k++) P.push_back({t[k * 3], t[k * 3 + 1], t[k * 3 + 2]}); }
    fclose(f); if (P.empty()) return; vec3 lo = P[0], hi = P[0]; for (auto& p : P) { lo = {std::min(lo.x, p.x), std::min(lo.y, p.y), std::min(lo.z, p.z)}; hi = {std::max(hi.x, p.x), std::max(hi.y, p.y), std::max(hi.z, p.z)}; }
    float s = 5 / (hi.x - lo.x); vec3 c = (lo + hi) * .5f; float lim = 242; // entre le « C » et le manchot
    auto cle = [](vec3 p) { char b[64]; snprintf(b, sizeof b, "%.3f %.3f %.3f", p.x, p.y, p.z); return std::string(b); }; std::map<std::string, std::vector<vec3>> N; // normales pondérées : lisses sur les courbes, vives aux arêtes
    std::vector<vec3> fn; for (size_t i = 0; i + 2 < P.size(); i += 3) { vec3 k = cross(P[i + 1] - P[i], P[i + 2] - P[i]); fn.push_back(k); for (int j = 0; j < 3; j++) N[cle(P[i + j])].push_back(k); }
    MeshData m; for (size_t i = 0; i + 2 < P.size(); i += 3) { vec3 k = fn[i / 3]; if (len(k) < 1e-9f) continue; vec3 u = norm(k); bool lettre = (P[i].x + P[i + 1].x + P[i + 2].x) / 3 < lim; for (int j = 0; j < 3; j++) { vec3 q{}; for (auto& o : N[cle(P[i + j])]) if (len(o) > 1e-9f && dot(norm(o), u) > .80f) q += o; Vtx v{}; v.p = (P[i + j] - c) * s; v.n = norm(q); v.col = rgba(hex(lettre ? 0x7d2be0 : 0xf6f7fb), 0); v.mat = M_GLOSS; m.i.push_back(u32(m.v.size())); m.v.push_back(v); } }
    GlbOut o; o.m = &m; o.name = "logo_rezopc"; ecrireGlb(data + "/modeles/objets/logo_rezopc.glb", o); printf("logo : %zu triangles\n", m.i.size() / 3);
}
