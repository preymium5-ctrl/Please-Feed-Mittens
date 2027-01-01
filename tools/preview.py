"""blender -b --factory-startup -P tools/preview.py -- body side face34   (monster previews, one process per shot is fine)"""
import bpy, sys, os
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'art/monster.blend'))
sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'; sc.render.resolution_x=560; sc.render.resolution_y=640
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; next(n for n in w.node_tree.nodes if n.type=='BACKGROUND').inputs[0].default_value=(.35,.38,.42,1)
sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=1.0
l=bpy.data.lights.new('k','SUN'); l.energy=5; lo=bpy.data.objects.new('k',l); lo.rotation_euler=(.7,.3,-.5); sc.collection.objects.link(lo)
cam=bpy.data.cameras.new('c'); cam.lens=50; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
J={'body':((0,.05,1.05),(-.75,-1,.05),3.6),'side':((0,.05,1.05),(1,0,0),3.6),'face':((0,-.55,1.80),(.12,-1,0),1.0),'face34':((0,-.52,1.80),(.8,-1,.05),1.0)}
for k in sys.argv[sys.argv.index('--')+1:]:
    t,d,dist=J[k]; t=Vector(t); co.location=t+Vector(d).normalized()*dist; co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler()
    for o in bpy.data.objects:
        if o.name=='Fingers': o.hide_render=True
    sc.render.filepath=os.path.join(ROOT,'art/previews',f'm_{k}.png'); bpy.ops.render.render(write_still=True)
