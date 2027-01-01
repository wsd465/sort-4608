import bpy as b, bmesh, sys, time, math, csv, json
from math import sin,cos,pi,atan2,acos,hypot
from mathutils import Vector, Matrix
from pathlib import Path
W=Path(__file__).resolve().parent
R=W/'generated';(R/'01_project').mkdir(parents=True,exist_ok=False)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
s.frame_start=1;s.frame_end=960
r=s.render;r.engine='CYCLES';r.fps=24;r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16';r.image_settings.compression=65;r.dither_intensity=0
s.cycles.samples=6;s.cycles.max_bounces=4;s.cycles.glossy_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.sample_clamp_indirect=1.5;s.cycles.sample_clamp_direct=7;s.cycles.use_denoising=True;s.cycles.denoiser='OPTIX';s.cycles.device='GPU'
s.cycles.use_adaptive_sampling=False
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
b.context.preferences.filepaths.save_version=0
s.world=b.data.worlds.new('Slate studio');s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.29,.37,.53,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.52
def collection(n):
 global C
 C=b.data.collections.new(n);s.collection.children.link(C)
def obj(n,data):
 o=b.data.objects.new(n,data);C.objects.link(o);return o
def mat(n,hex,metal=0,rough=.3,light=0):
 m=b.data.materials.new(n);m.use_nodes=True
 rgb=tuple((int(hex[i:i+2],16)/255.)**2.2 for i in (0,2,4))+(1,)
 m.diffuse_color=rgb
 bs=m.node_tree.nodes['Principled BSDF'];bs.inputs[0].default_value=rgb;bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
 if light:bs.inputs['Emission Color'].default_value=rgb;bs.inputs['Emission Strength'].default_value=light
 return m
ink=mat('01 / Blue-black anodised alloy','172334',.62,.26)
mid=mat('02 / Basalt enamel','35485D',.46,.32)
slate=mat('03 / Edge band','586B7C',.6,.26)
pearl=mat('04 / Ceramic ivory','DFE5E4',.17,.24)
white=mat('05 / White ink','F7F6E9',.05,.32)
steel=mat('06 / Ground steel','A5B2C3',.88,.22)
orange=mat('07 / Signal tangerine','FF5A16',.25,.255)
teal=mat('08 / Jade','10B9AC',.28,.24)
lit=mat('09 / Ready LED','3FF9CE',.13,.19,3.0)
amber=mat('10 / Read LED','FF762A',.05,.25,2.8)
rubber=mat('11 / Belt nitrile','202F40',.04,.53)
pad=mat('12 / Finger elastomer','111923',.01,.61)
floor=mat('13 / Studio sweep','243750',.12,.44)
gold=mat('14 / Brass inserts','F0B86B',.77,.27)
L=.415;M=.39;base=(0,.28,0)
collection('01   /   SCARA motion')
A=b.data.armatures.new('AX2 | joint chain');arm=obj('AX2 | articulated rig',A);arm.location=base;arm.show_in_front=True;A.display_type='STICK'
b.context.view_layer.objects.active=arm;arm.select_set(True);b.ops.object.mode_set(mode='EDIT')
bones={'J1':(0,L,None),'J2':(L,M,'J1'),'WRIST':(L+M,.06,'J2'),'Z':(L+M,.035,'WRIST'),'FINGER.L':(L+M,.025,'Z'),'FINGER.R':(L+M,.025,'Z')}
for key,(y,ln,parent) in bones.items():
 bn=A.edit_bones.new(key);bn.head=(0,y,0);bn.tail=(0,y+ln,0)
 if parent:bn.parent=A.edit_bones[parent]
b.ops.object.mode_set(mode='OBJECT');arm.select_set(False)
for bn in arm.pose.bones:bn.rotation_mode='XYZ'
arm['pitch_m']=[L,M];arm['cycle']='J1 and J2 revolute. WRIST cancels tool yaw. Z in meters. Fingers travel along cell X.'
def place(o,p,par=None,rot=(0,0,0)):
 o.location=p;o.rotation_euler=rot
 if isinstance(par,str):
  o.parent=arm;o.parent_type='BONE';o.parent_bone=par;o.location.y-=bones[par][1]
 elif par:o.parent=par
 return o
def empty(n,p,par=None):
 o=place(obj(n,None),p,par);o.empty_display_size=.026;return o
