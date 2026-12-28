TEX(2) uniform sampler2DArray texArr;
IO(0) in vec2 vUV; layout(location=0) out vec4 oC;
float n(vec2 p){ return textureLod(texArr,vec3(p,22.0),0.0).r; }
float hash(vec3 p){ p=fract(p*0.3183099+.1); p*=17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
void main(){
  vec4 a=ivp*vec4(vUV*2.0-1.0,1.0,1.0); vec3 d=normalize(a.xyz/a.w-cam.xyz); float h=d.y;
  vec3 c=mix(skyHor.rgb,skyTop.rgb,pow(clamp(h*1.25,0.0,1.0),0.62));
  c=mix(c,fog.rgb,smoothstep(0.10,-0.02,h));
  float s=max(dot(d,sunDir.xyz),0.0); vec3 sc=min(sunCol.rgb,vec3(1.0));
  c+=sc*(pow(s,8.0)*0.13+pow(s,90.0)*0.35+smoothstep(0.9988,0.9994,s)*1.2);
  if(misc2.y>0.0&&h>0.0){ vec3 q=floor(d*170.0); float st=hash(q); vec3 f=fract(d*170.0)-0.5; c+=misc2.y*smoothstep(0.985,1.0,st)*smoothstep(0.35,0.0,length(f))*(0.7+0.3*sin(cam.w*2.0+st*900.0)); }
  if(misc2.x>0.0&&h>0.02){ // gros cumulus peints
    vec2 u=d.xz/(h+0.22)*0.13+vec2(cam.w*0.0011,cam.w*0.0004);
    float f=n(u)*0.62+n(u*2.7+0.3)*0.26+n(u*7.1)*0.12;
    float th=mix(0.72,0.38,misc2.x); float m=smoothstep(th,th+0.10,f);
    float f2=n(u+sunDir.xz*0.02)*0.62+n((u+sunDir.xz*0.02)*2.7+0.3)*0.26+0.06;
    float li=clamp(0.62+(f-f2)*5.0+(0.75-f)*0.7,0.0,1.0);
    vec3 cc=mix(mix(skyTop.rgb,skyHor.rgb,0.55)*0.92,vec3(1.0,0.985,0.95)*mix(vec3(1),sc,0.35),li);
    c=mix(c,cc,m*smoothstep(0.02,0.16,h)*0.95);
  }
  if(mount.w>0.0){ // deux rangées de reliefs lointains
    float az=atan(d.x,d.z)/6.2831853; float w=abs(sin(az*3.14159*2.0));
    for(int i=0;i<2;i++){ float k=float(i); float y=(n(vec2(az*(2.0+k),0.13+k*0.37))*0.75+n(vec2(az*(9.0+k*3.0),0.6+k*.2))*0.25-0.28)*mount.w*(1.0-0.45*k);
      float e=smoothstep(y+0.002,y-0.002,h); c=mix(c,mix(mount.rgb,fog.rgb,0.62-0.27*k+smoothstep(y,-0.02,h)*0.3),e); }
  }
  oC=vec4(c,1.0);
}
