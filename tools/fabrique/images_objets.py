#!/usr/bin/env python3
"""Fabrique data/textures/objets/*.jpg : les images montrées dans les bulles (objets, armes, sphères, scènes).
Il faut Python, avec « pip install bpy pillow ». Usage : python3 tools/fabrique/images_objets.py [nom ...]   (sans nom : tout)"""
import warnings; warnings.filterwarnings("ignore")
import bpy, math, os, sys, random
from mathutils import Vector, Matrix
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); OUT = os.path.join(R, 'data', 'textures', 'objets'); TAILLE = 512
def lin(h):
    c = [(h >> s & 255) / 255 for s in (16, 8, 0)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]
_m = {}
def mat(c, r=.45, m=0., e=0., a=1., v=False, t=0.):
    k = (c, r, m, e, a, v, t)
    if k in _m: return _m[k]
    M = bpy.data.materials.new('m'); M.use_nodes = True; b = M.node_tree.nodes['Principled BSDF']; I = b.inputs
    I['Base Color'].default_value = lin(c); I['Roughness'].default_value = r; I['Metallic'].default_value = m; I['Alpha'].default_value = a; I['Transmission Weight'].default_value = t
    if e: I['Emission Color'].default_value = lin(c); I['Emission Strength'].default_value = e
    if v: n = M.node_tree.nodes.new('ShaderNodeVertexColor'); n.layer_name = 'Color'; M.node_tree.links.new(n.outputs[0], I['Base Color'])
    _m[k] = M; return M
def fin(o, M, loc=(0, 0, 0), rot=(0, 0, 0), sc=None, biseau=0., lisse=True):
    o.location = loc; o.rotation_euler = [math.radians(x) for x in rot]
    if sc: o.scale = sc if hasattr(sc, '__len__') else (sc,) * 3
    if M: o.data.materials.clear(); o.data.materials.append(M)
    if biseau:
        bpy.context.view_layer.update(); b = o.modifiers.new('b', 'BEVEL'); b.width = biseau; b.segments = 4; b.limit_method = 'ANGLE'
    if lisse and o.type == 'MESH':
        for p in o.data.polygons: p.use_smooth = True
        if biseau: o.modifiers.new('n', 'WEIGHTED_NORMAL')
    return o
def act(): return bpy.context.object
def boite(d, M, loc=(0, 0, 0), rot=(0, 0, 0), b=.04):
    bpy.ops.mesh.primitive_cube_add(size=1); o = act(); o.data.transform(Matrix.Diagonal((*d, 1))); return fin(o, M, loc, rot, None, b)
def cyl(r, h, M, loc=(0, 0, 0), rot=(0, 0, 0), b=.03, n=48, r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r if r2 is None else r2, depth=h); return fin(act(), M, loc, rot, None, b)
def boule(r, M, loc=(0, 0, 0), sc=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=48, ring_count=32); return fin(act(), M, loc, rot, sc)
def tore(R_, r, M, loc=(0, 0, 0), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r, major_segments=64, minor_segments=20); return fin(act(), M, loc, rot)
def tube(pts, r, M, ferme=False, pointe=False):
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 5; c.use_fill_caps = True; s = c.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1); s.use_cyclic_u = ferme
    for i, (p, q) in enumerate(zip(s.bezier_points, pts)): p.co = q; p.handle_left_type = p.handle_right_type = 'AUTO'; p.radius = max(.04, 1.25 - i / (len(pts) - 1) * 1.21) if pointe else 1
    o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); o.data.materials.append(M); return o
def forme(pts, ep, M, loc=(0, 0, 0), rot=(0, 0, 0), b=.02): # contour 2D extrudé (plan XZ, face vers -Y)
    me = bpy.data.meshes.new('f'); n = len(pts); V = [(x, -ep / 2, z) for x, z in pts] + [(x, ep / 2, z) for x, z in pts]; me.from_pydata(V, [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i + n, (i + 1) % n + n, (i + 1) % n, i) for i in range(n)]); me.update()
    o = bpy.data.objects.new('f', me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return fin(o, M, loc, rot, None, b, False)
def etoile(r, n=5, k=.5, a0=90): return [(math.cos(math.radians(a0 + i * 180 / n)) * (r if i % 2 == 0 else r * k), math.sin(math.radians(a0 + i * 180 / n)) * (r if i % 2 == 0 else r * k)) for i in range(2 * n)]
_f = {}
def texte(s, t, M, loc, rot=(90, 0, 0), ep=.008, police='LilitaOne-Regular.ttf', al='CENTER'):
    if police not in _f: _f[police] = bpy.data.fonts.load(os.path.join(R, 'data', 'fonts', police))
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = t; c.font = _f[police]; c.align_x = al; c.align_y = 'CENTER'; c.extrude = ep; o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o); o.data.materials.append(M); o.location = loc; o.rotation_euler = [math.radians(x) for x in rot]; return o
def groupe(f, loc=(0, 0, 0), rot=(0, 0, 0), sc=1.):
    av = set(bpy.data.objects); f(); bpy.ops.object.empty_add(); e = act()
    for o in set(bpy.data.objects) - av - {e}:
        if o.parent is None: o.parent = e
    e.location = loc; e.rotation_euler = [math.radians(x) for x in rot]; e.scale = (sc,) * 3; return e
GM = {'metal': (.28, .9), 'brillant': (.15, .6), 'bois': (.6, 0), 'tuile': (.5, 0), 'tissu': (.85, 0), 'roche': (.85, 0)}
def modele(chemin, h=2., loc=(0, 0, 0), rot=(0, 0, 0)): # un modèle du jeu, mis à la hauteur h et centré
    av = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(R, 'data', 'modeles', chemin)); N = [o for o in set(bpy.data.objects) - av]; L = [o for o in N if o.type == 'MESH' and '_leger' not in o.name]
    for o in N:
        if o.type == 'MESH' and o not in L: o.hide_render = True
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3); bpy.context.view_layer.update()
    for o in L:
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            for i in range(3): lo[i] = min(lo[i], p[i]); hi[i] = max(hi[i], p[i])
        for i, s in enumerate(o.material_slots):
            if s.material:
                n = s.material.name.split('.')[0]
                if any(x.type == 'TEX_IMAGE' for x in s.material.node_tree.nodes): continue
                r, m = GM.get(n, (.6, 0)); M = mat(0xffffff, r, m, v=bool(o.data.color_attributes))
                if o.data.color_attributes: o.data.color_attributes[0].name = 'Color'
                s.material = M
    k = h / max(1e-6, max(hi - lo)); c = (lo + hi) / 2; bpy.ops.object.empty_add(); e = act()
    for o in N:
        if o.parent is None: o.parent = e; o.matrix_parent_inverse = Matrix.Translation(-c)
    e.scale = (k,) * 3; e.rotation_euler = [math.radians(x) for x in rot]; e.location = loc; return e
# ---- couleurs
OR, ACIER, BOIS, CUIR, BLANC, NOIR, PAPIER = 0xe8b23a, 0xb8c4d0, 0x8a5a34, 0x7a4a2a, 0xf4f0e6, 0x22242c, 0xf2e2b8
def symbole(M, r=.5, y=0, ep=.06): # le signe de l'installation : une étoile dans un anneau
    forme(etoile(r * .62, 4, .36), ep, M, (0, y, 0)); tore(r * .86, r * .07, M, (0, y, 0), (90, 0, 0))
    for a in (45, 135, 225, 315): boule(r * .10, M, (math.cos(math.radians(a)) * r * .58, y, math.sin(math.radians(a)) * r * .58))
def fiole(c, s=1., bouchon=BOIS, col=0xd8e8f0):
    boule(.72, mat(c, .12, 0, .55), (0, 0, -.35), (1, 1, .95)); boule(.80, mat(0xffffff, .02, 0, 0, .18), (0, 0, -.35), (1, 1, .97)); cyl(.26, .62, mat(c, .15, 0, .3), (0, 0, .42)); cyl(.32, .7, mat(0xffffff, .02, 0, 0, .16), (0, 0, .46)); tore(.33, .07, mat(OR, .25, 1), (0, 0, .70)); cyl(.25, .36, mat(bouchon, .7), (0, 0, .95))
    for x, z, r in ((-.28, -.15, .07), (.2, -.5, .09), (.05, -.05, .05), (-.1, -.62, .06), (.34, -.2, .045)): boule(r, mat(0xffffff, .2, 0, 1.2), (x, -.62, z))