cache={}
def mesh(n,kind,dims,m,seg=48):
 key=(kind,dims,m.name,seg)
 if key in cache:return cache[key]
 me=b.data.meshes.new(n);bm=bmesh.new()
 if kind=='B':
  bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=dims,verts=bm.verts[:])
 else:
  radius,h=dims
  bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=seg,radius1=radius,radius2=radius,depth=h)
  for face in bm.faces:face.smooth=len(face.verts)==4 and seg>12
 bm.to_mesh(me);bm.free();me.materials.append(m);cache[key]=me;return me
def bevel(o,w):
 if w>0:
  mod=o.modifiers.new('Edge radius','BEVEL');mod.width=w;mod.segments=3;mod.limit_method='ANGLE';mod.harden_normals=True
  mod=o.modifiers.new('Face normals','WEIGHTED_NORMAL');mod.keep_sharp=True
 return o
def box(n,p,d,m,w=.003,par=None,rot=(0,0,0)):
 return bevel(place(obj(n,mesh(n,'B',tuple(d),m)),p,par,rot),w)
def cyl(n,p,radius,h,m,w=.001,par=None,rot=(0,0,0),seg=48):
 return bevel(place(obj(n,mesh(n,'C',(radius,h),m,seg)),p,par,rot),w)
def label(n,p,size,m,par=None,rot=(0,0,0)):
 t=b.data.curves.new(n,'FONT');t.body=n;t.align_x='CENTER';t.align_y='CENTER';t.size=size;t.space_character=1.08;t.resolution_u=5;t.extrude=.00014;t.materials.append(m)
 return place(obj('Mark | '+n,t),p,par,rot)
def bolt(p,par=None,rad=.007):
 cyl('Socket cap',p,rad,.003,steel,.00055,par,seg=16)
 cyl('Hex recess',(p[0],p[1],p[2]+.00153),rad*.53,.00015,pad,0,par,seg=6)
def ringbolts(y,z,rad,count,par=None):
 for q in range(count):
  a=2*pi*(q+.5)/count;bolt((rad*cos(a),y+rad*sin(a),z),par)
def target(o,p):
 o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def key(o,path,f):o.keyframe_insert(data_path=path,frame=f)
def ramp(f,a,z):
 t=min(1,max(0,(f-a)/(z-a)));return t*t*t*(10+t*(-15+6*t))
def interp(f,points):
 if f<=points[0][0]:return points[0][1:]
 for a,b0 in zip(points,points[1:]):
  if f<=b0[0]:
   u=ramp(f,a[0],b0[0]);return tuple(q+(r0-q)*u for q,r0 in zip(a[1:],b0[1:]))
 return points[-1][1:]
pick=(-.32,-.29);big=(.255,-.315);small=(.634,.066)
XY=[(1,-.04,-.097),(108,-.04,-.097),(220,-.095,-.135),(307,*pick),(426,*pick),(510,*big),(577,*big),(650,*pick),(730,*pick),(785,*small),(832,*small),(930,-.04,-.097),(960,-.04,-.097)]
Z=[(1,.48),(222,.48),(310,.427),(357,.26),(383,.26),(431,.472),(497,.472),(537,.231),(568,.231),(606,.47),(650,.47),(682,.26),(701,.26),(733,.465),(778,.465),(805,.231),(826,.231),(861,.48),(960,.48)]
G=[(1,.162),(352,.162),(370,.135),(552,.135),(565,.165),(617,.165),(654,.119),(682,.119),(694,.085),(814,.085),(825,.123),(904,.162)]
def pose(f):
 x,y=interp(f,XY);y-=base[1];angle=acos((x*x+y*y-L*L-M*M)/(2*L*M))
 a=atan2(y,x)-atan2(M*sin(angle),L+M*cos(angle))-pi/2
 return a,angle,-a-angle,interp(f,Z)[0],interp(f,G)[0]
for f in sorted(set(range(1,961,3))|{k[0] for k in XY+Z+G}|{960}):
 j1,j2,w,z,g=pose(f)
 for nm,v in [('J1',j1),('J2',j2),('WRIST',w)]:
  bn=arm.pose.bones[nm];bn.rotation_euler.z=v;bn.keyframe_insert(data_path='rotation_euler',index=2,frame=f)
 for nm,v,axis in [('Z',z,2),('FINGER.L',-g,0),('FINGER.R',g,0)]:
  bn=arm.pose.bones[nm];bn.location[axis]=v;bn.keyframe_insert(data_path='location',index=axis,frame=f)
