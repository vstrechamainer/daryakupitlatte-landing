# Сцена первого экрана. Запуск: python scene3d.py <layer> <width> <samples> <out.png>
# layer: base | doc | coin | all | office | lens
import bpy,sys,math,os
from mathutils import Vector
layer,W,S,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
FONT=os.environ.get('FONT','M800.ttf')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;col=sc.collection
def rgb(h):
    f=lambda c:(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)
    return tuple(f(int(h[i:i+2],16)/255) for i in(0,2,4))+(1,)
def mat(name,c,**k):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=rgb(c)
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m
navy=mat('navy','1b3158',Roughness=.22,Coat_Weight=.6)
white=mat('white','eef2f8',Roughness=.38,Coat_Weight=.25)
paper=mat('paper','ffffff',Roughness=.45)
glass=mat('glass','2f74ff',Roughness=.16,Transmission_Weight=.62,IOR=1.3,Coat_Weight=.8)
goldl=mat('goldl','ffd88a',Roughness=.32,Metallic=.85)
bluel=mat('bluel','7fb0ff',Roughness=.3,Metallic=.5)
clear=mat('clear','cfe0ff',Roughness=.05,Alpha=.28)
slab=mat('slab','8fb8ff',Roughness=.12,Transmission_Weight=.9,IOR=1.35)
blue=mat('blue','1a50c8',Roughness=.28,Coat_Weight=.6)
bluem=mat('bluem','2c66e6',Roughness=.22,Metallic=.9)
gold=mat('gold','f0b856',Roughness=.24,Metallic=1.)
grey=mat('grey','b9c5d8',Roughness=.5)
F=math.radians(28)
def add(o,m,lay,par=None):
    col.objects.link(o) if o.name not in col.objects else None
    o.data.materials.clear();o.data.materials.append(m);o['lay']=lay
    if par:o.parent=par
    return o
def smooth(o):
    for p in o.data.polygons:p.use_smooth=True
def box(size,loc,m,lay,r=.12,rz=0,par=None,seg=6):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.scale=size;o.rotation_euler[2]=rz
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    b=o.modifiers.new('b','BEVEL');b.width=r;b.segments=seg;b.harden_normals=True;smooth(o);return add(o,m,lay,par)
def cyl(r,d,loc,rot,m,lay,par=None,bev=.03):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,vertices=128,location=loc,rotation=rot);o=bpy.context.object
    b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4;b.limit_method='ANGLE';smooth(o)
    b.harden_normals=True;return add(o,m,lay,par)
font=bpy.data.fonts.load(os.path.abspath(FONT))
def text(t,size,ext,bev,loc,rot,m,lay,par=None):
    c=bpy.data.curves.new(t,'FONT');c.body=t;c.font=font;c.size=size;c.extrude=ext;c.bevel_depth=bev;c.bevel_resolution=5;c.align_x='CENTER';c.align_y='CENTER';c.resolution_u=24
    o=bpy.data.objects.new('t'+t,c);o.location=loc;o.rotation_euler=rot;return add(o,m,lay,par)
def empty(loc,rot):
    o=bpy.data.objects.new('e',None);col.objects.link(o);o.location=loc;o.rotation_euler=rot;return o