def page(l=6, M=None, w=1.5, h=2.):
    boite((w, .03, h), mat(PAPIER, .9), b=.01)
    for i in range(l): L = w * (.72 if i % 3 != 2 else .48); boite((L, .012, .045), M or mat(0x4a3a6a, .8), (-(w * .76 - L) / 2, -.02, h * .36 - i * h * .125), b=0)
def champi(r=1.):
    cyl(.22 * r, .9 * r, mat(0xe8eef6, .7), (0, 0, -.1 * r), b=.05, r2=.17 * r); boule(.72 * r, mat(0x3a78e8, .3, 0, .12), (0, 0, .28 * r), (1, 1, .68)); cyl(.66 * r, .1 * r, mat(0xbcd4f6, .8), (0, 0, .25 * r), b=.04)
    for a, e, q in ((-110, 40, .13), (-60, 25, .10), (-85, 68, .11), (-150, 30, .09), (-25, 45, .11), (-85, 18, .07)): A, B = math.radians(a), math.radians(e); boule(q * r, mat(0xeaf4ff, .5, 0, .5), (math.cos(A) * math.cos(B) * .70 * r, math.sin(A) * math.cos(B) * .70 * r, .28 * r + math.sin(B) * .48 * r), (1, 1, .7))
def boulon(M=None):
    M = M or mat(0xd86a4a, .3, .8); cyl(.62, .36, M, (0, 0, .62), n=6, b=.06); cyl(.30, 1.5, M, (0, 0, -.25))
    for i in range(7): tore(.31, .05, mat(0x9a4a3a, .35, .8), (0, 0, .2 - i * .17), (5, 0, 0))
def carte_(c=0x3a6ad8):
    boite((1.9, .06, 1.2), mat(c, .3), b=.05); boite((1.9, .065, .22), mat(NOIR, .4), (0, 0, .33), b=0); boite((.34, .08, .28), mat(OR, .2, 1), (-.62, 0, -.08), b=.02); texte('ACCÈS', .26, mat(0xffffff, .4, 0, .4), (.28, -.045, -.06)); symbole(mat(0xffd84a, .3, 0, .6), .2, -.04, .03) if False else None
    for i in range(9): boite((.03 + .02 * (i % 3), .07, .17), mat(0xffffff, .5), (-.1 + i * .11, 0, -.38), b=0)
def cahier(c=0x8a2a3a, t='CRADOS'):
    boite((1.5, .30, 2.), mat(PAPIER, .9), (.03, 0, 0), b=.02)
    for y in (-.18, .18): boite((1.6, .06, 2.12), mat(c, .6), (0, y, 0), b=.03)
    cyl(.18, 2.12, mat(c, .6), (-.8, 0, 0), b=.02); texte(t, .30, mat(OR, .3, .8), (.05, -.22, .5)); forme(etoile(.3), .03, mat(OR, .3, .8), (.05, -.22, -.15))
def dossier(c=0xd8b070, t='', tache=False):
    boite((2., .05, 1.5), mat(c, .8), (0, .08, 0), b=.02); boite((.6, .05, .2), mat(c, .8), (-.6, .08, .82), b=.03); boite((1.85, .03, 1.42), mat(BLANC, .9), (.05, .03, .03), (0, 2, 0), b=.01); boite((2., .05, 1.42), mat(c, .8), (0, -.03, -.04), (-3, 0, 0), b=.02)
    for i, l in enumerate(t.split('\n')): texte(l, .21 if len(l) < 15 else .17, mat(0xa82a2a, .7), (0, -.075, .28 - i * .26), (87, 0, 0), .004)
    if tache: forme([(math.cos(a / 24 * 6.283) * (.26 + .06 * math.sin(a * 1.7)), math.sin(a / 24 * 6.283) * (.2 + .05 * math.cos(a * 2.3))) for a in range(24)], .012, mat(0xe8c42a, .3), (.62, -.10, -.42)), tube([(.2, -.3, -.75), (.55, -.42, -.9), (.95, -.3, -.7)], .11, mat(0xf2d03a, .4))
def caisse(M=None, s=1.):
    M = M or mat(0xb07a44, .75); boite((1.2 * s, 1.2 * s, 1.1 * s), M, b=.03); D = mat(0x7a5230, .75)
    for x in (-.56, .56):
        for y in (-.56, .56): boite((.16 * s, .16 * s, 1.16 * s), D, (x * s, y * s, 0), b=.02)
    for z in (-.5, .5):
        for y in (-.6, .6): boite((1.24 * s, .08 * s, .16 * s), D, (0, y * s, z * s), b=.02)
        for x in (-.6, .6): boite((.08 * s, 1.24 * s, .16 * s), D, (x * s, 0, z * s), b=.02)
def pelote():
    c = mat(0xd82a34, .85); boule(.78, mat(0xa81c28, .9)); rnd = random.Random(4)
    for k in range(26):
        u = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized(); q = u.to_track_quat('Z', 'Y').to_euler(); h = rnd.uniform(-.35, .35); o = tore(math.sqrt(.82 ** 2 - h * h), .05, c if k % 3 else mat(0xf0505a, .85)); o.rotation_euler = q; o.location = u * h
    tube([(.55, -.55, -.35), (1.0, -.7, -.72), (1.35, -.4, -.78), (1.0, -.1, -.78), (1.55, .2, -.78)], .05, c)
def coffret():
    b = mat(0x8a4a2a, .55); boite((1.9, 1.2, .8), b, (0, 0, -.3), b=.05); cyl(.6, 1.9, b, (0, 0, .1), (0, 90, 0), b=.05); o = mat(OR, .25, 1)
    for x in (-.7, .7): boite((.16, 1.28, .86), o, (x, 0, -.3), b=.03); cyl(.64, .16, o, (x, 0, .1), (0, 90, 0), b=.03)
    boite((.42, .12, .46), o, (0, -.62, .02), b=.04); cyl(.07, .1, mat(NOIR), (0, -.69, .05), (90, 0, 0), b=0); texte('NE PAS OUVRIR', .17, mat(BLANC, .7), (0, -.615, -.42))
def fragment(c=0xffe27a, e=2.2):
    forme(etoile(.95, 5, .52, 98), .34, mat(c, .15, 0, e), rot=(0, 0, 14), b=.12)
    for x, z, s in ((-.95, .7, .1), (1.05, .25, .13), (.75, -.8, .08), (-1.0, -.45, .09)): forme(etoile(s * 1.6, 4, .3), .03, mat(0xffffff, .2, 0, 3), (x, -.3, z), b=0)
def plume():
    p = mat(0xffc46a, .7, 0, .25); A = [(-.9 + t * 1.9, 0, -.9 + t * 1.8 + .25 * math.sin(t * 3)) for t in [i / 8 for i in range(9)]]; tube(A, .035, mat(BLANC, .6))
    for i in range(34):
        t = .2 + .8 * i / 33; x, z = -.9 + t * 1.9, -.9 + t * 1.8 + .25 * math.sin(t * 3); L = .50 * math.sin(min(1, (1.06 - t) * 2.2) * 1.57) * (.55 + .45 * min(1, (t - .15) * 5))
        for s in (1, -1): a = math.radians(43 + s * 42); boule(.5, mat([0xffc46a, 0xff8a4a][i % 5 == 0], .7, 0, .25), (x + math.cos(a) * L / 2, 0, z + math.sin(a) * L / 2), (L, .05, .10), (0, -math.degrees(a), 0))
def moteur():
    m = mat(ACIER, .25, 1); cyl(.72, .28, m, (0, 0, -.85), b=.06); cyl(.72, .28, m, (0, 0, .85), b=.06); cyl(.5, 1.5, mat(0xff7a3a, .2, 0, 3)); cyl(.58, 1.45, mat(0xffffff, .03, 0, 0, .14))
    for i in range(3): tore(.6, .06, mat(OR, .25, 1), (0, 0, -.45 + i * .45))
    for a in range(4): x, y = math.cos(a * 1.57 + .78) * .66, math.sin(a * 1.57 + .78) * .66; cyl(.07, 1.6, m, (x, y, 0), b=0)
    cyl(.2, .2, m, (0, 0, 1.08)); cyl(.2, .2, m, (0, 0, -1.08))