for fc in arm.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
collection('02   /   Cell & indexing conveyor')
box('Studio infinity',(0,0,-.071),(200,200,.10),floor,0)
box('Bed | lower casting',(-.29,0,.022),(2.38,1.275,.086),ink,.039)
box('Bed | brushed reveal',(-.29,0,.069),(2.35,1.24,.014),steel,.006)
box('Bed | ceramic platen',(-.29,0,.085),(2.35,1.24,.022),pearl,.009)
box('Bed | inset',(-.29,.005,.096),(2.272,1.149,.006),mid,.003)
for x in [-1.413,-.87,-.29,.29,.83]:
 for y in [-.593,.593]:bolt((x,y,.097),rad=.008)
for x in [-1.354,-1.025,-.692,-.36,-.028,.304,.636]:
 for y in [.324,.432,.54]:
  if x<-.21 or x>.21:cyl('Grid fixture',(x,y,.0993),.008,.0007,ink,0,seg=16)
for y in [-.49,-.09]:
 box('Rail extrusion',(-.758,y,.153),(1.271,.046,.091),ink,.011)
 box('Rail bright edge',(-.758,y,.199),(1.213,.035,.008),steel,.003)
 for x in [-1.315,-1.055,-.795,-.535,-.275]:bolt((x,y,.204))
for x in [-1.355,-.157]:
 cyl('Belt drum',(x,-.29,.16),.049,.355,slate,.002,rot=(pi/2,0,0))
 for y in [-.52,-.06]:
  cyl('Axle bearing',(x,y,.16),.032,.021,steel,.002,rot=(pi/2,0,0))
  cyl('Encoder hub',(x,y+(-.012 if y<-.3 else .012),.16),.021,.007,ink,.001,rot=(pi/2,0,0))
box('Conveyor | continuous web',(-.756,-.29,.202),(1.225,.349,.016),rubber,.007)
def travel(f):return .46*(ramp(f,89,264)+ramp(f,464,639))
for j in range(17):
 o=box('Belt | recessed cleat',(-1.348+j*.07,-.29,.21004),(.003,.34,.00008),slate,0)
 for f in sorted(set(range(1,961,4))|{89,264,464,639,960}):
  o.location.x=-1.348+((j*.07+travel(f))%1.19);key(o,'location',f)
 for fc in o.animation_data.action.fcurves:
  for a,bb in zip(fc.keyframe_points,fc.keyframe_points[1:]):a.interpolation='CONSTANT' if a.co.y-bb.co.y>.3 else 'LINEAR'
for x in [-1.355,-.157]:
 o=box('Rotor | witness mark',(x,-.536,.16),(.028,.004,.005),orange,.001)
 for f in range(1,961,4):o.rotation_euler.y=travel(f)/.049;key(o,'rotation_euler',f)
for y in [-.487,-.093]:
 box('Optical caliper',(-.555,y,.297),(.062,.048,.19),pearl,.011)
 box('Reader face',(-.555,y,.35),(.064,.05,.044),ink,.005)
 box('Line scanner',(-.555,y,.369),(.065,.052,.004),lit,.001)
 cyl('Mount',(-.555,y,.208),.039,.018,steel,.003)
box('Caliper | bridge',(-.555,-.29,.406),(.064,.45,.037),pearl,.011)
box('Caliper | sensor bar',(-.555,-.29,.386),(.038,.334,.011),ink,.004)
box('Caliper | active field',(-.555,-.29,.38),(.005,.322,.002),lit,.0005)
label('SCAN    /    X',(-.555,-.29,.425),.022,ink,rot=(0,0,pi/2))
for k in range(5):
 box('Status strip',(-1.285+k*.045,-.517,.153),(.034,.005,.009),lit if k<3 else slate,.001)
for k in range(32):
 x=-1.345+k*.026
 box('Index graduation',(x,-.547,.100),(.002,.021 if k%4==0 else .011,.001),white,0)
label('IN     >>>',(-1.163,-.006,.100),.038,white)
label('SORT   /   AX2',(-.742,.403,.100),.094,white)
label('PRECISION     TRANSFER     CELL',(-.75,.31,.100),.027,steel)
for i in range(5):box('Safety stripe',(-1.27+i*.044,.362,.100),(.024,.13,.001),orange,.0003,rot=(0,0,-.3))


collection('03   /   Actuator & gearboxes')
for zn,ra,h,m in [(.112,.185,.026,ink),(.141,.16,.032,steel),(.171,.146,.03,ink),(.347,.128,.326,pearl),(.506,.131,.014,orange),(.532,.135,.036,ink),(.555,.114,.014,steel)]:
 cyl('Pedestal',(0,.28,zn),ra,h,m,min(.006,h*.2),seg=80)
