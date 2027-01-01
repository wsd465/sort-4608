"""Blender 4.5.3 background renderer. The scene is never saved."""
from pathlib import Path
import bpy,sys,os,time,struct,hashlib,json,shutil
args=sys.argv[sys.argv.index('--')+1:]
root=Path(args[0]).resolve();mode=args[1];specs=args[2:]
assert mode in ['final','proof','grey','board','recheck','test']
pref=bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX';pref.get_devices()
for dev in pref.devices:dev.use=dev.type=='OPTIX'
assert any(dev.use for dev in pref.devices)
print('DEVICE',bpy.app.version_string,[(d.name,d.use) for d in pref.devices],flush=True)
def valid(p,w,h,depth):
 if not p.is_file() or p.stat().st_size<1000:return False
 with p.open('rb') as f:
  head=f.read(26);f.seek(-12,2);tail=f.read()
 return head[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>IIBB',head[16:])==(w,h,depth,2) and tail==b'\x00\x00\x00\x00IEND\xaeB\x60\x82'
for spec in specs:
 shot,*ts=spec.split(',')
 blend=root/'01_project'/(shot+'.blend')
 bpy.ops.wm.open_mainfile(filepath=str(blend),load_ui=False,use_scripts=False)
 s=bpy.context.scene;r=s.render
 assert (r.engine,r.resolution_x,r.resolution_y,r.fps,r.fps_base)==('CYCLES',1920,1080,24,1.0)
 assert r.image_settings.color_depth=='16' and r.image_settings.color_mode=='RGB' and r.image_settings.file_format=='PNG'
 print('SOURCE',shot,hashlib.sha256(blend.read_bytes()).hexdigest(),s.frame_start,s.frame_end,s.cycles.samples,s.view_settings.view_transform,flush=True)
 s.cycles.device='GPU';s.cycles.denoiser='OPTIX';s.cycles.use_denoising=True;r.use_persistent_data=True
 if mode in ('proof','grey','board'):
  r.resolution_percentage=50 if mode!='board' else 40
  s.cycles.samples={'proof':5,'grey':3,'board':4}[mode]
  r.image_settings.color_depth='8';r.image_settings.compression=10
 if mode=='grey':
  m=bpy.data.materials.new('Porcelain Study');m.use_nodes=True
  m.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(.56,.54,.50,1)
  s.view_layers[0].material_override=m
 w=1920*r.resolution_percentage//100;h=1080*r.resolution_percentage//100
 depth=int(r.image_settings.color_depth)
 if depth==16:r.image_settings.compression=12
 if mode in ('final','recheck','test'):assert (w,h,depth)==(1920,1080,16)
 out=(root/'04_render'/shot if mode=='final' else root.parent/('_review_'+root.name)/mode/shot)
 out.mkdir(parents=True,exist_ok=True)
 frames=list(map(int,ts)) if ts else range(s.frame_start,s.frame_end+1)
 for t in frames:
  assert s.frame_start<=t<=s.frame_end
  target=out/f'{shot}_{t:04}.png'
  if mode=='final' and valid(target,w,h,depth):continue
  assert shutil.disk_usage(out).free>2*1024**3
  start=time.perf_counter();s.frame_set(t)
  tmp=target.with_suffix('.rendering.png')
  s.render.filepath=str(tmp);bpy.ops.render.render(write_still=True)
  assert valid(tmp,w,h,depth),tmp
  tmp.replace(target)
  print('SAVED',mode,shot,t,round(time.perf_counter()-start,3),target.stat().st_size,flush=True)
print('RENDER PASS',mode,flush=True)