def boussole():
    boule(.95, mat(0xbfe4ff, .02, 0, 0, .20)); tore(.98, .07, mat(OR, .2, 1), rot=(78, 0, 0)); tore(.98, .05, mat(OR, .2, 1), rot=(14, 0, 0)); cyl(.62, .05, mat(0x2a3a78, .4), rot=(70, 0, 0)); forme([(0, .78), (.13, 0), (0, -.15), (-.13, 0)], .07, mat(0xff4a4a, .3, 0, 1.2), (0, -.1, .05), (-10, 30, 0)); forme([(0, -.62), (.11, 0), (-.11, 0)], .07, mat(0xffffff, .3, 0, .5), (0, -.1, .05), (-10, 30, 0)); forme(etoile(.16, 4, .35), .05, mat(0xffe87a, .2, 0, 4), (.48, -.2, .72), b=0)
def condensateur():
    m = mat(0x8a9aa8, .3, 1); cyl(.55, .9, mat(0x3a8a6a, .35), (0, 0, -.1)); cyl(.58, .16, m, (0, 0, .4)); cyl(.58, .16, m, (0, 0, -.6))
    for s in (-1, 1): cyl(.07, .7, m, (s * .25, 0, .85), b=0); boule(.13, mat(OR, .2, 1), (s * .25, 0, 1.2)); tube([(s * .25, 0, -.6), (s * .4, 0, -.95), (s * .8, -.1, -1.0)], .04, mat(0xd84a3a, .5))
    P = [(-.13, 1.2), (-.05, 1.32), (0, 1.12), (.06, 1.3), (.13, 1.2)]; tube([(x, -.02, z) for x, z in P], .03, mat(0xaaf0ff, .2, 0, 8)); texte('⚡' if False else '220 Mars', .2, mat(BLANC, .6), (0, -.57, -.1))
def plaque():
    boite((1.9, .14, 1.9), mat(0x7a8a96, .38, .9), b=.08); symbole(mat(0x5affb0, .25, 0, 2.2), .68, -.09, .05)
    for x in (-.78, .78):
        for z in (-.78, .78): cyl(.09, .08, mat(0xd0d8e0, .25, 1), (x, -.09, z), (90, 0, 0), b=.02)
    for x, z, r in ((.5, .62, 20), (-.6, -.3, -35), (.3, -.75, 50)): boite((.34, .02, .018), mat(0x4a545c, .7), (x, -.07, z), (0, r, 0), b=0)
def disque():
    cyl(.95, .07, mat(0xc8d4e8, .12, 1), rot=(90, 0, 0), b=.02)
    for i, c in enumerate((0xff7ab8, 0x7ad8ff, 0xffe07a, 0x8af0a0)): tore(.46 + i * .13, .022, mat(c, .2, 0, .8), (0, -.04, 0), (90, 0, 0))
    cyl(.28, .09, mat(0x3a4a8a, .3), rot=(90, 0, 0)); cyl(.10, .12, mat(NOIR), rot=(90, 0, 0))
def plans(c=0x2a5aa8):
    boite((2.1, .03, 1.5), mat(c, .8), b=.01); b = mat(0xd8ecff, .6, 0, .3)
    for s in (-1, 1): cyl(.1, 1.5, mat(c, .8), (s * 1.08, -.04, 0), b=0)
    tore(.42, .018, b, (-.15, -.03, .05), (90, 0, 0)); tore(.26, .014, b, (-.15, -.03, .05), (90, 0, 0))
    for a in range(0, 360, 45): A = math.radians(a); boite((.28, .015, .025), b, (-.15 + math.cos(A) * .58, -.025, .05 + math.sin(A) * .58), (0, -a, 0), b=0)
    for i in range(4): boite((.36, .015, .03), b, (.70, -.025, .35 - i * .14), b=0)
    texte('CRADOS !!!', .2, mat(0xff6a5a, .6, 0, .4), (.55, -.03, -.55))
def the():
    def f():
        P = [(0, 1.)] + [(.42 * math.sin(t / 8 * 3.1416) ** .8, 1. - t / 8 * 1.7) for t in range(1, 8)] + [(0, -.7)] + [(-.42 * math.sin(t / 8 * 3.1416) ** .8, 1. - t / 8 * 1.7) for t in range(7, 0, -1)]; forme(P, .06, mat(0x4aa84a, .4, 0, .1), b=.02); tube([(0, -.05, .9), (0, -.05, 0), (0, 0, -1.)], .03, mat(0x9ae08a, .5))
        for i in range(5):
            for s in (-1, 1): tube([(0, -.05, .55 - i * .25), (s * .27, -.05, .72 - i * .25)], .016, mat(0x9ae08a, .5))
    groupe(f, (0, 0, .25), (0, 24, -12)); 
    for x, z, s in ((-.6, -.85, .5), (.1, -.95, .6), (.75, -.85, .45)): boule(.5, mat(0xffffff, 1, 0, .2, .55), (x, .1, z), (s * 1.6, .4, s * .55))
def pepite(c=OR):
    rnd = random.Random(7)
    for x, y, z, s in ((0, 0, 0, .78), (-.55, -.1, -.3, .48), (.55, -.15, -.25, .55), (.15, -.35, -.45, .5)):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=s, subdivisions=2); o = act()
        for v in o.data.vertices: v.co *= rnd.uniform(.82, 1.12)
        fin(o, mat(c, .22, 1), (x, y, z), lisse=False)
def marchandise():
    caisse(); texte('FRAGILE', .26, mat(0xd83a2a, .6), (0, -.66, .1)); texte('LOURD ET CHER', .13, mat(0xd83a2a, .6), (0, -.66, -.15))
def bibelot():
    cyl(.5, .2, mat(0x6a4ad8, .3, .5), (0, 0, -.9)); boule(.62, mat(0x3ac8a0, .25, .2), (0, 0, -.25)); tore(.66, .07, mat(OR, .25, 1), (0, 0, -.25), (12, 8, 0)); boule(.2, mat(0xffffff, .2), (0, -.53, -.15)); boule(.1, mat(NOIR, .2), (0, -.70, -.14))
    for s in (-1, 1): tube([(s * .2, 0, .3), (s * .35, 0, .7), (s * .6, 0, .9)], .035, mat(0x3ac8a0, .3)); boule(.15, mat([0xff5ab0, 0xffe04a][s > 0], .2, 0, 4), (s * .62, 0, .95))
def friandise():
    M = mat(0xc87a3a, .7)
    for x, y, z, r in ((0, -.15, 0, 10), (-.75, .25, -.35, -20), (.75, .2, -.4, 35)):
        k = 1 if x == 0 else .62
        for s in (-1, 1): boule(.34 * k, M, (x + s * .36 * k, y, z + s * .10 * k)); boule(.34 * k, M, (x + s * .36 * k, y, z - .2 * k + s * .05))
        boite((.8 * k, .36 * k, .4 * k), M, (x, y, z - .08 * k), (0, -r, 0), b=.14 * k)
    forme(etoile(.22), .06, mat(0xffe27a, .2, 0, 2), (0, -.47, -.05)); boite((.01, .01, .01), M)
    for x, z in ((-.9, .6), (.95, .5), (.1, .85)): forme(etoile(.12, 4, .3), .03, mat(0xffffff, .2, 0, 3), (x, 0, z), b=0)
def medaille():
    for s in (-1, 1): boite((.34, .05, 1.1), mat([0x3a6ad8, 0xd84a5a][s > 0], .7), (s * .26, .08, .75), (0, s * 20, 0), b=.01)
    cyl(.75, .14, mat(OR, .2, 1), (0, 0, -.25), (90, 0, 0), b=.05); tore(.68, .05, mat(0xfff0b0, .2, 1), (0, -.08, -.25), (90, 0, 0)); forme(etoile(.5), .12, mat(0xfff6c8, .2, .6, .5), (0, -.08, -.25))
