// Textures peintes par le code (herbe, bois, tuiles, tissus…) et visages des personnages.
#include "meshgen.h"
#include <functional>
#include <thread>
#include <atomic>
namespace {
struct Cv { // toile carrée répétable
    int n; std::vector<vec4> p; Cv(int s, vec4 c = {.5f, .5f, .5f, 0}) : n(s), p(size_t(s) * s, c) {}
    void each(std::function<vec4(float, float, vec4)> f) { for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { auto& c = p[size_t(y) * n + x]; c = f((x + .5f) / n, (y + .5f) / n, c); } }
    void shape(vec4 c, std::function<float(float, float)> d) { float aa = .75f / n; for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { float a = smooth(aa, -aa, d((x + .5f) / n, (y + .5f) / n)) * c.w; if (a <= 0) continue; auto& o = p[size_t(y) * n + x]; float na = a + o.w * (1 - a); o = {mix(o.x, c.x, a / na), mix(o.y, c.y, a / na), mix(o.z, c.z, a / na), na}; } }
};
float lat(int x, int y, int per, u32 s) { x = ((x % per) + per) % per; y = ((y % per) + per) % per; return hash1(u32(x * 374761 + y * 668265 + int(s) * 9176)); }
float vn(float u, float v, int per, u32 s) { float x = u * per, y = v * per; int i = int(std::floor(x)), j = int(std::floor(y)); float a = x - i, b = y - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); return mix(mix(lat(i, j, per, s), lat(i + 1, j, per, s), a), mix(lat(i, j + 1, per, s), lat(i + 1, j + 1, per, s), a), b); }
float fbm(float u, float v, int per, u32 s, int oct = 4) { float r = 0, a = .5f, t = 0; for (int i = 0; i < oct; i++) { r += vn(u, v, per << i, s + i) * a; t += a; a *= .5f; } return r / t; }
// cellules de Worley : distance au plus proche, au second, et identifiant
void cell(float u, float v, int per, u32 s, float& d1, float& d2, float& id, float jit = .9f) { float x = u * per, y = v * per; int i = int(std::floor(x)), j = int(std::floor(y)); d1 = d2 = 9; for (int b = -1; b <= 1; b++) for (int a = -1; a <= 1; a++) { float cx = i + a + .5f + (lat(i + a, j + b, per, s) - .5f) * jit - x, cy = j + b + .5f + (lat(i + a, j + b, per, s + 77) - .5f) * jit - y; float d = std::sqrt(cx * cx + cy * cy); if (d < d1) { d2 = d1; d1 = d; id = lat(i + a, j + b, per, s + 33); } else if (d < d2) d2 = d; } }
vec4 G(float v, float a = 0) { return {v, v, v, a}; }