ringbolts(.28,.126,.17,12)
for j in range(27):
 a=j*2*pi/27
 box('Motor | cooling slot',(.128*cos(a),.28+.128*sin(a),.262),(.006,.009,.106),slate,.002,rot=(0,0,a))
label('AX / 2',(0,.1505,.42),.042,ink,rot=(pi/2,0,0))
def link(par,ln,z0,width,h,body,topcol):
 box('Arm | core',(0,ln*.5,z0),(width,ln,h),body,.028,par)
 box('Arm | lid',(0,ln*.5,z0+h/2),(.80*width,ln-.073,.018),topcol,.008,par)
 for q in [-1,1]:
  box('Arm | flank trim',(q*width*.501,ln*.5,z0-.009),(.003,ln-.105,.014),ink,.0014,par)
  box('Arm | flank index',(q*width*.512,ln*.385,z0-.009),(.002,.068,.008),lit,.0008,par)
 for y in [0,ln]:
  cyl('Axis | gearbox',(0,y,z0),width*.60,h+.016,body,.012,par,seg=72)
  cyl('Axis | seal',(0,y,z0+h*.5+.011),width*.48,.014,ink,.003,par)
  cyl('Axis | cover',(0,y,z0+h*.5+.021),width*.414,.014,steel,.003,par)
  cyl('Axis | medallion',(0,y,z0+h*.5+.03),width*.277,.007,mid,.002,par)
  ringbolts(y,z0+h*.5+.0295,width*.35,6,par)
 for q in range(5):box('Heat vent',(0,ln*.48+q*.015,z0+h*.5+.0092),(.071,.006,.0009),ink,.00035,par)
link('J1',L,.621,.182,.115,orange,pearl)
cyl('J2 | slew ring',(0,0,.722),.106,.036,ink,.004,'J2')
cyl('J2 | spacer',(0,0,.741),.088,.023,steel,.004,'J2')
link('J2',M,.801,.144,.096,pearl,slate)
cyl('J2 | brake cap',(0,0,.887),.067,.039,orange,.008,'J2')
cyl('J2 | torque mark',(0,0,.909),.045,.006,ink,.002,'J2')
label('02',(0,0,.913),.036,white,'J2')
for z,rad,h,m in [(.741,.068,.037,ink),(.713,.058,.022,steel),(.696,.054,.015,orange),(.876,.072,.035,orange),(.903,.063,.025,ink),(.918,.047,.008,steel)]:
 cyl('Wrist | spline housing',(0,0,z),rad,h,m,.003,'WRIST')
cyl('Z | spindle',(0,0,.425),.03,.56,steel,.0015,'Z')
cyl('Z | stop',(0,0,.705),.035,.02,ink,.003,'Z')
cyl('Z | tip',(0,0,.717),.026,.004,orange,.001,'Z')
for z,rad,h,m in [(.166,.054,.036,ink),(.184,.047,.012,steel),(.195,.042,.012,lit)]:cyl('Z | tool changer',(0,0,z),rad,h,m,.002,'Z')
box('Grip | slide',(0,0,.118),(.391,.114,.068),pearl,.015,'Z')
box('Grip | rack',(0,0,.087),(.362,.083,.023),ink,.006,'Z')
box('Grip | rubber seal',(0,-.057,.112),(.323,.003,.016),ink,.001,'Z')
box('Grip | status',(0,-.059,.112),(.079,.002,.008),lit,.0006,'Z')
for j in (-1,1):
 par='FINGER.L' if j==-1 else 'FINGER.R'
 box('Grip | carriage',(j*.009,0,.073),(.057,.094,.022),steel,.004,par)
 box('Grip | finger',(j*.017,0,.018),(.022,.096,.105),orange,.006,par)
 box('Grip | contact pad',(j*.003,0,.002),(.006,.087,.066),pad,.001,par)
 for z in [.005,.045]:cyl('Grip | pin',(j*.017,-.049,z),.006,.004,ink,.001,par,rot=(pi/2,0,0),seg=16)
 for y in [-.027,.027]:bolt((j*.156,y,.153),'Z')
