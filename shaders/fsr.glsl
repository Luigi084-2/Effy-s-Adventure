// FSR 1 (EASU et RCAS), réécrit en GLSL 330 d'après ffx_fsr1.h.
// Copyright (c) 2021 Advanced Micro Devices, Inc. All rights reserved. Licence MIT : third_party/fsr/LICENSE
float easuL(vec3 c){ return c.b*0.5+(c.r*0.5+c.g); }
void easuSet(inout vec2 dir,inout float len,float w,float lA,float lB,float lC,float lD,float lE){
  float dx=lD-lB, m=max(abs(lD-lC),abs(lC-lB)); float lx=clamp(abs(dx)/max(m,1e-5),0.0,1.0); dir.x+=dx*w; len+=lx*lx*w;
  float dy=lE-lA, k=max(abs(lE-lC),abs(lC-lA)); float ly=clamp(abs(dy)/max(k,1e-5),0.0,1.0); dir.y+=dy*w; len+=ly*ly*w; }
void easuTap(inout vec3 aC,inout float aW,vec2 off,vec2 dir,vec2 len,float lob,float clp,vec3 c){
  vec2 v=vec2(dot(off,dir),dot(off,vec2(-dir.y,dir.x)))*len; float d2=min(dot(v,v),clp);
  float wB=0.4*d2-1.0, wA=lob*d2-1.0; wB*=wB; wA*=wA; wB=1.5625*wB-0.5625; float w=wB*wA; aC+=c*w; aW+=w; }
vec3 easu(sampler2D t, vec2 uv){
  ivec2 sz=textureSize(t,0); vec2 pp=uv*vec2(sz)-0.5, fp=floor(pp); pp-=fp; ivec2 p=ivec2(fp), M=sz-1;
#define T_(x,y) texelFetch(t,clamp(p+ivec2(x,y),ivec2(0),M),0).rgb
  vec3 b=T_(0,-1),c=T_(1,-1),e=T_(-1,0),f=T_(0,0),g=T_(1,0),h=T_(2,0),i=T_(-1,1),j=T_(0,1),k=T_(1,1),l=T_(2,1),n=T_(0,2),o=T_(1,2);
  float bL=easuL(b),cL=easuL(c),eL=easuL(e),fL=easuL(f),gL=easuL(g),hL=easuL(h),iL=easuL(i),jL=easuL(j),kL=easuL(k),lL=easuL(l),nL=easuL(n),oL=easuL(o);
  vec2 dir=vec2(0); float len=0.0;
  easuSet(dir,len,(1.0-pp.x)*(1.0-pp.y),bL,eL,fL,gL,jL); easuSet(dir,len,pp.x*(1.0-pp.y),cL,fL,gL,hL,kL);
  easuSet(dir,len,(1.0-pp.x)*pp.y,fL,iL,jL,kL,nL); easuSet(dir,len,pp.x*pp.y,gL,jL,kL,lL,oL);
  float r=dot(dir,dir); dir=r<1.0/32768.0?vec2(1,0):dir*inversesqrt(r); len*=0.5; len*=len;
  float st=1.0/max(abs(dir.x),abs(dir.y)); vec2 len2=vec2(1.0+(st-1.0)*len,1.0-0.5*len); float lob=0.5+((1.0/4.0-0.04)-0.5)*len, clp=1.0/lob;
  vec3 aC=vec3(0); float aW=0.0;
#define P_(x,y,v) easuTap(aC,aW,vec2(x,y)-pp,dir,len2,lob,clp,v);
  P_(0,-1,b) P_(1,-1,c) P_(-1,1,i) P_(0,1,j) P_(0,0,f) P_(-1,0,e) P_(1,1,k) P_(2,1,l) P_(2,0,h) P_(1,0,g) P_(1,2,o) P_(0,2,n)
  return min(max(max(f,g),max(j,k)),max(min(min(f,g),min(j,k)),aC/aW)); }
vec3 rcas(sampler2D t, vec2 uv, float con){
  ivec2 sz=textureSize(t,0), p=ivec2(uv*vec2(sz)), M=sz-1; vec3 b=T_(0,-1),d=T_(-1,0),e=T_(0,0),f=T_(1,0),h=T_(0,1);
  vec3 mn=min(min(b,d),min(f,h)), mx=max(max(b,d),max(f,h)); vec3 lo=min(mn,e)/max(4.0*mx,vec3(1e-4)), hi=(1.0-max(mx,e))/min(4.0*mn-4.0,vec3(-1e-4));
  vec3 q=max(-lo,hi); float lobe=max(-0.1875,min(max(q.r,max(q.g,q.b)),0.0))*con; return (lobe*(b+d+f+h)+e)/(4.0*lobe+1.0); }
