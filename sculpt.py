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
def smooth(o,m,name):
 o.data.materials.append(m);o.name=name
 for f in o.data.polygons:f.use_smooth=True
 return o
def mesh(name,verts,faces,m):
 d=b.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update()
 o=b.data.objects.new(name,d);S.collection.objects.link(o);return smooth(o,m,name)
def bevel(o,a):
 mod=o.modifiers.new('Soft edge','BEVEL');mod.width=a;mod.segments=5;mod.harden_normals=True
 mod=o.modifiers.new('Normals','WEIGHTED_NORMAL');mod.keep_sharp=True
 return o
def disc(x,y,z,r,h,m,edge=1,name='Cap'):
 b.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=h,location=(x,-y,z-h/2))
 return bevel(smooth(b.context.object,m,name),edge)
def box(x,y,z,w,h,d,r,m,a=0,name='Switch',edge=1):
 v=[]
 for k,(xx,yy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
  for i in range(13):
   t=pi/2*(k+i/12)
   v.append(((w/2-r)*xx+r*cos(t),(h/2-r)*yy+r*sin(t)))
 N=len(v)
 o=mesh(name,[(u,t,c) for c in [-d,0] for u,t in v],[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,N+i) for i in range(N)],m)
 o.location=(x,-y,z);o.rotation_euler.z=-a*pi/180;return bevel(o,edge)
# Continuous loft from the shoulders to the flared handles
def interp(t,keys):
 for (x,y),(u,v) in zip(keys,keys[1:]):
  if x<=t<=u:
   f=(t-x)/(u-x);return y+(v-y)*f
 return keys[-1][1]
def shell():
 v=[];faces=[];W=180;H=124
 for j in range(H+1):
  q=(1-cos(pi*j/H))/2
  for i in range(W+1):
   a=-cos(pi*i/W);u=abs(a)
   y0=10+5*u**2+7*u**7+37*u**18
   y1=262+interp(u,[(0,0),(.42,0),(.46,1),(.50,4),(.54,11),(.58,22),(.62,36),(.66,47),(.70,53),(.75,56),(.79,56.4),(.84,54),(.89,49),(.934,40),(.966,28),(.985,16),(.995,4),(1,-11)])
   y=y0+(y1-y0)*q
   width=182+46*sin(q*pi*.6)**1.18-5*q**6
   x=228+a*width
   z=18+8*exp(-((q-.22)/.26)**2)+9*exp(-((u-.79)/.16)**2)*q
   z-=19*u**18+18*(1-q)**22+18*q**21+3.25*math.tanh((y-118-14*u**3)/8)*max(.01,1-u**4)
   v.append((x,-y,z))
   if i*j:
    k=len(v)-1;faces.append((k-W-2,k-1,k,k-W-1))
 o=mesh('Single piece sculpted chassis',v,faces,body)
 sub=o.modifiers.new('Contour','SUBSURF');sub.render_levels=2
 thick=o.modifiers.new('Backing','SOLIDIFY');thick.thickness=4
shell()
for s in (1,-1):
 x=lambda a:228+s*(a-228)
 box(x(89),16,12,68,20,14,9,rub,-9*s,'Shoulder seat',3)
 disc(x(162),109,32,33,17,gap,2)
 disc(x(162),109,33,31.7,10,metal,1.7)
 disc(x(162),109,34,29.4,9,gap,1.2)
 disc(x(162),109,35,26,8,rub,3)
 box(x(141),194,23,99,99,15,17,gap,10*s,'Trackpad well',2)
 box(x(141),194,25,95,95,9,15,metal,10*s,'Polished border',1.3)
 box(x(141),194,26,93.6,93.6,6,14,pad,10*s,'Capacitive pad',1)
 box(x(147),44,33,32,16,10,7.9,gap,0,'Menu well')
