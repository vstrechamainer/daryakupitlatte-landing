"""Предметы «Встречи»: python props.py <имя> <куда.png> [размер] [сэмплы]. Нужен пакет bpy 4.5 (Blender)."""
import bpy, sys, math, random
from mathutils import Vector, Euler, noise
name, out = sys.argv[1:3]; SIZE = int(sys.argv[3]) if len(sys.argv) > 3 else 360; SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 48
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(7)
sc = bpy.context.scene; D = bpy.data; root = D.objects.new('root', None); sc.collection.objects.link(root)
def hexc(h): return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in (1,3,5))+(1,)
def mat(color, metal=0, rough=.4, coat=0, bump=None, sss=0, emit=0):
    m = D.materials.new('m'); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = hexc(color)
    b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .08
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.12,.08,.04)
    if emit: b.inputs['Emission Color'].default_value = hexc(color); b.inputs['Emission Strength'].default_value = emit
    if bump:
        t = n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = bump[0]; t.inputs['Detail'].default_value = 6; c = n.nodes.new('ShaderNodeTexCoord'); u = n.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump[1]; u.inputs['Distance'].default_value = .02
        n.links.new(c.outputs['Object'], t.inputs['Vector']); n.links.new(t.outputs['Fac'], u.inputs['Height']); n.links.new(u.outputs['Normal'], b.inputs['Normal'])
        if len(bump) > 2:
            r = n.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .72; r.color_ramp.elements[0].color = hexc(bump[2]); r.color_ramp.elements[1].color = hexc(color)
            t2 = n.nodes.new('ShaderNodeTexNoise'); t2.inputs['Scale'].default_value = bump[3]; n.links.new(c.outputs['Object'], t2.inputs['Vector']); n.links.new(t2.outputs['Fac'], r.inputs['Fac']); n.links.new(r.outputs['Color'], b.inputs['Base Color'])
    return m
def obj(verts, faces, m, smooth=True, parent=root, mats=None, idx=None):
    me = D.meshes.new('x'); me.from_pydata(verts, [], faces); me.validate(); o = D.objects.new('x', me); sc.collection.objects.link(o); o.parent = parent
    for q in (mats or [m]): me.materials.append(q)
    if idx: me.polygons.foreach_set('material_index', idx)
    me.polygons.foreach_set('use_smooth', [smooth]*len(me.polygons)); me.update(); return o
def lathe(prof, m, seg=128, wob=None, mats=None, pick=None, parent=root):
    v, f, ix = [], [], []
    for i, (r, z) in enumerate(prof):
        for s in range(seg):
            a = s/seg*2*math.pi; q = r+(wob(a, z) if wob else 0); v.append((q*math.cos(a), q*math.sin(a), z))
    for i in range(len(prof)-1):
        for s in range(seg):
            f.append((i*seg+s, i*seg+(s+1)%seg, (i+1)*seg+(s+1)%seg, (i+1)*seg+s)); ix.append(pick(s/seg, i) if pick else 0)
    return obj(v, f, m, parent=parent, mats=mats, idx=ix if pick else None)
def curve(pts, n=10):
    P = [Vector((*p, 0)) for p in pts]; o = []
    for i in range(len(P)-1):
        a, b, c, d = P[max(i-1,0)], P[i], P[i+1], P[min(i+2,len(P)-1)]
        for k in range(n):
            t = k/n; q = .5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3); o.append((max(q.x,0), q.y))
    return o+[pts[-1]]
def mod(o, kind, **k):
    m = o.modifiers.new(kind, kind)
    for a, b in k.items(): setattr(m, a, b)
    return m
def link(o, parent=root):
    for c in o.users_collection: c.objects.unlink(o)
    sc.collection.objects.link(o); o.parent = parent; return o
def prim(op, m, smooth=True, **k):
    getattr(bpy.ops.mesh, op)(**k); o = bpy.context.object; o.parent = root; o.data.materials.append(m)
    o.data.polygons.foreach_set('use_smooth', [smooth]*len(o.data.polygons)); return o
rot = (0,0,0)
if name == 'mic':
    chrome = mat('#d8d8dc', 1, .22); body = mat('#26262b', .7, .38, 0, (90,.12)); foam = mat('#0c0c0d', 0, .95)
    prim('primitive_uv_sphere_add', foam, segments=48, ring_count=32, radius=.5, location=(0,0,1.0))
    for k in range(2):
        g = prim('primitive_uv_sphere_add', chrome, segments=64, ring_count=40, radius=.555, location=(0,0,1.0)); g.scale = (1,1,.98)
        if k: g.rotation_euler = (0,0,math.pi/64)
        mod(g, 'WIREFRAME', thickness=.017, use_even_offset=False)
    lathe(curve([(.5,.86),(.585,.87),(.6,.95),(.6,1.03),(.585,1.1),(.53,1.11)],6), chrome)
    lathe([(.0,.42),(.34,.42),(.37,.47),(.43,.6),(.5,.76),(.53,.86),(.5,.9)], chrome); 
    lathe([(.3,.3),(.35,.31),(.36,.36),(.36,.41),(.33,.43)], mat('#111113',0,.5))
    lathe([(0,-2.0),(.2,-2.0),(.215,-1.97),(.215,-1.9),(.225,-1.86),(.335,.28),(.33,.33),(.2,.34)], body)
    lathe([(.17,-2.18),(.19,-2.18),(.195,-2.0),(.17,-2.0)], chrome)
    s = prim('primitive_cube_add', chrome, size=1, location=(.0,-.29,-.35)); s.scale = (.1,.05,.26); mod(s,'BEVEL',width=.02,segments=4)
    s = prim('primitive_cube_add', mat('#0a0a0b',0,.4), size=1, location=(0,-.315,-.3)); s.scale = (.055,.05,.09); mod(s,'BEVEL',width=.012,segments=3)
    rot = (.42, .62, .1)
