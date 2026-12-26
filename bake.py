"""Run using blender -b ApexPad.blend -P bake.py. Writes motion atlases only."""
import bpy as b,math
from pathlib import Path
from mathutils import Vector,Matrix
S=b.context.scene;dest=Path(__file__).resolve().parent/'art'
try:
 p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 S.cycles.device='GPU' if any(d.use for d in p.devices) else 'CPU'
except Exception:pass
S.cycles.samples=10
allparts=[a for a in S.objects if a.type=='MESH']
for a in allparts:a.hide_render=True
def instance(o,loc,rot,origin):
 n=o.copy();n.animation_data_clear();S.collection.objects.link(n);n.hide_render=False
 n.matrix_world=Matrix.Translation(Vector(loc))@rot@Matrix.Translation(-Vector(origin))@o.matrix_world
 return n
def render(name,width,height):
 S.camera.data.sensor_fit='HORIZONTAL';S.camera.data.ortho_scale=width
 S.render.resolution_x=3*width;S.render.resolution_y=3*height
 S.render.filepath=str(dest/(name+'.png'));b.ops.render.render(write_still=True)
trigger=[a for a in allparts if a.name.startswith('Trigger')]
for side in (0,1):
 for n in range(16):
  q=n/15
  for o in trigger:
   if (o.location.x>228)!=bool(side):continue
   x=228+((n%4)-1.5)*88
   y=-140+(3.5-side*4-n//4)*66
   instance(o,(x,y,23),Matrix.Rotation(.63*q,4,'X'),(365 if side else 91,11,23))
render('hinge',352,528)
for a in S.objects:
 if a.type=='MESH':a.hide_render=True
sticks=[a for a in allparts if a.name.startswith(('Dish','Tactile lip')) and not a.name.endswith(('.002','.003')) and a.name!='Dish.001' or a.name.startswith('Cap') and a.location.x==162 and a.location.z>=39]
print('Moving hardware',[(a.name,tuple(a.location)) for a in sticks])
for k in range(32):
 t=2*math.pi*(k%16)/16;tilt=.23 if k<16 else .47
 rot=Matrix.Rotation(tilt,4,Vector((math.sin(t),math.cos(t),0)))
 center=Vector((162,-109,46))
 for o in sticks:
  x=228+(k%8-3.5)*56;y=-140+(1.5-k//8)*56
  instance(o,(x,y,46),rot,center)
render('tilt',448,224)

