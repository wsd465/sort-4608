import bpy as b,sys,csv,json,time,math
from pathlib import Path
from mathutils import Vector
W=Path(__file__).resolve().parent
R=W.parents[2]
D=W/'local_results';D.mkdir(parents=True,exist_ok=True)
dst=D/'measured';dst.mkdir(exist_ok=True)
def vec(v):return [round(vv,7) for vv in v]
def loc(name):return b.data.objects[name].matrix_world.translation.copy()
peak=0;dev=0;radial=0;cacheinfo=[];metrics=[]
for i in range(1,8):
 name=f'S{i:02d}';b.ops.wm.open_mainfile(filepath=str(R/'01_project'/f'{name}.blend'),use_scripts=False)
 s=b.context.scene;rig=b.data.objects['AX2 | articulated rig'];rw=s.rigidbody_world;pc=rw.point_cache
 assert pc.is_baked and not pc.use_disk_cache
 assert (pc.frame_start,pc.frame_end)==(1,960)
 assert s.render.resolution_percentage==100 and s.render.image_settings.color_depth=='16'
 assert len(b.data.libraries)==0 and not any(im.source=='FILE' and not im.packed_file for im in b.data.images)
 print('FILE',name,'range',s.frame_start,s.frame_end,'cache',pc.is_baked,pc.frame_start,pc.frame_end,pc.info,'cycles',s.cycles.samples,s.cycles.denoiser,'objects',len(s.objects),'solver',rw.substeps_per_frame,rw.solver_iterations,flush=True)
 values=[]
 for f in range(s.frame_start,s.frame_end+1):
  s.frame_set(f)
  tcp=loc('TCP | load centre');large=loc('LOAD | L');small=loc('LOAD | S')
  grip=2*rig.pose.bones['FINGER.R'].location[0]
  A=rig.pose.bones['J1'];B=rig.pose.bones['J2'];C=rig.pose.bones['WRIST']
  radial=max(radial,(A.tail-B.head).length,(B.tail-C.head).length,abs(.415-(A.tail-A.head).length),abs(.39-(B.tail-B.head).length))
  active='L' if 370<=f<553 else 'S' if 694<=f<815 else '-'
  if active!='-':
   dist=(tcp-(large if active=='L' else small)).length
   dev=max(dev,dist)
   assert dist<.00001 and abs(grip-(.27 if active=='L' else .17))<1e-5
  if f>=553:peak=max(peak,.201-large.z)
  if f>=815:peak=max(peak,.201-small.z)
  if f in (370,430,552,553,554,565,694,733,814,815,816,826,960):print('SAMPLE',f,'TCP',vec(tcp),'L',vec(large),'S',vec(small),'grip',round(grip,6),flush=True)
  values.append([f,active,*vec(tcp),round(grip,7),*vec(large),*vec(small),round(math.degrees(A.rotation_euler.z),5),round(math.degrees(B.rotation_euler.z),5)])
  metrics.append((f,*vec(tcp)))
 with (dst/(name+'_rigid.csv')).open('w',newline='') as out:
  writer=csv.writer(out);writer.writerow('frame,latch,tcp_x_m,tcp_y_m,tcp_z_m,gap_m,L_x_m,L_y_m,L_z_m,S_x_m,S_y_m,S_z_m,J1_deg,J2_deg'.split(','));writer.writerows(values)
 cacheinfo.append(dict(shot=name,range=[s.frame_start,s.frame_end],storage='01_project/'+name+'.blend',samples='03_cache/'+name+'_rigid.csv',is_baked=pc.is_baked,cache_range=[pc.frame_start,pc.frame_end]))
print('SUMMARY frames',len(metrics),'max_wrist_axis_error_m',radial,'max_latch_gap_m',dev,'max_impact_overlap_m',peak,'vertical_travel_m',max(k[-1] for k in metrics)-min(k[-1] for k in metrics),flush=True)
assert len(metrics)==960 and radial<1e-5 and dev<1e-5 and peak<.00025
params={}
for n in ('LOAD | L','LOAD | S','ANVIL | L','ANVIL | S'):
 rb=b.data.objects[n].rigid_body
 params[n]={k:getattr(rb,k) for k in ('type','collision_shape','mass','friction','restitution','linear_damping','angular_damping','collision_margin')}
(dst/'solver.json').write_text(json.dumps(dict(blender=b.app.version_string,solver='Bullet',gravity_m_s2=vec(s.gravity),units='m',fps=24,steps_per_frame=rw.substeps_per_frame,iterations=rw.solver_iterations,objects=params,embedded_bakes=cacheinfo,liquid='N/A - dry electric pick-and-place cell',measured=dict(max_wrist_axis_error_m=radial,max_latch_error_m=dev,max_transient_contact_depth_m=peak)),indent=2),'utf8')

