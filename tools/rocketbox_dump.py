"""Reads one Rocketbox avatar (art/rocketbox/<model>/<model>_facial.fbx) into art/rocketbox/_raw/<model>.npz, y up, facing +z, in metres.
Run: blender -b --factory-startup -P tools/rocketbox_dump.py -- <model>"""
import bpy, sys, os, numpy as np
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'art', 'rocketbox'); N = sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(R, N, N+'_facial.fbx'))
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); ob = next(o for o in bpy.data.objects if o.type == 'MESH'); me = ob.data
T = lambda a: np.stack([a[:,0], a[:,2], -a[:,1]], 1)
M = np.array(ob.matrix_world); nv = len(me.vertices)
def co(kb): a = np.empty(nv*3); kb.data.foreach_get('co', a); a = a.reshape(-1,3); return T(a@M[:3,:3].T+M[:3,3])
K = me.shape_keys.key_blocks; base = co(K[0]); keys = [k.name for k in K][1:]; morph = np.stack([(co(K[k])-base).astype(np.float32) for k in keys])
me.calc_loop_triangles(); tri = np.array([t.vertices for t in me.loop_triangles]); tl = np.array([t.loops for t in me.loop_triangles]); mi = np.array([t.material_index for t in me.loop_triangles])
nl = len(me.loops); uv = np.empty(nl*2); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1,2); no = np.array([c.vector for c in me.corner_normals]); no = T(no@np.linalg.inv(M[:3,:3])); no /= np.linalg.norm(no,axis=1)[:,None]+1e-12
names = [g.name for g in ob.vertex_groups]; W = np.zeros((nv,len(names)), np.float32)
for v in me.vertices:
    for g in v.groups: W[v.index,g.group] = g.weight
A = np.array(arm.matrix_world); bn = [b.name for b in arm.data.bones]; bh = T(np.array([list(b.head_local) for b in arm.data.bones])@A[:3,:3].T+A[:3,3]); par = [b.parent.name if b.parent else '' for b in arm.data.bones]
os.makedirs(R+'/_raw', exist_ok=True); np.savez_compressed(R+f'/_raw/{N}.npz', v=base, tri=tri, tl=tl, mi=mi, uv=uv, no=no, W=W, groups=names, mats=[m.name for m in me.materials], keys=keys, morph=morph, bones=bn, heads=bh, parents=par)
print('DUMP', N, nv, len(tri), [m.name for m in me.materials], base.min(0).round(3), base.max(0).round(3), 'maxinfl', int((W>0).sum(1).max()))
