import bpy as b,sys,time,os,math
from pathlib import Path
W=Path(__file__).resolve().parent
R=W.parents[2]
b.ops.wm.open_mainfile(filepath=str(R/'01_project'/'S04.blend'),use_scripts=False)
s=b.context.scene;c=s.camera
for k in list(c.constraints):c.constraints.remove(k)
c.animation_data_clear();c.data.type='ORTHO';c.data.ortho_scale=2.29;c.data.dof.use_dof=False;c.location=(-.05,-4,.595);c.rotation_euler=(math.pi/2,0,0)
r=s.render;r.engine='BLENDER_WORKBENCH';r.resolution_x=960;r.resolution_y=540;r.resolution_percentage=100;r.image_settings.file_format='PNG';r.image_settings.color_depth='8';r.image_settings.compression=12
s.display.shading.light='STUDIO';s.display.shading.color_type='MATERIAL';s.display.shading.show_shadows=False;s.display.shading.show_cavity=True;s.display.shading.cavity_type='WORLD';s.display.shading.show_specular_highlight=True;s.display.render_aa='5'
s.display.shading.background_type='WORLD'
s.world.color=(.016,.031,.059);s.view_settings.view_transform='Standard';s.view_settings.look='None'
D=W/'side';D.mkdir(exist_ok=True)
start,end=map(int,sys.argv[sys.argv.index('--')+1:]);t=time.time()
for f in range(start,end+1):
 if 581<=f<654:continue
 s.frame_set(f);r.filepath=str(D/f'{f:04}.png');b.ops.render.render(write_still=True)
 if f%10==0:print('SIDE',f,round(time.time()-t,2),flush=True)

