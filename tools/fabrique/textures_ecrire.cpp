// Écrit les textures de la bibliothèque : couleur (jpg, ou png s'il y a de la transparence) et relief.
#include "fabrique.h"
#include "../../third_party/stb_image_write.h"
#include <filesystem>
#include <cstdio>
void fabriquerTextures(const std::string& data) {
    std::string d = data + "/textures/"; std::filesystem::create_directories(d); int n = gTex.size; auto& m = gTex.mips[0]; static const float K[24] = {0, 5, 7, 11, 7, 9, 9, 3, 11, 9, 2, 4, 6, 7, 0, 0, 6, 7, 1, 10, 4, 0, 0, 0}; size_t tot = 0; for (int L = 0; L < gTex.layers; L++) { const u8* p = &m[size_t(L) * n * n * 4]; bool al = L >= 24 || L == M_SPOTS || L == M_TABBY || L == M_WINDOW; std::string nm = L >= 24 ? "visage" + std::to_string((L - 24) / 3) + (const char*[]){"_neutre", "_ferme", "_joie"}[(L - 24) % 3] : MAT_NAMES[L]; std::string f = d + nm + (al ? ".png" : ".jpg"); if (al) stbi_write_png(f.c_str(), n, n, 4, p, n * 4); else stbi_write_jpg(f.c_str(), n, n, 4, p, 90); tot += std::filesystem::file_size(f);
        if (L < 24 && K[L] > 0) { std::vector<u8> o(size_t(n) * n * 3); auto h = [&](int x, int y) { const u8* q = p + (size_t((y + n) % n) * n + (x + n) % n) * 4; return (q[0] + q[1] + q[2]) / 765.f; }; for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { float dx = 0, dy = 0; for (int r = 1; r <= 4; r *= 2) { dx += (h(x + r, y) - h(x - r, y)) / r; dy += (h(x, y + r) - h(x, y - r)) / r; } vec3 v = norm({-dx * K[L] * .5f, -dy * K[L] * .5f, 1}); u8* q = &o[(size_t(y) * n + x) * 3]; q[0] = u8((v.x * .5f + .5f) * 255 + .5f); q[1] = u8((v.y * .5f + .5f) * 255 + .5f); q[2] = u8((v.z * .5f + .5f) * 255 + .5f); } f = d + nm + "_relief.jpg"; stbi_write_jpg(f.c_str(), n, n, 3, o.data(), 88); tot += std::filesystem::file_size(f); } } printf("textures : %.1f Mo\n", tot / 1e6);
}
