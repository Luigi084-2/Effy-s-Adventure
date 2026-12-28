IO(0) out vec3 vW; IO(1) out vec3 vN; IO(2) out vec4 vC; IO(3) out vec3 vR; IO(4) out vec3 vRN; IO(5) flat out float vM; IO(6) out vec4 vS; IO(7) out vec2 vT;
void main(){ vec3 w,n; place(w,n); vW=w; vN=n; vC=aC; vR=aP; vRN=aN; vM=aM; vT=aT;
  vS=lvp*vec4(w+normalize(n)*0.03,1); vec4 p=vp*vec4(w,1); FIXCLIP(p) gl_Position=p; }
