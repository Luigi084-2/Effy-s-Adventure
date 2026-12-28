// Image intermédiaire entre deux images calculées. EXTRA.x : instant (0 précédente, 1 actuelle). texFlow : où retrouver chaque pixel dans l'une et l'autre.
TEX1(0) uniform sampler2D texBase; TEX1(1) uniform sampler2D texPrev; TEX2(0) uniform sampler2D texZ; TEX2(1) uniform sampler2D texZP; TEX2(2) uniform sampler2D texFlow;
IO(0) in vec2 vUV; layout(location=0) out vec4 oC;
const float FAR=1e4;
bool dedans(vec2 p){ return all(greaterThanEqual(p,vec2(0)))&&all(lessThanEqual(p,vec2(1))); }
vec2 ecran(vec2 uv){ return vec2(uv.x,FLIPV(uv.y))*2.0-1.0; }
bool bord(sampler2D z,vec2 p,float id){ vec2 e=1.0/vec2(textureSize(z,0)); return textureLod(z,p+vec2(e.x,0),0.0).g!=id||textureLod(z,p-vec2(e.x,0),0.0).g!=id||textureLod(z,p+vec2(0,e.y),0.0).g!=id||textureLod(z,p-vec2(0,e.y),0.0).g!=id; }
void main(){
  vec2 x=vec2(vUV.x,FLIPV(vUV.y)); float t=EXTRA.x; vec4 f=textureLod(texFlow,x,0.0);
  if(f.x>5.0){ vec2 n=ecran(x); vec4 a=ivp*vec4(n,1,1), p=pvp*vec4(a.xyz/a.w-cam.xyz,0); vec2 m=p.w>0.0?(p.xy/p.w-n)*0.5:vec2(0); m.y*=FLIPV(1.0)-FLIPV(0.0); f=vec4(m*t,-m*(1.0-t)); } // ciel
  vec2 pa=x+f.xy, pb=x+f.zw; vec2 qa=textureLod(texZP,pa,0.0).rg, qb=textureLod(texZ,pb,0.0).rg; float za=qa.r, zb=qb.r; if(za<=0.0) za=FAR; if(zb<=0.0) zb=FAR;
  float ze=FAR; if(zb<FAR){ vec4 q=ivp*vec4(ecran(pb),1,1); vec3 P=q.xyz/q.w; ze=(pvp*vec4(cam.xyz+(P-cam.xyz)*(zb/(vp*vec4(P,1)).w),1)).w; } // distance attendue dans l'image précédente
  float d=za-ze, s=0.10+0.02*min(ze,zb), w=t;
  if(qa.g!=qb.g) w=qa.g==0.0?0.0:qb.g==0.0?1.0:d<0.0?1.0:0.0; else if(d<-s) w=1.0; else if(d>s) w=0.0; // caché dans l'une des deux images
  else { bool ba=bord(texZP,pa,qa.g), bb=bord(texZ,pb,qb.g); if(ba&&!bb) w=1.0; else if(bb&&!ba) w=0.0; } // contour déjà mêlé au décor
  if(!dedans(pa)) w=1.0; else if(!dedans(pb)) w=0.0;
  oC=vec4(mix(textureLod(texPrev,pa,0.0).rgb,textureLod(texBase,pb,0.0).rgb,w),1.0); }
