import bpy, sys, os
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'art/'+sys.argv[sys.argv.index('--')+1]+'.blend'))
sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'; sc.render.resolution_x=520; sc.render.resolution_y=640
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; next(n for n in w.node_tree.nodes if n.type=='BACKGROUND').inputs[0].default_value=(.35,.38,.42,1); sc.view_settings.view_transform='Standard'
l=bpy.data.lights.new('k','SUN'); l.energy=3; lo=bpy.data.objects.new('k',l); lo.rotation_euler=(.8,.3,-.5); sc.collection.objects.link(lo)
cam=bpy.data.cameras.new('c'); cam.lens=50; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
J={'full':((0,0,.88),(-.45,-1,.05),2.9),'hand':((.335,-.03,.82),(-1,-.35,.0),.42),'face':((0,0,1.60),(.35,-1,0),.62)}
for k in sys.argv[sys.argv.index('--')+2:]:
    t,d,dist=J[k]; t=Vector(t); co.location=t+Vector(d).normalized()*dist; co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=os.path.join(ROOT,'art/previews',sys.argv[sys.argv.index('--')+1]+f'_{k}.png'); bpy.ops.render.render(write_still=True)