void face(Cv& c, int who, int ex) { // repère : (0,0) centre de la tête, 1 = 0,34 m
    struct F { vec3 iris, brow; float eye; bool lash, beard, stache, wrinkle; } fs[10] = {{hex(0x6b3d1c), hex(0x6a3a22), 1.f, true, false, false, false}, {hex(0x3f7a9c), hex(0x5a4030), .82f, true, false, false, false}, {hex(0x4c6b3a), hex(0xd8d4cc), .72f, false, false, true, true}, {hex(0x2e2018), hex(0x201814), .78f, true, false, false, false}, {hex(0x4a6a80), hex(0x6a4a2a), .76f, false, true, true, false}, {hex(0x35241a), hex(0xc9c6c0), .7f, false, true, true, true}, {hex(0x6a5236), hex(0xc4bcb2), .74f, true, false, false, true}, {hex(0x4a3018), hex(0x2e1e16), .76f, false, true, true, false}, {hex(0x5a4632), hex(0x9a8878), .72f, false, false, false, true}, {hex(0x5e6e48), hex(0x5a4030), .96f, true, false, false, false}};
    F f = fs[who]; vec3 lash = who == 0 ? hex(0x2a140c) : hex(0x1d1512); auto V = [](vec3 v, float a = 1) { return vec4(v, a); };
    for (int s = -1; s <= 1; s += 2) { float ex0 = .5f + s * .178f, ey = .525f, w = .073f * f.eye, h = .098f * f.eye; auto X = [=](float u) { return (u - ex0) * s; };
        c.shape(V(hex(0xff7a6a), who == 0 ? .30f : .18f), [=](float u, float v) { float a = (u - .5f - s * .235f) / .085f, b = (v - .665f) / .048f; return (std::sqrt(a * a + b * b) - 1) * .06f; });
        if (ex == 0) {
            auto eye = [=](float u, float v) { float x = X(u) / w, y = (v - ey) / h; y += x * .10f; return (std::sqrt(x * x * .92f + y * y) - 1) * w; };
            c.shape(V(lash), [=](float u, float v) { return eye(u, v + .008f) - .0085f; }); c.shape(V(hex(0xfffaf4)), eye);
            c.shape(V(f.iris * .55f), [=](float u, float v) { float x = X(u) + .004f, y = v - ey - .006f; return std::max(std::sqrt(x * x * 1.35f + y * y * .82f) - .061f * f.eye, eye(u, v) + .001f); });
            c.shape(V(f.iris * 1.55f), [=](float u, float v) { float x = X(u) + .004f, y = v - ey - .034f; return std::max({std::sqrt(x * x * 1.3f + y * y * 1.1f) - .045f * f.eye, eye(u, v) + .004f}); });
            c.shape(V(hex(0x120a08)), [=](float u, float v) { float x = X(u) + .004f, y = v - ey - .004f; return std::max(std::sqrt(x * x * 1.35f + y * y * .8f) - .031f * f.eye, eye(u, v) + .001f); });
            c.shape(V(hex(0x2a140c), .45f), [=](float u, float v) { return std::max(eye(u, v), v - (ey - h * .55f)); });
            c.shape(V({1, 1, 1}), [=](float u, float v) { float x = u - ex0 + .020f * f.eye, y = v - ey + .036f * f.eye; return std::sqrt(x * x + y * y) - .0165f * f.eye; }); c.shape(V({1, 1, 1}, .85f), [=](float u, float v) { float x = u - ex0 - .022f * f.eye, y = v - ey - .034f * f.eye; return std::sqrt(x * x + y * y) - .008f * f.eye; });
            c.shape(V(lash), [=](float u, float v) { float x = X(u) / w; float y0 = ey - h * std::sqrt(std::max(0.f, 1.f - x * x * .86f)) - .10f * x * h + (x > .8f ? (x - .8f) * .02f : 0); return std::max(std::fabs(v - y0) - (.008f + .006f * sat(x + .3f)), std::fabs(X(u) - .006f) - w * 1.12f); });
        } else { float up = ex == 2 ? -1.f : 1.f; c.shape(V(lash), [=](float u, float v) { float x = X(u) / w; float y0 = ey + .02f + up * h * .38f * (1 - x * x) - (up > 0 ? 0 : -.02f); return std::max(std::fabs(v - y0) - .0095f, std::fabs(X(u)) - w); }); }
        c.shape(V(f.brow, .92f), [=](float u, float v) { float x = X(u) / .082f; float y0 = ey - .150f * (.45f + .55f * f.eye) - .02f * (1 - x * x) - (ex == 2 ? .018f : 0); return std::max(std::fabs(v - y0) - (f.beard || f.wrinkle ? .017f : .0095f) * (1.1f - .45f * sat(x)), std::fabs(X(u) - .006f) - .072f); });
        if (f.wrinkle) c.shape(V(hex(0x8a5a40), .5f), [=](float u, float v) { float x = X(u); return std::max(std::fabs(v - .665f - x * .6f) - .004f, std::fabs(x) - .05f); });
    }
    c.shape(V(hex(0xb5604a), .45f), [](float u, float v) { float x = u - .5f, y = v - .655f; return std::max(std::fabs(y + x * x * 14 * .5f) - .005f, std::fabs(x) - .022f); });
    if (ex == 2) { c.shape(V(hex(0x7a2420)), [](float u, float v) { float x = (u - .5f) / .068f, y = (v - .748f) / .050f; return std::max(std::sqrt(x * x + y * y) - 1, -y - .05f) * .05f; }); c.shape(V(hex(0xe8776a)), [](float u, float v) { float x = (u - .5f) / .040f, y = (v - .788f) / .02f; return (std::sqrt(x * x + y * y) - 1) * .02f; }); }
    else c.shape(V(hex(0x8c3a30)), [](float u, float v) { float x = u - .5f; return std::max(std::fabs(v - .758f + x * x * 5.f) - .0075f, std::fabs(x) - .056f); });
    if (f.stache && who != 7) c.shape(V(f.brow, who == 7 ? .70f : 1.f), [](float u, float v) { float x = std::fabs(u - .5f); return std::max(std::fabs(v - .712f - x * .35f) - (.026f - x * .13f), x - .13f); });
    if (who == 7) for (int k = 0; k < 5; k++) c.shape(V(f.brow, .20f), [k](float u, float v) { float g = k * .012f, x = (u - .5f) / (.150f - g), y = (v - .775f) / (.125f - g); float o = (std::sqrt(x * x + y * y) - 1) * .13f, a = (u - .5f) / .072f, b = (v - .757f) / (.024f + k * .002f); return std::max({o, .690f + g * .5f - v, -(std::sqrt(a * a + b * b) - 1) * .03f}); }); else if (f.beard) c.shape(V(f.brow, who == 7 ? .62f : .9f), [](float u, float v) { float x = (u - .5f) / .30f, y = (v - .62f) / .33f; float o = std::sqrt(x * x + y * y) - 1; float a = (u - .5f) / .115f, b = (v - .742f) / .06f; return std::max({o * .2f, .725f - v - std::fabs(u - .5f) * .55f, -(std::sqrt(a * a + b * b) - 1) * .05f}); });
}
void layer(Cv& c, int L) {
    if (L >= 24) { c = Cv(c.n, {.5f, .3f, .2f, 0}); face(c, (L - 24) / 3, (L - 24) % 3); return; }
    c.each([L](float u, float v, vec4) -> vec4 { float a, b, id = 0; switch (L) {
        case 0: return G(.48f + .04f * vn(u, v, 8, 1));
        case M_GRASS: { float g = fbm(u, v, 6, 3), s = vn(u, v * .34f, 90, 5) * .6f + vn(u + v * .12f, v * .5f, 60, 8) * .4f; float k = .30f + .22f * g + .22f * s; cell(u, v, 14, 9, a, b, id); float fl = id > .93f ? smooth(.14f, .08f, a) : 0; return {mix(k * .96f, .85f, fl), mix(k * 1.06f, .85f, fl), mix(k * .80f, .62f, fl), 0}; }
        case M_DIRT: { cell(u, v, 11, 21, a, b, id); return G(.36f + .20f * fbm(u, v, 5, 11) + (id > .6f ? .10f * smooth(.38f, .2f, a) : 0) + .05f * vn(u, v, 64, 2)); }
        case M_ROCK: { float s = fbm(u, v, 3, 31), w = std::sin((v * 7 + s * 1.6f) * 2 * PI) * .5f + .5f; cell(u + s * .05f, v, 7, 5, a, b, id); return G(.34f + .13f * w * w + .18f * fbm(u, v, 8, 41) - .10f * smooth(.10f, .0f, b - a)); }
        case M_WOOD: { float y = v * 4; int r = int(y); float f = y - r; float g = vn(u * 1.f + r * .37f, f * .9f + r, 1 << 3, 50 + r) * .4f + vn(u * .25f, v, 64, 60) * .35f + .25f * vn(u, v, 24, 6); float e = smooth(0, .05f, f) * smooth(1, .95f, f); return G((.32f + .26f * g + .05f * hash1(r + 9)) * mix(.45f, 1, e)); }
        case M_ROOF: { float y = v * 6; int r = int(y); float f = y - r, x = u * 6 + (r & 1) * .5f; int q = int(std::floor(x)); float g = x - q - .5f; float arc = .72f + .25f * std::sqrt(std::max(0.f, 1 - 4 * g * g)); float sh = f < arc ? mix(.62f, 1.05f, f) : .42f; return G((.42f + .16f * lat(q % 6, r, 6, 4)) * sh * (.92f + .16f * vn(u, v, 40, 7)) * (std::fabs(g) > .47f && f < arc ? .7f : 1)); }
        case M_BRICK: { float y = v * 6; int r = int(y); float f = y - r, x = u * 3 + (r & 1) * .5f; int q = int(std::floor(x)); float g = x - q; float e = smooth(.0f, .09f, std::min({f, 1 - f, g * 2, (1 - g) * 2})); return G((.40f + .17f * lat(q % 3, r, 6, 8) + .10f * (fbm(u, v, 12, 3) - .5f)) * mix(.62f, 1, e)); }
        case M_PLASTER: return G(.44f + .10f * fbm(u, v, 5, 71) + .03f * vn(u, v, 50, 3));
        case M_BARK: { float s = vn(u, v * .3f + .1f * vn(u, v, 4, 1), 16, 81) * .6f + vn(u, v * .2f, 40, 82) * .4f; return G(.26f + .40f * s * s + .06f); }
        case M_LEAF: { cell(u, v, 9, 91, a, b, id); return G(.30f + .20f * id + .22f * smooth(.55f, .05f, a) - .08f * smooth(.08f, 0, b - a)); }
        case M_FABRIC: { float w = std::sin(u * 48 * PI) * std::sin(v * 48 * PI); return G(.47f + .035f * w + .07f * (fbm(u, v, 6, 101) - .5f)); }
        case M_FUR: { float s = vn(u, v * .25f, 70, 111) * .55f + vn(u, v * .3f, 34, 112) * .45f; return G(.36f + .26f * s); }
        case M_METAL: { float x = u * 2, y = v * 2; float f = std::min({x - std::floor(x), 1 - (x - std::floor(x)), y - std::floor(y), 1 - (y - std::floor(y))}); float r = 0; { float p = x - std::floor(x), q = y - std::floor(y); float dx = std::min(p, 1 - p) - .09f, dy = std::min(q, 1 - q) - .09f; r = smooth(.026f, .016f, std::sqrt(dx * dx + dy * dy)); } return G((.44f + .06f * vn(u * .1f, v, 60, 5) + .06f * fbm(u, v, 4, 12)) * mix(.55f, 1, smooth(.01f, .03f, f)) + r * .12f); }
        case M_SCALE: { float y = v * 10; int r = int(y); float f = y - r, x = u * 10 + (r & 1) * .5f; float g = x - std::floor(x) - .5f; float d = std::sqrt(g * g * 3.2f + (f - .1f) * (f - .1f) * .9f); return G(.34f + .26f * smooth(.95f, .1f, d)); }
        case M_SPOTS: { cell(u + .02f * vn(u, v, 12, 2), v, 9, 121, a, b, id, .75f); float d = (b - a) * .5f; float s = smooth(.10f, .16f, d) * (id > .12f ? 1.f : 0.f); return {.96f, .90f, .78f, s}; }
        case M_TABBY: { float w = std::sin((u * 5 + .7f * fbm(u, v, 4, 6)) * 2 * PI); float p = fbm(u, v, 5, 131, 3); cell(u, v, 6, 17, a, b, id); float st = smooth(.62f, .85f, w * .5f + .5f) * .55f, gr = smooth(.50f, .58f, p) * .85f; vec3 k = mix(hex(0x3a2418), hex(0x8d8f94), sat(gr * 1.3f)); return vec4(k, std::max(st * (1 - gr), gr)); }
        case M_SAND: { float w = std::sin((v * 9 + 1.4f * fbm(u, v, 3, 141)) * 2 * PI) * .5f + .5f; return G(.44f + .07f * w + .06f * fbm(u, v, 9, 142) + .04f * vn(u, v, 90, 3)); }
        case M_PANEL: { float x = u * 3, y = v * 3; float f = std::min({x - std::floor(x), 1 - (x - std::floor(x)), y - std::floor(y), 1 - (y - std::floor(y))}); int q = int(x), r = int(y); return G((.42f + .10f * lat(q, r, 3, 3)) * mix(.5f, 1, smooth(.015f, .04f, f))); }
        case M_SKIN: return G(.485f + .03f * vn(u, v, 20, 151));
        case M_COBBLE: { cell(u, v, 7, 161, a, b, id, .7f); return G((.36f + .2f * id) * mix(.5f, 1.08f, smooth(.02f, .22f, b - a))); }
        case M_WINDOW: { float x = u * 4, y = v * 4; int q = int(x), r = int(y); float fx = x - q, fy = y - r; bool in = fx > .16f && fx < .84f && fy > .18f && fy < .82f; float on = lat(q, r, 4, 171) > .32f ? 1.f : 0.f; return in ? vec4(on > 0 ? mix(vec3{.98f, .86f, .5f}, vec3{.55f, .9f, 1.f}, lat(q, r, 4, 5)) * .9f : vec3{.14f, .2f, .28f}, on) : G(.46f + .05f * vn(u, v, 30, 2)); }
        case M_HEX: { cell(u, v, 6, 181, a, b, id, 0.f); return G(.5f); }
        case M_CLOUD: { float f = fbm(u, v, 4, 191, 5); float w = 0; cell(u + .04f * f, v, 5, 7, a, b, id); w = 1 - a; return G(sat((f - .5f) * 1.25f + .5f) * .62f + w * .36f); }
        default: return G(.5f); } });
}
} // namespace
TexSet makeTextures(int size) {
    TexSet t; t.size = size; t.layers = 24 + 30; for (int s = size; s >= 1; s /= 2) t.mips.emplace_back(size_t(s) * s * 4 * t.layers);
    std::atomic<int> next{0}; auto work = [&] { for (int L; (L = next++) < t.layers;) { Cv c(size); layer(c, L); bool alpha = L >= 24; std::vector<vec4> cur = c.p; int s = size;
        for (size_t m = 0; m < t.mips.size(); m++) { u8* o = &t.mips[m][size_t(s) * s * 4 * L]; for (size_t i = 0; i < cur.size(); i++) { vec4 q = cur[i]; u32 v = rgba(q.x, q.y, q.z, q.w); o[i * 4] = u8(v); o[i * 4 + 1] = u8(v >> 8); o[i * 4 + 2] = u8(v >> 16); o[i * 4 + 3] = u8(v >> 24); }
            if (s == 1) break; std::vector<vec4> n(size_t(s / 2) * (s / 2)); for (int y = 0; y < s / 2; y++) for (int x = 0; x < s / 2; x++) { vec4 r, *k = &r; float wt = 0; for (int j = 0; j < 4; j++) { auto& e = cur[size_t(y * 2 + (j >> 1)) * s + x * 2 + (j & 1)]; float w = alpha ? e.w + .001f : 1; k->x += e.x * w; k->y += e.y * w; k->z += e.z * w; k->w += e.w * .25f; wt += w; } r.x /= wt; r.y /= wt; r.z /= wt; n[size_t(y) * (s / 2) + x] = r; } cur = std::move(n); s /= 2; } } };
    std::vector<std::thread> th; for (unsigned i = 0; i < std::max(1u, std::min(8u, std::thread::hardware_concurrency())); i++) th.emplace_back(work); for (auto& x : th) x.join(); return t;
}
