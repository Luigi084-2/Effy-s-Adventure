// Géométrie à un instant entre l'image précédente et l'actuelle. MODEL, TINT, EXTRA : deux matrices 3x4 (actuelle, précédente) ; MORE : animé, durée, instant, distance seule (1 + personnage).
UBO(1) uniform Bones { vec4 bones[240]; };
layout(location=0) in vec3 aP; layout(location=3) in vec4 aB; layout(location=4) in vec4 aW;
IO(0) out vec4 vA; IO(1) out vec4 vB; IO(2) out vec4 vP;
vec3 pose(vec4 a,vec4 b,vec4 c,int o,float t){
  vec4 p=vec4(aP,1);
  if(MORE.x>0.5){ vec4 r0=vec4(0),r1=vec4(0),r2=vec4(0); for(int i=0;i<4;i++){ int k=int(aB[i]*255.0+0.5)*3+o; r0+=bones[k]*aW[i]; r1+=bones[k+1]*aW[i]; r2+=bones[k+2]*aW[i]; } p.xyz=vec3(dot(r0,p),dot(r1,p),dot(r2,p)); }
  vec3 w=vec3(dot(a,p),dot(b,p),dot(c,p));
  if(MORE.x<0.5&&aW.x>0.0){ float s=sin(t*1.7+w.x*0.7+w.z*0.5)+0.5*sin(t*3.1+w.x*1.9); w.x+=s*0.09*aW.x; w.z+=s*0.05*aW.x; }
  return w; }
void main(){ vA=vp*vec4(pose(MODEL[0],MODEL[1],MODEL[2],0,cam.w),1); vB=pvp*vec4(pose(MODEL[3],TINT,EXTRA,120,cam.w-MORE.y),1); vP=mix(vB,vA,MORE.z); vec4 p=vP; FIXCLIP(p) gl_Position=p; }