R90=math.pi/2
if layer not in('office','lens'):
  exec('''
# постаменты
box((2.3,2.3,5),(1.35,1.1,-1.0),navy,'base',.1)
box((2.3,2.3,.42),(1.35,1.1,1.73),slab,'base',.1)
box((2.15,2.15,3.4),(-1.25,-1.0,-2.3),white,'base',.1)
# стеклянный знак юаня
y=text('¥',4.1,.26,.07,(-1.25,-1.0,.6),(R90,0,F),glass,'base')
bpy.context.view_layer.update()
y.location.z+=-.6+.02-min((y.matrix_world@Vector(c)).z for c in y.bound_box)
# инвойс
d=empty((1.25,.6,3.55),(math.radians(-14),math.radians(13),math.radians(20)))
box((1.9,.09,2.5),(0,0,0),paper,'doc',.04,par=d)
bpy.context.object.modifiers['b'].width=.04
for z,w,x in((.86,.8,-.36),(.5,1.4,-.06),(.24,1.4,-.06),(-.02,1.05,-.235)):
    box((w,.05,.11 if z<.8 else .2),(x,-.06,z),blue if z>.8 else grey,'doc',.02,par=d,seg=3)
cyl(.42,.12,(.38,-.08,-.68),(R90,0,0),blue,'doc',d)
ck=bpy.data.curves.new('ck','CURVE');ck.dimensions='3D';sp=ck.splines.new('POLY');sp.points.add(2)
for p,v in zip(sp.points,((-.18,0),(-.05,-.14),(.2,.15))):p.co=(v[0],0,v[1],1)
ck.bevel_depth=.042;ck.bevel_resolution=5;ck.use_fill_caps=True
o=bpy.data.objects.new('ck',ck);o.location=(.38,-.15,-.68);add(o,white,'doc',d)
# монеты
def coin(loc,rot,r,m,lay):
    e=empty(loc,rot);cyl(r,.2,(0,0,0),(R90,0,0),m,lay,e,.035)
    bpy.ops.mesh.primitive_torus_add(major_radius=r*.86,minor_radius=.035,major_segments=128,location=(0,-.1,0),rotation=(R90,0,0));t=bpy.context.object;smooth(t);add(t,m,lay,e)
    t=text('¥',r*1.5,.05,.015,(0,-.13,0),(R90,0,0),goldl if m is gold else bluel,lay,e)
    bpy.context.view_layer.update();bb=[Vector(c) for c in t.bound_box];t.location.z-=(min(c.y for c in bb)+max(c.y for c in bb))/2
coin((-.38,-.55,3.35),(math.radians(8),math.radians(-12),math.radians(14)),.74,gold,'coin')
coin((2.75,-.5,2.75),(math.radians(-10),math.radians(18),math.radians(46)),.52,bluem,'coin')
''')
elif layer=='office':
  box((2,1.7,3.2),(0,0,1.6),white,'office',.07,rz=.0);box((2.25,1.95,.24),(0,0,3.3),blue,'office',.06)
  for i in range(3):
    for j in range(3):
      if (i,j)!=(1,0): box((.4,.1,.5),(-.6+.6*i,-.85,.62+.86*j),blue if (i+j)%2 else navy,'office',.03)
    if i<2:
      for j in range(3): box((.1,.42,.5),(1.0,-.38+.76*i,.62+.86*j),navy,'office',.03)
  box((.5,.12,.95),(0,-.86,.47),navy,'office',.03);box((.86,.42,.1),(0,-1.0,1.04),gold,'office',.03)
  box((3.4,3.1,.22),(0,0,-.11),slab,'office',.08)
else:
  e=empty((0,0,1.5),(math.radians(-8),math.radians(-38),math.radians(24)))
  bpy.ops.mesh.primitive_torus_add(major_radius=1.15,minor_radius=.17,major_segments=128,minor_segments=32,location=(0,0,.5),rotation=(R90,0,0));t=bpy.context.object;smooth(t);add(t,blue,'lens',e)
  cyl(1.08,.1,(0,0,.5),(R90,0,0),clear,'lens',e);cyl(.12,.4,(0,0,-.82),(0,0,0),gold,'lens',e);cyl(.21,1.35,(0,0,-1.6),(0,0,0),navy,'lens',e,.08)
# слой: остальные предметы не видны камере, но отражаются и дают тени
for o in list(col.objects):
    if 'lay' in o and layer!='all' and o['lay']!=layer:
        o.visible_camera=False
        if layer in('doc','coin') : o.visible_transmission=False
# свет
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.88,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.65
def area(loc,e,s,c=(1,1,1),t=(0,0,1)):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=s;l.color=c;o=bpy.data.objects.new('l',l);o.location=loc;o.rotation_euler=(Vector(t)-Vector(loc)).to_track_quat('-Z','Y').to_euler();col.objects.link(o)
area((-6,-6,9),900,4);area((7,-5,5),260,3,(.75,.86,1));area((2,7,7),700,5);area((-7,3,2),220,3,(.7,.83,1))
# камера
cam=bpy.data.cameras.new('c');cam.type='PERSP';cam.lens=70;co=bpy.data.objects.new('c',cam);tgt=Vector((.45,0,1.55));dr=Vector((.53,-1,.5)).normalized();
if layer in('office','lens'): tgt=Vector((0,0,1.6 if layer=='office' else 1.35))
co.location=tgt+dr*(17 if layer not in('office','lens') else 13.5)
co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler();col.objects.link(co);sc.camera=co
sc.render.engine='CYCLES';sc.cycles.samples=S;sc.cycles.use_denoising=True;sc.cycles.max_bounces=10;sc.cycles.transmission_bounces=10
sc.render.film_transparent=True;sc.cycles.film_transparent_glass=True
sc.render.resolution_x=W;sc.render.resolution_y=int(W*1.1) if layer not in('office','lens') else W;sc.view_settings.view_transform='Standard'
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
sc.render.filepath=os.path.abspath(out);bpy.ops.render.render(write_still=True)