elif name == 'pot':
    clay = mat('#a9603f', 0, .62, .12, (30,.45,'#7d4229',2.6))
    w = lambda a, z: .006*math.sin(z*52+a)+.005*math.sin(z*31+a*2)+.014*math.sin(a*2+z*3)
    lathe(curve([(0,.02),(.45,.02),(.62,.1),(.86,.5),(.9,.85),(.72,1.25),(.5,1.52),(.47,1.66),(.6,1.84),(.64,1.87),(.6,1.88),(.5,1.8),(.41,1.66),(.44,1.5),(.62,1.2),(.78,.8),(.7,.4),(0,.2)],12), clay, wob=w)
    lathe([(0,-.12),(1.32,-.12),(1.36,-.09),(1.36,-.02),(1.32,.015),(0,.015)], mat('#aeb0b6',1,.32,0,(40,.15)))
    lathe([(0,-.42),(.3,-.42),(.3,-.12)], mat('#3a3a40',.8,.4))
    for i in range(46):
        a = random.random()*6.28; r = random.uniform(.68,1.24); b = prim('primitive_ico_sphere_add', clay, subdivisions=2, radius=random.uniform(.012,.05), location=(r*math.cos(a),r*math.sin(a),.02)); b.scale = (1.5,1,.45); b.rotation_euler = (0,0,a)
    rot = (.34, 0, .4)
elif name == 'popcorn':
    A, B = mat('#e8331c',0,.42,.25), mat('#fbf6ec',0,.42,.25)
    ped = lambda a, z: .012*math.cos(a*20)
    lathe([(0,-1.1),(.62,-1.1),(.635,-1.09),(.9,.66),(.925,.68),(.93,.72),(.905,.74),(.88,.72),(.86,.6),(.6,-1.05)], A, seg=160, wob=ped, mats=[A,B], pick=lambda s,i: int(s*20)%2)
    corn = mat('#fff3d2', 0, .62, 0, (16,.5,'#f0b950',3.2), .25); protos = []
    for k in range(7):
        mb = D.metaballs.new('b'); mb.resolution = .035; mb.render_resolution = .035; mb.threshold = .55; mo = D.objects.new(f'corn{k}', mb); sc.collection.objects.link(mo)
        for j in range(random.randint(6,8)):
            e = mb.elements.new(); d = Vector([random.gauss(0,1) for _ in range(3)]).normalized()*random.uniform(.09,.16); e.co = d; e.radius = random.uniform(.12,.2)
        bpy.context.view_layer.update(); me = D.meshes.new_from_object(mo.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(mo)
        for v in me.vertices: v.co += v.co.normalized()*(.028*noise.noise(v.co*9+Vector((k*9,0,0)))+.012*noise.noise(v.co*24))
        me.materials.clear(); me.materials.append(corn); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); protos.append(me)
    lathe([(0,.5),(.84,.5)], corn)
    pts = []
    for i in range(9000):
        a = random.random()*6.283; r = .86*math.sqrt(random.random()); top = .72+.52*(1-(r/.9)**2); z = random.uniform(.55, top)
        p = Vector((r*math.cos(a), r*math.sin(a), z))
        if all((p-q).length > .185 for q in pts): pts.append(p)
    pts += [Vector((.3,-.25,1.5)), Vector((-.62,.1,1.42)), Vector((1.12,-.3,.98)), Vector((-1.06,-.35,.62)), Vector((.02,.1,1.72))]
    for p in pts:
        o = D.objects.new('c', random.choice(protos)); sc.collection.objects.link(o); o.parent = root; o.location = p; o.rotation_euler = [random.random()*6 for _ in range(3)]; o.scale = [random.uniform(.9,1.2)]*3
    rot = (.26, -.16, .1)
elif name == 'dice':
    def die(loc, r, col, pipc, s=1.0):
        e = D.objects.new('e', None); sc.collection.objects.link(e); e.parent = root; e.location = loc; e.rotation_euler = r; e.scale = [s]*3
        bpy.ops.mesh.primitive_cube_add(size=1); c = bpy.context.object; c.parent = e; c.data.materials.append(mat(col,0,.14,.8,None,.08)); pm = mat(pipc,0,.25,.4); mod(c,'BEVEL',width=.13,segments=10)
        q = .24; faces = {1:[(0,0)],2:[(-q,-q),(q,q)],3:[(-q,-q),(0,0),(q,q)],4:[(-q,-q),(q,q),(-q,q),(q,-q)],5:[(-q,-q),(q,q),(-q,q),(q,-q),(0,0)],6:[(-q,-q),(-q,0),(-q,q),(q,-q),(q,0),(q,q)]}
        ax = {1:lambda a,b:(a,b,.5),6:lambda a,b:(a,b,-.5),2:lambda a,b:(a,-.5,b),5:lambda a,b:(a,.5,b),3:lambda a,b:(.5,a,b),4:lambda a,b:(-.5,a,b)}
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.1); base = bpy.context.object; me = base.data; me.materials.append(pm); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); D.objects.remove(base); cut = None; bm_v, bm_f = [], []
        for n in faces:
            for a,b in faces[n]:
                p = Vector(ax[n](a,b)); p *= 1; o0 = len(bm_v); d = Vector(ax[n](0,0)).normalized()
                bm_v += [tuple(Vector(v.co)+p+d*.045) for v in me.vertices]; bm_f += [tuple(i+o0 for i in f.vertices) for f in me.polygons]
        cut = obj(bm_v,bm_f,pm,parent=e); cut.hide_render = True; m = mod(c,'BOOLEAN',operation='DIFFERENCE',object=cut,solver='EXACT'); m.material_mode = 'TRANSFER'
        c.data.polygons.foreach_set('use_smooth',[True]*6); w = mod(c,'WEIGHTED_NORMAL'); w.keep_sharp = False
    die((-.62,.1,.28),(.5,.35,.5),'#f7f3ea','#17151a',1.12); die((.62,-.15,-.42),(-.35,.6,-.3),'#ff5a1c','#fff6ea',1.0)
    half = [(0,1.0),(.17,.96),(.26,.82),(.24,.68),(.2,.58),(.42,.5),(.68,.34),(.72,.22),(.6,.12),(.36,.12),(.3,.1),(.44,-.3),(.52,-.5),(.46,-.58),(.18,-.58),(.12,-.52),(0,-.24)]
    H = curve(half,8); poly = H+[(-x,y) for x,y in reversed(H[1:-1])]; n = len(poly); v = [(x,-.17,y) for x,y in poly]+[(x,.17,y) for x,y in poly]
    m = obj(v,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],mat('#7b5cff',0,.35,.5,(5,.1)),smooth=False); mod(m,'BEVEL',width=.045,segments=5,limit_method='ANGLE',angle_limit=.6)
    m.location = (.62,.35,.72); m.rotation_euler = (.1,.28,.35); m.scale = [.85]*3; rot = (.28,0,0)
