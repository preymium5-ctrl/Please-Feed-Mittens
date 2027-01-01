"""Bakes the light of every lamp in the house, in Blender:
  blender -b --factory-startup -P tools/bake_house.py -- <floor 0|1> <sheet 0|1|2> [samples]
Each sheet holds three lamps in red, green and blue, so the game can switch every lamp on its own. The last channel is moonlight."""
import bpy, json, sys, time, numpy as np
from pathlib import Path
ROOT = Path(__file__).parent.parent; a = sys.argv[sys.argv.index('--')+1:]; floor, sheet = int(a[0]), int(a[1]); spp = int(a[2]) if len(a) > 2 else 128
H = json.loads((ROOT/'art/house/out/house.json').read_text()); Z = np.load(ROOT/'art/house/bake.npz'); lumT = json.loads((ROOT/'art/house/out/tex/light.json').read_text()); LM = H['lm']; mats = list(Z['mats'])
alb = {m: lumT.get(m, dict(ceramic=.75, steel=.55, brass=.45, plastic=.7, paper=.8, mirror=.5, glass2=.4).get(m, .6)) for m in mats}
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 6; sc.cycles.sample_clamp_indirect = 3.; sc.cycles.use_light_tree = True
def B(p): p = np.asarray(p, float); return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)
img = bpy.data.images.new('lm', LM, LM, alpha=False, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; NG = 14; M = []
for i in range(NG):
    m = bpy.data.materials.new(f'g{i}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfDiffuse'); v = (i+.5)/NG*.85; b.inputs['Color'].default_value = (v, v, v, 1); nt.links.new(b.outputs[0], o.inputs['Surface']); t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; nt.nodes.active = t; M.append(m)
m = bpy.data.materials.new('shell'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .62; b = nt.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs['Color'].default_value = (.5, .5, .5, 1); tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs['Color'].default_value = (.9, .9, .9, 1); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs['Surface']); t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; nt.nodes.active = t; M.append(m)      # window-pane shell lets light through
F, mt, lum, fl = Z['F'], Z['mat'], Z['lum'], Z['floor']; skip = np.isin(mt, [mats.index(m) for m in ('shade', 'bulb', 'glass') if m in mats]); level = np.clip(np.array([alb[m] for m in mats])[mt]*lum/.85*NG, 0, NG-1).astype(int); level[mt == (mats.index('capiz') if 'capiz' in mats else -1)] = NG; P = B(Z['P']); N = B(Z['N']); L = Z['lm'].copy(); L[:, 1] = 1-L[:, 1]; objs = []
for f in (0, 1):
    q = np.where((fl == f) & ~skip)[0]; use, inv = np.unique(F[q].ravel(), return_inverse=True); me = bpy.data.meshes.new(f'f{f}'); me.from_pydata(P[use].tolist(), [], inv.reshape(-1, 3).tolist()); uv = me.uv_layers.new(name='lm'); uv.data.foreach_set('uv', L[use][inv].ravel().astype('f4')); [me.materials.append(m) for m in M]; me.polygons.foreach_set('material_index', level[q].astype('i4')); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool)); me.normals_split_custom_set_from_vertices(N[use].tolist()); ob = bpy.data.objects.new(f'f{f}', me); sc.collection.objects.link(ob); objs.append(ob)
for d in H['doors']:                                                       # doors that stay shut keep the light in
    if d['kind'] in ('locked', 'front', 'backdoor'):
        y = d['floor']*3.; h = d['w']/2+.01; c = [(-h, y), (h, y), (h, y+2.07), (-h, y+2.07)]; pts = [(d['c']+u, v, d['line']) if d['axis'] == 'x' else (d['line'], v, d['c']+u) for u, v in c]; me = bpy.data.meshes.new('door'); me.from_pydata(B(np.array(pts)).tolist(), [], [(0, 1, 2, 3)]); me.materials.append(M[4]); sc.collection.objects.link(bpy.data.objects.new('door', me))
rgb = [(1,0,0), (0,1,0), (0,0,1)]; n = 0
for k in range(3):
    ch = sheet*3+k
    if ch == 8:                                                            # moon through the windows, plus the sky's own glow
        s = bpy.data.lights.new('moon', 'SUN'); s.energy = 2.2; s.angle = .012; s.color = rgb[k]; o = bpy.data.objects.new('moon', s); from mathutils import Vector; o.rotation_euler = Vector(B(np.array([-.52, -.62, -.80]))).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
        for room, side, c, w, y0, y1 in H['wins']:
            r = next(q for q in H['rooms'] if q['id'] == room); x0, z0, x1, z1 = r['box']; pos, out = {'N': ((c, 0, z0-.12), (0,0,1)), 'S': ((c, 0, z1+.12), (0,0,-1)), 'W': ((x0-.12, 0, c), (1,0,0)), 'E': ((x1+.12, 0, c), (-1,0,0))}[side]; l = bpy.data.lights.new('sky', 'AREA'); l.shape = 'RECTANGLE'; l.size = w; l.size_y = y1-y0; l.energy = 1.5*w*(y1-y0); l.color = rgb[k]; o = bpy.data.objects.new('sky', l); o.location = Vector(B(np.array([pos[0], r['floor']*3+(y0+y1)/2, pos[2]]))); o.rotation_euler = Vector(B(np.array(out, float))).to_track_quat('-Z', 'Y' if side in 'NS' else 'Y').to_euler(); o.visible_camera = False; sc.collection.objects.link(o)
        continue
    for room in H['channels'][floor][ch]:
        for x, y, z, p in H['lamps'][room]: l = bpy.data.lights.new(room, 'POINT'); l.energy = p; l.color = rgb[k]; l.shadow_soft_size = .07; o = bpy.data.objects.new(room, l); o.location = B(np.array([x, y, z])); sc.collection.objects.link(o); n += 1
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(q for q in w.node_tree.nodes if q.type == 'BACKGROUND'); bg.inputs[0].default_value = (0, 0, 0, 1)
ob = objs[floor]; bpy.context.view_layer.objects.active = ob; ob.select_set(True); t = time.time(); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=4, margin_type='EXTEND', use_clear=True)
px = np.empty(LM*LM*4, 'f4'); img.pixels.foreach_get(px); px = px.reshape(LM, LM, 4)[::-1, :, :3]; np.save(ROOT/f'art/house/lm{floor}{sheet}.npy', px.astype('f2')); print(f'BAKED floor {floor} sheet {sheet}: {n} lamps, {time.time()-t:.0f}s, mean', px.mean((0, 1)).round(3), 'p99.9', np.percentile(px[::7, ::7], 99.9, axis=(0, 1)).round(2))
