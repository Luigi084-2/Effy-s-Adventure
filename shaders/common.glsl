#ifdef VULKAN
#define UBO(b) layout(std140,set=0,binding=b)
#define TEX(b) layout(set=0,binding=b)
#define IO(n) layout(location=n)
#define TEX1(b) layout(set=1,binding=b)
#define TEX2(b) layout(set=2,binding=b)
layout(push_constant) uniform PC{ mat4 model; vec4 tint; vec4 extra; vec4 more; } pc;
#define MORE pc.more
#define MODEL pc.model
#define TINT pc.tint
#define EXTRA pc.extra
#define FIXCLIP(p) p.y=-p.y; p.z=(p.z+p.w)*0.5;
#define FLIPV(v) (1.0-(v))
#else
#define UBO(b) layout(std140)
#define TEX(b)
#define IO(n)
#define TEX1(b)
#define TEX2(b)
uniform mat4 MODEL; uniform vec4 TINT; uniform vec4 EXTRA; uniform vec4 MORE;
#define FIXCLIP(p)
#define FLIPV(v) (v)
#endif
UBO(0) uniform Frame { mat4 vp, lvp, ivp; vec4 cam, sunDir, sunCol, ambUp, ambDn, fog, skyTop, skyHor, misc, misc2, mount; vec4 lpos[6]; vec4 lcol[6]; mat4 pvp; };
