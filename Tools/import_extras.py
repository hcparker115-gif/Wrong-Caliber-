# The eight travellers (Docs/EXTRAS-KIT.md): one mesh each, on the bones the outfits already use.   bash Tools/extras.sh [force] [names]
import os, sys
ROOT0 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/') + '/'; EXP = ROOT0 + 'Art/ExportExtras/'; PACK = ROOT0 + 'Intermediate/PackedExtras/'
WHO = {'A_Trader': ('BaseColor', 'BaseColor'), 'B_Loader': ('BaseColor', 'BaseColor'), 'C_Toll': ('Ink', 'BaseColor'), 'D_Gunner': ('Peat', 'Sacking'), 'E_Pilot': ('BaseColor', 'BaseColor'), 'F_Keeper': ('BaseColor', 'BaseColor'), 'G_Diver': ('BaseColor', 'Salvage'), 'H_Hermit': ('Peat', 'Foil')}
def pack():
    import cv2, numpy as np
    os.makedirs(PACK, exist_ok=True)
    def rm(a, pre, out):
        r = cv2.imread(f'{EXP}Maps/{a}/T_{a}_{pre}Roughness.png', 0); m = cv2.imread(f'{EXP}Maps/{a}/T_{a}_{pre}Metallic.png', 0); cv2.imwrite(PACK + out, np.dstack([np.zeros_like(r), m, r]))
    rm('Overalls', '', 'T_EX_Overalls_RM.png'); rm('Foundry', '', 'T_EX_Foundry_RM.png'); rm('Foundry', 'Foil_', 'T_EX_Foil_RM.png'); print('packed')
def bring():
    import unreal
    D = '/Game/WC/Hero'; args = os.environ.get('WC_IMPORT', '').split(); FORCE = 'force' in args; ONLY = [a for a in args if a != 'force']; bad = []
    E = unreal.EditorAssetLibrary; L = unreal.MaterialEditingLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); C = unreal.TextureCompressionSettings
    def log(*a): unreal.log('WCIMPORT ' + ' '.join(str(x) for x in a))
    def need(n): return FORCE or not E.does_asset_exist(f'{D}/{n}')
    def run(f, name, o=None):
        t = unreal.AssetImportTask(); t.filename = f; t.destination_path = D; t.destination_name = name; t.automated = True; t.replace_existing = True; t.save = False
        if o: t.options = o
        T.import_asset_tasks([t]); return E.load_asset(f'{D}/{name}')
    M = EXP + 'Maps/'; tx = {f'T_EX_{a}_{k}': f'{M}{a}/T_{a}_{k}.png' for a, ks in (('Overalls', ('BaseColor', 'Ink', 'Peat', 'Normal')), ('Foundry', ('BaseColor', 'Sacking', 'Salvage', 'Foil', 'Normal'))) for k in ks}; tx['T_EX_Foil_Normal'] = M + 'Foundry/T_Foundry_Foil_Normal.png'
    for q in ('Overalls', 'Foundry', 'Foil'): tx[f'T_EX_{q}_RM'] = f'{PACK}T_EX_{q}_RM.png'
    for n, f in tx.items():
        if not need(n): continue
        t = run(f, n)
        if not t: bad.append(n); continue
        N, R = n.endswith('Normal'), n.endswith('RM'); t.set_editor_property('srgb', not (N or R)); t.set_editor_property('compression_settings', C.TC_NORMALMAP if N else C.TC_MASKS if R else C.TC_DEFAULT); t.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_CHARACTER_NORMAL_MAP if N else unreal.TextureGroup.TEXTUREGROUP_CHARACTER)
        if N: t.set_editor_property('flip_green_channel', True)
        E.save_loaded_asset(t); log('TEX', n)
    def mi(a, k):
        n = f'MI_EX_{a}_{k}'; g = 'Foil' if k == 'Foil' else a
        if need(n):
            i = E.load_asset(f'{D}/{n}') or T.create_asset(n, D, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); L.set_material_instance_parent(i, E.load_asset(D + '/M_Hero')); L.set_material_instance_scalar_parameter_value(i, 'Weave', 0)
            for p, t in (('BaseColor', f'T_EX_{a}_{k}'), ('Normal', f'T_EX_{g}_Normal'), ('RM', f'T_EX_{g}_RM')): L.set_material_instance_texture_parameter_value(i, p, E.load_asset(f'{D}/{t}'))
            L.update_material_instance(i); E.save_loaded_asset(i)
        return E.load_asset(f'{D}/{n}')
    sub = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem); sk = E.load_asset(D + '/SKEL_Hero')
    for w, (a, b) in WHO.items():
        n = 'SK_EX_' + w; mats = (mi('Overalls', a), mi('Foundry', b))
        if ONLY and w not in ONLY or not need(n): continue
        o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = True; o.import_materials = o.import_textures = o.import_animations = o.create_physics_asset = False; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_SKELETAL_MESH; o.automated_import_should_detect_type = False; q = o.skeletal_mesh_import_data; q.convert_scene_unit = True; q.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS; o.skeleton = sk
        f = f'{EXP}EX_{w}/SK_EX_{w}.fbx'; m = run(f, n, o)
        if not m: bad.append(n); continue
        ms = m.get_editor_property('materials'); names = []
        for j in range(len(ms)): x = ms[j]; s = str(x.get_editor_property('material_slot_name')); names.append(s); x.set_editor_property('material_interface', mats['Foundry' in s]); ms[j] = x
        m.set_editor_property('materials', ms)
        for j in (1, 2, 3):
            if sub.import_lod(m, j, f[:-4] + f'_LOD{j}.fbx') < 0: bad.append(f'{n} LOD{j}')
        for j in range(sub.get_lod_count(m)): bs = sub.get_lod_build_settings(m, j); bs.set_editor_property('use_full_precision_u_vs', True); sub.set_lod_build_settings(m, j, bs)
        E.save_loaded_asset(m); b = m.get_bounds(); log('MESH', n, names, 'lods', sub.get_lod_count(m), 'top %.0f' % (b.origin.z + b.box_extent.z), 'same bones', m.get_editor_property('skeleton') == sk)
    for n in ('A_Waiting', 'A_Leaning', 'A_Talking'):
        if not need(n): continue
        a = unreal.FbxImportUI(); a.import_mesh = False; a.import_as_skeletal = True; a.import_animations = True; a.import_materials = a.import_textures = False; a.skeleton = sk; a.mesh_type_to_import = unreal.FBXImportType.FBXIT_ANIMATION; a.automated_import_should_detect_type = False; a.anim_sequence_import_data.convert_scene_unit = False; a.anim_sequence_import_data.import_uniform_scale = 100.0
        q = run(f'{EXP}Anim/{n}.fbx', n, a)
        if not q: bad.append(n); continue
        b = unreal.AnimationLibrary.get_bone_pose_for_frame(q, 'pelvis', 0, False); log('ANIM', n, '%.3f' % q.get_play_length(), 'pelvis', '%.1f %.1f %.1f' % (b.translation.x, b.translation.y, b.translation.z)); E.save_loaded_asset(q)
    E.save_loaded_asset(sk); log('DONE', len(bad), 'problems')
    for b in bad: log('PROBLEM', b)
if 'pack' in sys.argv: pack()
else: bring()