def sous():
    for i, (x, y, n) in enumerate(((-.55, .1, 4), (.1, .35, 7), (.6, -.1, 3))):
        for k in range(n): cyl(.42, .13, mat(OR, .22, 1), (x + .02 * ((k * 7) % 3 - 1), y, -.9 + k * .15), b=.03)
    def f(): cyl(.55, .14, mat(OR, .2, 1), rot=(90, 0, 0), b=.04); forme(etoile(.32), .08, mat(0xfff0b0, .2, .8), (0, -.07, 0))
    groupe(f, (-.1, -.65, -.38), (-12, 0, 12))
def cristal(c=0x3a1a5a, e=.15):
    M = mat(c, .08, .2, e); G = mat(0xb04aff, .2, 0, 5)
    for x, y, h, r, tl, ro in ((0, 0, 2., .34, 0, 0), (-.45, -.1, 1.2, .24, -24, 20), (.48, -.05, 1.35, .26, 22, 10), (.15, -.4, .8, .2, 8, 0)):
        def f(): cyl(r, h * .7, M, (0, 0, h * .35), n=6, b=.015); o = cyl(r, h * .3, M, (0, 0, h * .85), n=6, b=.015, r2=.01)
        groupe(f, (x, y, -.95), (0, tl, ro))
    for o in [o for o in bpy.data.objects if o.type == 'MESH']:
        for p in o.data.polygons: p.use_smooth = False
    tube([(-.05, -.33, -.7), (.03, -.33, -.2), (-.04, -.33, .3)], .02, G); boule(1.3, mat(0xb04aff, 1, 0, .6, .07))
def orbe(c, n):
    boule(1., mat(c, .05, 0, .55)); boule(1.05, mat(0xffffff, .01, 0, 0, .14)); boule(.19, mat(0xffffff, .2, 0, 3.5), (-.42, -.80, .55), (1.3, .5, .8), (0, 35, 0)); S = mat(0xffffff, .2, 0, 1.6); y = -1.08
    def L(p, r=.05): tube([(x, -math.sqrt(max(.05, 1.12 - x * x - z * z)), z) for x, z in p], r, S)
    D = {'feu': lambda: forme([(0, .6), (.14, .3), (.36, .1), (.38, -.2), (.2, -.45), (-.2, -.45), (-.38, -.2), (-.3, .1), (-.14, .05)], .05, S, (0, y, 0)), 'glace': lambda: [L([(math.cos(a) * .5, math.sin(a) * .5), (0, 0), (-math.cos(a) * .5, -math.sin(a) * .5)]) for a in (0.52, 1.57, 2.62)], 'foudre': lambda: forme([(.1, .6), (-.28, -.05), (-.02, -.05), (-.12, -.6), (.3, .12), (.04, .12), (.22, .6)], .05, S, (0, y, 0)), 'vent': lambda: [L([(-.5, z), (0, z + .1), (.3, z), (.38, z + .2), (.2, z + .25)], .045) for z in (-.35, -.05, .25)], 'terre': lambda: [forme([(-.55, -.35), (-.15, .35), (.05, .05), (.22, .28), (.55, -.35)], .05, S, (0, y, 0))], 'soin': lambda: (boite((.26, .05, .8), S, (0, y, 0)), boite((.8, .05, .26), S, (0, y, 0))), 'reveil': lambda: (boule(.22, S, (0, -1, 0), (1, .3, 1)), [L([(math.cos(a) * .36, math.sin(a) * .36), (math.cos(a) * .58, math.sin(a) * .58)]) for a in [i * .785 for i in range(8)]]), 'barriere': lambda: forme([(0, .5), (.42, .35), (.38, -.15), (0, -.55), (-.38, -.15), (-.42, .35)], .05, S, (0, y, 0)), 'hate': lambda: [forme([(-.1, .4), (.28, 0), (-.1, -.4), (-.1, -.15), (.03, 0), (-.1, .15)], .05, S, (x, y, 0)) for x in (-.25, .2)], 'poison': lambda: (boule(.3, S, (0, -1, .08), (1, .3, .9)), boite((.28, .05, .22), S, (0, y, -.25)), [boule(.08, mat(0x5a2a7a), (s * .12, -1.10, .07), (1, .3, 1)) for s in (-1, 1)]), 'drain': lambda: forme([(math.cos(a) * .5, math.sin(a) * .5) for a in [.9 + i * .28 for i in range(16)]] + [(math.cos(a) * .38 + .2, math.sin(a) * .38 + .08) for a in [5.0 - i * .25 for i in range(15)]], .05, S, (0, y, 0)), 'vitalite': lambda: forme([(0, -.5)] + [(.24 + .26 * math.cos(a), .15 + .26 * math.sin(a)) for a in [-.5 + i * .4 for i in range(9)]] + [(-.24 + .26 * math.cos(a), .15 + .26 * math.sin(a)) for a in [.3 + i * .4 for i in range(9)]], .05, S, (0, y, 0)), 'force': lambda: [forme([(-.4, -.05), (0, .3), (.4, -.05), (.4, -.25), (0, .08), (-.4, -.25)], .05, S, (0, y, z)) for z in (.15, -.2)], 'echo': lambda: [tore(r, .04, S, (0, -1.06, 0), (90, 0, 0)) for r in (.15, .33, .52)], 'sagesse': lambda: (boite((.45, .04, .6), S, (-.25, y, 0), (0, 0, 15)), boite((.45, .04, .6), S, (.25, y, 0), (0, 0, -15)))}
    D['garde'] = D['barriere']; D['vitesse'] = D['hate']; D['esprit'] = lambda: forme(etoile(.55, 4, .35), .05, S, (0, y, 0)); D['fortune'] = lambda: forme(etoile(.55), .05, S, (0, y, 0)); D[n]()
def griffes(a, b):
    boite((1.2, .5, .62), mat(b, .7), (0, 0, -.55), b=.18); boite((1.3, .56, .16), mat(a, .25, 1), (0, 0, -.38), b=.05)
    for i in range(4): x = -.45 + i * .3; tube([(x, -.1, -.35), (x + .02, -.35, .25), (x + .10, -.28, .75), (x + .22, -.02, 1.05)], .10, mat(a, .2, .9, .08), pointe=True); cyl(.1, .1, mat(OR, .3, 1), (x, -.13, -.25), (20, 0, 0))
def harnais(a, b):
    c = mat(b, .7); tore(.82, .13, c, (0, 0, .15), (74, 0, 0)); tore(.66, .11, c, (0, .35, -.45), (74, 0, 0))
    for s in (-1, 1): tube([(s * .55, -.35, -.35), (s * .5, -.05, -.6), (s * .42, .2, -.85)], .09, c)
    boite((.62, .16, .62), mat(a, .22, .9), (0, -.30, -.66), (0, 45, 0), b=.08); forme(etoile(.2), .08, mat(0xfff0b0, .2, .5, .6), (0, -.41, -.66))
    for i in range(9): A = math.radians(-20 + i * 27.5); o = cyl(.09, .24, mat(a, .2, 1), (math.cos(A) * .86, -.18, .2 + math.sin(A) * .86), (0, 90 - math.degrees(A), 0), b=0, r2=.01)
def dagues(a, b):
    def une():
        forme([(0, 1.1), (.15, .75), (.13, 0), (-.13, 0), (-.15, .75)], .07, mat(a, .15, .95, .06), b=.03); boite((.56, .16, .12), mat(b, .3, .8), (0, 0, -.04), b=.04); cyl(.085, .5, mat(CUIR, .8), (0, 0, -.33)); boule(.12, mat(b, .25, .8), (0, 0, -.62))
    groupe(une, (-.42, 0, -.15), (0, 34, 0), 1.05); groupe(une, (.42, -.18, -.15), (0, -34, 0), 1.05)
def tasse():
    M = mat(BLANC, .25); cyl(.62, 1.1, M, (-.1, .1, -.1)); cyl(.52, .05, mat(0x4a2a1a, .3), (-.1, .1, .46), b=0); tore(.34, .09, M, (.62, .1, -.1), (90, 0, 0))
    for i, l in enumerate(('MEILLEUR', 'PATRON', "DE L'UNIVERS")): texte(l, (.21, .27, .15)[i], mat(0xd83a2a, .5), (-.1, -.53, .2 - i * .25))
    groupe(carte_, (.25, -.6, -.84), (-78, 0, 18), .62)
