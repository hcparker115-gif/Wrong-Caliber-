# The last shift: twelve walkers, three levels each, played by their material (Docs/CROWD2-KIT.md). Run: bash Tools/crowd2.sh [Rail Docker ...] [force]
import json, os, re, unreal
ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()).replace('\\', '/'); EXP = ROOT + 'Art/ExportCrowd2/'; TX, MT, MS = '/Game/WC/Textures', '/Game/WC/Materials', '/Game/WC/Meshes'
args = os.environ.get('WC_IMPORT', '').split(); FORCE = 'force' in args; ONLY = [a for a in args if a not in ('force', 'mat')]
E = unreal.EditorAssetLibrary; L = unreal.MaterialEditingLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); MP = unreal.MaterialProperty; ST = unreal.MaterialSamplerType; C = unreal.TextureCompressionSettings; bad = []
def log(*a): unreal.log('WCIMPORT ' + ' '.join(str(x) for x in a))
def need(p): return FORCE or not E.does_asset_exist(p)
def run(f, dest, name, o=None):
    t = unreal.AssetImportTask(); t.filename = f; t.destination_path = dest; t.destination_name = name; t.automated = True; t.replace_existing = True; t.save = False
    if o: t.options = o
    T.import_asset_tasks([t]); return E.load_asset(f'{dest}/{name}')
