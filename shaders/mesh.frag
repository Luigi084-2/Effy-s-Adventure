TEX(2) uniform sampler2DArray texArr; TEX(3) uniform sampler2DShadow texShadow; TEX(7) uniform sampler2DArray texArrN; TEX1(0) uniform sampler2D texAlb; TEX1(1) uniform sampler2D texNrm;
IO(0) in vec3 vW; IO(1) in vec3 vN; IO(2) in vec4 vC; IO(3) in vec3 vR; IO(4) in vec3 vRN; IO(5) flat in float vM; IO(6) in vec4 vS; IO(7) in vec2 vT;
layout(location=0) out vec4 oC;
//            0    1grass 2dirt 3rock 4wood 5roof 6brick 7plast 8bark 9leaf 10fabr 11fur 12metal 13scale 14spot 15tabby 16sand 17panel 18skin 19cobb 20win 21hex
const float SC[22]=float[22](0.6,0.22,0.25,0.16,0.55,0.5, 0.4,  0.3,  0.6,  0.5,  4.0,  2.2,  0.5,   2.6,   3.7,   1.9,    0.14,  0.5,    3.0,   0.35,  0.33, 0.6);
vec4 tri(vec3 p, vec3 n, float layer, float sc){
  vec3 a=abs(n); a=pow(a,vec3(6.0)); a/=(a.x+a.y+a.z);
  p*=sc; vec4 c=vec4(0);
  vec2 u1=vec2(p.z*sign(n.x),-p.y),u2=vec2(p.x,p.z),u3=vec2(p.x*sign(n.z),-p.y);
  vec2 dx1=dFdx(u1),dy1=dFdy(u1),dx2=dFdx(u2),dy2=dFdy(u2),dx3=dFdx(u3),dy3=dFdy(u3);
  if(a.x>0.05) c+=a.x*textureGrad(texArr,vec3(u1,layer),dx1,dy1);
  if(a.y>0.05) c+=a.y*textureGrad(texArr,vec3(u2,layer),dx2,dy2);
  if(a.z>0.05) c+=a.z*textureGrad(texArr,vec3(u3,layer),dx3,dy3);
  return c/max(0.01,(a.x>0.05?a.x:0.0)+(a.y>0.05?a.y:0.0)+(a.z>0.05?a.z:0.0));
}
vec3 triN(vec3 p, vec3 n, float layer, float sc, vec3 N){ // relief des textures projetées
  vec3 a=abs(n); a=pow(a,vec3(6.0)); a/=(a.x+a.y+a.z); p*=sc; vec3 r=N; float s=1.1;
  if(a.x>0.1){ vec2 q=texture(texArrN,vec3(p.z*sign(n.x),-p.y,layer)).xy*2.0-1.0; r+=a.x*s*(vec3(0,0,sign(n.x))*q.x+vec3(0,-1,0)*q.y); }
  if(a.y>0.1){ vec2 q=texture(texArrN,vec3(p.x,p.z,layer)).xy*2.0-1.0; r+=a.y*s*(vec3(1,0,0)*q.x+vec3(0,0,1)*q.y); }
  if(a.z>0.1){ vec2 q=texture(texArrN,vec3(p.x*sign(n.z),-p.y,layer)).xy*2.0-1.0; r+=a.z*s*(vec3(sign(n.z),0,0)*q.x+vec3(0,-1,0)*q.y); }
  return normalize(r);
}
float shadow(){
  if(sunDir.w<0.01) return 1.0;
  vec3 s=vS.xyz/vS.w*0.5+0.5; s.y=FLIPV(s.y); s.z-=0.0012;
  if(s.x<=0.0||s.x>=1.0||s.y<=0.0||s.y>=1.0||s.z>=1.0) return 1.0;
  float t=misc.y, r;
  if(misc.z<1.5){ r=0.25*(texture(texShadow,s+vec3(-t,-t,0)*.5)+texture(texShadow,s+vec3(t,-t,0)*.5)+texture(texShadow,s+vec3(-t,t,0)*.5)+texture(texShadow,s+vec3(t,t,0)*.5)); }
  else { r=0.0; for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++) r+=texture(texShadow,s+vec3(float(x)*t*1.3,float(y)*t*1.3,0)); r/=9.0; }
  vec2 e=smoothstep(vec2(0.5),vec2(0.42),abs(s.xy-0.5)); return mix(1.0,r,e.x*e.y*sunDir.w);
}
void main(){
  vec3 N=normalize(vN), V=normalize(cam.xyz-vW); if(EXTRA.y>8.5&&dot(vN,cam.xyz-vW)<0.0) discard; // murs et plafonds : invisibles de dos
  if(!gl_FrontFacing) N=-N;
  if(EXTRA.w<0.0&&fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(0.06711056,0.00583715))))>-EXTRA.w) discard; // disparition en trame : jamais de transparence qui montre l'intérieur
  vec3 alb=pow(vC.rgb,vec3(2.2)); float em=vC.a; float spec=0.0; int m=int(vM+0.5); bool uvd=vT.x>=0.0;
  if(uvd){ alb*=pow(texture(texAlb,vT).rgb,vec3(2.2)); if(misc.w>0.5){ vec3 p1=dFdx(vW),p2=dFdy(vW); vec2 u1=dFdx(vT),u2=dFdy(vT); float r=sign(u1.x*u2.y-u2.x*u1.y); vec3 T=(p1*u2.y-p2*u1.y)*r,B=(p2*u1.x-p1*u2.x)*r; T-=N*dot(T,N); B-=N*dot(B,N); float lt=dot(T,T),lb=dot(B,B); if(lt>1e-16&&lb>1e-16){ vec3 q=texture(texNrm,vT).xyz*2.0-1.0; N=normalize(T*q.x/sqrt(lt)-B*q.y/sqrt(lb)+N*q.z); } } }
  if(m==40){ // eau
    float t=cam.w*0.03; vec2 q=vW.xz*0.09;
    float a=texture(texArr,vec3(q+vec2(t,t*.6),22.0)).r+texture(texArr,vec3(q*1.7-vec2(t*.8,t),22.0)).r-1.0;
    N=normalize(vec3(dFdx(a),0.35,dFdy(a))+vec3(a*.12,0.6,a*.1));
    float f=pow(1.0-max(dot(V,vec3(0,1,0)),0.0),3.0); alb=mix(alb,pow(skyHor.rgb,vec3(2.2)),0.25+0.6*f); alb+=smoothstep(0.42,0.6,a)*0.35; spec=1.4;
  } else if(m>=24&&m<36){ // visages peints : couche = 24 + groupe*3 + expression
    vec2 uv=vec2(vR.x,1.14-vR.y)*2.9412+0.5;
    float base=float(24+(m-24)*3)+EXTRA.y;
    vec4 f=vRN.z>0.05?texture(texArr,vec3(clamp(uv,0.002,0.998),base)):vec4(0);
    alb=mix(alb,pow(f.rgb,vec3(2.2)),f.a*smoothstep(0.05,0.3,vRN.z));
  } else if(m>0&&m<22&&!uvd){
    vec4 t=tri(vR,normalize(vRN),float(m),SC[m]);
    if(m==14||m==15) alb=mix(alb,pow(t.rgb,vec3(2.2)),t.a); else { alb*=t.rgb*2.0; if(misc.w>0.5&&EXTRA.x<0.5&&length(vW-cam.xyz)<45.0) N=triN(vR,normalize(vRN),float(m),SC[m],N); }
    if(m==12||m==17) spec=0.7; if(m==13) spec=0.45; if(m==20){ em=max(em,t.a*misc2.w); }
  } else if(m==23) spec=1.6; // brillant (yeux, cristal, lames)
  alb*=TINT.w>0.0?mix(vec3(1),TINT.rgb,TINT.w):TINT.rgb;
  vec3 L=sunDir.xyz; float nl=dot(N,L); float lit=smoothstep(-0.12,0.55,nl);
  float sh=nl>-0.12?shadow():1.0; lit*=sh;
  vec3 amb=mix(ambDn.rgb,ambUp.rgb,N.y*0.5+0.5);
  vec3 c=alb*(amb+sunCol.rgb*lit);
  for(int i=0;i<6;i++){ if(lpos[i].w<=0.0) continue; vec3 d=lpos[i].xyz-vW; float r=length(d); float k=clamp(1.0-r/lpos[i].w,0.0,1.0); c+=alb*lcol[i].rgb*k*k*(0.35+0.65*max(dot(N,d/max(r,0.001)),0.0)); }
  vec3 H=normalize(L+V); c+=sunCol.rgb*spec*sh*pow(max(dot(N,H),0.0),48.0)*0.55;
  if(EXTRA.x>0.5||spec>1.0) c+=(ambUp.rgb*0.5+sunCol.rgb*0.18*sh)*pow(1.0-max(dot(N,V),0.0),3.0)*(0.25+alb);
  c=mix(c,alb*1.6,em);
  if(EXTRA.z<0.0){ vec3 h=EXTRA.z<-2.5?vec3(0.10,0.42,1.0):EXTRA.z<-1.5?vec3(1.0,0.10,0.06):vec3(0.08,0.95,0.34); float g=dot(alb,vec3(0.35,0.5,0.15)),b=0.72+0.28*sin(vW.y*150.0-cam.w*7.0); b*=0.94+0.06*sin(vW.y*9.0+cam.w*5.0); c=h*(0.16+1.05*sqrt(g)*(0.6+0.4*nl))*b+(h+0.25)*0.55*pow(1.0-max(dot(N,V),0.0),2.0); em=1.0; } else c=mix(c,vec3(1.3),EXTRA.z); // hologramme : vert, rouge ou bleu
  float d=length(vW-cam.xyz); float fg=1.0-exp(-pow(d*fog.a,1.6)); vec3 vd=(vW-cam.xyz)/d;
  vec3 fc=pow(fog.rgb,vec3(2.2)); fc+=sunCol.rgb*0.12*pow(max(dot(vd,L),0.0),6.0); c=mix(c,fc,clamp(fg,0.0,1.0)*(1.0-em*0.5));
  c=c/(1.0+max(c-0.8,0.0)*0.6);
  oC=vec4(pow(max(c,0.0),vec3(1.0/2.2)),EXTRA.w<0.0?1.0:EXTRA.w);
}