def soupe():
    cyl(.55, .6, mat(0xe8604a, .3), (0, 0, -.55), r2=.95, b=.05); tore(.93, .07, mat(BLANC, .3), (0, 0, -.24)); cyl(.86, .05, mat(0xf0a03a, .25), (0, 0, -.28), b=0); tube([(.3, 0, -.25), (.8, .1, .3), (1.05, .15, .6)], .06, mat(BOIS, .6))
    for x, y in ((-.3, -.3), (.1, -.5), (.25, .1), (-.45, .1)): cyl(.10, .06, mat(0x6ab83a, .6), (x, y, -.22))
    vapeur()
def vapeur(z=.1):
    for x in (-.35, 0, .35): tube([(x, .1, z), (x + .12, .1, z + .3), (x - .08, .1, z + .6), (x + .06, .1, z + .9)], .045, mat(0xffffff, 1, 0, .5, .45))
def marmite():
    cyl(.72, .9, mat(0x3a3e4a, .35, .8), (0, .1, -.55), r2=.9, b=.12); tore(.9, .08, mat(0x5a606e, .3, .9), (0, .1, -.1)); cyl(.84, .05, mat(0x6a9af0, .2, 0, .4), (0, .1, -.12), b=0); [tore(.16, .05, mat(0x5a606e, .3, .9), (s * .95, .1, -.35), (90, 0, 0)) for s in (-1, 1)]
    groupe(champi, (-.3, 0, .05), (0, -18, 0), .45); groupe(champi, (.32, -.1, .05), (0, 22, 0), .42); groupe(champi, (.95, -.5, -.75), (0, 10, 0), .45); tube([(0, .3, -.1), (.35, .35, .6), (.5, .4, 1.0)], .06, mat(BOIS, .6)); vapeur(.3)
def mur():
    for x in (-1, 0, 1):
        for z in (-.75, .75): boite((1.04, .2, 1.54), mat(0x66767e, .4, .9), (x * 1.06, .1, z), b=.05)
    texte('PROJET', .42, mat(0x5affb0, .3, 0, 2), (0, -.03, .70)); texte('STELLAIRE', .42, mat(0x5affb0, .3, 0, 2), (0, -.03, .28)); groupe(lambda: symbole(mat(0x5affb0, .3, 0, 2), .42, 0, .05), (0, -.03, -.5)); boule(.07, mat(0x4aff6a, .2, 0, 10), (1.15, -.05, -.5)); rnd = random.Random(3)
    for k in range(5):
        x = (-1.45, -1.2, 1.2, 1.5, -1.0)[k]; z1 = (.0, .5, .55, -.2, .9)[k]; P = [(x + .08 * math.sin(i * 1.9 + k), -.08, 1.55 - i * (1.55 - z1) / 5) for i in range(6)]; tube(P, .03, mat(0x4a6a2a, .8))
        for p in P + [((a[0] + b[0]) / 2, -.08, (a[2] + b[2]) / 2) for a, b in zip(P, P[1:])]:
            for s in (-1, 1): boule(.13, mat(rnd.choice((0x4a9a3a, 0x3a8030, 0x6ab848)), .6), (p[0] + s * .12, -.13, p[2] + rnd.uniform(-.06, .06)), (1, .25, .72), (0, rnd.uniform(-50, 50), 0))
def ecran(t=True):
    boite((2.5, .3, 1.75), mat(0x5a6a78, .35, .8), (0, .1, 0), b=.1); boite((2.2, .1, 1.45), mat(0x0c1638, .2, 0, .15), (0, -.03, 0), b=.04); rnd = random.Random(2)
    for i in range(36): boule(.012 + .012 * rnd.random(), mat(0xffffff, .2, 0, 4), (rnd.uniform(-1.03, 1.03), -.09, rnd.uniform(-.66, .66)))
    boule(.42, mat(0xffd03a, .3, 0, 1.3), (.85, -.05, .45), (1, .2, 1)); boule(.27, mat(0xe8c48a, .4, 0, .5), (.25, -.08, -.1), (1, .25, 1)); tore(.42, .025, mat(0xfff0c8, .3, 0, .8), (.25, -.12, -.1), (76, 18, 0)); boule(.17, mat(0xe84a2a, .3, 0, .9), (-.6, -.08, .12), (1, .3, 1)); tore(.27, .018, mat(0x5affb0, .3, 0, 4), (-.6, -.12, .12), (90, 0, 0)); texte('MARS', .17, mat(0x5affb0, .3, 0, 3), (-.6, -.10, -.28)); texte('OÙ VOULEZ-VOUS ALLER ?', .13, mat(0xffffff, .3, 0, 2), (-.25, -.10, -.58))
def bouclier():
    modele('decor/vaisseau_1.glb', 1.5, rot=(0, 0, 30)); boule(1.12, mat(0x4ab8ff, .05, 0, .5, .22)); [tore(1.12, .015, mat(0x9ae4ff, .2, 0, 3), rot=r) for r in ((20, 20, 0), (75, 0, 30))]
def usine():
    groupe(lambda: caisse(mat(0x6a7480, .4, .7)), (-.0, .3, -.45), (0, 0, 12), 1.3); rnd = random.Random(5)
    for i in range(16): c = 0xb8c4d0 if i % 3 else 0xd89a4a; groupe(lambda: boulon(mat(c, .25, 1)), (rnd.uniform(-.55, .55), rnd.uniform(-.45, .5), .42 + rnd.uniform(0, .2)), (rnd.uniform(0, 180), rnd.uniform(0, 180), 0), .26)
    for x, z in ((-.35, 1.15), (.1, 1.45), (.45, 1.1)): groupe(lambda: boulon(mat(0xb8c4d0, .25, 1)), (x, 0, z), (40 * x * 5, 30, 0), .25)
def plan_olympe():
    boite((2.3, .03, 1.7), mat(0xd8b884, .9), b=.01); s = mat(0x8a3a24, .8); forme([(-.95, -.4), (-.55, .05), (-.35, -.05), (-.08, .55), (.12, .55), (.35, .1), (.5, .2), (.95, -.4)], .03, mat(0xc8603a, .8), (0, -.03, -.05)); tube([(-.95, -.05, -.62), (-.5, -.05, -.45), (-.2, -.06, -.3), (-.05, -.06, .0)], .018, s)
    for a in (45, -45): boite((.34, .03, .07), mat(0xe82020, .6, 0, .5), (.0, -.07, .14), (0, a, 0), b=.01)
    texte('LABO', .26, mat(0xa81818, .7), (.55, -.05, .58)); texte('Mont Olympe', .14, s, (.42, -.05, -.62))
def stele():
    P = [(-.85, -1.2), (.85, -1.2), (.85, .55)] + [(.85 * math.cos(a), .55 + .6 * math.sin(a)) for a in [i * 3.1416 / 12 for i in range(1, 12)]] + [(-.85, .55)]; forme(P, .35, mat(0x8a8e88, .9), b=.06); o = mat(0xffe08a, .3, .3, .9)
    cyl(.17, .05, o, (0, -.18, .72), (90, 0, 0)); [boite((.14, .04, .04), o, (math.cos(a) * .28, -.18, .72 + math.sin(a) * .28), (0, -math.degrees(a), 0), b=0) for a in [i * .785 for i in range(8)]]
    forme([(math.cos(a) * .23, math.sin(a) * .23) for a in [1. + i * .28 for i in range(16)]] + [(math.cos(a) * .17 + .1, math.sin(a) * .17 + .03) for a in [5.0 - i * .25 for i in range(15)]], .05, mat(0xd8e4ff, .3, .3, .9), (0, -.18, .05), b=0); forme(etoile(.16), .05, mat(0xaaf4ff, .3, 0, 1.4), (0, -.18, -.52), b=.01)
    for i, z in enumerate((.38, -.28, -.82)): boite((.9 - .1 * i, .03, .035), mat(0x5a5e58, .9), (0, -.18, z), b=0)
