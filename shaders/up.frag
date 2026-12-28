TEX(6) uniform sampler2D texScene;
IO(0) in vec2 vUV; layout(location=0) out vec4 oC;
void main(){ vec2 uv=vec2(vUV.x,FLIPV(vUV.y)); oC=vec4(EXTRA.x>0.5?easu(texScene,uv):textureLod(texScene,uv,0.0).rgb,1.0); }
