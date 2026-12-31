# The five outfits (Docs/HERO3-KIT.md) as skeletal parts on one skeleton, with their moving cloth.
# Run: bash Tools/hero.sh [tex] [mat] [mesh] [anim]     nothing named: everything that is missing. "force" redoes it.
import importlib.util, json, os, sys, unreal
ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()).replace('\\', '/'); EXP = ROOT + 'Art/ExportHero3/'; PACK = ROOT + 'Intermediate/PackedHero/'; D = '/Game/WC/Hero'
args = os.environ.get('WC_IMPORT', '').split(); FORCE = 'force' in args; PH = [a for a in args if a in ('tex', 'mat', 'mesh', 'anim')] or ['tex', 'mat', 'mesh', 'anim']; ONLY = [a for a in args if a not in ('force', 'tex', 'mat', 'mesh', 'anim')]
E = unreal.EditorAssetLibrary; L = unreal.MaterialEditingLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); MP = unreal.MaterialProperty; ST = unreal.MaterialSamplerType; bad = []
ATLAS = ('Drill', 'Forge', 'Head', 'Leather', 'Loader', 'Watch', 'Yard')
def log(*a): unreal.log('WCIMPORT ' + ' '.join(str(x) for x in a))
def run(f, dest, name, o=None):
    t = unreal.AssetImportTask(); t.filename = f; t.destination_path = dest; t.destination_name = name; t.automated = True; t.replace_existing = True; t.save = False
    if o: t.options = o
    T.import_asset_tasks([t]); return E.load_asset(f'{dest}/{name}')
def need(p): return FORCE or not E.does_asset_exist(p)

def tex():
    C = unreal.TextureCompressionSettings
    for a, k in [(a, k) for a in ATLAS for k in ('BaseColor', 'Normal', 'RM', 'Paint')] + [('Fibre', 'Normal')]:
        n = f'T_HR_{a}_{k}'
        if not need(f'{D}/{n}'): continue
        t = run(f'{PACK}{n}.png', D, n)
        if not t: bad.append(n); continue
        t.set_editor_property('srgb', k == 'BaseColor'); t.set_editor_property('compression_settings', {'BaseColor': C.TC_DEFAULT, 'Normal': C.TC_NORMALMAP}.get(k, C.TC_MASKS)); t.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_CHARACTER_NORMAL_MAP if k == 'Normal' else unreal.TextureGroup.TEXTUREGROUP_CHARACTER)
        if k == 'Normal': t.set_editor_property('flip_green_channel', True)
        E.save_loaded_asset(t); log('TEX', n)

