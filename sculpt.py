"""Blender 5.3. Run from this folder or use blender -b -P sculpt.py"""
import bpy as b, math, os
from math import sin,cos,pi,exp,sqrt
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES';S.cycles.samples=20;S.cycles.use_denoising=True
try:
 p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
 for dev in p.devices:dev.use=dev.type=='OPTIX'
 if any(d.use for d in p.devices):S.cycles.device='GPU'
except Exception:pass
S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA'
S.render.resolution_x=1440;S.render.resolution_y=1200;S.render.resolution_percentage=100
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.world=b.data.worlds.new('Studio');S.world.color=(.24,.26,.32)
b.ops.object.camera_add(location=(228,-140,900));cam=b.context.object
cam.data.type='ORTHO';cam.data.ortho_scale=480;S.camera=cam
def light(x,y,z,size,height,power,color):
 b.ops.object.light_add(type='AREA',location=(x,-y,z));o=b.context.object
 o.rotation_euler=(Vector((228,-140,0))-o.location).to_track_quat('-Z','Y').to_euler()
 o.data.shape='RECTANGLE';o.data.size=size;o.data.size_y=height;o.data.energy=power;o.data.color=color
light(135,-160,350,500,150,2720000,(1,.97,.94))
light(-180,150,120,100,420,890000,(.77,.84,1))
light(645,135,105,90,380,1220000,(.86,.91,1))
light(228,510,125,335,75,435000,(.82,.86,1))
def mat(name,col,r=.34,metal=0,grain=False):
 m=b.data.materials.new(name);m.use_nodes=True
 n=m.node_tree.nodes;sh=n.get('Principled BSDF')
 sh.inputs['Base Color'].default_value=(*col,1);sh.inputs['Metallic'].default_value=metal;sh.inputs['Roughness'].default_value=r
 if grain:
  noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=510
  bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.14
  m.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs['Normal'],sh.inputs['Normal'])
 return m
body=mat('Basalt satin',(.024,.025,.030),.47,0,True)
gap=mat('Recess',(.001,.001,.002),.65)
rub=mat('Elastomer',(.013,.015,.019),.53,0,True)
glass=mat('Piano black',(.008,.009,.012),.17)
metal=mat('Machined graphite',(.085,.09,.102),.29,.78)
top=mat('Satin graphite',(.051,.055,.061),.34,.36)
pad=mat('Etched glass',(.022,.024,.03),.51,0,True)
from mathutils import Matrix
import pickle,sys
from collections import defaultdict
W=root.parent.parent/'work'
S.unit_settings.system='METRIC';S.unit_settings.scale_length=.001/2.85
S.render.use_stamp=False
b.context.preferences.filepaths.save_version=0
S.cycles.samples=10
scale=2.85;cy=18.9
gold=mat('Pogo contacts',(.92,.52,.08),.23,.7)
def layer(name):
 S.render.filepath=str(root/'art'/(name+'.png'));b.ops.render.render(write_still=True)
def obj(name,parts,m,origin=(0,0,0)):
 v=[];n=[];t=[]
 for points,norms,tris in parts:
  k=len(v)
  v.extend([(scale*x,-scale*z,scale*y) for x,y,z in points]);n.extend([(x,-z,y) for x,y,z in norms])
  t.extend([(a+k,b+k,c+k) for a,b,c in tris])
 d=b.data.meshes.new(name);d.from_pydata(v,[],t);d.update()
 d.polygons.foreach_set('use_smooth',[True]*len(t))
 d.normals_split_custom_set_from_vertices(n)
 d.materials.append(m);o=b.data.objects.new(name,d);S.collection.objects.link(o);o.location=origin
 return o
def bounds(f):
 return [n for a in zip(*f[0]) for n in (min(a),max(a))]
def load(name):
 with open(W/(name+'.pickle'),'rb') as h:return pickle.load(h)
padfaces=load('pad');puckfaces=load('puck')
assert len(padfaces)==848 and len(puckfaces)==207
origin=(228,-cy,0)
def shift(o,center):
 o.data.transform(Matrix.Translation(Vector(o.location)-Vector(center)));o.location=center
# The source solids remain intact and can be toggled in the Outliner.
refs=b.data.collections.new('STEP • complete reference bodies');S.collection.children.link(refs)
for name,fac,org in [('Controller • 158.753 mm',padfaces,origin),('Puck • 49.974 mm',puckfaces,(228,130,100))]:
 o=obj(name,fac,body,org);S.collection.objects.unlink(o);refs.objects.link(o)
refs.hide_render=True;refs.hide_viewport=True
puckparts=[obj('Puck • housing',puckfaces[:158],body),obj('Puck • insert',puckfaces[158:180],gap),obj('Puck • gold contacts',puckfaces[180:],gold)]
for o in puckparts:o.location=(228,-140+16.5*scale,30*scale)
cam.data.ortho_scale=156;S.render.resolution_x=624;S.render.resolution_y=368
layer('puck')
for o in puckparts:
 o.location.y+=210;o.hide_render=True
