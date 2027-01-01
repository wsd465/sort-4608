import bpy as b,sys,time,os,csv,math
from pathlib import Path
from mathutils import Vector
W=Path(__file__).resolve().parent
R=W.parents[2]
D=W/'local_results';D.mkdir(parents=True,exist_ok=True)
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
for device in p.devices:device.use=(device.type=='OPTIX')
b.ops.wm.open_mainfile(filepath=str(R/'01_project'/'S04.blend'),use_scripts=False)
s=b.context.scene;pc=s.rigidbody_world.point_cache
print('SOFTWARE',b.app.version_string,b.app.build_hash,[(k.name,k.type,k.use) for k in p.devices],flush=True)
def stamp(label):
 s.frame_set(445)
 r=s.render;r.resolution_percentage=50;r.image_settings.color_depth='8';r.filepath=str(D/(label+'.png'))
 tcp=b.data.objects['TCP | load centre'].matrix_world.translation.copy();load=b.data.objects['LOAD | L'].matrix_world.translation.copy()
 print('\nCONTROL',label,'f445','Z input m',round(b.data.objects['AX2 | articulated rig'].pose.bones['Z'].location.z,6),'TCP m',list(tcp),'LOAD L m',list(load),'cache baked',pc.is_baked,flush=True)
 b.ops.render.render(write_still=True)
 return tcp,load
def simulate():
 s.frame_set(1)
 with b.context.temp_override(point_cache=pc):b.ops.ptcache.bake(bake=True)
 assert pc.is_baked and not pc.is_outdated
def release():
 with b.context.temp_override(point_cache=pc):b.ops.ptcache.free_bake()
def sample(f):
 s.frame_set(f)
 return [b.data.objects[n].matrix_world.translation.copy() for n in ('LOAD | L','LOAD | S','TCP | load centre')]
frames=[1,264,337,370,414,445,552,553,554,570,694,745,814,815,816,830,960]
original={f:sample(f) for f in reversed(frames)}
release();simulate()
error=max((obs-base).length for f in frames for obs,base in zip(sample(f),original[f]))
print('\nREBAKE',frames,'max_position_delta_m',error,'baked',pc.is_baked,'fresh',not pc.is_outdated,flush=True)
assert error<.000001
a,b0=stamp('A_445')
release()
action=b.data.objects['AX2 | articulated rig'].animation_data.action
fc=next(fc for fc in action.fcurves if fc.data_path=='pose.bones["Z"].location' and fc.array_index==2)
touched=0
for k in fc.keyframe_points:
 f=k.co.x
 if 384<f<537:
  weight=max(0,min(1,(f-384)/(431-384),(537-f)/(537-497)))
  k.co.y+=.032*weight;touched+=1
fc.update();print('EDIT','Z keys',touched,'peak_delta_m',.032,flush=True)
simulate();c,d=stamp('B_445')
residual=max((v1-v2).length for f in (552,553,554,570,814,815,816,960) for v1,v2 in zip(sample(f),original[f]))
print('RESULT','TCP delta m',list(c-a),'LOAD delta m',list(d-b0),'post-release residual m',residual,flush=True)
assert abs((d-b0).z-.032)<1e-6 and abs((c-a).z-.032)<1e-6 and residual<1e-6
print('PASS',flush=True)

