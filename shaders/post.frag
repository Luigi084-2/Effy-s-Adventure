TEX(6) uniform sampler2D texScene; TEX1(0) uniform sampler2D texBase; // MODEL[0] : image agrandie présente, netteté
IO(0) in vec2 vUV; layout(location=0) out vec4 oC;
void main(){
  vec2 uv=vec2(vUV.x,FLIPV(vUV.y)); float sw=EXTRA.x; vec3 c;
  if(sw>0.0){ vec2 d=uv-0.5; d.x*=misc2.z; float r=length(d); float a=sw*sw*7.0*max(0.0,1.0-r); float z=1.0-sw*0.55; d=mat2(cos(a),-sin(a),sin(a),cos(a))*d*z; d.x/=misc2.z; vec2 q=d+0.5;
    c=vec3(0); for(int i=0;i<6;i++) c+=textureLod(texScene,clamp(0.5+(q-0.5)*(1.0-float(i)*0.03*sw),0.001,0.999),sw*2.0*misc.x).rgb/6.0; c+=sw*sw*0.35; }
  else if(MODEL[0].x>0.5) c=MODEL[0].y>0.0?rcas(texBase,uv,MODEL[0].y):textureLod(texBase,uv,0.0).rgb;
  else c=textureLod(texScene,uv,0.0).rgb;
  if(misc.x>0.5){ vec3 b=textureLod(texScene,uv,3.0).rgb*0.4+textureLod(texScene,uv,4.0).rgb*0.35+textureLod(texScene,uv,5.0).rgb*0.25; b=max(b-0.62,0.0)*1.5; c+=b*0.42*EXTRA.z*(1.0-c*0.5); }
  float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,1.03); // couleurs franches
  vec2 v=vUV-0.5; c*=1.0-dot(v,v)*0.35*EXTRA.w;
  oC=vec4(mix(c,TINT.rgb,TINT.a),1.0);
}
