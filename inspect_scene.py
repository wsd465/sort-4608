"""Run via blender -b --factory-startup -Y --python-exit-code 1 -P inspect_scene.py -- SORT"""
from pathlib import Path
import bpy,sys,math
args=sys.argv[sys.argv.index('--')+1:]
root=Path(args[0]).resolve();tag=root.name
assert tag in ['SORT','COCOA']
print('BLENDER',bpy.app.version_string,'BUILD',bpy.app.build_hash.decode(),flush=True)
assert bpy.app.version[:3]==(4,5,3)
cuts=[0,120,240,336,456,600,840,960] if tag=='SORT' else list(range(0,1441,240))
def load(name):
 p=root/name
 assert p.is_file(),p.name
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 s=bpy.context.scene
 assert len(bpy.data.libraries)==0
 for obj in list(bpy.data.images)+list(bpy.data.fonts)+list(bpy.data.cache_files)+list(bpy.data.sounds):
  path=getattr(obj,'filepath','')
  if not path or path=='<builtin>' or getattr(obj,'packed_file',None) or getattr(obj,'source',None) in ['GENERATED','VIEWER']:continue
  assert path.startswith('//') and Path(bpy.path.abspath(path)).is_file(),(obj.name,path)
 return s
for i,(prev,last) in enumerate(zip(cuts,cuts[1:]),1):
 shot=f'S{i:02d}';first=prev+1;mid=(first+last)//2
 s=load('01_project/'+shot+'.blend');r=s.render
 assert (s.frame_start,s.frame_end)==(first,last)
 assert (r.engine,r.resolution_x,r.resolution_y,r.resolution_percentage,r.fps,r.fps_base,r.image_settings.file_format,r.image_settings.color_depth,r.image_settings.color_mode)==('CYCLES',1920,1080,100,24,1.0,'PNG','16','RGB')
 assert r.filepath.replace(chr(92),'/')=='//../04_render/'+shot+'/'+shot+'_',r.filepath
 assert s.camera.animation_data.action
 rig=s.objects['AX2 | articulated rig' if tag=='SORT' else 'Snap | control']
 assert rig.animation_data.action
 state=[];cam=[]
 for t in [first,mid,last]:
  s.frame_set(t);cam.append(tuple(s.camera.matrix_world.translation))
  if tag=='SORT':
   assert s.rigidbody_world.point_cache.is_baked
   state.append(tuple(round(s.objects['LOAD | '+k].matrix_world.translation.z,5) for k in ['L','S']))
  else:
   o=s.objects['Ganache | baked surface'].evaluated_get(bpy.context.evaluated_depsgraph_get())
   state.append((len(o.data.vertices),int(o.hide_render)))
   if not o.hide_render:assert len(o.data.vertices)>20
 assert len(set(cam))==3,cam
 s.frame_set(mid)
 x=s.camera.location.x;s.camera.location.x+=0.013;s.camera.keyframe_insert('location',frame=mid)
 bone=rig.pose.bones['J1' if tag=='SORT' else 'Shell.L']
 yaw=bone.rotation_euler.z;bone.rotation_euler.z+=0.036;bone.keyframe_insert('rotation_euler',frame=mid)
 bsdf=next(n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED' and not n.inputs['Roughness'].is_linked)
 bsdf.inputs['Roughness'].default_value=.816
 s.frame_set(first);s.frame_set(mid)
 assert abs(s.camera.location.x-x-.013)<1e-4 and abs(bone.rotation_euler.z-yaw-.036)<1e-4 and abs(bsdf.inputs['Roughness'].default_value-.816)<1e-4
 print('SHOT',shot,first,mid,last,'objects',len(s.objects),'samples',s.cycles.samples,'view',s.view_settings.view_transform,'cache',state,'camera/bone/material change OK',flush=True)
if tag=='COCOA':
 s=load('01_project/Syrup_FLIP.blend')
 obj=s.objects['Ganache | FLIP'];domain=next(m.domain_settings for m in obj.modifiers if m.type=='FLUID')
 assert domain.cache_directory.startswith('//') and Path(bpy.path.abspath(domain.cache_directory)).is_dir()
 for t in (12,75,130):
  s.frame_set(t);v=len(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices);assert v>50;print('FLIP',t,v,flush=True)
 s=load('01_project/Crumbs_Bullet.blend');assert s.rigidbody_world.point_cache.is_baked
 print('BULLET',s.rigidbody_world.point_cache.info,flush=True)
 s=load('01_project/Trial.blend');assert (s.frame_start,s.frame_end)==(1,120)
if '--source-only' not in args:
 s=load('05_edit/'+tag+'_Edit.blend')
 assert s.frame_end==cuts[-1] and s.frame_start==1 and s.render.fps==24
 images=sorted([x for x in s.sequence_editor.strips if x.type=='IMAGE'],key=lambda x:x.frame_final_start)
 assert len(images)==len(cuts)-1
 for i,x in enumerate(images):
  assert (x.frame_final_start,x.frame_final_end)==(cuts[i]+1,cuts[i+1]+1)
  assert x.directory.startswith('//') and len(x.elements)==cuts[i+1]-cuts[i]
  assert all((Path(bpy.path.abspath(x.directory))/e.filename).is_file() for e in x.elements)
  print('VSE',x.type,x.frame_final_start,x.frame_final_end-1,len(x.elements),flush=True)
 assert sum(st.type=='SOUND' for st in s.sequence_editor.strips)==1
 print('VSE SOUND OK',flush=True)
print('PASS',tag,'shots',len(cuts)-1,'frames',cuts[-1],'seconds',cuts[-1]//24,flush=True)