def levier(n):
    boite((1.3, .7, .5), mat(0x7a6a5a, .7), (0, 0, -.9), b=.06); cyl(.34, .3, mat(0xb87a3a, .3, 1), (0, 0, -.62), (90, 0, 0)); tube([(0, 0, -.6), (.35, 0, .1), (.62, 0, .62)], .09, mat(0xb87a3a, .3, 1)); boule(.17, mat(0xd83a2a, .3), (.66, 0, .7)); o = mat(0xffd84a, .3, .5, 1)
    def f():
        if n == 's': cyl(.3, .08, o, rot=(90, 0, 0)); [forme([(-.08, 0), (.08, 0), (0, .2)], .06, o, (math.sin(a) * .38, 0, math.cos(a) * .38), (0, math.degrees(a), 0), b=0) for a in [i * .785 for i in range(8)]]
        elif n == 'l': forme([(math.cos(a) * .5, math.sin(a) * .5) for a in [1. + i * .28 for i in range(16)]] + [(math.cos(a) * .37 + .2, math.sin(a) * .37 + .06) for a in [5.0 - i * .25 for i in range(15)]], .08, mat(0xd8e4ff, .3, .3, 1))
        else: forme(etoile(.5), .1, mat(0xaaf4ff, .3, 0, 1.6))
    groupe(f, (-.45, -.1, .35))
def affiche():
    im = bpy.data.images.load(os.path.join(R, 'data', 'textures', 'portraits.png')); M = bpy.data.materials.new('p'); M.use_nodes = True; N, L = M.node_tree.nodes, M.node_tree.links; t = N.new('ShaderNodeTexImage'); t.image = im; L.new(t.outputs[0], N['Principled BSDF'].inputs['Base Color']); N['Principled BSDF'].inputs['Roughness'].default_value = .8
    for x, y, r, s in ((-1.12, .25, -8, 'LE BEAU'), (1.12, .25, 7, 'LE MALIN'), (0, -.1, 1, 'LE GRAND')):
        def f():
            boite((1.25, .03, 1.75), mat(0xf0d8a0, .9), b=.01); bpy.ops.mesh.primitive_plane_add(size=1.02); o = act(); U = o.data.uv_layers[0].data; u0, v0 = 0, 1 - 2 / 7
            for l in U: l.uv = (u0 + l.uv[0] / 7, v0 + l.uv[1] / 7)
            fin(o, M, (0, -.022, .22), (90, 0, 0), lisse=False); texte('CRADOS', .27, mat(0xb82020, .7), (0, -.03, -.45), ep=.004); texte(s, .19, mat(0x3a2a4a, .7), (0, -.03, -.69), ep=.004); [tube([(0, -.035, .12), (q * .12, -.035, .17), (q * .26, -.035, .09), (q * .33, -.035, .19)], .028, mat(0x1a1a20, .5)) for q in (-1, 1)]
        groupe(f, (x, y, 0), (0, r, 0))
def cables():
    boite((2.3, .3, 1.9), mat(0x4a5462, .4, .8), (0, .2, 0), b=.08); boite((1.95, .1, 1.55), mat(0x1c2028, .6), (0, .04, 0), b=.04)
    for x, c in ((-.6, 0x3a7af0), (0, 0xe83a34), (.6, 0xf6cf2a)): tube([(x, -.05, .7), (x + .14, -.18, .3), (x - .12, -.2, -.2), (x, -.05, -.7)], .085, mat(c, .35, 0, .15)); [boite((.3, .2, .2), mat(ACIER, .3, 1), (x, -.03, z), b=.03) for z in (.7, -.7)]
    boite((.62, .03, .27), mat(BLANC, .8), (.58, -.34, .02), (0, -8, 0), b=.01); texte('LE BON', .15, mat(0xc82020, .7), (.58, -.37, .02), (90, -8, 0))
def porte3():
    boite((2.5, .3, 2.4), mat(0x4a5664, .4, .85), (0, .2, 0), b=.08)
    for s in (-1, 1): boite((1.1, .14, 2.05), mat(0x6a7886, .35, .9), (s * .57, .02, 0), b=.05)
    for i in range(3): z = .6 - i * .6; boite((.66, .14, .42), mat(NOIR, .5), (0, -.08, z), b=.05); boule(.065, mat(0x4aff6a, .2, 0, 8), (.22, -.16, z + .1)); groupe(carte_, (-.05, -.2, z - .03), (-70, 0, 0), .25)
def astre_mort():
    boule(.95, mat(0x08080c, .9), (0, .3, .15)); tore(1.0, .03, mat(0x8a5aff, .3, 0, 3), (0, .3, .15), (90, 0, 0)); rnd = random.Random(8)
    for i in range(11):
        a = i * .571; bpy.ops.mesh.primitive_ico_sphere_add(radius=rnd.uniform(.09, .24), subdivisions=2); o = act()
        for v in o.data.vertices: v.co *= rnd.uniform(.75, 1.15)
        fin(o, mat(0x6a6078, .9), (math.cos(a) * rnd.uniform(1.15, 1.4), -.2, .1 + math.sin(a) * rnd.uniform(1.05, 1.3)), lisse=False)
def toit_dore():
    modele('decor/pagode_1.glb', 1.7, (0, .6, .15)); rnd = random.Random(1)
    for i in range(14): boule(.5, mat(0xffffff, 1, 0, .25, .55), (rnd.uniform(-1.4, 1.4), rnd.uniform(-.3, .5), rnd.uniform(-1.05, -.55)), (rnd.uniform(1, 1.7), .6, rnd.uniform(.4, .7)))
    forme([(-1.6, -1.2), (-.9, -.5), (-.35, -.72), (.3, -.55), (.95, -.35), (1.6, -1.2)], .3, mat(0x6a7a8a, .9), (0, 1., 0))
def nuit(n, r=7, y=3.2): # un ciel étoilé derrière la scène
    rnd = random.Random(n); [boule(rnd.uniform(.012, .03), mat(0xffffff, .2, 0, 6), (rnd.uniform(-2., 2.), 2.4, rnd.uniform(-.2, 1.9))) for _ in range(60)]
def legende1(): # une étoile se pose doucement près de la forêt
    nuit(4); boite((14, 12, .3), mat(0x2a4a3a, .9), (0, .3, -1.35), b=.05).name = 'sol'
    for x, y, h in ((-1.9, 1.6, 1.5), (-1.5, 2., 1.8), (-1.1, 1.8, 1.4), (1.3, 1.9, 1.7), (1.7, 1.6, 1.5), (2., 2., 1.8), (.4, 2.1, 1.3)): cyl(.07, .3, mat(0x4a3424), (x, y, -1.1)); [cyl(.42 - k * .1, h * .38, mat(0x1e4a3e, .9), (x, y, -.85 + k * h * .24), r2=.02) for k in range(3)]
    for x, y in ((-1.5, -.9), (1.75, -.7)): boite((.8, .6, .55), mat(0xd8c8a8, .8), (x, y, -.93)); forme([(-.52, 0), (.52, 0), (0, .45)], .72, mat(0x8a3a30, .7), (x, y, -.66)); boite((.16, .02, .18), mat(0xffd070, .3, 0, 4), (x - .18, y - .31, -.93), b=0); boite((.16, .02, .18), mat(0xffd070, .3, 0, 4), (x + .18, y - .31, -.93), b=0)
    groupe(lambda: forme(etoile(.5, 5, .5), .22, mat(0xfff0a0, .2, 0, 3.2), b=.08), (.15, .5, .95)); boule(.75, mat(0xfff0a0, 1, 0, .7, .10), (.15, .5, .95)); cyl(.55, 1.9, mat(0xfff0a0, 1, 0, .5, .10), (.15, .5, -.2), b=0, r2=.16)