cam.data.ortho_scale=480;S.render.resolution_x=1440;S.render.resolution_y=1200
caps=[];parts=[];buckets=defaultdict(list)
left=set([203,204,207,797,*range(798,811)])
def reflect(i):
 x,X,y,Y,z,Z=bounds(padfaces[i]);ref=(-X,-x,y,Y,z,Z)
 return min(range(848),key=lambda j:sum((u-v)**2 for u,v in zip(bb[j],ref)))
bb=list(map(bounds,padfaces))
right={reflect(i) for i in left}
bumps={192,193,194,195,196,197,*range(221,244),811}
rb={reflect(i) for i in bumps}
print('shoulders',right,rb,flush=True)
for i,f in enumerate(padfaces):
 group='Housing';m=body
 if i in left|right:group='Trigger L' if i in left else 'Trigger R';m=top
 elif i in bumps|rb:group='Bumper L' if i in bumps else 'Bumper R';m=rub
 elif i in range(15,108):group='D-pad';m=glass
 elif 108<=i<=121 or 124<=i<=137:group='View' if i<122 else 'Menu';m=top
 elif 138<=i<170:group=['A','X','B','Y'][(i-138)//8];m=glass
 elif 813<=i<822 or i==122:group='Guide';m=top
 elif 775<=i<=788:group='Quick access';m=top
 elif 336<=i<=361 or 822<=i<=847:
  group='Stick R' if i<400 else 'Stick L';m=rub if i in (342,347,828,833) else metal
 elif i in (287,302):group='Pad L' if i==287 else 'Pad R';m=pad
 elif i in (0,335,1,4):group='Stick sockets';m=gap
 elif i in (170,171,172,173):group='LED';m=metal
 buckets[group,m].append(f)
for (name,m),faces in buckets.items():
 o=obj(name,faces,m,origin)
 if name in ['Housing','Stick sockets','Pad L','Pad R','LED']:parts.append(o)
 else:caps.append(o)
triggers=[o for o in caps if o.name.startswith('Trigger')]
sticks=[o for o in caps if o.name.startswith('Stick')]
for o in triggers:shift(o,(228+(-1 if o.name.endswith('L') else 1)*48*scale,-cy-3*scale,-21*scale))
for o in sticks:shift(o,(228+(-1 if o.name.startswith('Stick L') else 1)*23*scale,-cy-31.5*scale,6*scale))
for o in caps:o.hide_render=True
# Shadow inserts cover exposed apertures under the animated controls.
wells=[]
for o in caps:
 if o in triggers:continue
 u=o.copy();u.data=o.data.copy();S.collection.objects.link(u);u.data.materials[0]=gap;u.name='Shadow • '+o.name;u.location.z-=1.8;u.hide_render=False;wells.append(u)
layer('chassis')
for o in parts+wells:o.hide_render=True
for o in caps:o.hide_render=o in triggers
layer('switches')
for o in caps:o.hide_render=True
def atlas(group,nx,ny,w,h,name):
 objects=[]
 for col,o,rot in group:
  u=o.copy();S.collection.objects.link(u);u.hide_render=False
  u.location=(228+(col%nx-(nx-1)/2)*w,-140+((ny-1)/2-col//nx)*h-(22 if name=="hinge" else 0),0)
  u.rotation_euler=rot.to_euler();objects.append(u)
 cam.data.sensor_fit='HORIZONTAL';cam.data.ortho_scale=w*nx
 S.render.resolution_x=3*w*nx;S.render.resolution_y=3*h*ny
 layer(name)
 for o in objects:b.data.objects.remove(o,do_unlink=True)
cam.data.sensor_fit='HORIZONTAL'
atlas([(j+side*16,next(o for o in triggers if o.name.endswith(letter)),Matrix.Rotation(1.21-.68*j/15,4,'X')) for side,letter in enumerate('LR') for j in range(16)],4,8,88,90,'hinge')
atlas([(k,o,Matrix.Rotation(.23 if k<16 else .47,4,Vector((sin(k*pi/8),cos(k*pi/8),0)))) for o in sticks if o.name.startswith('Stick L') for k in range(32)],8,4,56,56,'tilt')
for o in caps+parts:o.hide_render=False
for o in wells:o.hide_set(True)
cam.data.ortho_scale=480;S.render.resolution_x=1440;S.render.resolution_y=450*3;cam.location.y=-116
for o in puckparts:o.hide_render=False
S.frame_end=60
for o in triggers:
 for f,r in [(1,0),(15,1.21),(30,.53),(45,1.21),(60,0)]:
  o.rotation_euler.x=r;o.keyframe_insert(data_path='rotation_euler',frame=f)
S.frame_set(1);S.render.filepath='//CAD-'
b.ops.wm.save_as_mainfile(filepath=str(root/'Controller.blend'))