elif name == 'mat':
    A = mat('#b99bf2',0,.72,0,(60,.7)); turns = 5.2; N = 420; t = .075; I, O = [], []
    for i in range(N+1):
        a = i/N*turns*2*math.pi; r = .1+a/(2*math.pi)*.098; I.append((r*math.cos(a),r*math.sin(a))); O.append(((r+t)*math.cos(a),(r+t)*math.sin(a)))
    ring = O+I[::-1]; n = len(ring); L = 1.35; v = [(x,-L,y) for x,y in ring]+[(x,L,y) for x,y in ring]; f = [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    for k in (0,n):
        for i in range(N): q = (i+k,i+1+k,n-2-i+k,n-1-i+k); f.append(q if k else q[::-1])
    o = obj(v,f,A,smooth=True); o.data.set_sharp_from_angle(angle=.7)
    def rim(a, z):
        u = (a/(2*math.pi))%1; e = .2; k = max(0,1-abs(u-e)/.05) if u > e else 1; return .1+(4+u+k)*.098+t if u > .06 else .1+(4+u+u/.06)*.098+t
    R = .677; st = mat('#2b2140',0,.6,0,(80,.4))
    for y in (-.72,.72):
        s = lathe([(.004,-.09),(.028,-.085),(.028,.085),(.004,.09)],st,wob=rim); s.rotation_euler = (math.pi/2,0,0); s.location = (0,y,0)
        b = prim('primitive_cube_add',mat('#e4e2ec',1,.25),size=1,location=(R*.72,y,R*.74)); b.scale = (.2,.24,.045); b.rotation_euler = (0,.78,0); mod(b,'BEVEL',width=.02,segments=4)
    rot = (.42,.12,-.75)
elif name == 'disco':
    R = 1.0; v, f, ix = [], [], []; mats = [mat(c,1,.045) for c in ('#f4f2f8','#e6e4f2','#fff6ef')]; rows = 34
    for i in range(rows):
        th = (i+.5)/rows*math.pi; n = max(5,int(2*math.pi*R*math.sin(th)/(math.pi*R/rows))); h = math.pi/rows*.46; w = math.pi/n*.92
        for j in range(n):
            ph = (j+.5*(i%2))/n*2*math.pi; q = Vector((random.gauss(0,.022),random.gauss(0,.022),random.gauss(0,.022))); k = len(v); c = Vector((math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th)))
            for a,b in ((-h,-w),(h,-w),(h,w),(-h,w)):
                p = Vector((math.sin(th+a)*math.cos(ph+b),math.sin(th+a)*math.sin(ph+b),math.cos(th+a))); d = p-c; v.append(tuple(R*(c+d+c*d.dot(q))))
            f.append((k,k+1,k+2,k+3)); ix.append(random.randrange(3))
    obj(v,f,None,smooth=False,mats=mats,idx=ix); prim('primitive_uv_sphere_add',mat('#1a1720',.6,.5),segments=96,ring_count=48,radius=.982)
    ch = mat('#d8d8dc',1,.2); lathe([(0,1.12),(.13,1.12),(.15,1.1),(.17,.99),(.17,.97)],ch); bpy.ops.mesh.primitive_torus_add(location=(0,0,1.19),rotation=(math.pi/2,0,0),major_radius=.085,minor_radius=.018); t = bpy.context.object; t.parent = root; t.data.materials.append(ch); rot = (.3,.12,0)
elif name == 'buzzer':
    lathe(curve([(0,.86),(.3,.83),(.6,.7),(.8,.48),(.87,.24),(.86,.1),(.84,0)],10),mat('#ff3b16',0,.16,1,None,.12))
    lathe([(.8,.02),(.98,.02),(1.02,.06),(1.06,.05),(1.08,0),(1.08,-.08)],mat('#e2e2e8',1,.14)); lathe([(1.07,-.06),(1.2,-.1),(1.27,-.18),(1.32,-.5),(1.3,-.56),(1.22,-.58),(0,-.58)],mat('#1b1a20',0,.35,.5,(60,.12)))
    for a in range(4):
        x = a*math.pi/2+.6; s = prim('primitive_cylinder_add',mat('#cfcfd6',1,.25),vertices=32,radius=.055,depth=.03,location=(1.16*math.cos(x),1.16*math.sin(x),-.075)); mod(s,'BEVEL',width=.012,segments=3)
    rot = (.62,.18,0)
