// Génération d'images : mouvements entre deux images calculées, et cadence d'affichage. Commun à Vulkan et OpenGL.
#include "renderer.h"
#include <SDL3/SDL_timer.h>
#include <cstring>
bool Motion::update(FrameData& f) {
    vec3 e{f.u.cam.x, f.u.cam.y, f.u.cam.z}; vec4 a = f.u.ivp.mul(vec4(0, 0, 1, 1)); vec3 d = norm(vec3{a.x / a.w, a.y / a.w, a.z / a.w} - e); dt = f.u.cam.w - t;
    bool link = ok && f.sky && len(e - eye) < 2.5f && dot(d, dir) > .80f && dt >= 0 && dt < .3f; f.u.pvp = link ? vp : f.u.vp; if (!link) dt = 0;
    prev.resize(f.draws.size()); prevBone.assign(f.bones.size() / (BONES * 3), -1);
    if (link) for (size_t i = 0; i < f.draws.size(); i++) {
        auto& x = f.draws[i]; prev[i] = x.model; if (!moves(x)) continue; auto it = last.find(x.mesh); if (it == last.end()) continue; float best = 2.25f; const D* b = nullptr; // plus de 1,5 m : ce n'est pas le même
        for (auto& p : it->second) { if (x.bone < 0 && !memcmp(p.m.m, x.model.m, sizeof p.m.m)) { b = nullptr; break; } vec3 q{p.m.m[12] - x.model.m[12], p.m.m[13] - x.model.m[13], p.m.m[14] - x.model.m[14]}; float l = dot(q, q); if (l < best) { best = l; b = &p; } }
        if (b) { prev[i] = b->m; if (x.bone >= 0 && x.bone < int(prevBone.size())) prevBone[x.bone] = b->bone; }
    }
    for (auto& l : last) l.second.clear(); for (auto& x : f.draws) if (moves(x)) last[x.mesh].push_back({x.model, x.bone});
    std::swap(oldBones, lastBones); lastBones = f.bones; vp = f.u.vp; eye = e; dir = d; t = f.u.cam.w; ok = f.sky; return link;
}
void Pace::begin() { uint64_t n = SDL_GetTicksNS(); if (last) avg += (std::min(double(n - last), 60e6) - avg) * .15; last = n; }
void Pace::wait(int k, int n) { uint64_t now = SDL_GetTicksNS(); if (k <= 1) { first = now; return; } uint64_t w = first + uint64_t(avg * .92 * (k - 1) / n); if (w > now) SDL_DelayPrecise(w - now); }
