// Moteur OpenGL 3.3 (repli quand Vulkan n'est pas disponible).
#include "renderer.h"
#include "shaders_gen.h"
#include <SDL3/SDL.h>
#include <SDL3/SDL_opengl.h>
#include <cstring>
#include <map>

#define GLF(X) \
X(PFNGLCREATESHADERPROC,glCreateShader) X(PFNGLSHADERSOURCEPROC,glShaderSource) X(PFNGLCOMPILESHADERPROC,glCompileShader) X(PFNGLGETSHADERIVPROC,glGetShaderiv) X(PFNGLGETSHADERINFOLOGPROC,glGetShaderInfoLog) \
X(PFNGLCREATEPROGRAMPROC,glCreateProgram) X(PFNGLATTACHSHADERPROC,glAttachShader) X(PFNGLLINKPROGRAMPROC,glLinkProgram) X(PFNGLGETPROGRAMIVPROC,glGetProgramiv) X(PFNGLGETPROGRAMINFOLOGPROC,glGetProgramInfoLog) X(PFNGLUSEPROGRAMPROC,glUseProgram) \
X(PFNGLGETUNIFORMLOCATIONPROC,glGetUniformLocation) X(PFNGLUNIFORM1IPROC,glUniform1i) X(PFNGLUNIFORM4FVPROC,glUniform4fv) X(PFNGLUNIFORMMATRIX4FVPROC,glUniformMatrix4fv) X(PFNGLGETUNIFORMBLOCKINDEXPROC,glGetUniformBlockIndex) X(PFNGLUNIFORMBLOCKBINDINGPROC,glUniformBlockBinding) \
X(PFNGLGENBUFFERSPROC,glGenBuffers) X(PFNGLDELETEBUFFERSPROC,glDeleteBuffers) X(PFNGLBINDBUFFERPROC,glBindBuffer) X(PFNGLBUFFERDATAPROC,glBufferData) X(PFNGLBUFFERSUBDATAPROC,glBufferSubData) X(PFNGLBINDBUFFERRANGEPROC,glBindBufferRange) \
X(PFNGLGENVERTEXARRAYSPROC,glGenVertexArrays) X(PFNGLDELETEVERTEXARRAYSPROC,glDeleteVertexArrays) X(PFNGLBINDVERTEXARRAYPROC,glBindVertexArray) X(PFNGLENABLEVERTEXATTRIBARRAYPROC,glEnableVertexAttribArray) X(PFNGLVERTEXATTRIBPOINTERPROC,glVertexAttribPointer) \
X(PFNGLGENFRAMEBUFFERSPROC,glGenFramebuffers) X(PFNGLDELETEFRAMEBUFFERSPROC,glDeleteFramebuffers) X(PFNGLBINDFRAMEBUFFERPROC,glBindFramebuffer) X(PFNGLFRAMEBUFFERTEXTURE2DPROC,glFramebufferTexture2D) X(PFNGLFRAMEBUFFERRENDERBUFFERPROC,glFramebufferRenderbuffer) X(PFNGLCHECKFRAMEBUFFERSTATUSPROC,glCheckFramebufferStatus) \
X(PFNGLGENRENDERBUFFERSPROC,glGenRenderbuffers) X(PFNGLDELETERENDERBUFFERSPROC,glDeleteRenderbuffers) X(PFNGLBINDRENDERBUFFERPROC,glBindRenderbuffer) X(PFNGLRENDERBUFFERSTORAGEMULTISAMPLEPROC,glRenderbufferStorageMultisample) X(PFNGLBLITFRAMEBUFFERPROC,glBlitFramebuffer) \
X(PFNGLACTIVETEXTUREPROC,glActiveTexture_) X(PFNGLTEXIMAGE3DPROC,glTexImage3D_) X(PFNGLGENERATEMIPMAPPROC,glGenerateMipmap)
namespace {
#define D(t,n) t n;
GLF(D)
#undef D
// Fonctions GL 1.x chargées dynamiquement aussi, pour ne dépendre d'aucune bibliothèque à l'édition de liens.
#define G1(r,n,p) typedef r (APIENTRY *P_##n) p; P_##n n##_;
#define GL1(X) X(void,glEnable,(GLenum)) X(void,glDisable,(GLenum)) X(void,glViewport,(GLint,GLint,GLsizei,GLsizei)) X(void,glClear,(GLbitfield)) X(void,glClearColor,(GLfloat,GLfloat,GLfloat,GLfloat)) X(void,glDepthFunc,(GLenum)) X(void,glDepthMask,(GLboolean)) \
X(void,glColorMask,(GLboolean,GLboolean,GLboolean,GLboolean)) X(void,glBlendFunc,(GLenum,GLenum)) X(void,glCullFace,(GLenum)) X(void,glPolygonOffset,(GLfloat,GLfloat)) X(void,glDrawElements,(GLenum,GLsizei,GLenum,const void*)) X(void,glDrawArrays,(GLenum,GLint,GLsizei)) \
X(void,glGenTextures,(GLsizei,GLuint*)) X(void,glDeleteTextures,(GLsizei,const GLuint*)) X(void,glBindTexture,(GLenum,GLuint)) X(void,glTexParameteri,(GLenum,GLenum,GLint)) X(void,glTexParameterf,(GLenum,GLenum,GLfloat)) X(void,glTexImage2D,(GLenum,GLint,GLint,GLsizei,GLsizei,GLint,GLenum,GLenum,const void*)) \
X(void,glReadPixels,(GLint,GLint,GLsizei,GLsizei,GLenum,GLenum,void*)) X(const GLubyte*,glGetString,(GLenum)) X(void,glGetIntegerv,(GLenum,GLint*)) X(void,glDrawBuffer,(GLenum)) X(void,glReadBuffer,(GLenum)) X(void,glPixelStorei,(GLenum,GLint)) X(GLenum,glGetError,(void))
GL1(G1)

struct Prog { GLuint id = 0; GLint model, tint, extra; };
struct GMesh { GLuint vao, vb, ib; int n; };

struct GLRenderer : Renderer {
    SDL_Window* win = nullptr; SDL_GLContext ctx = nullptr; GfxOpts o;
    Prog mesh, shadow, sky, dyn, post; std::vector<GMesh> meshes; std::vector<int> freeIds;
    std::vector<std::pair<GLuint, GLuint>> mats; GLuint texArrN = 0; GLuint ubo = 0, boneBuf = 0, dynVao = 0, dynVb = 0, emptyVao = 0, texArr = 0, uiTex[2] = {}, shTex = 0, shFbo = 0;
    GLuint msFbo = 0, msCol = 0, msDep = 0, scFbo = 0, scTex = 0; int sw = 0, sh = 0, ssamp = 0, shSize = 0; GLint uboAlign = 256; int maxSamples = 4;

