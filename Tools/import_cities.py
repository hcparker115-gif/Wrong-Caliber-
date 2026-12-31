# The drawn towns (Docs/CITIES-KIT.md and later ones): static meshes with their LODs, one trim sheet and one material per town.
# Run: bash Tools/towns.sh [C1 C2 ...] [force]
import json, os, unreal
ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()).replace('\\', '/'); EXP = ROOT + 'Art/ExportCities/'; TX, MT, MS = '/Game/WC/Textures', '/Game/WC/Materials', '/Game/WC/Meshes'
args = os.environ.get('WC_IMPORT', '').split(); FORCE = 'force' in args; TOWNS = [a for a in args if a != 'force'] or ['C1', 'C2', 'C3']
E = unreal.EditorAssetLibrary; L = unreal.MaterialEditingLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); MP = unreal.MaterialProperty; ST = unreal.MaterialSamplerType; C = unreal.TextureCompressionSettings; bad = []
def log(*a): unreal.log('WCIMPORT ' + ' '.join(str(x) for x in a))
def need(p): return FORCE or not E.does_asset_exist(p)
def run(f, dest, name, o=None):
    t = unreal.AssetImportTask(); t.filename = f; t.destination_path = dest; t.destination_name = name; t.automated = True; t.replace_existing = True; t.save = False
    if o: t.options = o
    T.import_asset_tasks([t]); return E.load_asset(f'{dest}/{name}')
def tex(c):
    for k in ('BaseColor', 'Normal', 'Roughness', 'Metallic', 'Emissive'):
        n = f'T_{c}_Trim_{k}'
        if not need(f'{TX}/{n}'): continue
        t = run(f'{EXP}{c}_Trim/{n}.png', TX, n)
        if not t: bad.append(n); continue
        t.set_editor_property('srgb', k == 'BaseColor'); t.set_editor_property('compression_settings', {'BaseColor': C.TC_DEFAULT, 'Normal': C.TC_NORMALMAP}.get(k, C.TC_MASKS)); t.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP if k == 'Normal' else unreal.TextureGroup.TEXTUREGROUP_WORLD)
        if k == 'Normal': t.set_editor_property('flip_green_channel', True)
        if k in ('Metallic', 'Emissive'): t.set_editor_property('max_texture_size', 2048)
        E.save_loaded_asset(t); log('TEX', n)
def master():
    p = f'{MT}/M_Town'
    if E.does_asset_exist(p): return E.load_asset(p)
    m = T.create_asset('M_Town', MT, unreal.Material, unreal.MaterialFactoryNew()); m.set_editor_property('used_with_instanced_static_meshes', True)
    def ex(cls, x, y, **q):
        n = L.create_material_expression(m, cls, x, y)
        for k, v in q.items(): n.set_editor_property(k, v)
        return n
    def tx(k, y, typ): return ex(unreal.MaterialExpressionTextureSampleParameter2D, -800, y, parameter_name=k, texture=E.load_asset(f'{TX}/T_C1_Trim_{k}'), sampler_type=typ, sampler_source=unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
    b, n, r, me, em = tx('BaseColor', -400, ST.SAMPLERTYPE_COLOR), tx('Normal', 300, ST.SAMPLERTYPE_NORMAL), tx('Roughness', -150, ST.SAMPLERTYPE_MASKS), tx('Metallic', 80, ST.SAMPLERTYPE_MASKS), tx('Emissive', 520, ST.SAMPLERTYPE_MASKS)
    g = ex(unreal.MaterialExpressionVectorParameter, -800, 760, parameter_name='Glow', default_value=unreal.LinearColor(16, 10, 4.6, 1)); mu = ex(unreal.MaterialExpressionMultiply, -400, 600); L.connect_material_expressions(em, 'R', mu, 'A'); L.connect_material_expressions(g, '', mu, 'B')
    L.connect_material_property(b, 'RGB', MP.MP_BASE_COLOR); L.connect_material_property(r, 'R', MP.MP_ROUGHNESS); L.connect_material_property(me, 'R', MP.MP_METALLIC); L.connect_material_property(n, 'RGB', MP.MP_NORMAL); L.connect_material_property(mu, '', MP.MP_EMISSIVE_COLOR); L.recompile_material(m); E.save_loaded_asset(m); log('MAT M_Town'); return m
for c in TOWNS:
    tex(c); M = master(); n = f'MI_{c}_Trim'; p = f'{MT}/{n}'; mi = E.load_asset(p) if E.does_asset_exist(p) else None
    if not mi or FORCE:
        mi = mi or T.create_asset(n, MT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); L.set_material_instance_parent(mi, M)
        for k in ('BaseColor', 'Normal', 'Roughness', 'Metallic', 'Emissive'): L.set_material_instance_texture_parameter_value(mi, k, E.load_asset(f'{TX}/T_{c}_Trim_{k}'))
        L.update_material_instance(mi); E.save_loaded_asset(mi)
    sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for k, x in json.load(open(f'{EXP}{c}.json', encoding='utf8')).items():
        n = 'SM_' + k; p = f'{MS}/{n}'
        if not need(p): continue
        o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = False; o.import_materials = o.import_textures = o.import_animations = False; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH; o.automated_import_should_detect_type = False; q = o.static_mesh_import_data; q.combine_meshes = True; q.auto_generate_collision = False; q.generate_lightmap_u_vs = False; q.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
        m = run(f'{EXP}{k}/{n}.fbx', MS, n, o)
        if not m: bad.append(k); continue
        for j in (1, 2):
            g = f'{EXP}{k}/{n}_LOD{j}.fbx'
            if os.path.exists(g) and sub.import_lod(m, j, g) < 0: bad.append(f'{k} LOD{j}')
        lods = sub.get_lod_count(m); sub.set_lod_screen_sizes(m, [1.0, .28, .09][:lods]) if lods > 1 else None
        for i in range(len(m.get_editor_property('static_materials'))): m.set_material(i, mi)
        E.save_loaded_asset(m); b = m.get_bounding_box(); w = x['bounds']; off = max(abs(getattr(e, a) - w[i][j]) for i, e in ((0, b.min), (1, b.max)) for j, a in enumerate('xyz')); log('MESH', k, 'lods', lods, 'slots', len(m.get_editor_property('static_materials')), 'off by %.1f' % off)
        if off > 3: bad.append(f'{k} is not the size it says')
log('TOWNS problems', len(bad), bad)
