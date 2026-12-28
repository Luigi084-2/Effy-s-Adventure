UBO(1) uniform Bones { vec4 bones[120]; };
layout(location=0) in vec3 aP; layout(location=1) in vec3 aN; layout(location=2) in vec4 aC;
layout(location=3) in vec4 aB; layout(location=4) in vec4 aW; layout(location=5) in float aM; layout(location=6) in vec2 aT;
void place(out vec3 wp, out vec3 wn){
  vec3 p=aP, n=aN;
  if(EXTRA.x>0.5){
    vec4 r0=vec4(0),r1=vec4(0),r2=vec4(0);
    for(int i=0;i<4;i++){ int b=int(aB[i]*255.0+0.5)*3; r0+=bones[b]*aW[i]; r1+=bones[b+1]*aW[i]; r2+=bones[b+2]*aW[i]; }
    vec4 q=vec4(p,1); p=vec3(dot(r0,q),dot(r1,q),dot(r2,q)); n=vec3(dot(r0.xyz,n),dot(r1.xyz,n),dot(r2.xyz,n));
  }
  wp=(MODEL*vec4(p,1)).xyz; wn=mat3(MODEL)*n;
  if(EXTRA.x<0.5 && aW.x>0.0){ float t=cam.w; float s=sin(t*1.7+wp.x*0.7+wp.z*0.5)+0.5*sin(t*3.1+wp.x*1.9); wp.x+=s*0.09*aW.x; wp.z+=s*0.05*aW.x; }
}