    GLuint compile(GLenum t, const char* s, std::string& err) {
        GLuint id = glCreateShader(t); glShaderSource(id, 1, &s, nullptr); glCompileShader(id); GLint ok; glGetShaderiv(id, GL_COMPILE_STATUS, &ok);
        if (!ok) { char b[2048]; glGetShaderInfoLog(id, 2048, nullptr, b); err += b; return 0; } return id;
    }
    bool prog(Prog& p, const char* v, const char* f, std::string& err) {
        GLuint a = compile(GL_VERTEX_SHADER, v, err), b = compile(GL_FRAGMENT_SHADER, f, err); if (!a || !b) return false;
        p.id = glCreateProgram(); glAttachShader(p.id, a); glAttachShader(p.id, b); glLinkProgram(p.id); GLint ok; glGetProgramiv(p.id, GL_LINK_STATUS, &ok);
        if (!ok) { char l[2048]; glGetProgramInfoLog(p.id, 2048, nullptr, l); err += l; return false; }
        glUseProgram(p.id); p.model = glGetUniformLocation(p.id, "MODEL"); p.tint = glGetUniformLocation(p.id, "TINT"); p.extra = glGetUniformLocation(p.id, "EXTRA");
        const char* n[] = {"texArr", "texShadow", "texFont", "texImg", "texScene", "texArrN", "texAlb", "texNrm"}; for (int i = 0; i < 8; i++) glUniform1i(glGetUniformLocation(p.id, n[i]), 2 + i);
        GLuint u = glGetUniformBlockIndex(p.id, "Frame"); if (u != GL_INVALID_INDEX) glUniformBlockBinding(p.id, u, 0);
        u = glGetUniformBlockIndex(p.id, "Bones"); if (u != GL_INVALID_INDEX) glUniformBlockBinding(p.id, u, 1); return true;
    }
    bool init(SDL_Window* w, const GfxOpts& opt, std::string& err) override {
        win = w; ctx = SDL_GL_CreateContext(w); if (!ctx) { err = SDL_GetError(); return false; }
#define D(t,n) { std::string s = #n; if (s.back() == '_') s.pop_back(); n = (t)SDL_GL_GetProcAddress(s.c_str()); if (!n) { err = "fonction absente : " + s; return false; } }
        GLF(D)
#undef D
#define D(r,n,p) n##_ = (P_##n)SDL_GL_GetProcAddress(#n); if (!n##_) { err = "fonction absente : " #n; return false; }
        GL1(D)
#undef D
        api = "OpenGL"; device = (const char*)glGetString_(GL_RENDERER); integrated = device.find("Intel") != std::string::npos || device.find("llvmpipe") != std::string::npos;
        if (!prog(mesh, gl_mesh_vert, gl_mesh_frag, err) || !prog(shadow, gl_shadow_vert, gl_shadow_frag, err) || !prog(sky, gl_full_vert, gl_sky_frag, err) || !prog(dyn, gl_dyn_vert, gl_dyn_frag, err) || !prog(post, gl_full_vert, gl_post_frag, err)) return false;
        glGetIntegerv_(GL_UNIFORM_BUFFER_OFFSET_ALIGNMENT, &uboAlign); glGetIntegerv_(GL_MAX_SAMPLES, &maxSamples);
        glGenBuffers(1, &ubo); glGenBuffers(1, &boneBuf); glGenBuffers(1, &dynVb); glGenVertexArrays(1, &emptyVao); glGenVertexArrays(1, &dynVao); glBindVertexArray(dynVao); glBindBuffer(GL_ARRAY_BUFFER, dynVb);
        auto at = [](int i, int n, GLenum t, bool nm, size_t st, size_t off) { glEnableVertexAttribArray(i); glVertexAttribPointer(i, n, t, nm, GLsizei(st), (void*)off); };
        at(0, 3, GL_FLOAT, false, sizeof(DVtx), offsetof(DVtx, p)); at(1, 2, GL_FLOAT, false, sizeof(DVtx), offsetof(DVtx, uv)); at(2, 4, GL_UNSIGNED_BYTE, true, sizeof(DVtx), offsetof(DVtx, col)); at(3, 1, GL_FLOAT, false, sizeof(DVtx), offsetof(DVtx, mode)); at(4, 4, GL_FLOAT, false, sizeof(DVtx), offsetof(DVtx, ex));
        u8 white[4] = {255, 255, 255, 255}; setUITex(0, 1, 1, white); setUITex(1, 1, 1, white); u8 fl[4] = {128, 128, 255, 255}; { std::vector<std::vector<u8>> w1{std::vector<u8>(white, white + 4)}, n1{std::vector<u8>(fl, fl + 4)}; mats.push_back({tex2D(1, 1, w1), tex2D(1, 1, n1)}); setNormalArray(1, 1, n1); }
        setOptions(opt); return true;
    }
    ~GLRenderer() override { if (ctx) SDL_GL_DestroyContext(ctx); }
    void setOptions(const GfxOpts& n) override {
        o = n; if (!SDL_GL_SetSwapInterval(n.vsync ? -1 : 0) && n.vsync) SDL_GL_SetSwapInterval(1); sw = 0;
        if (shTex) { glDeleteTextures_(1, &shTex); glDeleteFramebuffers(1, &shFbo); shTex = 0; } shSize = n.shadow > 0 ? n.shadow : 1;
        glGenTextures_(1, &shTex); glActiveTexture_(GL_TEXTURE3); glBindTexture_(GL_TEXTURE_2D, shTex); glTexImage2D_(GL_TEXTURE_2D, 0, GL_DEPTH_COMPONENT24, shSize, shSize, 0, GL_DEPTH_COMPONENT, GL_UNSIGNED_INT, nullptr);
        glTexParameteri_(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR); glTexParameteri_(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri_(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE); glTexParameteri_(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
        glTexParameteri_(GL_TEXTURE_2D, GL_TEXTURE_COMPARE_MODE, GL_COMPARE_REF_TO_TEXTURE); glTexParameteri_(GL_TEXTURE_2D, GL_TEXTURE_COMPARE_FUNC, GL_LEQUAL);
        glGenFramebuffers(1, &shFbo); glBindFramebuffer(GL_FRAMEBUFFER, shFbo); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, shTex, 0); glDrawBuffer_(GL_NONE); glReadBuffer_(GL_NONE);
    }
    int createMesh(const std::vector<Vtx>& v, const std::vector<u32>& i) override {
        GMesh m; m.n = int(i.size()); glGenVertexArrays(1, &m.vao); glBindVertexArray(m.vao); glGenBuffers(1, &m.vb); glBindBuffer(GL_ARRAY_BUFFER, m.vb); glBufferData(GL_ARRAY_BUFFER, v.size() * sizeof(Vtx), v.data(), GL_STATIC_DRAW);
        glGenBuffers(1, &m.ib); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, m.ib); glBufferData(GL_ELEMENT_ARRAY_BUFFER, i.size() * 4, i.data(), GL_STATIC_DRAW);
        auto at = [](int k, int n, GLenum t, bool nm, size_t off) { glEnableVertexAttribArray(k); glVertexAttribPointer(k, n, t, nm, sizeof(Vtx), (void*)off); };
        at(0, 3, GL_FLOAT, false, offsetof(Vtx, p)); at(1, 3, GL_FLOAT, false, offsetof(Vtx, n)); at(2, 4, GL_UNSIGNED_BYTE, true, offsetof(Vtx, col)); at(3, 4, GL_UNSIGNED_BYTE, true, offsetof(Vtx, b)); at(4, 4, GL_UNSIGNED_BYTE, true, offsetof(Vtx, w)); at(5, 1, GL_FLOAT, false, offsetof(Vtx, mat)); at(6, 2, GL_FLOAT, false, offsetof(Vtx, uv));
        glBindVertexArray(0); if (!freeIds.empty()) { int id = freeIds.back(); freeIds.pop_back(); meshes[id] = m; return note(id, i.size()); } meshes.push_back(m); return note(int(meshes.size()) - 1, i.size());
    }
    void destroyMesh(int id) override { auto& m = meshes[id]; glDeleteVertexArrays(1, &m.vao); glDeleteBuffers(1, &m.vb); glDeleteBuffers(1, &m.ib); m.n = 0; freeIds.push_back(id); }
    void setNormalArray(int size, int layers, const std::vector<std::vector<u8>>& mips) override {
        if (!texArrN) glGenTextures_(1, &texArrN); glActiveTexture_(GL_TEXTURE7); glBindTexture_(GL_TEXTURE_2D_ARRAY, texArrN); for (size_t l = 0; l < mips.size(); l++) glTexImage3D_(GL_TEXTURE_2D_ARRAY, GLint(l), GL_RGBA8, size >> l, size >> l, layers, 0, GL_RGBA, GL_UNSIGNED_BYTE, mips[l].data());
        glTexParameteri_(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAX_LEVEL, int(mips.size()) - 1); glTexParameteri_(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri_(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAG_FILTER, GL_LINEAR); }
    GLuint tex2D(int w, int h, const std::vector<std::vector<u8>>& m) { GLuint t; glGenTextures_(1, &t); glActiveTexture_(GL_TEXTURE8); glBindTexture_(GL_TEXTURE_2D, t); for (size_t l = 0; l < m.size(); l++) glTexImage2D_(GL_TEXTURE_2D, GLint(l), GL_RGBA8, std::max(1, w >> l), std::max(1, h >> l), 0, GL_RGBA, GL_UNSIGNED_BYTE, m[l].data()); glTexParameteri_(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, int(m.size()) - 1); glTexParameteri_(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri_(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameterf_(GL_TEXTURE_2D, 0x84FE, 4.f); while (glGetError_()) {} return t; }
    int createMaterial(int w, int h, const std::vector<std::vector<u8>>& a, const std::vector<std::vector<u8>>& n) override { mats.push_back({tex2D(w, h, a), n.empty() ? mats[0].second : tex2D(w, h, n)}); return int(mats.size()) - 1; }
    void setTexArray(int size, int layers, const std::vector<std::vector<u8>>& mips) override {
        if (!texArr) glGenTextures_(1, &texArr); glActiveTexture_(GL_TEXTURE2); glBindTexture_(GL_TEXTURE_2D_ARRAY, texArr);
        for (size_t l = 0; l < mips.size(); l++) glTexImage3D_(GL_TEXTURE_2D_ARRAY, GLint(l), GL_RGBA8, size >> l, size >> l, layers, 0, GL_RGBA, GL_UNSIGNED_BYTE, mips[l].data());
        glTexParameteri_(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAX_LEVEL, int(mips.size()) - 1); glTexParameteri_(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri_(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
        glTexParameterf_(GL_TEXTURE_2D_ARRAY, 0x84FE, 4.f); while (glGetError_()) {}
    }
    void setUITex(int s, int w, int h, const u8* d) override {
        if (!uiTex[s]) glGenTextures_(1, &uiTex[s]); glActiveTexture_(GL_TEXTURE4 + s); glBindTexture_(GL_TEXTURE_2D, uiTex[s]); glTexImage2D_(GL_TEXTURE_2D, 0, GL_RGBA8, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, d); glGenerateMipmap(GL_TEXTURE_2D);
        glTexParameteri_(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, s ? GL_LINEAR_MIPMAP_LINEAR : GL_LINEAR); glTexParameteri_(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri_(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE); glTexParameteri_(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
    }
    void targets(int w, int h) {
        int samp = std::min(o.msaa, int(maxSamples)); if (w == sw && h == sh && samp == ssamp) return; sw = w; sh = h; ssamp = samp;
        if (scTex) { glDeleteTextures_(1, &scTex); glDeleteFramebuffers(1, &scFbo); glDeleteFramebuffers(1, &msFbo); glDeleteRenderbuffers(1, &msCol); glDeleteRenderbuffers(1, &msDep); }
        glGenTextures_(1, &scTex); glActiveTexture_(GL_TEXTURE6); glBindTexture_(GL_TEXTURE_2D, scTex); glTexImage2D_(GL_TEXTURE_2D, 0, GL_RGBA8, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr);
        glTexParameteri_(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri_(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri_(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE); glTexParameteri_(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE); glGenerateMipmap(GL_TEXTURE_2D);
        glGenFramebuffers(1, &scFbo); glBindFramebuffer(GL_FRAMEBUFFER, scFbo); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, scTex, 0);
        int s = samp > 1 ? samp : 0; glGenRenderbuffers(1, &msCol); glBindRenderbuffer(GL_RENDERBUFFER, msCol); glRenderbufferStorageMultisample(GL_RENDERBUFFER, s, GL_RGBA8, w, h); glGenRenderbuffers(1, &msDep); glBindRenderbuffer(GL_RENDERBUFFER, msDep); glRenderbufferStorageMultisample(GL_RENDERBUFFER, s, GL_DEPTH_COMPONENT24, w, h);
        glGenFramebuffers(1, &msFbo); glBindFramebuffer(GL_FRAMEBUFFER, msFbo); glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_RENDERBUFFER, msCol); glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_RENDERBUFFER, msDep);
    }
    void push(Prog& p, const mat4& m, const vec4& t, const vec4& e) { glUniformMatrix4fv(p.model, 1, 0, m.m); glUniform4fv(p.tint, 1, &t.x); glUniform4fv(p.extra, 1, &e.x); }
    size_t boneStride = 0;
    void drawMeshes(FrameData& f, Prog& p, bool shadowPass, bool blend) {
        glUseProgram(p.id); int lastBone = -2, lastTex = -1;
        for (auto& d : f.draws) { if (shadowPass ? (d.flags & (DF_NOSHADOW | DF_BLEND)) != 0 : ((d.flags & DF_SHADOWONLY) || bool(d.flags & DF_BLEND) != blend)) continue; auto& m = meshes[d.mesh]; if (!m.n) continue;
            if (d.bone != lastBone) { glBindBufferRange(GL_UNIFORM_BUFFER, 1, boneBuf, std::max(0, d.bone) * boneStride, BONES * 48); lastBone = d.bone; }
            if (!shadowPass && d.tex != lastTex) { lastTex = d.tex; auto& k = mats[d.tex]; glActiveTexture_(GL_TEXTURE8); glBindTexture_(GL_TEXTURE_2D, k.first); glActiveTexture_(GL_TEXTURE9); glBindTexture_(GL_TEXTURE_2D, k.second); } push(p, d.model, d.tint, d.extra); glBindVertexArray(m.vao); glDrawElements_(GL_TRIANGLES, m.n, GL_UNSIGNED_INT, nullptr); }
    }
    void render(FrameData& f, int W, int H) override {
        if (W < 1 || H < 1) return; int w = std::max(16, int(W * o.scale)), h = std::max(16, int(H * o.scale)); targets(w, h);
        f.u.misc.x = o.bloom; f.u.misc.w = o.bump; f.u.misc.y = 1.f / shSize; f.u.misc.z = shSize > 2048 ? 2 : 1; f.u.misc2.z = float(W) / H; if (o.shadow <= 0) f.u.sunDir.w = 0;
        glBindBuffer(GL_UNIFORM_BUFFER, ubo); glBufferData(GL_UNIFORM_BUFFER, sizeof(FrameU), &f.u, GL_STREAM_DRAW); glBindBufferRange(GL_UNIFORM_BUFFER, 0, ubo, 0, sizeof(FrameU));
        boneStride = (BONES * 48 + uboAlign - 1) / uboAlign * uboAlign; size_t nb = std::max<size_t>(1, f.bones.size() / (BONES * 3)); static std::vector<u8> bb; bb.resize(nb * boneStride);
        for (size_t i = 0; i < f.bones.size() / (BONES * 3); i++) memcpy(&bb[i * boneStride], &f.bones[i * BONES * 3], BONES * 48);
        glBindBuffer(GL_UNIFORM_BUFFER, boneBuf); glBufferData(GL_UNIFORM_BUFFER, bb.size(), bb.data(), GL_STREAM_DRAW);
        size_t nf = f.fx.size(), na = f.fxAdd.size(), nu = f.ui.size(); glBindBuffer(GL_ARRAY_BUFFER, dynVb); glBufferData(GL_ARRAY_BUFFER, (nf + na + nu + 1) * sizeof(DVtx), nullptr, GL_STREAM_DRAW);
        if (nf) glBufferSubData(GL_ARRAY_BUFFER, 0, nf * sizeof(DVtx), f.fx.data()); if (na) glBufferSubData(GL_ARRAY_BUFFER, nf * sizeof(DVtx), na * sizeof(DVtx), f.fxAdd.data()); if (nu) glBufferSubData(GL_ARRAY_BUFFER, (nf + na) * sizeof(DVtx), nu * sizeof(DVtx), f.ui.data());
        glActiveTexture_(GL_TEXTURE2); glBindTexture_(GL_TEXTURE_2D_ARRAY, texArr); glActiveTexture_(GL_TEXTURE7); glBindTexture_(GL_TEXTURE_2D_ARRAY, texArrN); glActiveTexture_(GL_TEXTURE3); glBindTexture_(GL_TEXTURE_2D, 0);
        glEnable_(GL_DEPTH_TEST); glDepthMask_(1); glDepthFunc_(GL_LEQUAL); glDisable_(GL_BLEND); glDisable_(GL_CULL_FACE);
        if (o.shadow > 0) { glBindFramebuffer(GL_FRAMEBUFFER, shFbo); glViewport_(0, 0, shSize, shSize); glClear_(GL_DEPTH_BUFFER_BIT); glEnable_(GL_POLYGON_OFFSET_FILL); glPolygonOffset_(1.5f, 2.f); drawMeshes(f, shadow, true, false); glDisable_(GL_POLYGON_OFFSET_FILL); }
        glActiveTexture_(GL_TEXTURE3); glBindTexture_(GL_TEXTURE_2D, shTex);
        glBindFramebuffer(GL_FRAMEBUFFER, msFbo); glViewport_(0, 0, w, h); glClearColor_(f.u.fog.x, f.u.fog.y, f.u.fog.z, 1); glClear_(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
        drawMeshes(f, mesh, false, false);
        if (f.sky) { glUseProgram(sky.id); glBindVertexArray(emptyVao); glDepthMask_(0); glDrawArrays_(GL_TRIANGLES, 0, 3); }
        glDepthMask_(0); glEnable_(GL_BLEND); glBlendFunc_(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA); drawMeshes(f, mesh, false, true);
        glUseProgram(dyn.id); push(dyn, {}, {}, {}); glBindVertexArray(dynVao); if (nf) glDrawArrays_(GL_TRIANGLES, 0, GLsizei(nf)); glBlendFunc_(GL_SRC_ALPHA, GL_ONE); if (na) glDrawArrays_(GL_TRIANGLES, GLint(nf), GLsizei(na));
        glDisable_(GL_BLEND); glDepthMask_(1); glDisable_(GL_DEPTH_TEST); glBindFramebuffer(GL_READ_FRAMEBUFFER, msFbo); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, scFbo); glBlitFramebuffer(0, 0, w, h, 0, 0, w, h, GL_COLOR_BUFFER_BIT, GL_NEAREST);
        glActiveTexture_(GL_TEXTURE6); glBindTexture_(GL_TEXTURE_2D, scTex); if (o.bloom) glGenerateMipmap(GL_TEXTURE_2D);
        glTexParameteri_(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, o.bloom ? GL_LINEAR_MIPMAP_LINEAR : GL_LINEAR);
        glBindFramebuffer(GL_FRAMEBUFFER, 0); glViewport_(0, 0, W, H); glUseProgram(post.id); push(post, {}, f.fade, f.post); glBindVertexArray(emptyVao); glDrawArrays_(GL_TRIANGLES, 0, 3);
        glEnable_(GL_BLEND); glBlendFunc_(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA); glUseProgram(dyn.id); push(dyn, {}, {}, {1, 0, 0, 0}); glBindVertexArray(dynVao); if (nu) glDrawArrays_(GL_TRIANGLES, GLint(nf + na), GLsizei(nu));
        if (f.capture) { std::vector<u8> t(size_t(W) * H * 4); glPixelStorei_(GL_PACK_ALIGNMENT, 1); glReadPixels_(0, 0, W, H, GL_RGBA, GL_UNSIGNED_BYTE, t.data()); f.capture->resize(t.size()); for (int y = 0; y < H; y++) memcpy(&(*f.capture)[size_t(y) * W * 4], &t[size_t(H - 1 - y) * W * 4], size_t(W) * 4); f.capW = W; f.capH = H; f.capture = nullptr; }
        if (f.present) SDL_GL_SwapWindow(win);
    }
};
} // namespace
std::unique_ptr<Renderer> createOpenGL() { return std::make_unique<GLRenderer>(); }