socket=empty('TCP | load centre',(0,0,0),'Z')
collection('04   /   Output docks & payloads')
def rigid(o,mode):
 b.context.view_layer.objects.active=o;o.select_set(True);b.ops.rigidbody.object_add(type=mode);o.select_set(False)
 rb=o.rigid_body;rb.collision_shape='BOX';rb.use_margin=True;rb.collision_margin=.0005;rb.friction=.73;rb.restitution=.12;rb.linear_damping=.12;rb.angular_damping=.42
 return rb
for dest,wid,dpt,accent,code in [(big,.416,.34,orange,'L'),(small,.322,.297,teal,'S')]:
 x,y=dest
 box('Dock | foundation',(x,y,.113),(wid+.033,dpt+.033,.028),ink,.012)
 box('Dock | colour trim',(x,y,.127),(wid+.022,dpt+.022,.012),accent,.005)
 o=box('ANVIL | '+code,(x,y,.142),(wid,dpt,.018),slate,.008)
 rigid(o,'PASSIVE')
 for sign in [-1,1]:
  box('Dock | guide',(x,y+sign*(dpt*.5-.009),.166),(wid,.018,.036),pearl,.006)
  box('Dock | lug',(x+sign*(wid*.5-.01),y,.163),(.02,dpt-.042,.025),ink,.004)
  for side in [-1,1]:bolt((x+sign*(wid/2-.01),y+side*(dpt/2-.05),.176))
 for q in range(4):
  box('Dock | register',(x-.066+q*.044,y-.5*dpt+.009,.1842),(.033,.01,.001),accent,.00035)
 label('OUT   /   '+code,(x,y-dpt/2-.043,.100),.036,white)
loads=[]
for idx,(dest,half,depth,accent,code,grip,release,mass) in enumerate([(big,.135,.184,orange,'L',370,553,.74),(small,.085,.152,teal,'S',694,815,.39)]):
 p0=(-.78-.46*idx,-.29,.26)
 o=box('LOAD | '+code,p0,(2*half,depth,.100),accent,.012);loads.append(o)
 rb=rigid(o,'ACTIVE');rb.mass=mass
 rb.kinematic=True;key(rb,'kinematic',1);key(rb,'kinematic',release-1);rb.kinematic=False;key(rb,'kinematic',release)
 for f in sorted(set(range(1,grip,4))|{89,264,grip,grip+1,release-1,release}):
  if f<grip:o.location=(p0[0]+travel(f),-.29,.26)
  elif f==grip:o.location=(*pick,.26)
  else:o.location=(*dest,.231)
  key(o,'location',f)
 c=o.constraints.new('COPY_LOCATION');c.name='Pickup | TCP latch';c.target=socket
 for f,v in [(1,0),(grip-1,0),(grip,1),(release-1,1),(release,0)]:
  c.influence=v;key(c,'influence',f)
 box('Load | faceplate',(0,0,.0502),(2*half-.031,depth-.036,.002),ink,.00085,o)
 label(code,(0,.007,.0515),.076,white,o)
 label('270' if code=='L' else '170',(0,-.039,.0515),.018,accent,o)
 for j in [-1,1]:
  box('Load | fiducial',(j*(half-.029),0,.0515),(.005,depth-.058,.0008),accent,.0002,o)
  for z in [-.014,.002,.018]:
   box('Load | barcode',(j*(half-(.039 if code=='L' else .022)),-depth/2-.0003,z),(.042 if code=='L' else .016,.001,.005),ink,.0003,o)
 label('L  /  270' if code=='L' else 'S  /  170',(0,-depth/2-.0008,.002),.024 if code=='L' else .02,ink,o,(pi/2,0,0))
world=s.rigidbody_world;world.substeps_per_frame=32;world.solver_iterations=25;pc=world.point_cache;pc.frame_start=1;pc.frame_end=960
s.gravity=(0,0,-9.81)
collection('05   /   Softboxes & camera')
def lamp(name,loc,watts,color,size,sy,aim):
 d=b.data.lights.new(name,'AREA');d.shape='RECTANGLE';d.size=size;d.size_y=sy;d.energy=watts;d.color=color;o=obj(name,d);o.location=loc;target(o,aim);return o
