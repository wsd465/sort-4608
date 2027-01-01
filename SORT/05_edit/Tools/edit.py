"""Run from the project root, inside Blender 4.5.3 LTS."""
import bpy as b, json, sys, os
from pathlib import Path
root=Path.cwd()
name,layout,mode=sys.argv[sys.argv.index('--')+1:]
layout=json.loads(layout)
n=layout[-1][1]
edit=Path('05_edit',name+'_Edit.blend')
foley=Path('06_audio',name+'_Foley.wav')
def report(*fields): print('VSE',*fields,flush=True)
assert b.app.version[:3]==(4,5,3)
report('Blender',b.app.version_string,'mode',mode)
if mode=='write':
    b.ops.wm.read_factory_settings(use_empty=True)
    b.context.preferences.filepaths.save_version=0
    scene=b.context.scene
    scene.name=name+'   /   Picture + Foley'
    scene.frame_start=1;scene.frame_end=n
    r=scene.render
    r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100
    r.fps=24;r.fps_base=1.0;r.use_sequencer=True
    r.image_settings.file_format='FFMPEG'
    r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.constant_rate_factor='HIGH'
    r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.audio_codec='AAC';r.ffmpeg.audio_mixrate=48000
    r.ffmpeg.audio_bitrate=192;r.ffmpeg.gopsize=24
    r.filepath='//../07_output/'+name+'_Master.mp4'
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
    scene.sequencer_colorspace_settings.name='sRGB'
    scene.sequence_editor_create()
    ed=scene.sequence_editor
    ed.channels[1].name='Picture / 16-bit RGB'
    ed.channels[3].name='Foley / 48 kHz'
    for i,(first,last,title) in enumerate(layout,1):
        shot=f'S{i:02d}'
        directory=Path('04_render',shot)
        strip=ed.strips.new_image(shot+'   /   '+title,str(root/directory/f'{shot}_{first:04d}.png'),1,first)
        for f in range(first+1,last+1):
            strip.elements.append(f'{shot}_{f:04d}.png')
        strip.frame_final_duration=last-first+1
        strip.directory='//../04_render/'+shot+'/'
        strip.color_tag=['COLOR_05','COLOR_06'][i%2] if name=='SORT' else ['COLOR_02','COLOR_03'][i%2]
        scene.timeline_markers.new(shot+'  '+title,frame=first)
    snd=ed.strips.new_sound('Original Foley   /   Stereo',str(root/foley),3,1)
    snd.sound.filepath='//../'+foley.as_posix()
    snd.color_tag='COLOR_04'
    snd.show_waveform=True
    scene.frame_set(1)
    if b.context.window and b.data.workspaces.get('Video Editing'):
        b.context.window.workspace=b.data.workspaces['Video Editing']
    b.ops.wm.save_as_mainfile(filepath=str(root/edit),compress=True,relative_remap=False)
    report('saved',edit.as_posix())
elif mode=='check':
    b.ops.wm.open_mainfile(filepath=str(root/edit),use_scripts=False)
    scene=b.context.scene
    r=scene.render;ed=scene.sequence_editor
    assert r.filepath.replace('\\','/')=='//../07_output/'+name+'_Master.mp4'
    assert (scene.frame_start,scene.frame_end,r.fps,r.fps_base)==(1,n,24,1.0)
    assert (r.resolution_x,r.resolution_y,r.resolution_percentage)==(1920,1080,100)
    assert len(ed.strips)==len(layout)+1
    assert not b.data.libraries
    pictures=sorted((s for s in ed.strips if s.type=='IMAGE'),key=lambda s:s.frame_final_start)
    for i,(strip,(first,last,title)) in enumerate(zip(pictures,layout,strict=True),1):
        shot=f'S{i:02d}'
        assert strip.directory.replace('\\','/')=='//../04_render/'+shot+'/'
        assert (strip.frame_final_start,strip.frame_final_end)==(first,last+1)
        assert len(strip.elements)==last-first+1
        for f,el in enumerate(strip.elements,first):
            assert el.filename==f'{shot}_{f:04d}.png'
            assert (Path(b.path.abspath(strip.directory))/el.filename).is_file()
        for f in (first,(first+last)//2,last):
            scene.frame_set(f)
            assert strip.strip_elem_from_frame(f).filename==f'{shot}_{f:04d}.png'
        report(shot,first,last,len(strip.elements),'frames',strip.directory.replace('\\','/'))
    snd=next(s for s in ed.strips if s.type=='SOUND')
    assert (snd.frame_final_start,snd.frame_final_end)==(1,n+1)
    assert snd.sound.filepath.replace('\\','/')=='//../'+foley.as_posix()
    assert Path(b.path.abspath(snd.sound.filepath)).is_file()
    report('sound',snd.frame_final_start,snd.frame_final_end-1,snd.sound.filepath.replace('\\','/'))
    report('missing external files',0,'timeline',n,'frames at',r.fps,'fps',scene.view_settings.view_transform)
else: raise ValueError(mode)

