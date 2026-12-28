#!/usr/bin/env python3
"""Compile les shaders : source GLSL 330 pour OpenGL + SPIR-V pour Vulkan -> src/shaders_gen.h (à relancer après modification de shaders/)."""
import subprocess, os, struct, tempfile
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); S=lambda n: open(os.path.join(R,'shaders',n),encoding='utf8').read()
P={'mesh_vert':['skin.glsl','mesh.vert'],'mesh_frag':['mesh.frag'],'shadow_vert':['skin.glsl','shadow.vert'],'shadow_frag':['shadow.frag'],'full_vert':['full.vert'],'sky_frag':['sky.frag'],'dyn_vert':['dyn.vert'],'dyn_frag':['dyn.frag'],'post_frag':['fsr.glsl','post.frag'],'up_frag':['fsr.glsl','up.frag'],'vel_vert':['vel.vert'],'vel_frag':['vel.frag'],'interp_frag':['interp.frag']}
out=['// Fichier généré par tools/gen_shaders.py — ne pas modifier.','#pragma once','#include <cstdint>']
for k,fs in P.items():
    body=S('common.glsl')+''.join(S(f) for f in fs)
    gl='#version 330 core\n#define gl_VertexID_ gl_VertexID\n#define FIXY(y) (y)\n'+body
    vk='#version 450\n#define gl_VertexID_ gl_VertexIndex\n#define FIXY(y) (-(y))\n'+body
    st=k.split('_')[1]
    with tempfile.TemporaryDirectory() as t:
        for src,args in ((vk,['-V']),(gl,[])):
            p=os.path.join(t,'s.'+st); open(p,'w',encoding='utf8').write(src); o=os.path.join(t,'o.spv')
            r=subprocess.run(['glslangValidator',*args,*(['-o',o] if args else []),p],capture_output=True,text=True)
            if r.returncode: raise SystemExit(k+'\n'+r.stdout)
            if args: w=struct.unpack('<%dI'%(os.path.getsize(o)//4),open(o,'rb').read())
    out.append('static const char* const gl_%s = R"GLSL(%s)GLSL";'%(k,gl))
    out.append('static const uint32_t vk_%s[] = {%s};'%(k,','.join('0x%x'%x for x in w)))
open(os.path.join(R,'src','shaders_gen.h'),'w',encoding='utf8').write('\n'.join(out)+'\n'); print('ok')