lamp('Key | silk',(-1.25,-1.6,2.85),180,(1,.89,.76),2.4,1.52,(-.26,0,.29))
lamp('Edge | ice',(1.7,.95,1.9),210,(.64,.83,1),1.8,.37,(0,0,.48))
lamp('Top | ribbon',(-1.1,1.53,2.0),175,(.78,.87,1),1.91,.47,(-.5,.1,.28))
lamp('Fill | portrait',(1.2,-2,.91),58,(.91,.95,1),.56,1.4,(.12,-.1,.43))
cam=obj('Camera | tracking',b.data.cameras.new('AX2 | gate 36'));cam.data.lens=54;cam.data.clip_start=.01;cam.data.clip_end=200;s.camera=cam
focus=empty('Focus | optical axis',(0,0,.4))
ct=cam.constraints.new('TRACK_TO');ct.target=focus;ct.track_axis='TRACK_NEGATIVE_Z';ct.up_axis='UP_Y'
cam.data.dof.use_dof=True;cam.data.dof.focus_object=focus;cam.data.dof.aperture_fstop=6.3
shots=[
(1,120,'Station',[(1,(2.69,-4.15,2.61),(-.27,-.005,.348)),(120,(1.35,-4.33,2.35),(-.28,-.02,.35))]),
(121,240,'Index',[(121,(-1.58,-1.37,.81),(-.76,-.29,.266)),(184,(-1.12,-1.34,.719),(-.565,-.29,.298)),(240,(-.785,-1.35,.65),(-.39,-.29,.277))]),
(241,336,'Slew',[(241,(-1.33,-1.05,1.50),(-.215,.042,.703)),(287,(-.916,-1.30,1.46),(-.29,.019,.684)),(336,(-.65,-1.58,1.18),(-.308,-.121,.603))]),
(337,456,'Grip',[(337,(.202,-1.32,.575),(-.317,-.286,.341)),(380,(.089,-1.30,.531),(-.322,-.289,.318)),(420,(-.126,-1.32,.686),(-.317,-.29,.49)),(456,(-.161,-1.46,.802),(-.181,-.3,.519))]),
(457,600,'Deliver L',[(457,(.928,-1.725,1.328),(-.161,-.26,.399)),(509,(1.262,-1.335,1.018),(.22,-.316,.425)),(548,(1.09,-1.19,.791),(.263,-.313,.257)),(600,(.682,-1.52,.692),(.227,-.312,.252))]),
(601,840,'Sort S',[(601,(-.53,-1.70,2.294),(-.13,-.12,.37)),(684,(-.846,-1.63,1.481),(-.272,-.24,.368)),(728,(-.427,-1.83,1.6),(-.23,-.21,.413)),(779,(1.003,-1.84,1.57),(.392,-.02,.367)),(816,(1.392,-1.396,1.161),(.521,-.062,.249)),(840,(1.502,-1.461,1.23),(.491,-.113,.298))]),
(841,960,'Home',[(841,(1.778,-1.681,1.63),(.329,-.08,.34)),(904,(2.215,-2.86,2.31),(-.105,-.053,.401)),(960,(2.63,-4.11,2.49),(-.275,-.009,.35))])]
for i,(a,z,title,keys) in enumerate(shots):
 for f,lp,fp in keys:
  cam.location=lp;focus.location=fp;key(cam,'location',f);key(focus,'location',f)
 s.timeline_markers.new('S%02d  |  %s'%(i+1,title),frame=a)
for f,n in [(370,'Latch L'),(553,'Release L'),(694,'Latch S'),(815,'Release S')]:s.timeline_markers.new(n,frame=f)
for ob in (cam,focus):
 for fc in ob.animation_data.action.fcurves:
  pp=fc.keyframe_points
  for k in pp:k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
  for p1,p2 in zip(pp,pp[1:]):
   if p2.co.x-p1.co.x==1:p1.interpolation='CONSTANT'
print('BAKING',len(s.objects),flush=True)
s.frame_set(1)
with b.context.temp_override(point_cache=pc):
 print('BAKE_RES',b.ops.ptcache.bake(bake=True),pc.is_baked,flush=True)
assert pc.is_baked
def xyz(o):return tuple(round(v,6) for v in o.matrix_world.translation)
for f in (1,264,370,385,420,499,552,553,554,555,556,590,680,694,731,785,814,815,816,817,818,840,960):
 s.frame_set(f);print('POSE',f,xyz(socket),*[xyz(o) for o in loads],flush=True)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False
for i,(a,z,title,keys) in enumerate(shots):
 name='S%02d'%(i+1);s.name='AX2   /   '+name+'   /   '+title
 s.frame_start=a;s.frame_end=z;r.filepath='//../04_render/'+name+'/'+name+'_';s.frame_set(a)
 print('SAVE',name,pc.is_baked,flush=True)
 b.ops.wm.save_as_mainfile(filepath=str(R/'01_project'/(name+'.blend')),compress=True,relative_remap=False)
