TEX(4) uniform sampler2D texFont; TEX(5) uniform sampler2D texImg;
IO(0) in vec2 vUV; IO(1) in vec4 vC; IO(2) flat in float vM; IO(3) flat in vec4 vE;
layout(location=0) out vec4 oC;
// modes : 0 uni, 1 texte SDF (ex: contour), 2 rectangle arrondi (uv px, ex: demi-taille, rayon, bord), 3 halo rond, 4 image arrondie, 5 anneau, 6 étincelle, 7 carte (ex : centre et rayon du disque), 8 illustration des bulles
void main(){
  int m=int(vM+0.5); vec4 c=vC;
  if(m==1){ float d=texture(texFont,vUV).r; float w=max(fwidth(d)*0.75,0.004); float a=smoothstep(0.5-w,0.5+w,d);
    if(vE.x>0.0){ float o=smoothstep(0.5-vE.x-w,0.5-vE.x+w,d); c=vec4(mix(vE.yzw,vC.rgb,a),vC.a*o); } else c.a*=a; }
  else if(m==2||m==4||m==8){ vec2 q=abs(vUV)-vE.xy+vE.z; float d=length(max(q,0.0))+min(max(q.x,q.y),0.0)-vE.z; float w=fwidth(d);
    if(m==4) c*=texture(texImg,vE.w>1.5?vec2(0):((vUV/vE.xy*0.5+0.5)+(vE.w>1.11?vec2(floor(vE.w*32.0+0.5)-36.0,6.0):vE.w>1.08?vec2(2.0,5.0):vE.w>0.77?vec2(5.0+mod(floor(vE.w*32.0+0.5)-25.0,2.0),2.0+floor((floor(vE.w*32.0+0.5)-25.0)/2.0)):vec2(mod(floor(vE.w*32.0+0.5),5.0),floor(floor(vE.w*32.0+0.5)/5.0))))/7.0);
    if(m==8) c*=texture(texImg,((vUV/vE.xy*0.5+0.5)*1.99+vec2(0.005,5.005))/7.0);
    float a=1.0-smoothstep(-w*.5,w*.5,d); if(m==2&&vE.w>0.0) a*=smoothstep(-vE.w-w*.5,-vE.w+w*.5,d); c.a*=a; }
  else if(m==3){ float d=length(vUV); c.a*=pow(max(1.0-d,0.0),vE.x>0.0?vE.x:1.5); }
  else if(m==5){ float d=length(vUV); c.a*=smoothstep(0.12,0.0,abs(d-0.85)); }
  else if(m==6){ vec2 q=abs(vUV); float d=max(0.0,1.0-(sqrt(q.x)+sqrt(q.y))); c.a*=min(1.0,d*4.0); }
  else if(m==7){ vec2 q=vUV; bool h=q.x<5.004/7.0||q.x>6.996/7.0||q.y<0.004/7.0||q.y>1.996/7.0; vec4 t=textureLod(texImg,q,0.0); c*=h?vec4(0.10,0.14,0.27,0.82):t; if(vE.z>0.0){ float d=length(vUV-vE.xy)/vE.z,w=fwidth(d); c.a*=1.0-smoothstep(1.0-w,1.0,d); } }
  if(c.a<0.004) discard; oC=c;
}