for x,y in [(367,102),(393,76),(341,76),(367,50),(228,76)]:disc(x,y,32,15.4,15,gap,1.6)
box(228,194,20,39,18,10,8.8,gap)
for w,h in [(68,26),(26,68)]:box(88,76,32,w,h,14,6,gap)
def shoulder(x,s,trigger):
 # Rounded, tapered cups over a recessed pivot. The top surface dishes toward its centre.
 W,H=(32,20.2) if trigger else (35.8,10.5)
 cx,cy,cz=(x(91),11,37) if trigger else (x(92),-9,36)
 rings=[(0.001,0),(.18,0),(.4,0),(.59,0),(.72,0),(.8,0),(.86,0),(.9,-.25),(.94,-.9),(.974,-2),(.997,-3.4),(1,-5),(.99,-8),(.96,-11),(.88,-13),(.7,-14),(.001,-15)]
 verts=[];faces=[];N=96
 for j,(r,z) in enumerate(rings):
  for i in range(N):
   t=2*pi*i/N
   a=math.copysign(abs(cos(t))**.66,cos(t))*r
   d=math.copysign(abs(sin(t))**.72,sin(t))*r
   xx=W*a*(1-.085*d)
   yy=H*d-(4.6 if trigger else 4.0)*a*a+2.3*s*a
   if trigger:
    zz=3.7*a*a+3.35*d*d+1.75*d
   else:zz=2.1-2.6*a*a-2.9*d*d
   verts.append((cx+xx,cy+yy,cz+zz+z))
   if j:
    prev=(j-1)*N+i;nxt=(j-1)*N+(i+1)%N
    faces.append((prev,prev+N,nxt+N,nxt))
 faces.extend([tuple(range(N)),tuple(reversed(range(len(verts)-N,len(verts))))])
 o=mesh('Trigger • dished' if trigger else 'Bumper • curved',verts,faces,top if trigger else rub)
 sub=o.modifiers.new('Polished radius','SUBSURF');sub.render_levels=2
 # Set the object origin at its physical hinge for the editable rig
 o.data.transform(Matrix.Translation((-cx,-cy,-23)))
 o.location=(cx,cy,23)
from mathutils import Matrix
base=set(S.objects)
def layer(name):
 S.render.filepath=str(root/'art'/(name+'.png'));b.ops.render.render(write_still=True)
b.context.preferences.filepaths.save_version=0
layer('chassis')
for o in base:
 if o.type=='MESH':o.hide_render=True
for s in (1,-1):
 x=lambda a:228+s*(a-228)
 shoulder(x,s,True)
 shoulder(x,s,False)
 box(x(147),44,38,28,12,8,5.9,top,0,'Menu',2.2)
 disc(x(162),109,46,21.8,12,rub,3)
 disc(x(162),109,47,18,5,metal,2)
 # Concave stick tops
 v=[];f=[]
 for j in range(17):
  for i in range(96):
   t=2*pi*i/96;r=.001+j
   v.append((x(162)+r*cos(t),-109+r*sin(t),47+2.7*(r/16)**2))
   if j:
    a=(j-1)*96+i;b2=(j-1)*96+(i+1)%96;f.append((a,b2,b2+96,a+96))
 mesh('Dish',v,f,metal)
 for j in range(2):
  b.ops.mesh.primitive_torus_add(major_radius=16+j*1.1,minor_radius=.56,major_segments=96,minor_segments=10,location=(x(162),-109,49.7-j*.9))
  smooth(b.context.object,rub,'Tactile lip')
for x,y in [(367,102),(393,76),(341,76),(367,50),(228,76)]:
 disc(x,y,40,13.6,11,glass if x!=228 else top,4)
box(228,194,24,35,14,9,6.9,top,0,'Quick access',2)
for w,h in [(64,22),(22,64)]:box(88,76,40,w,h,12,5,glass,0,'D-pad',3)
caps=set(S.objects)-base
triggers={o for o in caps if o.name.startswith('Trigger')}
for o in triggers:o.hide_render=True
layer('switches')
for o in caps:o.hide_render=o not in triggers
layer('triggers')
for o in caps:o.hide_render=True