# The weave: which of four cloths is in the whole part of the second UV, eight centimetres of it in the fraction.
WEAVE = """float2 uv = float2(UV.x, 1 - UV.y); float k = floor(uv.x / 128 + .001); float3 b = N; if (k > 3.5 || k < 0) return b; float2 f = frac(uv); f.y = 1 - f.y; float2 q = float2(fmod(k, 2), floor(k / 2)); float2 at = (q + clamp(f, .004, .996)) * .5;
float2 dx = ddx(UV) * .5, dy = ddy(UV) * .5; float3 d = Tex.SampleGrad(TexSampler, at, dx, dy).xyz; float2 xy = d.xy * 2 - 1; float fade = saturate(1.4 - length(dx + dy) * 14); return normalize(float3(b.xy + xy * Amount * fade, b.z));"""
def mats():
    def ex(m, cls, x, y, **p):
        n = L.create_material_expression(m, cls, x, y)
        for k, v in p.items(): n.set_editor_property(k, v)
        return n
    def master(name, kind):
        p = f'{D}/{name}'
        if not need(p): return E.load_asset(p)
        if E.does_asset_exist(p): E.delete_asset(p)
        m = T.create_asset(name, D, unreal.Material, unreal.MaterialFactoryNew())
        for f in ('used_with_skeletal_mesh', 'used_with_morph_targets'): m.set_editor_property(f, True)
        def tx(k, y, typ, a='Drill'): return ex(m, unreal.MaterialExpressionTextureSampleParameter2D, -800, y, parameter_name=k, texture=E.load_asset(f'{D}/T_HR_{a}_{k}'), sampler_type=typ, sampler_source=unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
        c, n, r = tx('BaseColor', -300, ST.SAMPLERTYPE_COLOR), tx('Normal', 200, ST.SAMPLERTYPE_NORMAL), tx('RM', 0, ST.SAMPLERTYPE_MASKS)
        L.connect_material_property(c, 'RGB', MP.MP_BASE_COLOR); L.connect_material_property(r, 'R', MP.MP_ROUGHNESS); L.connect_material_property(r, 'G', MP.MP_METALLIC)
        if kind == 'glow':
            g = ex(m, unreal.MaterialExpressionVectorParameter, -800, -600, parameter_name='Glow', default_value=unreal.LinearColor(9, 6.4, 3.6, 1)); L.connect_material_property(g, '', MP.MP_EMISSIVE_COLOR); L.connect_material_property(n, 'RGB', MP.MP_NORMAL)
        else:
            uv = ex(m, unreal.MaterialExpressionTextureCoordinate, -800, 600, coordinate_index=1); to = ex(m, unreal.MaterialExpressionTextureObject, -800, 750, texture=E.load_asset(f'{D}/T_HR_Fibre_Normal'), sampler_type=ST.SAMPLERTYPE_NORMAL); am = ex(m, unreal.MaterialExpressionScalarParameter, -800, 950, parameter_name='Weave', default_value=.7)
            cu = ex(m, unreal.MaterialExpressionCustom, -350, 400, code=WEAVE, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3); ci = []
            for q in ('UV', 'N', 'Tex', 'Amount'): i = unreal.CustomInput(); i.set_editor_property('input_name', q); ci.append(i)
            cu.set_editor_property('inputs', ci); L.connect_material_expressions(uv, '', cu, 'UV'); L.connect_material_expressions(n, 'RGB', cu, 'N'); L.connect_material_expressions(to, '', cu, 'Tex'); L.connect_material_expressions(am, '', cu, 'Amount'); L.connect_material_property(cu, '', MP.MP_NORMAL); m.set_editor_property('use_full_precision_u_vs', True) if False else None
        L.recompile_material(m); E.save_loaded_asset(m); log('MAT', name); return m
    M, G = master('M_Hero', 'cloth'), master('M_HeroGlow', 'glow')
    for a in ATLAS:
        for pre, par in (('MI_HR_', M), ('MI_HRG_', G)):
            n = pre + a; p = f'{D}/{n}'
            if not need(p): continue
            i = E.load_asset(p) or T.create_asset(n, D, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); L.set_material_instance_parent(i, par)
            for k in ('BaseColor', 'Normal', 'RM'): L.set_material_instance_texture_parameter_value(i, k, E.load_asset(f'{D}/T_HR_{a}_{k}'))
            L.update_material_instance(i); E.save_loaded_asset(i)

def files():
    F, S = {}, json.load(open(EXP + 'Sockets.json'))
    for c in range(1, 6): k = json.load(open(f'{EXP}Modules/0{c}/Kit.json')); F.update(k['files']); S.update(k.get('sockets', {}))
    return [(k, v, S[k]['atlas']) for k, v in F.items()]
def meshes():
    sub = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem); sk = E.load_asset(f'{D}/SKEL_Hero'); seen = set()
    for k, f, atlas in sorted(files(), key=lambda q: q[0] != 'Sleeves'):
        n = 'SK_HR_' + k; p = f'{D}/{n}'
        if ONLY and k not in ONLY or not need(p): continue
        o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = True; o.import_materials = o.import_textures = o.import_animations = o.create_physics_asset = False; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_SKELETAL_MESH; o.automated_import_should_detect_type = False; q = o.skeletal_mesh_import_data; q.convert_scene_unit = True; q.set_editor_property('import_morph_targets', True); q.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
        if sk: o.skeleton = sk
        m = run(EXP + f, D, n, o)
        if not m: bad.append(k); continue
        if not sk:
            sk = m.get_editor_property('skeleton'); E.rename_asset(sk.get_path_name().split('.')[0], f'{D}/SKEL_Hero'); sk = m.get_editor_property('skeleton'); E.save_loaded_asset(sk)
        ms = m.get_editor_property('materials'); names = []
        for j in range(len(ms)):
            x = ms[j]; s = str(x.get_editor_property('material_slot_name')); names.append(s); a = next((q for q in ATLAS if s.startswith(q) or ('_' + q) in s), atlas); x.set_editor_property('material_interface', E.load_asset(f'{D}/' + ('MI_HRG_' if 'Glow' in s else 'MI_HR_') + a)); ms[j] = x
        m.set_editor_property('materials', ms)
        for j in (1, 2, 3):
            g = (EXP + f)[:-4] + f'_LOD{j}.fbx'
            if os.path.exists(g) and sub.import_lod(m, j, g) < 0: bad.append(f'{k} LOD{j}')
        for j in range(sub.get_lod_count(m)): b = sub.get_lod_build_settings(m, j); b.set_editor_property('use_full_precision_u_vs', True); sub.set_lod_build_settings(m, j, b)
        E.save_loaded_asset(m); b = m.get_bounds(); log('MESH', k, names, 'lods', sub.get_lod_count(m), 'morphs', len(m.get_all_morph_target_names()) if hasattr(m, 'get_all_morph_target_names') else len(m.get_editor_property('morph_targets')), 'top %.0f' % (b.origin.z + b.box_extent.z), 'half %.0f' % b.box_extent.y)
    if sk: E.save_loaded_asset(sk)