elif name == 'frame':
    gold = mat('#d9a441',1,.3,0,(9,.55)); W, H = .82, 1.05
    prof = [(0,0),(0,.1),(.03,.13),(.06,.1),(.09,.1),(.14,.2),(.2,.24),(.26,.22),(.3,.15),(.33,.15),(.36,.2),(.4,.2),(.43,.13),(.43,-.05)]; prof = curve(prof,4); v, f = [], []
    for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1)): v += [(sx*(W+d),-z,sy*(H+d)) for d,z in prof]
    n = len(prof)
    for s in range(4):
        for i in range(n-1): f.append((s*n+i,s*n+i+1,((s+1)%4)*n+i+1,((s+1)%4)*n+i))
    o = obj(v,f,gold); o.data.set_sharp_from_angle(angle=.7)
    for sx in (-1,1):
        for sy in (-1,1):
            for k in range(5):
                b = prim('primitive_uv_sphere_add',gold,segments=32,ring_count=16,radius=[.13,.09,.09,.065,.065][k],location=(sx*(W+.2-[0,.17,0,.31,0][k]),-.22,sy*(H+.2-[0,0,.17,0,.31][k]))); b.scale = (1,.6,1)
    for e in range(4):
        L = W if e < 2 else H
        for i in range(int(L*2/.1)):
            t = -L+.05+i*.1; p = (t,-.115,(1 if e else -1)*(H+.055)) if e < 2 else ((1 if e == 3 else -1)*(W+.055),-.115,t); prim('primitive_uv_sphere_add',gold,segments=12,ring_count=8,radius=.034,location=p)
    m = D.materials.new('art'); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; c = n.nodes.new('ShaderNodeTexCoord'); a = n.nodes.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = 1.15; a.inputs['Distortion'].default_value = 2.6; a.inputs['Detail'].default_value = 3
    r = n.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'EASE'
    r.color_ramp.elements[0].color = hexc('#2b1a5e'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].color = hexc('#fff0d8'); r.color_ramp.elements[1].position = .72
    for p,q in ((.4,'#7b5cff'),(.47,'#ffb3cf'),(.55,'#ff6b22'),(.63,'#ffd166')): r.color_ramp.elements.new(p).color = hexc(q)
    s = n.nodes.new('ShaderNodeTexNoise'); s.inputs['Scale'].default_value = 22; s.inputs['Distortion'].default_value = 1.5; u = n.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .5; u.inputs['Distance'].default_value = .03
    for x,y in ((c.outputs['Object'],a.inputs['Vector']),(a.outputs['Fac'],r.inputs['Fac']),(r.outputs['Color'],b.inputs['Base Color']),(c.outputs['Object'],s.inputs['Vector']),(s.outputs['Fac'],u.inputs['Height']),(u.outputs['Normal'],b.inputs['Normal'])): n.links.new(x,y)
    b.inputs['Roughness'].default_value = .4; obj([(-W,0,-H),(W,0,-H),(W,0,H),(-W,0,H)],[(0,1,2,3)],m,smooth=False); rot = (.1,-.14,.42)
elif name == 'guitar':
    def wood(a, b, sc_, rough=.3):
        m = mat(a,0,rough,.7); n = m.node_tree; q = n.nodes['Principled BSDF']; c = n.nodes.new('ShaderNodeTexCoord'); mp = n.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sc_,sc_,sc_*.05); t = n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 3; t.inputs['Detail'].default_value = 5; e = n.nodes.new('ShaderNodeValToRGB'); e.color_ramp.elements[0].position = .32; e.color_ramp.elements[1].position = .7; e.color_ramp.elements[0].color = hexc(b); e.color_ramp.elements[1].color = hexc(a)
        n.links.new(c.outputs['Object'],mp.inputs['Vector']); n.links.new(mp.outputs['Vector'],t.inputs['Vector']); n.links.new(t.outputs['Fac'],e.inputs['Fac']); n.links.new(e.outputs['Color'],q.inputs['Base Color']); return m
    top, side, dark = wood('#eeb871','#c98238',9), wood('#8a3f1f','#4f2010',5), wood('#3a221a','#1d110d',7,.45); ivory = mat('#f3e8d2',0,.3,.4); steel = mat('#d9d9de',1,.2)
    half = curve([(0,1.0),(.32,.99),(.62,.84),(.73,.55),(.62,.24),(.57,.02),(.72,-.28),(.94,-.62),(.98,-1.0),(.8,-1.36),(.42,-1.53),(0,-1.56)],10); poly = half+[(-x,y) for x,y in reversed(half[1:-1])]; n = len(poly)
    v = [(x,-.21,y) for x,y in poly]+[(x,.21,y) for x,y in poly]; b = obj(v,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],None,smooth=True,mats=[top,side],idx=[0,1]+[1]*n); b.data.set_sharp_from_angle(angle=.7)
    v = [(x*k,yy,-.28+(y+.28)*k) for k,yy in ((1.006,-.215),(.975,-.222)) for x,y in poly]; obj(v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],ivory)
    def disc(r,y,m,z=.12,d=.01): return prim('primitive_cylinder_add',m,smooth=False,vertices=96,radius=r,depth=d,location=(0,y,z),rotation=(math.pi/2,0,0))
    disc(.345,-.212,dark); disc(.325,-.215,ivory); disc(.305,-.218,mat('#c0401c',0,.4)); disc(.29,-.221,ivory); disc(.272,-.225,mat('#060505',0,.9))
    def box(s,loc,m,bev=.02): o = prim('primitive_cube_add',m,smooth=False,size=1,location=loc); o.scale = s; mod(o,'BEVEL',width=bev,segments=4); return o
    box((.235,.05,2.2),(0,-.25,1.42),dark,.012); box((.2,.12,1.75),(0,-.19,1.75),side,.05); box((.6,.05,.13),(0,-.235,-.72),dark); box((.4,.03,.02),(0,-.27,-.7),ivory,.005); box((.24,.05,.03),(0,-.275,2.53),ivory,.006)
    hs = [(.12,2.53),(.19,2.68),(.2,3.12),(.1,3.17),(0,3.14)]; pl = hs+[(-x,y) for x,y in reversed(hs[:-1])]; k = len(pl); h = obj([(x,-.25+(y-2.53)*.16,y) for x,y in pl]+[(x,-.15+(y-2.53)*.16,y) for x,y in pl],[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)],side,smooth=False); mod(h,'BEVEL',width=.012,segments=3,limit_method='ANGLE')
    z = 2.53; L = 3.23
    for i in range(1,19):
        zf = 2.53-L*(1-2**(-i/12)); box((.232,.012,.012),(0,-.278,zf),steel,.003)
        if i in (3,5,7,9,12): prim('primitive_cylinder_add',ivory,vertices=32,radius=.024,depth=.008,location=(0,-.276,zf+.05),rotation=(math.pi/2,0,0))
    for s in range(6):
        x = -.085+s*.034; x2 = x*2.1; a, c = Vector((x,-.3,2.53)), Vector((x2,-.29,-.7)); d = c-a; o = prim('primitive_cylinder_add',steel,vertices=10,radius=.0075-.0007*s,depth=d.length,location=(a+c)/2); o.rotation_euler = d.to_track_quat('Z','Y').to_euler()
        g = -1 if s < 3 else 1; zz = 2.74+(s if s < 3 else 5-s)*.15; e = Vector((g*.11,-.27+(zz-2.53)*.16,zz)); d = e-a; o = prim('primitive_cylinder_add',steel,vertices=10,radius=.006,depth=d.length,location=(a+e)/2); o.rotation_euler = d.to_track_quat('Z','Y').to_euler()
        prim('primitive_cylinder_add',steel,vertices=24,radius=.024,depth=.09,location=e+Vector((0,-.01,0)),rotation=(math.pi/2,0,0)); prim('primitive_cylinder_add',steel,vertices=16,radius=.013,depth=.14,location=(g*.25,-.19+(zz-2.53)*.16,zz),rotation=(0,math.pi/2,0)); w = prim('primitive_uv_sphere_add',ivory,segments=24,ring_count=12,radius=.055,location=(g*.34,-.19+(zz-2.53)*.16,zz)); w.scale = (1,.5,.8)
        prim('primitive_uv_sphere_add',ivory,segments=16,ring_count=8,radius=.02,location=(x2,-.265,-.75))
    rot = (.1,-.62,.38)