def data(n):
    n = n[:-4]; p = f'{TX}/{n}'
    if need(p):
        t = run(f'{EXP}{n}.exr', TX, n)
        if not t: bad.append(n); return None
        for k, v in (('srgb', False), ('compression_settings', C.TC_HDR), ('filter', unreal.TextureFilter.TF_NEAREST), ('address_x', unreal.TextureAddress.TA_CLAMP), ('address_y', unreal.TextureAddress.TA_CLAMP), ('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS), ('never_stream', True)): t.set_editor_property(k, v)
        E.save_loaded_asset(t)
    return E.load_asset(p)
def skin(w, k):
    n = f'T_Z2_{w}_LOD0_{k}'; p = f'{TX}/{n}'
    if need(p):
        t = run(f'{EXP}Z2_{w}_LOD0/{n}.png', TX, n)
        if not t: bad.append(n); return None
        t.set_editor_property('srgb', k == 'BaseColor'); t.set_editor_property('compression_settings', {'BaseColor': C.TC_DEFAULT, 'Normal': C.TC_NORMALMAP}.get(k, C.TC_MASKS))
        if k == 'Normal': t.set_editor_property('flip_green_channel', True)
        if k in ('Metallic', 'Roughness'): t.set_editor_property('max_texture_size', 1024)
        E.save_loaded_asset(t)
    return E.load_asset(p)
def master(first):
    p = f'{MT}/M_Crowd2'
    if E.does_asset_exist(p) and 'mat' not in args: return E.load_asset(p)
    if E.does_asset_exist(p): m = E.load_asset(p); L.delete_all_material_expressions(m)
    else: m = T.create_asset('M_Crowd2', MT, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('used_with_instanced_static_meshes', True); m.set_editor_property('tangent_space_normal', False)
    def ex(cls, x, y, **q):
        n = L.create_material_expression(m, cls, x, y)
        for k, v in q.items(): n.set_editor_property(k, v)
        return n
    def join(a, o, b, i):
        if not L.connect_material_expressions(a, o, b, i): bad.append(f'link {i}')
    def custom(x, y, code, ins, more=()):
        c = ex(unreal.MaterialExpressionCustom, x, y, code=code, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3); ci = []
        for nm, _, _ in ins: i = unreal.CustomInput(); i.set_editor_property('input_name', nm); ci.append(i)
        c.set_editor_property('inputs', ci); outs = []
        for nm in more: q = unreal.CustomOutput(); q.set_editor_property('output_name', nm); q.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3); outs.append(q)
        if outs: c.set_editor_property('additional_outputs', outs)
        for nm, s, o in ins: join(s, o, c, nm)
        return c
    code = re.search(r'```hlsl\n(.*?)```', open(ROOT + 'Docs/CROWD-MATERIAL.md', encoding='utf-8-sig').read(), re.S).group(1); P0, N0 = data(first['position']), data(first['normal'])
    def tx(k, y, typ): return ex(unreal.MaterialExpressionTextureSampleParameter2D, -900, y, parameter_name=k, texture=skin('Rail', k), sampler_type=typ)
    c, n, r, me = tx('BaseColor', -500, ST.SAMPLERTYPE_COLOR), tx('Normal', 900, ST.SAMPLERTYPE_NORMAL), tx('Roughness', -250, ST.SAMPLERTYPE_MASKS), tx('Metallic', -50, ST.SAMPLERTYPE_MASKS)
    pt = ex(unreal.MaterialExpressionTextureObjectParameter, -1700, 0, parameter_name='PosTex', texture=P0, sampler_type=ST.SAMPLERTYPE_LINEAR_COLOR); nt = ex(unreal.MaterialExpressionTextureObjectParameter, -1700, 250, parameter_name='NrmTex', texture=N0, sampler_type=ST.SAMPLERTYPE_LINEAR_COLOR)
    uv = ex(unreal.MaterialExpressionTextureCoordinate, -1700, 500, coordinate_index=1); tm = ex(unreal.MaterialExpressionTime, -1700, 600); pc = [ex(unreal.MaterialExpressionPerInstanceCustomData, -1700, 700 + 100 * i, data_index=i, const_default_value=0.0 if i != 2 else 1.0) for i in range(4)]; ax = []
    for i, v in enumerate(((1, 0, 0), (0, 1, 0), (0, 0, 1))):
        k = ex(unreal.MaterialExpressionConstant3Vector, -2200, 200 * i, constant=unreal.LinearColor(*v, 0)); t = ex(unreal.MaterialExpressionTransform, -2000, 200 * i, transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_INSTANCE, transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD); join(k, '', t, ''); ax.append(t)
    cu = custom(-1200, 300, code, [('PosTex', pt, ''), ('NrmTex', nt, ''), ('VAT', uv, ''), ('NowSec', tm, ''), ('StartSec', pc[0], ''), ('Anim', pc[1], ''), ('Rate', pc[2], ''), ('Dirt', pc[3], ''), ('AxisX', ax[0], ''), ('AxisY', ax[1], ''), ('AxisZ', ax[2], '')], ('LocalOffset', 'WorldNormal', 'Tint'))
    vn = ex(unreal.MaterialExpressionVertexInterpolator, -900, 400); vt = ex(unreal.MaterialExpressionVertexInterpolator, -900, 550); join(cu, 'WorldNormal', vn, ''); join(cu, 'Tint', vt, '')
    # The weave, laid over a normal that moves: a frame made from how the picture lies on the screen.
    wp = ex(unreal.MaterialExpressionWorldPosition, -900, 1200, world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_CAMERA_RELATIVE); u0 = ex(unreal.MaterialExpressionTextureCoordinate, -900, 1300, coordinate_index=0)
    nn = custom(-450, 700, 'float3 Up = normalize(N0); float3 a = ddx(Q), b = ddy(Q); float2 s = ddx(UV0), t = ddy(UV0); float3 c = cross(b, Up), d = cross(Up, a); float3 Tn = c * s.x + d * t.x, Bn = c * s.y + d * t.y; float k = max(dot(Tn, Tn), dot(Bn, Bn)); if (k < 1e-20) return Up; k = rsqrt(k); return normalize(Tn * k * Nm.x + Bn * k * Nm.y + Up * max(Nm.z, .2));', [('N0', vn, ''), ('Q', wp, ''), ('UV0', u0, ''), ('Nm', n, 'RGB')])
    x = ex(unreal.MaterialExpressionMultiply, -400, -400); join(c, 'RGB', x, 'A'); join(vt, '', x, 'B')
    fr = ex(unreal.MaterialExpressionFresnel, -500, 1400, exponent=2.6, base_reflect_fraction=.0); pd = ex(unreal.MaterialExpressionPixelDepth, -500, 1550); rim = custom(-200, 1400, 'return F * float3(.34, .42, .50) * smoothstep(2200, 7000, D);', [('F', fr, ''), ('D', pd, '')])
    for a, o, q in ((cu, 'return', MP.MP_WORLD_POSITION_OFFSET), (nn, '', MP.MP_NORMAL), (x, '', MP.MP_BASE_COLOR), (r, 'R', MP.MP_ROUGHNESS), (me, 'R', MP.MP_METALLIC), (rim, '', MP.MP_EMISSIVE_COLOR)): L.connect_material_property(a, o, q)
    L.recompile_material(m); E.save_loaded_asset(m); log('MAT M_Crowd2'); return m
man = json.load(open(EXP + 'crowd_rings.json', encoding='utf-8-sig'))['meshes']; M = master(man[1]); sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for e in man:
    n = e['mesh'][3:-4]; w = n.split('_')[1]; p = f'{MS}/SM_{n}'
    if ONLY and w not in ONLY or not need(p) and 'mat' not in args: continue
    q = f'{MT}/MI_{n}'; mi = E.load_asset(q) if E.does_asset_exist(q) else T.create_asset('MI_' + n, MT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); L.set_material_instance_parent(mi, M)
    for k in ('BaseColor', 'Normal', 'Roughness', 'Metallic'): L.set_material_instance_texture_parameter_value(mi, k, skin(w, k))
    L.set_material_instance_texture_parameter_value(mi, 'PosTex', data(e['position'])); L.set_material_instance_texture_parameter_value(mi, 'NrmTex', data(e['normal'])); L.update_material_instance(mi); E.save_loaded_asset(mi)
    if not need(p): continue
    o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = False; o.import_materials = o.import_textures = o.import_animations = False; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH; o.automated_import_should_detect_type = False; s = o.static_mesh_import_data; s.combine_meshes = True; s.auto_generate_collision = False; s.generate_lightmap_u_vs = False; s.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    m = run(EXP + e['mesh'], MS, 'SM_' + n, o)
    if not m: bad.append(n); continue
    b = sub.get_lod_build_settings(m, 0); b.set_editor_property('use_full_precision_u_vs', True); b.set_editor_property('generate_lightmap_u_vs', False); sub.set_lod_build_settings(m, 0, b); ns = m.get_editor_property('nanite_settings'); ns.set_editor_property('enabled', False); m.set_editor_property('nanite_settings', ns)
    b = m.get_bounding_box(); lo, hi = e['bounds_min_cm'], e['bounds_max_cm']; A, B = (b.min.x, b.min.y, b.min.z), (b.max.x, b.max.y, b.max.z)
    m.set_editor_property('positive_bounds_extension', unreal.Vector(*[max(0, hi[i] - B[i]) + 5 for i in range(3)])); m.set_editor_property('negative_bounds_extension', unreal.Vector(*[max(0, A[i] - lo[i]) + 5 for i in range(3)]))
    for i in range(len(m.static_materials)): m.set_material(i, mi)
    E.save_loaded_asset(m); log('WALKER', n, m.get_num_triangles(0), 'verts/uv', m.get_num_vertices(0), e['width'], 'tall %.0f' % (B[2] - A[2]), 'x %.0f:%.0f' % (A[0], B[0]))
    if not 120 < B[2] - A[2] < 260: bad.append(f'{n} is not the size of a person')
log('CROWD2 problems', len(bad), bad)
