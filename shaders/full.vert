IO(0) out vec2 vUV;
void main(){ vec2 p=vec2(gl_VertexID_==1?3.0:-1.0, gl_VertexID_==2?3.0:-1.0); vUV=p*0.5+0.5; gl_Position=vec4(p.x,FIXY(p.y),1.0,1.0); }
