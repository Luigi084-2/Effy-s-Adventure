#include "meshgen.h"
std::vector<Blob> gBlobs; std::vector<int> gGroup;
float sdf(const Part& s, vec3 p) {
    if (s.type == 0) { vec3 pa = p - s.a, ba = s.b - s.a; float h = sat(dot(pa, ba) / std::max(1e-9f, dot(ba, ba))); return len(pa - ba * h) - mix(s.r1, s.r2, h); }
    vec3 q = rotate(conj(s.q), p - s.a);
    if (s.type == 1) { vec3 r = s.rad; float k0 = len({q.x / r.x, q.y / r.y, q.z / r.z}), k1 = len({q.x / (r.x * r.x), q.y / (r.y * r.y), q.z / (r.z * r.z)}); return k1 < 1e-6f ? -std::min({r.x, r.y, r.z}) : k0 * (k0 - 1) / k1; }
    vec3 d{std::fabs(q.x) - s.rad.x + s.r1, std::fabs(q.y) - s.rad.y + s.r1, std::fabs(q.z) - s.rad.z + s.r1}; return len({std::max(d.x, 0.f), std::max(d.y, 0.f), std::max(d.z, 0.f)}) + std::min(std::max({d.x, d.y, d.z}), 0.f) - s.r1;
}
void bounds(const Part& s, vec3& lo, vec3& hi) {
    if (s.type == 0) { float r = std::max(s.r1, s.r2); lo = {std::min(s.a.x, s.b.x) - r, std::min(s.a.y, s.b.y) - r, std::min(s.a.z, s.b.z) - r}; hi = {std::max(s.a.x, s.b.x) + r, std::max(s.a.y, s.b.y) + r, std::max(s.a.z, s.b.z) + r}; }
    else { vec3 x = rotate(s.q, {s.rad.x, 0, 0}), y = rotate(s.q, {0, s.rad.y, 0}), z = rotate(s.q, {0, 0, s.rad.z}); vec3 e{std::fabs(x.x) + std::fabs(y.x) + std::fabs(z.x), std::fabs(x.y) + std::fabs(y.y) + std::fabs(z.y), std::fabs(x.z) + std::fabs(y.z) + std::fabs(z.z)}; lo = s.a - e; hi = s.a + e; }
}
void Blob::build(MeshData& out, float detail) const {
    if (p.empty()) return; gBlobs.push_back(*this); gGroup.resize(out.v.size(), -1); float c = cell * detail; vec3 lo{1e9f, 1e9f, 1e9f}, hi{-1e9f, -1e9f, -1e9f};
    for (auto& s : p) if (!s.sub) { vec3 a, b; bounds(s, a, b); lo = {std::min(lo.x, a.x), std::min(lo.y, a.y), std::min(lo.z, a.z)}; hi = {std::max(hi.x, b.x), std::max(hi.y, b.y), std::max(hi.z, b.z)}; }
    float mg = c * 3 + k * .5f; lo = lo - vec3{mg, mg, mg}; hi = hi + vec3{mg, mg, mg}; int nx = int((hi.x - lo.x) / c) + 2, ny = int((hi.y - lo.y) / c) + 2, nz = int((hi.z - lo.z) / c) + 2;
    std::vector<float> g(size_t(nx) * ny * nz, .5f); auto id = [&](int x, int y, int z) { return size_t(z) * nx * ny + size_t(y) * nx + x; };
    for (auto& s : p) { vec3 a, b; bounds(s, a, b); float m2 = k + c * 2.5f; int x0 = std::max(0, int((a.x - m2 - lo.x) / c)), x1 = std::min(nx - 1, int((b.x + m2 - lo.x) / c) + 1), y0 = std::max(0, int((a.y - m2 - lo.y) / c)), y1 = std::min(ny - 1, int((b.y + m2 - lo.y) / c) + 1), z0 = std::max(0, int((a.z - m2 - lo.z) / c)), z1 = std::min(nz - 1, int((b.z + m2 - lo.z) / c) + 1);
        for (int z = z0; z <= z1; z++) for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) { float d = sdf(s, lo + vec3{x * c, y * c, z * c}); float& e = g[id(x, y, z)]; if (s.sub) { float h = std::max(k - std::fabs(e + d), 0.f) / k; e = std::max(e, -d) + h * h * k * .25f; } else { float h = std::max(k - std::fabs(e - d), 0.f) / k; e = std::min(e, d) - h * h * k * .25f; } } }
    std::vector<int> vi(g.size(), -1); auto G = [&](int x, int y, int z) { return g[id(std::min(std::max(x, 0), nx - 1), std::min(std::max(y, 0), ny - 1), std::min(std::max(z, 0), nz - 1))]; };
    for (int z = 0; z < nz - 1; z++) for (int y = 0; y < ny - 1; y++) for (int x = 0; x < nx - 1; x++) {
        float d[8]; int in = 0; for (int i = 0; i < 8; i++) { d[i] = g[id(x + (i & 1), y + (i >> 1 & 1), z + (i >> 2))]; in += d[i] < 0; } if (in == 0 || in == 8) continue;
        vec3 s; int n = 0; static const int E[12][2] = {{0, 1}, {2, 3}, {4, 5}, {6, 7}, {0, 2}, {1, 3}, {4, 6}, {5, 7}, {0, 4}, {1, 5}, {2, 6}, {3, 7}};
        for (auto& e : E) if ((d[e[0]] < 0) != (d[e[1]] < 0)) { float t = d[e[0]] / (d[e[0]] - d[e[1]]); vec3 a{float(e[0] & 1), float(e[0] >> 1 & 1), float(e[0] >> 2)}, b{float(e[1] & 1), float(e[1] >> 1 & 1), float(e[1] >> 2)}; s += mix(a, b, t); n++; }
        s = s / float(n); vec3 q = lo + (vec3{float(x), float(y), float(z)} + s) * c; auto gr = [&](int X, int Y, int Z) { return vec3{G(X + 1, Y, Z) - G(X - 1, Y, Z), G(X, Y + 1, Z) - G(X, Y - 1, Z), G(X, Y, Z + 1) - G(X, Y, Z - 1)}; };
        vec3 nn; for (int i = 0; i < 8; i++) { float w = ((i & 1) ? s.x : 1 - s.x) * ((i >> 1 & 1) ? s.y : 1 - s.y) * ((i >> 2) ? s.z : 1 - s.z); nn += gr(x + (i & 1), y + (i >> 1 & 1), z + (i >> 2)) * w; }
        float bw[BONES] = {}; vec3 col; float cw = 0, best = 1e9f; for (auto& o : p) if (!o.sub) best = std::min(best, sdf(o, q));
        for (auto& o : p) if (!o.sub) { float e = sdf(o, q) - best; if (e > .12f) continue; float w = std::exp(-e * 45.f); bw[o.bone] += w; float w2 = std::exp(-e * 160.f); col += o.col * w2; cw += w2; }
        Vtx v; v.p = q; v.n = norm(nn); v.col = rgba(col / cw, em); v.mat = mat; float tot = 0; int bi[4]; float bv[4]; for (int i = 0; i < 4; i++) { int m = 0; for (int j = 1; j < BONES; j++) if (bw[j] > bw[m]) m = j; bi[i] = m; bv[i] = bw[m]; tot += bw[m]; bw[m] = 0; }
        int sum = 0; for (int i = 3; i >= 0; i--) { v.b[i] = u8(bi[i]); int w = i ? int(bv[i] / tot * 255 + .5f) : 255 - sum; v.w[i] = u8(w); sum += w; }
        vi[id(x, y, z)] = int(out.v.size()); out.v.push_back(v); }
    for (int z = 1; z < nz - 1; z++) for (int y = 1; y < ny - 1; y++) for (int x = 1; x < nx - 1; x++) { bool a = g[id(x, y, z)] < 0;
        auto Q = [&](int i, int j, int k2, int l, bool f) { if (i < 0 || j < 0 || k2 < 0 || l < 0) return; u32 A = i, B = j, C = k2, D = l; if (f) out.i.insert(out.i.end(), {A, B, C, A, C, D}); else out.i.insert(out.i.end(), {A, C, B, A, D, C}); };
        if (a != (g[id(x + 1, y, z)] < 0)) Q(vi[id(x, y - 1, z - 1)], vi[id(x, y, z - 1)], vi[id(x, y, z)], vi[id(x, y - 1, z)], a);
        if (a != (g[id(x, y + 1, z)] < 0)) Q(vi[id(x - 1, y, z - 1)], vi[id(x - 1, y, z)], vi[id(x, y, z)], vi[id(x, y, z - 1)], a);
        if (a != (g[id(x, y, z + 1)] < 0)) Q(vi[id(x - 1, y - 1, z)], vi[id(x, y - 1, z)], vi[id(x, y, z)], vi[id(x - 1, y, z)], a); }
    gGroup.resize(out.v.size(), int(gBlobs.size()) - 1);
}
// ---- formes simples
u32 Geo::vert(vec3 p, vec3 n, vec3 c) { Vtx v; v.p = T.point(p); v.n = norm(T.dir(n)); v.col = rgba(c, em); v.mat = mat; v.b[0] = v.b[1] = v.b[2] = v.b[3] = u8(bone); v.w[0] = bone >= 0 && sway == 0 ? 255 : u8(sat(sway) * 255); v.w[1] = v.w[2] = v.w[3] = 0; m.v.push_back(v); return u32(m.v.size()) - 1; }
void Geo::quad(vec3 a, vec3 b, vec3 c, vec3 d) { vec3 n = norm(cross(b - a, c - a)); u32 i = vert(a, n); vert(b, n); vert(c, n); vert(d, n); tri(i, i + 1, i + 2); tri(i, i + 2, i + 3); }
void Geo::box(vec3 c, vec3 h) {
    vec3 p[8]; for (int i = 0; i < 8; i++) p[i] = c + vec3{(i & 1) ? h.x : -h.x, (i & 2) ? h.y : -h.y, (i & 4) ? h.z : -h.z};
    quad(p[4], p[5], p[7], p[6]); quad(p[1], p[0], p[2], p[3]); quad(p[5], p[1], p[3], p[7]); quad(p[0], p[4], p[6], p[2]); quad(p[6], p[7], p[3], p[2]); quad(p[0], p[1], p[5], p[4]);
}
void Geo::cyl(vec3 a, vec3 b, float r1, float r2, int n, bool caps) {
    vec3 d = norm(b - a), u = norm(std::fabs(d.y) < .9f ? cross(d, {0, 1, 0}) : cross(d, {1, 0, 0})), w = cross(d, u); float L = len(b - a), sl = (r1 - r2) / std::max(L, 1e-5f); u32 s = u32(m.v.size());
    for (int i = 0; i <= n; i++) { float t = i * 2 * PI / n; vec3 o = u * std::cos(t) + w * std::sin(t); vec3 nn = norm(o + d * sl); vert(a + o * r1, nn); vert(b + o * r2, nn); }
    for (int i = 0; i < n; i++) { u32 k = s + i * 2; tri(k, k + 2, k + 1); tri(k + 1, k + 2, k + 3); }
    if (caps) for (int e = 0; e < 2; e++) { float r = e ? r2 : r1; if (r < 1e-4f) continue; vec3 c = e ? b : a, nn = e ? d : -d; u32 k = vert(c, nn); for (int i = 0; i <= n; i++) { float t = i * 2 * PI / n; vert(c + (u * std::cos(t) + w * std::sin(t)) * r, nn); } for (int i = 0; i < n; i++) e ? tri(k, k + 1 + i, k + 2 + i) : tri(k, k + 2 + i, k + 1 + i); }
}
void Geo::sphere(vec3 c, vec3 r, int n) {
    int h = std::max(3, n * 2 / 3); u32 s = u32(m.v.size()); for (int y = 0; y <= h; y++) for (int x = 0; x <= n; x++) { float a = y * PI / h, b = x * 2 * PI / n; vec3 d{std::sin(a) * std::cos(b), std::cos(a), std::sin(a) * std::sin(b)}; vert(c + d * r, norm({d.x / r.x, d.y / r.y, d.z / r.z})); }
    for (int y = 0; y < h; y++) for (int x = 0; x < n; x++) { u32 a = s + y * (n + 1) + x, b = a + n + 1; tri(a, a + 1, b); tri(b, a + 1, b + 1); }
}
void Geo::prism(vec3 c, vec3 h) { // faîtage selon x
    vec3 a = c + vec3{-h.x, 0, h.z}, b = c + vec3{h.x, 0, h.z}, d = c + vec3{h.x, 0, -h.z}, e = c + vec3{-h.x, 0, -h.z}, t1 = c + vec3{-h.x, h.y, 0}, t2 = c + vec3{h.x, h.y, 0};
    quad(a, b, t2, t1); quad(d, e, t1, t2); vec3 n = {1, 0, 0}; u32 i = vert(b, n); vert(d, n); vert(t2, n); tri(i, i + 1, i + 2); i = vert(e, -n); vert(a, -n); vert(t1, -n); tri(i, i + 1, i + 2); quad(e, d, b, a);
}
void Geo::torus(vec3 c, vec3 ax, float R, float r, int n, int k) {
    vec3 d = norm(ax), u = norm(std::fabs(d.y) < .9f ? cross(d, {0, 1, 0}) : cross(d, {1, 0, 0})), w = cross(d, u); u32 s = u32(m.v.size());
    for (int i = 0; i <= n; i++) { float a = i * 2 * PI / n; vec3 o = u * std::cos(a) + w * std::sin(a); for (int j = 0; j <= k; j++) { float b = j * 2 * PI / k; vec3 nn = o * std::cos(b) + d * std::sin(b); vert(c + o * R + nn * r, nn); } }
    for (int i = 0; i < n; i++) for (int j = 0; j < k; j++) { u32 a = s + i * (k + 1) + j, b = a + k + 1; tri(a, b, a + 1); tri(b, b + 1, a + 1); }
}
static float bump(vec3 d, u32 s) { float v = 0; for (int i = 0; i < 5; i++) { vec3 a = norm({hash1(s + i * 7) - .5f, hash1(s + i * 7 + 1) - .5f, hash1(s + i * 7 + 2) - .5f}); v += std::sin(dot(d, a) * (3.f + i * 1.3f) + hash1(s + i * 7 + 3) * 6) / (1 + i * .5f); } return v * .35f; }
void Geo::rock(vec3 c, vec3 r, u32 seed, int n) { // facettes
    int h = std::max(4, n * 2 / 3); auto P = [&](int y, int x) { float a = y * PI / h, b = (x % n) * 2 * PI / n; vec3 d{std::sin(a) * std::cos(b), std::cos(a), std::sin(a) * std::sin(b)}; return c + d * r * (1 + .32f * bump(d, seed)); };
    for (int y = 0; y < h; y++) for (int x = 0; x < n; x++) { vec3 a = P(y, x), b = P(y, x + 1), d = P(y + 1, x), e = P(y + 1, x + 1); vec3 n1 = norm(cross(e - a, d - a) + cross(b - a, e - a)) ; u32 i = vert(a, n1); vert(b, n1); vert(e, n1); vert(d, n1); if (y) tri(i, i + 1, i + 2); if (y < h - 1) tri(i, i + 2, i + 3); else tri(i, i + 1, i + 3); }
}
void Geo::leafBall(vec3 c, vec3 r, u32 seed, int n) { // boule de feuillage lissée, plus claire en haut
    int h = std::max(4, n * 2 / 3); u32 s = u32(m.v.size()); for (int y = 0; y <= h; y++) for (int x = 0; x <= n; x++) { float a = y * PI / h, b = (x % n) * 2 * PI / n; vec3 d{std::sin(a) * std::cos(b), std::cos(a), std::sin(a) * std::sin(b)}; float k = bump(d, seed); vert(c + d * r * (1 + .28f * k), norm(d + vec3{0, .25f, 0}), col * (0.72f + .3f * (d.y * .5f + .5f) + .10f * k)); }
    for (int y = 0; y < h; y++) for (int x = 0; x < n; x++) { u32 a = s + y * (n + 1) + x, b = a + n + 1; tri(a, a + 1, b); tri(b, a + 1, b + 1); }
}