elif name == 'burger':
    bun = lambda: mat('#d98a3c',0,.42,.35,(26,.1,'#b9601f',1.5),.12)
    dome = curve([(0,1.02),(.35,.98),(.7,.8),(.93,.55),(1.03,.3),(1.0,.17),(.9,.13)],14); lathe(dome+[(0,.13)], bun(), wob=lambda a,z:.012*math.sin(a*2+1)+.008*math.sin(a*5))
    lathe(curve([(0,-.42),(.9,-.42),(1.0,-.5),(1.01,-.62),(.94,-.78),(.8,-.84),(0,-.84)],8), bun(), wob=lambda a,z:.012*math.sin(a*3))
    def zat(r):
        for (a,b),(c,d) in zip(dome,dome[1:]):
            if a <= r <= c: return b+(d-b)*(r-a)/max(1e-6,c-a), math.atan2(b-d,c-a)
    seed = mat('#fff0cd',0,.4,.2,None,.2); pts = []
    for i in range(4000):
        a = random.random()*6.283; r = .9*math.sqrt(random.random()); z,s = zat(r); q = Vector((r*math.cos(a),r*math.sin(a),z))
        if all((q-k).length > .15 for k in pts):
            pts.append(q); o = prim('primitive_uv_sphere_add',seed,segments=14,ring_count=8,radius=.05,location=q); o.scale = (.62,1.05,.42); n = Vector((math.sin(s)*math.cos(a),math.sin(s)*math.sin(a),math.cos(s))); o.rotation_euler = (n.to_track_quat('Z','Y').to_matrix() @ Euler((0,0,random.random()*6)).to_matrix()).to_euler()
    m = lathe(curve([(0,-.08),(.9,-.08),(1.04,-.14),(1.07,-.24),(1.02,-.34),(.9,-.38),(0,-.38)],10), mat('#5a2c17',0,.55,.3,(14,.9,'#2c130a',7)), seg=200)
    for v in m.data.vertices:
        if v.co.xy.length > .6: v.co += Vector((v.co.x,v.co.y,0)).normalized()*(.05*noise.noise(v.co*6)+.025*noise.noise(v.co*15))
    N = 60; g = lambda i: (i/N*2-1)*.98
    def cz(x,y): r = math.hypot(x,y); return -.055-max(0,r-1.02)*1.25-(.02*math.sin(x*7+y*3) if r > 1 else 0)
    def cx(x,y): r = math.hypot(x,y); k = 1 if r < 1.06 else (1.06+(r-1.06)*.35)/r; return x*k,y*k
    c = obj([(*cx(g(i),g(j)),cz(g(i),g(j))) for i in range(N+1) for j in range(N+1)],[(i*(N+1)+j,(i+1)*(N+1)+j,(i+1)*(N+1)+j+1,i*(N+1)+j+1) for i in range(N) for j in range(N)],mat('#ffae1c',0,.3,.4,None,.25)); c.rotation_euler = (0,0,.62); mod(c,'SOLIDIFY',thickness=.045,offset=1); mod(c,'BEVEL',width=.012,segments=3,limit_method='ANGLE')
    tom = mat('#e0301a',0,.22,.7,(8,.08),.2)
    for a in (-2.35,-.75,.8,2.4): t = prim('primitive_cylinder_add',tom,vertices=64,radius=.5,depth=.085,location=(.54*math.cos(a),.54*math.sin(a),.03+.012*(a>0))); mod(t,'BEVEL',width=.03,segments=4)
    S,Q = 420,16; v = []
    for i in range(Q+1):
        r = .55+i/Q*.6; k = (i/Q)**2
        for s in range(S): a = s/S*6.2832; w = math.sin(a*17+1.6*math.sin(a*3))+.5*math.sin(a*31+2); v.append(((r+.035*k*math.sin(a*9))*math.cos(a),(r+.035*k*math.sin(a*9))*math.sin(a),.105+k*(.062*w-.05)))
    l = obj(v,[(i*S+s,i*S+(s+1)%S,(i+1)*S+(s+1)%S,(i+1)*S+s) for i in range(Q) for s in range(S)],mat('#7cc22f',0,.38,.3,(22,.25,'#4f9a1c',5),.2)); mod(l,'SOLIDIFY',thickness=.014)
    rot = (.2,-.1,0)
