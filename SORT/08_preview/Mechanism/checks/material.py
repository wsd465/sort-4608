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
node=b.data.objects['LOAD | L'].data.materials[0].node_tree.nodes['Principled BSDF']
print('MATERIAL',node.id_data.name,'original',list(node.inputs['Base Color'].default_value),flush=True)
node.inputs['Base Color'].default_value=(0.084,0.169,0.83,1)
print('MATERIAL',node.id_data.name,'modified',list(node.inputs['Base Color'].default_value),flush=True)
stamp('C_445')