def anims():
    sk = E.load_asset(f'{D}/SKEL_Hero') or E.load_asset(f'{D}/SK_HR_Sleeves').get_editor_property('skeleton'); S = []
    for f in sorted(os.listdir(EXP + 'Anim')):
        if not f.endswith('.fbx'): continue
        n = f[:-4]; p = f'{D}/{n}'
        if need(p):
            if E.does_asset_exist(p): E.delete_asset(p)
            a = unreal.FbxImportUI(); a.import_mesh = False; a.import_as_skeletal = True; a.import_animations = True; a.import_materials = a.import_textures = False; a.skeleton = sk; a.mesh_type_to_import = unreal.FBXImportType.FBXIT_ANIMATION; a.automated_import_should_detect_type = False; a.anim_sequence_import_data.convert_scene_unit = False; a.anim_sequence_import_data.import_uniform_scale = 100.0
            q = run(EXP + 'Anim/' + f, D, n, a)
            if not q: bad.append(n); continue
            b = unreal.AnimationLibrary.get_bone_pose_for_frame(q, 'pelvis', 0, False); log("ANIM", n, '%.3f' % q.get_play_length(), 'pelvis', '%.1f %.1f %.1f' % (b.translation.x, b.translation.y, b.translation.z), 'scale %.2f' % b.scale3d.x)
        S.append(E.load_asset(p))
    class Pick:
        @staticmethod
        def get_selected_assets(): return S
    class U:
        EditorUtilityLibrary = Pick
        def __getattr__(self, k): return getattr(unreal, k)
    for py, js in (('ImportGearCurves', 'GearCurves'), ('Modules/02/ImportApronCurves', 'Modules/02/ApronCurves'), ('Modules/04/ImportHoseCurves', 'Modules/04/HoseCurves')):
        try: sp = importlib.util.spec_from_file_location('c' + str(len(py)), EXP + py + '.py'); mo = importlib.util.module_from_spec(sp); sp.loader.exec_module(mo); mo.install(U(), type(mo.Path())(EXP + js + '.json')); log('CURVES', js)
        except Exception as e: bad.append(f'{js}: {e}')
    for q in S: E.save_loaded_asset(q)
    E.save_loaded_asset(sk)

for k, fn in (('tex', tex), ('mat', mats), ('mesh', meshes), ('anim', anims)):
    if k in PH:
        try: fn()
        except Exception as e:
            import traceback; bad.append(k + ': ' + traceback.format_exc().replace('\n', ' | '))
log('DONE', len(bad), 'problems')
for b in bad: log('PROBLEM', b)
