"""Shared sculpting tools: signed distance shapes, meshing, painting, skinning and export."""
import bpy, json, os, sys, math
import numpy as np
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = lambda *a: np.array(a, dtype=np.float64)

# ---------------------------------------------------------------- SDF helpers
def smin(a, b, k):
    h = np.clip(k - np.abs(a - b), 0, None) / k
    return np.minimum(a, b) - h * h * k * 0.25
def smax(a, b, k): return -smin(-a, -b, k)
def sub(a, b, k=0.002): return smax(a, -b, k)
def cone(p, a, b, ra, rb):
    ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1) - (ra + (rb - ra) * t)
def ell(p, c, r):
    q = p - c; r = np.asarray(r, float)
    k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / (r * r), axis=1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)
def sph(p, c, r): return np.linalg.norm(p - c, axis=1) - r
def rot(ax, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return {'x': np.array([[1,0,0],[0,c,-s],[0,s,c]]), 'y': np.array([[c,0,s],[0,1,0],[-s,0,c]]),
            'z': np.array([[c,-s,0],[s,c,0],[0,0,1]])}[ax]
def local(p, c, R): return (p - c) @ R          # world -> local for rotation matrix R
def mir(p): return np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])
def seg_dist(p, a, b):
    ab = b - a; t = np.clip(((p - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)
def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

def surface_nets(f, lo, hi, h):
    n = np.ceil((hi - lo) / h).astype(int) + 1
    ax = [lo[i] + np.arange(n[i]) * h for i in range(3)]
    D = np.empty(n, dtype=np.float32)
    Y, Z = np.meshgrid(ax[1], ax[2], indexing='ij')
    def slab(i):                                  # slice by slice keeps memory small; numpy releases the GIL
        P = np.column_stack([np.full(Y.size, ax[0][i]), Y.ravel(), Z.ravel()])
        D[i] = f(P).reshape(n[1], n[2])
    with ThreadPoolExecutor(max(1, min(6, (os.cpu_count() or 2) - 2))) as ex: list(ex.map(slab, range(n[0])))
    S = D < 0
    cs = np.zeros(n - 1, np.int8)
    corners = [(a, b, c) for a in (0,1) for b in (0,1) for c in (0,1)]
    sl = lambda c: tuple(slice(c[i], n[i] - 1 + c[i]) for i in range(3))
    for c in corners: cs += S[sl(c)]
    act = (cs > 0) & (cs < 8); idx = np.argwhere(act)
    vid = np.full(n - 1, -1, np.int64); vid[act] = np.arange(len(idx))
    acc = np.zeros((len(idx), 3)); cnt = np.zeros(len(idx))
    for c in corners:
        for a in range(3):
            if c[a]: continue
            e = list(c); e[a] = 1
            d0 = D[tuple((idx + c).T)]; d1 = D[tuple((idx + e).T)]
            m = (d0 < 0) != (d1 < 0)
            t = d0[m] / (d0[m] - d1[m]); pt = np.tile(np.array(c, float), (m.sum(), 1)); pt[:, a] += t
            acc[m] += pt; cnt[m] += 1
    verts = lo + (idx + acc / cnt[:, None]) * h
    faces = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        s0 = [slice(None)] * 3; s1 = [slice(None)] * 3; s0[a] = slice(0, -1); s1[a] = slice(1, None)
        A, B = S[tuple(s0)], S[tuple(s1)]
        E = np.argwhere(A != B); E = E[(E[:, b] > 0) & (E[:, c] > 0) & (E[:, b] < n[b]-1) & (E[:, c] < n[c]-1)]
        inside = A[tuple(E.T)]
        q = []
        for db, dc in ((1,1),(0,1),(0,0),(1,0)):
            o = E.copy(); o[:, b] -= db; o[:, c] -= dc; q.append(vid[tuple(o.T)])
        q = np.stack(q, 1); q[~inside] = q[~inside][:, ::-1]; faces.append(q)
    return verts, np.concatenate(faces)


def hollow(f, p, n, es=(.008,.022,.055)):          # how deep in a crease each point sits: 1 out in the open, 0 buried. n: outward normals
    return np.mean([np.clip(f(p+n*e)/e, 0, 1) for e in es], 0)

mix = lambda a, b, t: a*(1-t)[:,None] + b*t[:,None]
wob = lambda p, s: np.sin(p[:,0]*s+1.3)*np.sin(p[:,1]*s*1.2+.4)*np.sin(p[:,2]*s*.9+2.)
# ---------------------------------------------------------------- blender mesh plumbing
bpy.ops.wm.read_factory_settings(use_empty=True)
B2 = lambda v: np.column_stack([v[:,0], -v[:,2], v[:,1]])
G2 = lambda v: np.column_stack([v[:,0], v[:,2], -v[:,1]])
def decimated(name, verts, faces, tris):
    me = bpy.data.meshes.new(name); me.from_pydata(B2(verts).tolist(), [], faces.tolist()); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    s = ob.modifiers.new('s','SMOOTH'); s.factor = .5; s.iterations = 2
    m = ob.modifiers.new('d','DECIMATE'); m.ratio = min(1, tris / (len(faces)*2)); m.use_symmetry = False
    dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    me2.name = name; ob.modifiers.clear(); ob.data = me2
    co = np.empty(len(me2.vertices)*3); me2.vertices.foreach_get('co', co)
    print(name, 'verts', len(me2.vertices), 'faces', len(me2.polygons)); return ob, G2(co.reshape(-1,3))
mat = bpy.data.materials.new('Mittens'); mat.use_nodes = True
vc = mat.node_tree.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Color'
bs = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
mat.node_tree.links.new(vc.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .75
arm_ob = None
def vnormals(ob):
    n = np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('normal', n); return G2(n.reshape(-1,3))
def finish(ob, col, fur, W, blood=None, kind=None):
    """col Nx3 linear, fur N (0..1), W dict bone -> weights, kind N: 1 skin, .5 cloth (kept in the alpha of the colour)"""
    me = ob.data; n = len(me.vertices)
    a = me.color_attributes.new('Color','FLOAT_COLOR','POINT'); a.data.foreach_set('color', np.column_stack([np.clip(col,0,1), np.ones(n) if kind is None else kind]).astype(np.float32).ravel())
    me.color_attributes.active_color = a
    f = me.attributes.new('_FUR','FLOAT','POINT'); f.data.foreach_set('value', np.asarray(fur, np.float32))
    if blood is not None:
        g = me.attributes.new('_BLOOD','FLOAT','POINT'); g.data.foreach_set('value', np.asarray(blood, np.float32))
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.materials.clear(); me.materials.append(mat)
    names = list(W); M = np.stack([W[k] for k in names], 1)
    order = np.argsort(-M, 1)[:, :4]; keep = np.zeros_like(M); r = np.arange(n)[:, None]; keep[r, order] = M[r, order]
    keep[keep < .004] = 0; keep /= keep.sum(1, keepdims=True)
    for i, k in enumerate(names):
        g = ob.vertex_groups.new(name=k)
        for v in np.nonzero(keep[:, i])[0]: g.add([int(v)], float(keep[v, i]), 'REPLACE')
    ob.parent = arm_ob; m = ob.modifiers.new('Armature','ARMATURE'); m.object = arm_ob
    return names, keep

def make_rig(SEG):
    global arm_ob
    ad = bpy.data.armatures.new('Rig'); arm_ob = bpy.data.objects.new('Mittens', ad); bpy.context.collection.objects.link(arm_ob)
    bpy.context.view_layer.objects.active = arm_ob; bpy.ops.object.mode_set(mode='EDIT')
    for n,(a,b) in SEG.items():
        e = ad.edit_bones.new(n); e.head = B2(a[None])[0]; e.tail = B2(b[None])[0]
    bpy.ops.object.mode_set(mode='OBJECT')

def export(name, info):
    json.dump(info, open(os.path.join(ROOT,f'public/models/{name}_rig.json'),'w'), indent=1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,f'art/{name}.blend'))
    bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT,f'public/models/{name}.glb'), export_format='GLB', export_attributes=True, export_vertex_color='ACTIVE', export_animations=False, export_materials='EXPORT', export_skins=True)
    print('DONE', name)