elif name == 'pizza':
    A = .43; R = 1.9; NR,NA = 90,60
    def top(r,a): p = Vector((r*math.sin(a)*2.2,r*2.2,0)); return .1+.035*noise.noise(p*1.4)+.02*noise.noise(p*4)-.09*max(0,abs(a)/A-.86)/.14*1
    def P3(r,a,h): e = 1+.035*noise.noise(Vector((r*3,a*2,5))); return (r*math.sin(a*e),-h+.16*max(0,.5-r)**2*4,r*math.cos(a*e))
    v = [P3(.03+i/NR*R,(j/NA*2-1)*A,top(i/NR*R,(j/NA*2-1)*A)) for i in range(NR+1) for j in range(NA+1)]
    q = lambda n0: [(n0+i*(NA+1)+j,n0+i*(NA+1)+j+1,n0+(i+1)*(NA+1)+j+1,n0+(i+1)*(NA+1)+j) for i in range(NR) for j in range(NA)]
    obj(v,q(0),mat('#ffc14d',0,.28,.5,(7,.35,'#f0762a',2.3),.2))
    d = obj([P3(.03+i/NR*R,(j/NA*2-1)*A*.985,.02) for i in range(NR+1) for j in range(NA+1)],q(0),mat('#e2a45a',0,.7,0,(14,.4,'#b56a2a',3))); mod(d,'SOLIDIFY',thickness=.1,offset=0)
    T = []; K = 60
    for i in range(K+1):
        a = (i/K*2-1)*(A+.03); e = min(1,min(i,K-i)/5+.35)
        for s in range(40):
            b = s/40*6.2832; k = .2*(math.sqrt(1-(1-e)**2))*(1+.12*noise.noise(Vector((i*.16,math.cos(b)*1.2,math.sin(b)*1.2)))); r = 1.95+k*math.cos(b); T.append((r*math.sin(a),-.08-k*math.sin(b),r*math.cos(a)))
    obj(T,[(i*40+s,i*40+(s+1)%40,(i+1)*40+(s+1)%40,(i+1)*40+s) for i in range(K) for s in range(40)]+[tuple(range(40)),tuple(range(K*40+39,K*40-1,-1))],mat('#d8893a',0,.55,.15,(16,.3,'#8f4617',2.6),.1))
    pep = mat('#c22f1c',0,.35,.5,(20,.3,'#8d1a10',6))
    for r,a,s in ((.72,.02,.21),(1.18,-.2,.24),(1.3,.21,.23),(1.68,-.02,.2)):
        o = lathe(curve([(0,.0),(.6,.0),(.88,.05),(1,.13),(1.03,.1),(.95,-.05),(0,-.08)],6),pep,seg=64); o.scale = (s,s,s); x = P3(r,a,top(r,a)+.03); o.location = x; o.rotation_euler = (math.pi/2,0,0)
    leaf = mat('#3f8f2a',0,.4,.4,(12,.3,'#246317',4))
    for x,z,t in ((-.13,1.5,.5),(.12,.98,-.7),(.36,1.62,1.1)):
        L = []
        for i in range(17):
            u = i/16*2-1; w = .5*(1-u*u)**.7*(1-.25*u)
            for j in range(9): k = j/8*2-1; L.append((w*k,-.1-.16*abs(k)**1.4+.12*u*u,u))
        o = obj(L,[(i*9+j,i*9+j+1,(i+1)*9+j+1,(i+1)*9+j) for i in range(16) for j in range(8)],leaf); o.scale = [.15]*3; o.location = (x,-.13,z); o.rotation_euler = (0,t,0); mod(o,'SOLIDIFY',thickness=.05)
    rot = (-.42,.36,.2)
