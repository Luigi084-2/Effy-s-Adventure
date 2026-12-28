void main(){ vec3 w,n; place(w,n); vec4 p=lvp*vec4(w,1); FIXCLIP(p) gl_Position=p; }
