layout(location=0) in vec3 aP; layout(location=1) in vec2 aUV; layout(location=2) in vec4 aC; layout(location=3) in float aM; layout(location=4) in vec4 aE;
IO(0) out vec2 vUV; IO(1) out vec4 vC; IO(2) flat out float vM; IO(3) flat out vec4 vE;
void main(){ vUV=aUV; vC=aC; vM=aM; vE=aE; vec4 p=EXTRA.x>0.5?vec4(aP.x*2.0-1.0,1.0-aP.y*2.0,0.0,1.0):vp*vec4(aP,1.0); FIXCLIP(p) gl_Position=p; }