elif name == 'donut':
    R,r = .68,.37; ns = lambda x: noise.noise(Vector(x))
    def tor(m,k,lo=None,seg=220,ring=64):
        v = []
        for i in range(seg):
            a = i/seg*6.2832; e = .2+.34*ns((math.cos(a)*1.7,math.sin(a)*1.7,3))+.12*ns((math.cos(a)*4.5,math.sin(a)*4.5,8))
            for j in range(ring):
                b = j/ring*6.2832 if lo is None else -e+(j/(ring-1))*(math.pi+2*e); q = r*k if lo is None else r*(1+.075*min(1,min(j,ring-1-j)/4+.05)**.5)
                v.append(((R+q*math.cos(b))*math.cos(a),(R+q*math.cos(b))*math.sin(a),q*math.sin(b)*.92))
        J = ring if lo is None else ring-1; return obj(v,[(i*ring+j,((i+1)%seg)*ring+j,((i+1)%seg)*ring+(j+1)%ring,i*ring+(j+1)%ring) for i in range(seg) for j in range(J)],m)
    tor(mat('#dc9a50',0,.6,.1,(20,.2,'#b86f2b',2),.15),1); tor(mat('#ff7fae',0,.16,.9,None,.15),1,1)
    cols = [mat(c,0,.3,.5) for c in ('#fff6ea','#ff6b22','#8f7bf0','#ffd166')]; pts = []
    for i in range(5000):
        a = random.random()*6.283; b = random.uniform(.35,2.8); n = Vector((math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b))); q = Vector((R*math.cos(a),R*math.sin(a),0))+n*r*1.09; q.z *= .92
        if all((q-k).length > .16 for k in pts):
            pts.append(q); o = prim('primitive_uv_sphere_add',random.choice(cols),segments=14,ring_count=10,radius=.026,location=q); o.scale = (1,2.9,1); o.rotation_euler = (n.to_track_quat('Z','Y').to_matrix() @ Euler((0,0,random.random()*6)).to_matrix()).to_euler()
    rot = (.86,.22,0)
elif name == 'coffee':
    lathe([(0,-1.2),(.52,-1.2),(.545,-1.24),(.56,-1.22),(.8,.86),(.0,.86)], mat('#fbf4ea',0,.45,.2,(60,.05)))
    lathe([(.628,-.72),(.642,-.73),(.772,.33),(.758,.34)], mat('#ff6b22',0,.55,.1,(50,.12)), seg=240, wob=lambda a,z:.006*math.cos(a*60))
    lid = mat('#1c1a20',0,.28,.5); lathe(curve([(.78,.8),(.86,.8),(.87,.86),(.86,.92),(.82,.94)],6)+[(.8,1.0),(.79,1.14),(.77,1.19),(.72,1.2),(.68,1.16),(.66,1.08),(0,1.08)], lid)
    o = prim('primitive_uv_sphere_add',mat('#050505',0,.9),segments=24,ring_count=12,radius=.06,location=(0,-.56,1.085)); o.scale = (1.8,.8,.2)
    eye = mat('#141014',0,.3,.5)
    for s in (-1,1): o = prim('primitive_uv_sphere_add',eye,segments=48,ring_count=24,radius=.125,location=(s*.19,-.7,-.17)); o.scale = (.72,.45,1.42); o.rotation_euler = (.12,0,s*.24)
    rot = (.3,.2,.0)
elif name == 'nigiri':
    rice = mat('#fffaf0',0,.38,.25,None,.3); b = prim('primitive_uv_sphere_add',rice,segments=64,ring_count=32,radius=1); b.scale = (1.12,.5,.3); pr = None; pts = []
    for i in range(26000):
        d = Vector([random.gauss(0,1) for _ in range(3)]).normalized(); q = Vector((math.copysign(abs(d.x)**.75,d.x)*1.16,math.copysign(abs(d.y)**.75,d.y)*.54,math.copysign(abs(d.z)**.75,d.z)*.34-.05))
        if all((q-k).length > .098 for k in pts[-900:]):
            pts.append(q)
            if pr is None: bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=.055); t = bpy.context.object; pr = t.data; pr.materials.append(rice); pr.polygons.foreach_set('use_smooth',[True]*len(pr.polygons)); D.objects.remove(t)
            o = D.objects.new('g',pr); sc.collection.objects.link(o); o.parent = root; o.location = q; o.scale = (1.0,1.85,.95); o.rotation_euler = [random.random()*6 for _ in range(3)]
    f = mat('#ff7430',0,.24,.7,None,.3); n = f.node_tree; p = n.nodes['Principled BSDF']; c = n.nodes.new('ShaderNodeTexCoord'); mp = n.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0,0,.62); w = n.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 1.35; w.inputs['Distortion'].default_value = 2.2; w.inputs['Detail Scale'].default_value = .8; e = n.nodes.new('ShaderNodeValToRGB'); e.color_ramp.elements[0].position = .74; e.color_ramp.elements[1].position = .97; e.color_ramp.elements[0].color = hexc('#ff6a28'); e.color_ramp.elements[1].color = hexc('#ffd9bd')
    for x,y in ((c.outputs['Object'],mp.inputs['Vector']),(mp.outputs['Vector'],w.inputs['Vector']),(w.outputs['Fac'],e.inputs['Fac']),(e.outputs['Color'],p.inputs['Base Color'])): n.links.new(x,y)
    I,J = 90,44; v = []
    for i in range(I+1):
        for j in range(J+1): u,k = i/I*2-1,j/J*2-1; X = u*1.42; Y = k*.64*(1-.28*abs(u)**4)*(1+.05*u); v.append((X,Y,.6-.42*abs(u)**2.6-.3*abs(k)**2.4+.02*noise.noise(Vector((X*2,Y*2,0)))))
    s = obj(v,[(i*(J+1)+j,(i+1)*(J+1)+j,(i+1)*(J+1)+j+1,i*(J+1)+j+1) for i in range(I) for j in range(J)],f); mod(s,'SOLIDIFY',thickness=.15,offset=-1); mod(s,'BEVEL',width=.05,segments=5,limit_method='ANGLE',angle_limit=.8)
    rot = (.5,.2,.5)
