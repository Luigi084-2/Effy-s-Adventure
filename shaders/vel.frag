IO(0) in vec4 vA; IO(1) in vec4 vB; IO(2) in vec4 vP; layout(location=0) out vec4 oC;
void main(){ if(MORE.w>0.5){ oC=vec4(vA.w,MORE.w-1.0,0,0); return; } vec2 x=vP.xy/vP.w, a=vA.w>0.02?vA.xy/vA.w:x, b=vB.w>0.02?vB.xy/vB.w:x; vec2 s=vec2(0.5,0.5*(FLIPV(1.0)-FLIPV(0.0))); oC=vec4((b-x)*s,(a-x)*s); }
