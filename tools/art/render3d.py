"""Blender (bpy/Cycles): recebe vértices já posados e devolve passes por pixel, sem suavização, em alta resolução."""
import os, tempfile, numpy as np, bpy, OpenEXR
from tipos import rig
Q = int(os.environ.get('QUADRO', 96)); ESC = 6            # lado do quadro em pixels de arte; amostras por pixel de arte
VQ = Q * 256 / 96              # lado do mesmo quadro na escala em que as poses e passadas foram escritas
MUNDO = 2 * Q / VQ        # um pixel de arte cobre 2 unidades do mundo (ART_SCALE do cenário)
ANC = (0.5, 0.69)          # pés dentro do quadro
class Camera:
    """pitch: altura da câmera; escala: px por unidade, num quadro de lado VQ; alto: estica a vertical (o corpo achata menos, o chão não muda).
    k: quanto uma distância vertical na tela cresce no chão 3D. SE/NE são corrigidos por k para casar com a diagonal do movimento."""
    def __init__(s, pitch, escala, alto):
        s.pitch, s.escala, s.alto = pitch, escala, alto; r = np.radians(pitch); s.seno, s.cosseno = np.sin(r), np.cos(r); s.k = 1 / s.seno; d = np.degrees(np.arctan2(1, s.k))
        s.giro = {'S': 0.0, 'SE': d, 'E': 90.0, 'NE': 180 - d, 'N': 180.0}; s.vis = np.array([0, -s.cosseno, s.seno])
CAMERAS = {'goblin': Camera(45.0, .83, 1.10), 'heroi': Camera(40.0, .80, 1.02), 'bicho': Camera(42.0, .80, 1.04), 'cavaleiro': Camera(40.0, 1.18, 1.02), 'morvana': Camera(40.0, 1.18, 1.02)}
def camera(id): return CAMERAS.get(id) or CAMERAS[rig(id)]
SOL = np.array([-.52, -.42, .74]); SOL /= np.linalg.norm(SOL)

class Cena:
    def __init__(s, cam, threads=1, esc=ESC):
        s.cm = cm = cam
        s.esc = esc; bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = s.sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles
        c.device = 'CPU'; c.samples = 1; c.use_denoising = False; c.use_adaptive_sampling = False; c.max_bounces = 0
        c.pixel_filter_type = 'BOX'; c.filter_width = .01; c.use_light_tree = False
        sc.render.threads_mode = 'FIXED'; sc.render.threads = threads; sc.render.use_persistent_data = False
        sc.render.resolution_x = sc.render.resolution_y = Q * esc; sc.render.film_transparent = True; sc.render.resolution_percentage = 100
        sc.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'
        sc.render.image_settings.color_depth = '32'; sc.render.image_settings.exr_codec = 'NONE'
        vl = s.vl = bpy.context.view_layer; vl.use_pass_normal = True; vl.use_pass_z = True
        for n in ('cor', 'dados', 'verso'):
            a = vl.aovs.add(); a.name = n; a.type = 'COLOR'
        p = np.radians(cm.pitch)
        ca = bpy.data.cameras.new('cam'); ca.type = 'ORTHO'; ca.ortho_scale = VQ / cm.escala; ca.clip_end = 2000
        co = bpy.data.objects.new('cam', ca); sc.collection.objects.link(co); sc.camera = co
        co.rotation_euler = (np.pi / 2 - p, 0, 0)
        s.fr = np.array([0, np.cos(p), -np.sin(p)]); s.up = np.array([0, np.sin(p), np.cos(p)])
        co.location = -s.fr * 600 + s.up * ((ANC[1] - .5) * VQ / cm.escala)
        sol = bpy.data.lights.new('sol', 'SUN'); sol.angle = 0; sol.energy = np.pi
        so = bpy.data.objects.new('sol', sol); sc.collection.objects.link(so)
        import mathutils; so.rotation_euler = mathutils.Vector(SOL).to_track_quat('Z', 'Y').to_euler()
        m = s.mat = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial'); df = nt.nodes.new('ShaderNodeBsdfDiffuse'); df.inputs['Color'].default_value = (1, 1, 1, 1)
        nt.links.new(df.outputs[0], out.inputs[0])
        for n in ('cor', 'dados'):
            at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = n; ao = nt.nodes.new('ShaderNodeOutputAOV'); ao.aov_name = n
            nt.links.new(at.outputs['Color'], ao.inputs['Color'])
        ge = nt.nodes.new('ShaderNodeNewGeometry'); ao = nt.nodes.new('ShaderNodeOutputAOV'); ao.aov_name = 'verso'; nt.links.new(ge.outputs['Backfacing'], ao.inputs['Color'])
        s.obs = {}; s.tmp = tempfile.mktemp(suffix='.exr', dir='/dev/shm')

    def malha(s, nome, V, T, cor, dados):
        me = bpy.data.meshes.new(nome); me.vertices.add(len(V)); me.loops.add(len(T) * 3); me.polygons.add(len(T))
        me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.foreach_set('vertex_index', T.ravel())
        me.polygons.foreach_set('loop_start', np.arange(len(T)) * 3); me.polygons.foreach_set('use_smooth', np.ones(len(T), bool))
        for n, d in (('cor', cor), ('dados', dados)):
            a = me.attributes.new(n, 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[d, np.ones(len(d))].astype(np.float32).ravel())
        me.update(calc_edges=True); me.materials.append(s.mat)
        o = bpy.data.objects.new(nome, me); s.sc.collection.objects.link(o); s.obs[nome] = o

    def atualiza(s, nome, V):
        V = V * (1, 1, s.cm.alto); me = s.obs[nome].data; me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.update()

    def tira(s, nome):
        for n, o in s.obs.items(): o.hide_render = n != nome
        s.sc.render.filepath = s.tmp; bpy.ops.render.render(write_still=True)
        ch = {}
        for p in OpenEXR.File(s.tmp, separate_channels=True).parts:
            for k, v in p.channels.items(): ch[k.split('.', 1)[1]] = v.pixels
        R = lambda b, cs: np.stack([ch[b + '.' + c] for c in cs], -1).astype(np.float64)
        a = ch['Combined.A'] > .5
        return dict(a=a, luz=ch['Combined.R'].astype(float), z=np.where(a, ch['Depth.Z'], 1e4).astype(float), n=R('Normal', 'XYZ'), cor=R('cor', 'RGB'), dados=R('dados', 'RGB'), verso=ch['verso.R'] > .5)