def legende2(): # l'herbe brûlée, l'épée et le bâton
    boite((20, 24, .3), mat(0x6aa84a, .9), (0, 0, -1.35), b=.05).name = 'sol'; cyl(1.5, .04, mat(0x2a2420, .95), (0, 0, -1.19), b=0); tore(1.5, .06, mat(0x4a3a28, .95), (0, 0, -1.19)); tore(.95, .03, mat(0xff8a3a, .6, 0, 1.5), (0, 0, -1.17)); rnd = random.Random(9)
    for i in range(70):
        a, d = rnd.uniform(0, 6.28), rnd.uniform(1.6, 2.); cyl(.03, rnd.uniform(.2, .4), mat([0x7ac050, 0x5a9a40][i % 2], .8), (math.cos(a) * d, math.sin(a) * d * .9, -1.08), (rnd.uniform(-15, 15), rnd.uniform(-15, 15), 0), b=0, r2=.004)
    modele('objets/effy1.glb', 2.5, (-.1, -.1, -.15), EPEE); modele('objets/aurora1.glb', 2.6, (.75, .25, -.05), (90, 12, 0))
    for x, z in ((-.75, .55), (.25, .75), (-.5, -.3), (.95, -.5)): forme(etoile(.10, 4, .3), .03, mat(0xfff0a0, .2, 0, 4), (x, -.5, z), b=0)
EPEE = (-90, 0, 0)
K = lambda f, **k: (lambda: f(**k))
I = {} # nom : (fond, fonction, rotation (x, z))
def add(n, fond, f, rot=(0, 18)): I[n] = (fond, f, rot)
for n, c in (('sante', 0xf04a5a), ('pouvoir', 0x3a7af0), ('antidote', 0x5ac85a)): add(n, 0x8ab8d8, K(fiole, c=c))
add('sante2', 0xe8b0a0, K(fiole, c=0xff3048, bouchon=OR)); add('sante3', 0xf0cc80, K(fiole, c=0xff2aa0, bouchon=0xfff0b0)); add('pouvoir2', 0xa0b0e8, K(fiole, c=0x5a4aff, bouchon=OR)); add('elixir', 0x5a4a9a, K(fiole, c=0xffe27a, bouchon=0x9a6aff)); add('plume', 0x7ab0c8, plume, (0, 0))
for n, c, f, r in (('moteur', 0x4a6a9a, moteur, (12, 0)), ('boussole', 0x5a5a9a, boussole, (0, 0)), ('condensateur', 0xd8a078, condensateur, (0, 12)), ('plaque', 0x8ab07a, plaque, (-8, 20)), ('cristalnoir', 0x9a8ab8, cristal, (0, 0)), ('disque', 0xc88a6a, disque, (0, 24)), ('fragment', 0x3a4a8a, fragment, (0, 0)), ('plans', 0xb89a78, plans, (-6, 10)), ('carte', 0x8a98a8, K(carte_), (-6, 18)), ('document', 0xa88a78, page, (-8, 16)), ('champignon', 0x8ac07a, champi, (8, 0)), ('boulon', 0xe0b890, boulon, (0, 0)), ('the', 0x9ac8c0, the, (0, 0)), ('pepite', 0xc88a6a, pepite, (0, 0)), ('pelote', 0x9ac88a, pelote, (0, 0)), ('coffret', 0x8ab078, coffret, (10, 24)), ('marchandise', 0xe0a080, marchandise, (12, 24)), ('bibelot', 0xe8a890, bibelot, (0, 10)), ('friandise', 0xe8a8b8, friandise, (8, 0)), ('medaille', 0x4a5aa8, medaille, (0, 14)), ('sous', 0x7ab090, sous, (10, 0))): add(n, c, f, r)
for n, c in (('feu', 0xff6a2a), ('glace', 0x5ac4ff), ('foudre', 0xf0c420), ('vent', 0x5ad89a), ('terre', 0xb07a3a), ('soin', 0x3ad05a), ('reveil', 0xf0d060), ('barriere', 0x5a84f8), ('hate', 0xff6ac0), ('poison', 0xa040e0), ('drain', 0x9a8ae0), ('vitalite', 0xe03a4a), ('esprit', 0x4a6aff), ('force', 0xff8a3a), ('fortune', 0xf0b820), ('echo', 0xa8b4c8), ('vitesse', 0x20d8c8), ('sagesse', 0x8a5aff), ('garde', 0x8088a0)): add(n, 0x3a4274, K(orbe, c=c, n=n), (0, 0))
C1 = (0xb9aca0, 0xdfe6ee, 0xcfe8d8, 0xb8d4ff, 0xc8a8ff, 0x7fe0b0, 0xffb07a, 0xffe27a, 0xffffff); C2 = (0x7a5a3a, 0xc9962c, 0x4a8a4a, 0x3a6ad8, 0xa04ad8, 0x2a8a6a, 0xc83a2a, 0xe89a1c, 0xff7ab8)
for i in range(9):
    for w, f in (('belle', griffes), ('vicky', harnais), ('fox', dagues)): add(w + str(i + 1), 0x6a88b0, K(f, a=C1[i], b=C2[i]), (0, 12))
    for w, h, r in (('maurice', 2.1, (0, 0, 0)), ('timeo', 2.5, (0, 0, 0)), ('aurora', 2.7, (0, 0, 0)), ('effy', 2.7, (0, 0, 0))):
        if w != 'effy' or i < 5: add(w + str(i + 1), 0x6a88b0 if w != 'effy' else 0x4a5aa0, K(modele, chemin='objets/%s%d.glb' % (w, i + 1), h=h), ('arme', w))
add('soupe', 0xe8c090, soupe, (22, 0)); add('recette', 0xe0b080, marmite, (18, 0)); add('mur', 0x5a7a4a, mur, (0, 12)); add('ecran', 0x3a4460, ecran, (0, 10)); add('bouclier', 0x1a2050, bouclier, (10, 0)); add('usine', 0xb89080, usine, (16, 0)); add('plan_olympe', 0xa87a60, plan_olympe, (-6, 8)); add('stele', 0x6a8a8a, stele, (0, 16)); add('levier_soleil', 0x7a8a9a, K(levier, n='s'), (0, 10)); add('levier_lune', 0x5a6a9a, K(levier, n='l'), (0, 10)); add('levier_etoile', 0x6a6aa0, K(levier, n='e'), (0, 10)); add('tasse', 0x8a98a8, tasse, (18, 0)); add('dossier_armee', 0x7a8896, K(dossier, t='PROJET\nARMÉE'), (-8, 14)); add('dossier_eteigneur', 0x7a8896, K(dossier, t='ÉTEIGNEUR\nSTELLAIRE\n96 %', tache=True), (-8, 12)); add('dossier_animaux', 0x7a8896, K(dossier, t='ANIMAUX\nCAPTURÉS\nLOT 12'), (-8, 14)); add('affiche', 0xa87868, affiche, (0, 6)); add('cahier', 0x6a5a7a, cahier, (-6, 22)); add('cables', 0x6a7484, cables, (0, 12)); add('porte3', 0x5a6674, porte3, (0, 12)); add('astre_mort', 0x1c1c38, astre_mort, (0, 0)); add('toit_dore', 0xc8d4e0, toit_dore, (4, 0))
def poisson(c, v, l=1., h=1., raies=None, e=0.): # de profil, tête à gauche
    M = mat(c, .3, .2, e); N = mat(v, .4, .1, e); boule(1, M, (0, 0, 0), (1.25 * l, .38, .62 * h)); boule(1, N, (.02, 0, -.12 * h), (1.15 * l, .36, .50 * h)); q = 1.15 * l
    for s in (1, -1): boule(.5, M, (q + .30, 0, s * .34 * h), (.85, .13, .42), (0, -s * 42, 0))
    boule(.5, N, (.1, 0, .62 * h), (1.0 * l, .09, .55 * h), (0, 12, 0)); boule(.3, N, (-.25 * l, -.34, -.10), (.9, .12, .5), (0, -25, 0)); boule(.15, mat(0xffffff, .2), (-.80 * l, -.28, .14 * h)); boule(.085, mat(0x14141c, .1), (-.83 * l, -.40, .15 * h)); tube([(-1.22 * l, -.12, -.08), (-1.08 * l, -.26, -.15), (-.92 * l, -.33, -.12)], .025, mat(0x5a3a3a, .6))
    for i in range(4 if raies else 0): boule(.5, mat(raies, .4), (-.35 * l + i * .36 * l, 0, .06), (.14, .80, (1.16 - .12 * abs(i - 1)) * h))