# Open-wheel front elevation, all measurements in model units
red=mat('Rosso corsa',(.72,.004,.018),.23,.23)
ice=mat('Pearl',(.86,.91,1),.24,.14)
gold=mat('Amber visor',(.95,.28,.008),.15,.65)
def rod(a,d,r,m):
 u=Vector(a);v=Vector(d)
 b.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=(v-u).length,location=(u+v)*.5)
 o=smooth(b.context.object,m,'Suspension');o.rotation_euler=(v-u).to_track_quat('Z','Y').to_euler()
def oval(x,y,z,w,l,h,m):
 b.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=(x,y,z))
 o=smooth(b.context.object,m,'Bodywork');o.scale=(w,l,h)
def carbox(x,y,z,w,l,h,r,m):
 return box(x,-y,z+h/2,w,l,h,r,m,0,'Aerodynamics',min(1,h*.4))
for side in [-1,1]:
 for y in [-39,43]:
  b.ops.mesh.primitive_cylinder_add(vertices=64,radius=13,depth=13 if y<0 else 16,location=(side*34,y,13),rotation=(0,pi/2,0))
  bevel(smooth(b.context.object,rub,'Slick'),2.4)
  for off in [-5,5]:
   b.ops.mesh.primitive_torus_add(major_radius=12.94,minor_radius=.2,location=(side*34+off,y,13),rotation=(0,pi/2,0))
   smooth(b.context.object,metal,'Tire shoulder')
 for h in [8,17]:
  for y in [-26,-47]:rod((side*4,y,h),(side*32,-39,13),.73,metal)
 rod((side*7,8,11),(side*37,41,12),1.2,metal)
 carbox(side*17,8,6,20,57,5,6,gap)
 oval(side*14,8,12,10,29,6,red)
 oval(side*15,-12,13,7,10,3.7,gap)
 carbox(side*24,49,25,1.4,13,14,.5,red)
 carbox(side*38,-60,4,1.4,13,7,.5,red)
 for i in range(3):
  wing=carbox(side*20,-64+3*i,2.4+i*1.8,36,4,1.5,.6,[red,ice,glass][i]);wing.rotation_euler.y=-.065*side
 rod((side*5,7,20),(side*7,-6,25),.8,gap)
 rod((side*7,-6,25),(0,-13,24),.9,metal)
 rod((side*9,-9,16),(side*19,-14,20),.6,metal)
 carbox(side*19,-14,20,5,2.6,2.3,1,ice)
carbox(0,48,29,48,11,4.5,1,glass);carbox(0,44,31,49,2,1.5,.8,ice)
oval(0,1,14,9,51,8,red);oval(0,13,22,5,17,10,red)
oval(0,1,28.6,3.6,5,2.4,gap)
oval(0,-4,21,4,5,4,ice);oval(0,-7,21,3.6,3,1.6,gold)
rod((0,-13,24),(0,-13,18),.85,glass)
oval(0,-37,12,5.6,29,5.5,red);oval(0,-43,15.8,1.3,21,1.45,ice)
carbox(0,-62,6,7,8,7,2,red)
car=set(S.objects)-base-caps
b.ops.object.empty_add(location=(228,-141,0));rig=b.context.object;rig.name='Gyro • formula car'
for o in car:o.parent=rig
rig.rotation_euler.x=math.radians(-81);rig.scale=(3.75,)*3
layer('formula')
for o in car:o.hide_render=True;o.hide_set(True)
for o in base|caps:o.hide_render=False
rig.hide_set(True)
# Editable demonstration of mechanical travel in the viewport.
S.frame_start=1;S.frame_end=60
for o in triggers:
 for frame,radians in [(1,0),(16,.63),(31,0),(46,.63),(60,0)]:
  o.rotation_euler.x=radians;o.keyframe_insert(data_path='rotation_euler',frame=frame)
S.frame_set(1)
S.render.filepath='//renders/apexpad-'
b.ops.wm.save_as_mainfile(filepath=str(root/'ApexPad.blend'))

