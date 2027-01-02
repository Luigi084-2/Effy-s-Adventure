// Petites maths 3D : vecteurs, quaternions, matrices (colonnes d'abord).
#pragma once
#include <cmath>
#include <cstdint>
#include <algorithm>
constexpr float PI = 3.14159265358979f;
using u8 = uint8_t; using u32 = uint32_t; using u16 = uint16_t;
struct vec2 { float x = 0, y = 0; };
struct vec3 {
    float x = 0, y = 0, z = 0;
    vec3 operator+(vec3 b) const { return {x + b.x, y + b.y, z + b.z}; }
    vec3 operator-(vec3 b) const { return {x - b.x, y - b.y, z - b.z}; }
    vec3 operator-() const { return {-x, -y, -z}; }
    vec3 operator*(float s) const { return {x * s, y * s, z * s}; }
    vec3 operator*(vec3 b) const { return {x * b.x, y * b.y, z * b.z}; }
    vec3 operator/(float s) const { return *this * (1.f / s); }
    vec3& operator+=(vec3 b) { x += b.x; y += b.y; z += b.z; return *this; }
};
struct vec4 { float x = 0, y = 0, z = 0, w = 0; vec4() = default; vec4(float a, float b, float c, float d) : x(a), y(b), z(c), w(d) {} vec4(vec3 v, float d) : x(v.x), y(v.y), z(v.z), w(d) {} };
inline vec4 operator*(vec4 a, float k) { return {a.x * k, a.y * k, a.z * k, a.w * k}; }
inline float dot(vec3 a, vec3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline vec3 cross(vec3 a, vec3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline float len(vec3 a) { return std::sqrt(dot(a, a)); }
inline vec3 norm(vec3 a) { float l = len(a); return l > 1e-8f ? a / l : vec3{0, 1, 0}; }
inline float clampf(float v, float a, float b) { return v < a ? a : v > b ? b : v; }
inline float sat(float v) { return clampf(v, 0, 1); }
inline float mix(float a, float b, float t) { return a + (b - a) * t; }
inline vec3 mix(vec3 a, vec3 b, float t) { return a + (b - a) * t; }
inline float smooth(float a, float b, float v) { float t = sat((v - a) / (b - a)); return t * t * (3 - 2 * t); }
inline float wrapPi(float a) { while (a > PI) a -= 2 * PI; while (a < -PI) a += 2 * PI; return a; }
inline float approachAngle(float a, float b, float t) { return a + wrapPi(b - a) * t; }
inline float hash1(u32 n) { n = (n << 13U) ^ n; n = n * (n * n * 15731U + 789221U) + 1376312589U; return float(n & 0x7fffffffU) / float(0x7fffffff); }
struct Rng { u32 s = 1; float f() { s = s * 1664525u + 1013904223u; return float((s >> 8) & 0xffffff) / 16777215.f; } float f(float a, float b) { return a + (b - a) * f(); } int i(int n) { return std::min(n - 1, int(f() * n)); } };

struct quat { float x = 0, y = 0, z = 0, w = 1; };
inline quat operator*(quat a, quat b) {
    return {a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x,
            a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w, a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z};
}
inline quat axisAngle(vec3 a, float r) { float s = std::sin(r / 2); return {a.x * s, a.y * s, a.z * s, std::cos(r / 2)}; }
inline quat rotX(float r) { return axisAngle({1, 0, 0}, r); }
inline quat rotY(float r) { return axisAngle({0, 1, 0}, r); }
inline quat rotZ(float r) { return axisAngle({0, 0, 1}, r); }
inline quat conj(quat q) { return {-q.x, -q.y, -q.z, q.w}; }
inline vec3 rotate(quat q, vec3 v) { vec3 u{q.x, q.y, q.z}; vec3 t = cross(u, v) * 2.f; return v + t * q.w + cross(u, t); }
inline quat nlerp(quat a, quat b, float t) {
    float d = a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w, s = d < 0 ? -1.f : 1.f;
    quat r{a.x + (b.x * s - a.x) * t, a.y + (b.y * s - a.y) * t, a.z + (b.z * s - a.z) * t, a.w + (b.w * s - a.w) * t};
    float l = std::sqrt(r.x * r.x + r.y * r.y + r.z * r.z + r.w * r.w); return {r.x / l, r.y / l, r.z / l, r.w / l};
}
inline quat fromTo(vec3 a, vec3 b) { // rotation la plus courte de a vers b (unitaires)
    float d = dot(a, b); if (d < -0.9999f) return axisAngle(std::fabs(a.x) < .9f ? norm(cross(a, {1, 0, 0})) : vec3{0, 1, 0}, PI);
    vec3 c = cross(a, b); quat q{c.x, c.y, c.z, 1 + d}; float l = std::sqrt(dot(c, c) + q.w * q.w); return {q.x / l, q.y / l, q.z / l, q.w / l};
}
struct mat4 {
    float m[16] = {1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1};
    mat4 operator*(const mat4& b) const {
        mat4 r; for (int c = 0; c < 4; c++) for (int i = 0; i < 4; i++) { float s = 0; for (int k = 0; k < 4; k++) s += m[k * 4 + i] * b.m[c * 4 + k]; r.m[c * 4 + i] = s; } return r;
    }
    vec3 point(vec3 p) const { return {m[0] * p.x + m[4] * p.y + m[8] * p.z + m[12], m[1] * p.x + m[5] * p.y + m[9] * p.z + m[13], m[2] * p.x + m[6] * p.y + m[10] * p.z + m[14]}; }
    vec3 dir(vec3 p) const { return {m[0] * p.x + m[4] * p.y + m[8] * p.z, m[1] * p.x + m[5] * p.y + m[9] * p.z, m[2] * p.x + m[6] * p.y + m[10] * p.z}; }
    vec4 mul(vec4 p) const { vec4 r; float* o = &r.x; const float* i = &p.x; for (int k = 0; k < 4; k++) o[k] = m[k] * i[0] + m[4 + k] * i[1] + m[8 + k] * i[2] + m[12 + k] * i[3]; return r; }
    vec3 pos() const { return {m[12], m[13], m[14]}; }
};
inline mat4 trs(vec3 t, quat q = {}, vec3 s = {1, 1, 1}) {
    mat4 r; vec3 x = rotate(q, {s.x, 0, 0}), y = rotate(q, {0, s.y, 0}), z = rotate(q, {0, 0, s.z});
    float v[16] = {x.x, x.y, x.z, 0, y.x, y.y, y.z, 0, z.x, z.y, z.z, 0, t.x, t.y, t.z, 1}; std::copy(v, v + 16, r.m); return r;
}
inline mat4 perspective(float fovy, float aspect, float n, float f) {
    mat4 r; std::fill(r.m, r.m + 16, 0.f); float t = 1 / std::tan(fovy / 2); r.m[0] = t / aspect; r.m[5] = t; r.m[10] = (f + n) / (n - f); r.m[11] = -1; r.m[14] = 2 * f * n / (n - f); return r;
}
inline mat4 ortho(float w, float h, float n, float f) { mat4 r; r.m[0] = 1 / w; r.m[5] = 1 / h; r.m[10] = -2 / (f - n); r.m[14] = -(f + n) / (f - n); return r; }
inline mat4 lookAt(vec3 e, vec3 c, vec3 up) {
    vec3 f = norm(c - e), s = norm(cross(f, up)), u = cross(s, f); mat4 r;
    float v[16] = {s.x, u.x, -f.x, 0, s.y, u.y, -f.y, 0, s.z, u.z, -f.z, 0, -dot(s, e), -dot(u, e), dot(f, e), 1}; std::copy(v, v + 16, r.m); return r;
}
inline mat4 inverse(const mat4& a) {
    double t[4][8]; for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) { t[i][j] = a.m[j * 4 + i]; t[i][j + 4] = i == j; }
    for (int i = 0; i < 4; i++) { int p = i; for (int k = i + 1; k < 4; k++) if (std::fabs(t[k][i]) > std::fabs(t[p][i])) p = k; for (int j = 0; j < 8; j++) std::swap(t[i][j], t[p][j]);
        double d = t[i][i]; if (std::fabs(d) < 1e-20) return {}; for (int j = 0; j < 8; j++) t[i][j] /= d; for (int k = 0; k < 4; k++) if (k != i) { double f = t[k][i]; for (int j = 0; j < 8; j++) t[k][j] -= f * t[i][j]; } }
    mat4 r; for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) r.m[j * 4 + i] = float(t[i][j + 4]); return r;
}