def p_soulier():
    M = mat(0x7a4a2c, .7); boite((2.0, .8, .22), mat(0x3a2418, .8), (0, 0, -.75), b=.09); boule(1, M, (-.52, 0, -.40), (.66, .40, .40)); cyl(.42, 1.15, M, (.50, 0, .05), b=.08); boule(1, M, (.32, 0, -.42), (.75, .41, .38)); tore(.42, .06, mat(0x5a3420, .7), (.50, 0, .62)); [tube([(-.12 + i * .11, -.42, -.18 + i * .2), (.0 + i * .11, -.5, -.05 + i * .2), (.12 + i * .08, -.42, -.12 + i * .2)], .03, mat(0xe8dcc0, .7)) for i in range(3)]; tube([(.5, 0, .6), (.7, -.1, 1.0), (.45, -.15, 1.25)], .05, mat(0x5aa84a, .6)); boule(.16, mat(0x6ab858, .6), (.42, -.15, 1.28), (1, .4, 1.5)); [boule(.07, mat(0x9ad8f0, .1, 0, 0, .8), (x, -.5, z)) for x, z in ((-.9, -.2), (.95, .1), (-.2, -.5))]
def p_seche(): poisson(0xc8a468, 0xe0c898, 1, .72, 0xa07a48); tube([(-1.2, 0, .3), (-1.35, 0, .9), (-1.1, 0, 1.35)], .035, mat(0xe8dcc0, .8))
def p_anguille(): M = mat(0x3a4a9a, .3, .2); tube([(-1.5, 0, .35), (-.9, -.1, .75), (-.2, 0, .15), (.5, .1, -.5), (1.2, 0, -.05), (1.7, 0, .55)][::-1], .26, M, pointe=False); boule(.36, M, (-1.5, 0, .35), (1.15, .85, .85)); boule(.12, mat(0xffffff, .2), (-1.62, -.26, .46)); boule(.07, mat(0x14141c, .1), (-1.65, -.36, .47)); [forme([(0, .3), (.12, .04), (.03, .04), (.1, -.3), (-.12, .0), (-.02, .0), (-.1, .3)], .05, mat(0xffe04a, .2, 0, 4), (x, -.5, z), b=.01) for x, z in ((-.5, 1.05), (.35, .55), (1.15, -.75), (-.3, -.55))]
def p_carpe(): poisson(0xf0903a, 0xffe0a8, 1, 1.05, None, .25); [boule(.10, mat(0xfff0a0, .2, 0, 7), (x, -.52 - .1 * (i % 2), z)) for i, (x, z) in enumerate(((-.3, .25), (.15, -.1), (.55, .2), (-.1, -.3), (.3, .42)))]; [tube([(-1.15, -.15, -.15), (-1.4, -.2, -.25 - .1 * s), (-1.55, -.2, -.1 - .2 * s)], .03, mat(0xf0903a, .4)) for s in (0, 1)]
def p_silencieux():
    poisson(0x4a6a8a, 0xa8c8d8, 1.12, 1.12, None, .05); [tube([(-1.15, -.2, -.2), (-1.35 - .1 * i, -.35, -.6), (-1.05 + .05 * i, -.35, -1.05 - .12 * i)], .05, mat(0xf0f4f8, .8), pointe=True) for i in range(4)]; tube([(-1.12, -.36, .42), (-.9, -.46, .5), (-.68, -.44, .42)], .05, mat(0xf0f4f8, .8)); groupe(lambda: [cyl(.34, .22, mat(0xf0c040, .25, 1), (0, 0, 0), b=.02)] + [cyl(.09, .3, mat(0xf0c040, .25, 1), (.27 * math.cos(i * 1.257), .27 * math.sin(i * 1.257), .22), r2=.01, b=0) for i in range(5)], (-.45, 0, .84), (0, -12, 0)); [boule(.05, mat(0xffffff, .2, 0, 8), (x, -.7, z)) for x, z in ((1.2, .9), (-1.5, .75), (.5, -1.0), (1.6, -.5))]
E_ = 0x3a9aa0; add('peche_soulier', 0x6a9a9a, p_soulier, (8, 0)); add('peche_seche', E_, p_seche, (4, 0)); add('peche_goujon', E_, lambda: poisson(0x8ab0c8, 0xe8f4f8, .9, .8), (4, 0)); add('peche_perche', E_, lambda: poisson(0x8ab84a, 0xf0f0b0, 1, 1, 0x3a6a3a), (4, 0)); add('peche_anguille', 0x2a5a7a, p_anguille, (4, 0)); add('peche_carpe', 0x1a3a5a, p_carpe, (4, 0)); add('peche_silencieux', 0x14284a, p_silencieux, (4, 0))
add('legende1', 0x1a2454, legende1, (0, 0)); add('legende2', 0x9ac4e8, legende2, (12, 0))
def rendre(n):
    fond, f, rot = I[n]; bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear(); _f.clear(); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = 14; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.cycles.transparent_max_bounces = 16; S.render.resolution_x = S.render.resolution_y = TAILLE; S.view_settings.view_transform = 'Standard'
    def tout(): f()
    if rot[0] == 'arme':
        groupe(tout); bpy.context.view_layer.update(); L = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render]; P = [o.matrix_world @ Vector(b) for o in L for b in o.bound_box]; d = [max(p[i] for p in P) - min(p[i] for p in P) for i in range(3)]; g = [o for o in bpy.data.objects if o.parent is None][0]; ax = d.index(max(d)); mi = d.index(min(d))
        M = Matrix.Identity(3); A = [Vector((0, 0, 0))] * 3; A[ax] = Vector((0, 0, 1)); A[mi] = Vector((0, -1, 0)); A[3 - ax - mi] = Vector((1, 0, 0)); M = Matrix((A[0], A[1], A[2])).transposed()
        if M.determinant() < 0: A[3 - ax - mi] = Vector((-1, 0, 0)); M = Matrix((A[0], A[1], A[2])).transposed()
        g.matrix_world = Matrix.Rotation(math.radians(0 if rot[1] == 'maurice' else 38), 4, 'Y') @ Matrix.Rotation(math.radians(-22), 4, 'Z') @ (Matrix.Rotation(math.radians(90), 4, 'Y') if rot[1] == 'maurice' else Matrix.Identity(4)) @ M.to_4x4()
    else: groupe(tout, (0, 0, 0), (rot[0], 0, rot[1]))
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = [o.matrix_world @ Vector(b) for o in bpy.data.objects if o.type in ('MESH', 'CURVE', 'FONT') and not o.hide_render and not o.name.startswith('sol') for b in o.evaluated_get(dg).bound_box]; lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); c = (lo + hi) / 2; r = max(hi.x - lo.x, (hi.z - lo.z) * 1.0) / 2
    bpy.ops.mesh.primitive_plane_add(size=60); o = act(); fin(o, mat(fond, .9), (0, c.y + 4 + r, 0), (90, 0, 0), lisse=False); bpy.ops.mesh.primitive_plane_add(size=60); fin(act(), mat(fond, .8), (0, 0, lo.z - .12 * r), lisse=False)
    ca = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', ca); S.collection.objects.link(co); S.camera = co; ca.angle = math.radians(26); D = r * 1.16 / math.tan(math.radians(13)) + (hi.y - lo.y) * .35; co.location = c + Vector((0, -D, D * .10)); co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler()
    for loc, e, s, col in (((-3, -4, 5), 520, 3, (1, .95, .86)), ((4.5, -3, 2), 190, 4, (.75, .85, 1)), ((1, 3, 4), 330, 2, (1, .9, 1))):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = e * r * r * 1.15; l.size = s * r; l.color = col; q = bpy.data.objects.new('l', l); S.collection.objects.link(q); q.location = c + Vector(loc) * r; q.rotation_euler = (c - q.location).to_track_quat('-Z', 'Y').to_euler()
    W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .75, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .55
    os.makedirs(OUT, exist_ok=True); S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 88; S.render.filepath = os.path.join(OUT, n + '.jpg'); bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    for n in (sys.argv[1:] or list(I)): rendre(n); print('image', n, flush=True)