elif name in ('percent','tag'):
    def pct(m, k=1, loc=(0,0,0)):
        e = D.objects.new('e',None); sc.collection.objects.link(e); e.parent = root; e.scale = [k]*3; e.location = loc
        for x,z in ((-.62,.56),(.62,-.56)): bpy.ops.mesh.primitive_torus_add(location=(x,0,z),rotation=(math.pi/2,0,0),major_radius=.34,minor_radius=.2,major_segments=96,minor_segments=40); o = bpy.context.object; o.parent = e; o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
        a,b = Vector((-.55,0,-.92)),Vector((.55,0,.92)); L = (b-a).length; pr = [(.19*math.sin(t/16*math.pi/2),-L/2-.19*math.cos(t/16*math.pi/2)) for t in range(17)]; pr += [(r,-z) for r,z in pr[::-1]]; o = lathe(pr,m,seg=64,parent=e); o.rotation_euler = (b-a).to_track_quat('Z','Y').to_euler()
    if name == 'percent': pct(mat('#ff4500',0,.13,1)); rot = (.12,-.12,.5)
    else:
        def rr(pts,rad):
            o = []
            for i,p in enumerate(pts):
                a,b,c = Vector(pts[i-1]),Vector(p),Vector(pts[(i+1)%len(pts)]); u,w = b+(a-b).normalized()*rad,b+(c-b).normalized()*rad
                for k in range(11): t = k/10; q = u*(1-t)**2+b*2*t*(1-t)+w*t*t; o.append((q.x,q.y))
            return o
        pl = rr([(-.95,-1.35),(.95,-1.35),(.95,.62),(.42,1.3),(-.42,1.3),(-.95,.62)],.28); n = len(pl); H = [(.15*math.cos(i/n*6.2832),.95+.15*math.sin(i/n*6.2832)) for i in range(n)]
        import bmesh
        o = obj([(x,-.1,y) for x,y in pl]+[(x,.1,y) for x,y in pl],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],mat('#8f7bf0',0,.25,.8,None,.08),smooth=False)
        cut = prim('primitive_cylinder_add',mat('#111111'),vertices=64,radius=.15,depth=1,location=(0,0,.95),rotation=(math.pi/2,0,0)); cut.hide_render = True; mod(o,'BOOLEAN',operation='DIFFERENCE',object=cut,solver='EXACT'); mod(o,'BEVEL',width=.05,segments=5,limit_method='ANGLE',angle_limit=.9)
        bpy.ops.mesh.primitive_torus_add(location=(0,-.09,.95),rotation=(math.pi/2,0,0),major_radius=.18,minor_radius=.045,major_segments=64); t = bpy.context.object; t.parent = root; t.data.materials.append(mat('#f0e2c8',1,.2)); t.data.polygons.foreach_set('use_smooth',[True]*len(t.data.polygons))
        pct(mat('#fff6ea',0,.18,.9,None,.1),.6,(0,-.16,-.28))
        cu = D.curves.new('s','CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .04; cu.bevel_resolution = 6; sp = cu.splines.new('NURBS'); K = [(0,-.32,.86),(0,-.05,.95),(.02,.25,1.1),(.3,.2,1.6),(.62,-.05,2.05),(.3,-.25,2.35),(-.08,-.3,2.0),(-.1,-.34,1.4),(0,-.32,.86)]; sp.points.add(len(K)-1)
        for q,k in zip(sp.points,K): q.co = (*k,1)
        sp.use_endpoint_u = True; sp.order_u = 4; sp.resolution_u = 16; o = D.objects.new('s',cu); sc.collection.objects.link(o); bpy.context.view_layer.update(); me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(o); me.materials.clear(); me.materials.append(mat('#ff6b22',0,.7,0,(40,.4))); o = D.objects.new('s',me); sc.collection.objects.link(o); o.parent = root
        rot = (.1,.3,-.42)
root.rotation_euler = rot
# Свет: белый софтбокс, сиреневый контур слева, оранжевый справа — цвета «Встречи»
def area(loc, size, power, col):
    l = D.lights.new('a','AREA'); l.size = size; l.energy = power; l.color = hexc(col)[:3]; o = D.objects.new('a',l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-2.6,-5,5),3.2,620,'#fff4ea'); area((5.2,-1.4,1.2),2.6,560,'#ff7a35'); area((-5,1.6,1),2.6,420,'#b7a2ff'); area((2.5,4.5,4),3,480,'#ffc7dc'); area((0,-6,-3),4,90,'#e9e2ff')
if name in ('disco','mic','buzzer','percent'):
    for i in range(190 if name == 'disco' else 46):
        d = Vector([random.gauss(0,1) for _ in range(3)]).normalized()*7; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=random.uniform(.18,.75),location=d); o = bpy.context.object; o.data.materials.append(mat(random.choice(['#ff6b22','#ffb3cf','#c9b8ff','#fff1dc','#ffd9a0']),emit=random.uniform(2,7))); o.visible_camera = False; o.visible_diffuse = False
w = D.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = hexc('#4a4150'); w.node_tree.nodes['Background'].inputs[1].default_value = .55
# Камера ставится по размеру предмета
bpy.context.view_layer.update(); P = []
for o in D.objects:
    top = o
    while top.parent: top = top.parent
    if o.type == 'MESH' and not o.hide_render and top == root: P += [o.matrix_world @ v.co for v in o.data.vertices]
lo = Vector([min(p[k] for p in P) for k in range(3)]); hi = Vector([max(p[k] for p in P) for k in range(3)]); mid = (lo+hi)/2
cam = D.cameras.new('c'); co = D.objects.new('c',cam); sc.collection.objects.link(co); sc.camera = co; cam.lens = 85; dist = max(hi.x-lo.x,hi.z-lo.z)*1.06*85/36+(hi.y-lo.y)/2
co.location = mid+Vector((0,-dist,0)); co.rotation_euler = (math.pi/2,0,0)
r = sc.render; r.engine = 'CYCLES'; r.film_transparent = True; r.resolution_x = r.resolution_y = SIZE; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = out
c = sc.cycles; c.samples = SPP; c.use_denoising = True; c.max_bounces = 8; c.device = 'CPU'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .35
bpy.ops.render.render(write_still=True)
