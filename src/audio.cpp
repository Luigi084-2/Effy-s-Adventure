#include "audio.h"
#include "mathx.h"
#include <SDL3/SDL.h>
#include <map>
#include <memory>
#include <mutex>
#include <sstream>
#include <vector>
#define STB_VORBIS_NO_PUSHDATA_API
#define STB_VORBIS_NO_STDIO
#define STB_VORBIS_MAX_CHANNELS 2
#include "stb_vorbis.c"
namespace {
constexpr int SR = 44100;
struct Son { std::vector<float> d; size_t frames() const { return d.size() / 2; } }; // stéréo
struct Flux { // un morceau décodé au fil de l'eau
    std::string id; std::vector<u8> file; stb_vorbis* v = nullptr; float g = 0, tg = 1, sp = 1; unsigned loop = 0; std::vector<float> b; size_t p = 0; bool mort = false; ~Flux() { if (v) stb_vorbis_close(v); }
    bool plein() { if (p + 2 <= b.size()) return true; b.resize(4096 * 2); p = 0; for (int e = 0; e < 3; e++) { int n = stb_vorbis_get_samples_float_interleaved(v, 2, b.data(), int(b.size())); if (n > 0) { b.resize(size_t(n) * 2); return true; } if (!stb_vorbis_seek(v, loop)) stb_vorbis_seek_start(v); } b.clear(); mort = true; return false; } };
struct Voix { const Son* s; double p = 0; float v = 1, rate = 1; };
std::mutex mu; std::string dir; std::map<std::string, Son> fx; std::vector<Voix> voix; AudioVol vol; SDL_AudioStream* stream = nullptr; std::unique_ptr<Flux> cur, old; std::string voulu; std::map<std::string, unsigned> reprise; std::map<std::string, float> boucles;
void SDLCALL cb(void*, SDL_AudioStream* st, int need, int) {
    static std::vector<float> b; int n = need / 8; if (n <= 0) return; b.assign(size_t(n) * 2, 0); std::lock_guard<std::mutex> l(mu); float mg = vol.master * vol.music;
    for (auto* t : {&old, &cur}) if (*t) { auto& f = **t; for (int i = 0; i < n && !f.mort; i++) { if (!f.plein()) break; f.g += clampf(f.tg - f.g, -f.sp / SR, f.sp / SR); b[size_t(i) * 2] += f.b[f.p] * f.g * mg; b[size_t(i) * 2 + 1] += f.b[f.p + 1] * f.g * mg; f.p += 2; } if (t == &old && f.g <= 0) old.reset(); }
    for (size_t k = 0; k < voix.size();) { auto& v = voix[k]; size_t f = v.s->frames(); bool end = false; for (int i = 0; i < n; i++) { size_t p = size_t(v.p); if (p + 1 >= f) { end = true; break; } float u = float(v.p - double(p)); b[size_t(i) * 2] += mix(v.s->d[p * 2], v.s->d[p * 2 + 2], u) * v.v; b[size_t(i) * 2 + 1] += mix(v.s->d[p * 2 + 1], v.s->d[p * 2 + 3], u) * v.v; v.p += v.rate; } if (end) { voix[k] = voix.back(); voix.pop_back(); } else k++; }
    for (auto& x : b) x = clampf(x, -1, 1); SDL_PutAudioStreamData(st, b.data(), n * 8);
}
bool charge(const std::string& f, Son& s) { // .wav ou .ogg, ramené à 44,1 kHz stéréo
    if (f.size() > 4 && f.substr(f.size() - 4) == ".ogg") { size_t n = 0; void* d = SDL_LoadFile(f.c_str(), &n); if (!d) return false; int ch = 0, sr = 0; short* o = nullptr; int k = stb_vorbis_decode_memory((u8*)d, int(n), &ch, &sr, &o); SDL_free(d); if (k <= 0 || !o) return false; SDL_AudioSpec a{SDL_AUDIO_S16, ch, sr}, b{SDL_AUDIO_F32, 2, SR}; Uint8* q = nullptr; int ql = 0; bool ok = SDL_ConvertAudioSamples(&a, (Uint8*)o, k * ch * 2, &b, &q, &ql); free(o); if (ok) { s.d.assign((float*)q, (float*)q + ql / 4); SDL_free(q); } return ok; }
    SDL_AudioSpec a, b{SDL_AUDIO_F32, 2, SR}; Uint8 *w = nullptr, *q = nullptr; Uint32 wl = 0; int ql = 0; if (!SDL_LoadWAV(f.c_str(), &a, &w, &wl)) return false; bool ok = SDL_ConvertAudioSamples(&a, w, int(wl), &b, &q, &ql); SDL_free(w); if (ok) { s.d.assign((float*)q, (float*)q + ql / 4); SDL_free(q); } return ok;
}
} // namespace
bool audioInit(const std::string& data, bool device) {
    dir = data; int n = 0; if (char** l = SDL_GlobDirectory((data + "/sons").c_str(), nullptr, 0, &n)) { for (int i = 0; i < n; i++) { std::string f = l[i]; size_t d = f.rfind('.'); if (d == std::string::npos) continue; Son s; if (charge(data + "/sons/" + f, s)) fx[f.substr(0, d)] = std::move(s); else SDL_Log("son illisible : %s", f.c_str()); } SDL_free(l); }
    size_t k = 0; if (void* t = SDL_LoadFile((data + "/musique/boucles.txt").c_str(), &k)) { std::istringstream s(std::string((char*)t, k)); SDL_free(t); std::string li; while (std::getline(s, li)) { std::istringstream q(li); std::string id; float x; if (q >> id >> x && id[0] != '#') boucles[id] = x; } }
    if (!device) return true; if (!SDL_InitSubSystem(SDL_INIT_AUDIO)) return false; SDL_AudioSpec sp{SDL_AUDIO_F32, 2, SR}; stream = SDL_OpenAudioDeviceStream(SDL_AUDIO_DEVICE_DEFAULT_PLAYBACK, &sp, cb, nullptr); if (!stream) return false; SDL_ResumeAudioStreamDevice(stream); return true;
}
void audioQuit() { if (stream) SDL_DestroyAudioStream(stream); stream = nullptr; std::lock_guard<std::mutex> l(mu); cur.reset(); old.reset(); voix.clear(); }
void audioVolumes(const AudioVol& v) { std::lock_guard<std::mutex> l(mu); vol = v; }
void musicPlay(const std::string& id, float fade) {
    if (!stream || voulu == id) return; auto f = std::make_unique<Flux>(); f->id = id; size_t n = 0; void* d = SDL_LoadFile((dir + "/musique/" + id + ".ogg").c_str(), &n); if (!d) { SDL_Log("musique absente : %s", id.c_str()); return; } f->file.assign((u8*)d, (u8*)d + n); SDL_free(d); int e = 0; f->v = stb_vorbis_open_memory(f->file.data(), int(f->file.size()), &e, nullptr); if (!f->v) { SDL_Log("musique illisible : %s", id.c_str()); return; }
    auto b = boucles.find(id); if (b != boucles.end()) f->loop = unsigned(b->second * stb_vorbis_get_info(f->v).sample_rate); f->sp = 1 / std::max(.02f, fade); std::lock_guard<std::mutex> l(mu); if (cur && cur->v) reprise[cur->id] = unsigned(std::max(0, stb_vorbis_get_sample_offset(cur->v))); bool neuf = id == "combat" || id == "boss" || id.rfind("victoire", 0) == 0 || id == "final" || id == "titre" || id == "fin"; if (!neuf && reprise.count(id)) stb_vorbis_seek(f->v, reprise[id]); old = std::move(cur); if (old) { old->tg = 0; old->sp = 1 / std::max(.05f, fade * .6f); } cur = std::move(f); voulu = id;
}
void sfx(const std::string& id, float v, float pitch) { std::lock_guard<std::mutex> l(mu); if (!stream) return; auto it = fx.find(id); if (it == fx.end() || voix.size() > 24) return; voix.push_back({&it->second, 0, v * vol.master * (id == "voix" ? vol.voice : vol.sfx), pitch}); }
