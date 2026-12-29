# Brings everything in Art/ into the project: textures, materials, meshes, characters, crowd, sounds and the map.
# Run: Tools\import.bat [name-part ...]   (names arrive through the WC_IMPORT environment variable)
#    With no names only missing assets are imported. "force" redoes the ones named.
import json, os, re, sys, time
import unreal

ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()).replace('\\', '/')
EXP = ROOT + 'Art/Export/'
PACK = ROOT + 'Intermediate/Packed/'
args = os.environ.get('WC_IMPORT', '').split()
FORCE = 'force' in args
WANT = [a for a in args if a != 'force']
L = unreal.MaterialEditingLibrary
E = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
MP = unreal.MaterialProperty
ST = unreal.MaterialSamplerType
made, problems = [], []


def log(*a): unreal.log('WCIMPORT ' + ' '.join(str(x) for x in a))
def have(p): return E.does_asset_exist(p)
def wanted(name): return not WANT or any(w.lower() in name.lower() for w in WANT)
def need(path, name): return wanted(name) and (FORCE or not have(path))


def run(files, dest, options=None, names=None):
    ts = []
    for i, f in enumerate(files):
        t = unreal.AssetImportTask()
        t.filename = f; t.destination_path = dest; t.automated = True; t.replace_existing = True; t.save = False
        if names: t.destination_name = names[i]
        if options: t.options = options
        ts.append(t)
    tools.import_asset_tasks(ts)
    return ts


# ------------------------------------------------------------------ textures
def small(name):
    # Repeated or tiny parts never fill the screen, so they do not get a full-size texture.
    return bool(re.search(r'_Kit\d|_Mag|_Bolt|_Pump|_Strut|Ammo_|_Handle|_Gate|_MotorWeight|_Beacon|_Lens|_Glass|_Screen|Pallet|Barrel$|Grass_|Crane_Cable|Rock_|DeadTree|Pylon', name))


def textures(folder, base, tile=False):
    """BaseColor, Normal and a packed mask (red roughness, green metallic)."""
    out = {}
    for kind, src in (('BaseColor', f'{folder}/T_{base}_BaseColor.png'), ('Normal', f'{folder}/T_{base}_Normal.png'), ('RM', f'{PACK}T_{base}_RM.png')):
        path = f'/Game/WC/Textures/T_{base}_{kind}'
        if need(path, base):
            if not os.path.exists(src): problems.append('no file ' + src); continue
            run([src], '/Game/WC/Textures', names=[f'T_{base}_{kind}'])
            t = E.load_asset(path)
            if not t: problems.append('texture failed ' + src); continue
            t.set_editor_property('srgb', kind == 'BaseColor')
            C = unreal.TextureCompressionSettings
            t.set_editor_property('compression_settings', {'BaseColor': C.TC_DEFAULT, 'Normal': C.TC_NORMALMAP, 'RM': C.TC_MASKS}[kind])
            if kind == 'Normal': t.set_editor_property('flip_green_channel', True)
            t.set_editor_property('max_texture_size', 1024 if small(base) else 2048)
            t.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP if kind == 'Normal' else unreal.TextureGroup.TEXTUREGROUP_WORLD)
            E.save_loaded_asset(t); made.append(path)
        out[kind] = path
    return out


# ------------------------------------------------------------------ materials
def new_mat(name):
    p = '/Game/WC/Materials/' + name
    if have(p): E.delete_asset(p)
    return tools.create_asset(name, '/Game/WC/Materials', unreal.Material, unreal.MaterialFactoryNew())


def ex(m, cls, x, y, **props):
    n = L.create_material_expression(m, cls, x, y)
    for k, v in props.items(): n.set_editor_property(k, v)
    return n


def tex(m, param, x, y, typ, default=None):
    n = ex(m, unreal.MaterialExpressionTextureSampleParameter2D, x, y, parameter_name=param)
    if default: n.set_editor_property('texture', default)
    n.set_editor_property('sampler_type', typ)
    return n


def done(m, name):
    L.recompile_material(m); E.save_loaded_asset(m); made.append(name)


def defaults():
    """Plain textures so master materials compile before any art is bound."""
    b = E.load_asset('/Game/WC/Textures/T_Belt_BaseColor'); n = E.load_asset('/Game/WC/Textures/T_Belt_Normal'); r = E.load_asset('/Game/WC/Textures/T_Belt_RM')
    return b, n, r


def masters():
    B, N, R = defaults()
    mel = unreal
    def base(name, skeletal=False, instanced=True, nanite=True):
        m = new_mat(name)
        for flag, on in (('used_with_instanced_static_meshes', instanced), ('used_with_nanite', nanite), ('used_with_skeletal_mesh', skeletal), ('used_with_spline_meshes', True)):
            try: m.set_editor_property(flag, on)
            except Exception as e: problems.append(f'{name}: {flag}: {e}')
        return m

    if FORCE and wanted('M_WC') or not have('/Game/WC/Materials/M_WC'):
        m = base('M_WC', skeletal=True)
        c = tex(m, 'BaseColor', -700, -200, ST.SAMPLERTYPE_COLOR, B); r = tex(m, 'RM', -700, 100, ST.SAMPLERTYPE_MASKS, R); n = tex(m, 'Normal', -700, 400, ST.SAMPLERTYPE_NORMAL, N)
        t = ex(m, mel.MaterialExpressionVectorParameter, -700, -400, parameter_name='Tint', default_value=unreal.LinearColor(1, 1, 1, 1))
        x = ex(m, mel.MaterialExpressionMultiply, -350, -250); L.connect_material_expressions(c, 'RGB', x, 'A'); L.connect_material_expressions(t, '', x, 'B')
        L.connect_material_property(x, '', MP.MP_BASE_COLOR); L.connect_material_property(r, 'R', MP.MP_ROUGHNESS); L.connect_material_property(r, 'G', MP.MP_METALLIC); L.connect_material_property(n, 'RGB', MP.MP_NORMAL)
        done(m, 'M_WC')

    if FORCE and wanted('M_Grass') or not have('/Game/WC/Materials/M_Grass'):
        m = base('M_Grass'); m.set_editor_property('two_sided', True)
        c = tex(m, 'BaseColor', -700, -200, ST.SAMPLERTYPE_COLOR, B); r = tex(m, 'RM', -700, 100, ST.SAMPLERTYPE_MASKS, R); n = tex(m, 'Normal', -700, 400, ST.SAMPLERTYPE_NORMAL, N)
        L.connect_material_property(c, 'RGB', MP.MP_BASE_COLOR); L.connect_material_property(r, 'R', MP.MP_ROUGHNESS); L.connect_material_property(n, 'RGB', MP.MP_NORMAL); done(m, 'M_Grass')

    if FORCE and wanted('M_BeltTop') or not have('/Game/WC/Materials/M_BeltTop'):
        m = base('M_BeltTop')
        uv = ex(m, mel.MaterialExpressionTextureCoordinate, -1300, 0); tm = ex(m, mel.MaterialExpressionTime, -1300, 150)
        sp = ex(m, mel.MaterialExpressionScalarParameter, -1300, 250, parameter_name='Speed', default_value=.55)
        cu = ex(m, mel.MaterialExpressionCustom, -1050, 60, code='return UV - float2(frac(T * S), 0);', output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT2)
        ci = []
        for nm in ('UV', 'T', 'S'):
            i = unreal.CustomInput(); i.set_editor_property('input_name', nm); ci.append(i)
        cu.set_editor_property('inputs', ci)
        L.connect_material_expressions(uv, '', cu, 'UV'); L.connect_material_expressions(tm, '', cu, 'T'); L.connect_material_expressions(sp, '', cu, 'S')
        c = tex(m, 'BaseColor', -700, -200, ST.SAMPLERTYPE_COLOR, B); r = tex(m, 'RM', -700, 100, ST.SAMPLERTYPE_MASKS, R); n = tex(m, 'Normal', -700, 400, ST.SAMPLERTYPE_NORMAL, N)
        for q in (c, r, n): L.connect_material_expressions(cu, '', q, 'UVs')
        L.connect_material_property(c, 'RGB', MP.MP_BASE_COLOR); L.connect_material_property(r, 'R', MP.MP_ROUGHNESS); L.connect_material_property(r, 'G', MP.MP_METALLIC); L.connect_material_property(n, 'RGB', MP.MP_NORMAL)
        done(m, 'M_BeltTop')

    if FORCE and wanted('M_Glow') or not have('/Game/WC/Materials/M_Glow'):
        m = base('M_Glow')
        c = tex(m, 'BaseColor', -700, -200, ST.SAMPLERTYPE_COLOR, B); r = tex(m, 'RM', -700, 100, ST.SAMPLERTYPE_MASKS, R); n = tex(m, 'Normal', -700, 400, ST.SAMPLERTYPE_NORMAL, N)
        g = ex(m, mel.MaterialExpressionVectorParameter, -700, -400, parameter_name='Glow', default_value=unreal.LinearColor(1, .7, .4, 1)); s = ex(m, mel.MaterialExpressionScalarParameter, -700, -500, parameter_name='Strength', default_value=6)
        x = ex(m, mel.MaterialExpressionMultiply, -350, -350); y = ex(m, mel.MaterialExpressionMultiply, -200, -350)
        L.connect_material_expressions(c, 'RGB', x, 'A'); L.connect_material_expressions(g, '', x, 'B'); L.connect_material_expressions(x, '', y, 'A'); L.connect_material_expressions(s, '', y, 'B')
        L.connect_material_property(c, 'RGB', MP.MP_BASE_COLOR); L.connect_material_property(y, '', MP.MP_EMISSIVE_COLOR); L.connect_material_property(r, 'R', MP.MP_ROUGHNESS); L.connect_material_property(r, 'G', MP.MP_METALLIC); L.connect_material_property(n, 'RGB', MP.MP_NORMAL)
        done(m, 'M_Glow')

    def picd(m, i, x, y): return ex(m, mel.MaterialExpressionPerInstanceCustomData, x, y, data_index=i, const_default_value=1.0)
    def custom(m, x, y, code, inputs, typ):
        cu = ex(m, mel.MaterialExpressionCustom, x, y, code=code, output_type=typ); ci = []
        for nm, _, _ in inputs:
            i = unreal.CustomInput(); i.set_editor_property('input_name', nm); ci.append(i)
        cu.set_editor_property('inputs', ci)
        for nm, src, pin in inputs: L.connect_material_expressions(src, pin, cu, nm)
        return cu
    F1, F3 = unreal.CustomMaterialOutputType.CMOT_FLOAT1, unreal.CustomMaterialOutputType.CMOT_FLOAT3

    if FORCE and wanted('M_Fx') or not have('/Game/WC/Materials/M_Tracer'):
        m = base('M_Tracer', nanite=False); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
        ps = [picd(m, i, -700, i * 120) for i in range(4)]
        c = custom(m, -350, 100, 'return float3(R,G,B) * S;', [(k, p, '') for k, p in zip('RGBS', ps)], F3); L.connect_material_property(c, '', MP.MP_EMISSIVE_COLOR); done(m, 'M_Tracer')

        m = base('M_Flash', nanite=False); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_ADDITIVE); m.set_editor_property('two_sided', True)
        uv = ex(m, mel.MaterialExpressionTextureCoordinate, -900, -100); ps = [picd(m, i, -900, i * 120) for i in range(4)]
        c = custom(m, -400, 0, 'float2 p = (UV - .5) * 2; float core = saturate(1 - length(p * float2(1.05, 1.5))); float a = atan2(p.y, p.x); float ray = pow(abs(cos(a * 2.5)), 6) * saturate(1 - length(p)); return float3(R,G,B) * S * (core * core * core * 1.6 + ray * .22);',
                   [('UV', uv, '')] + [(k, p, '') for k, p in zip('RGBS', ps)], F3); L.connect_material_property(c, '', MP.MP_EMISSIVE_COLOR); done(m, 'M_Flash')

        m = base('M_Puff', nanite=False); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('two_sided', True)
        try: m.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL)
        except Exception as e: problems.append(f'puff lighting: {e}')
        uv = ex(m, mel.MaterialExpressionTextureCoordinate, -900, -100); ps = [picd(m, i, -900, i * 120) for i in range(4)]
        c = custom(m, -400, -100, 'return float3(R,G,B);', [(k, p, '') for k, p in zip('RGB', ps)], F3)
        a = custom(m, -400, 200, 'float2 p = (UV - .5) * 2; float2 q = p * 2.2 + R * 91.0 + B * 37.0; float n = 0, w = .55; for (int i = 0; i < 3; ++i) { float2 g = floor(q), f = frac(q); f = f * f * (3 - 2 * f); float4 h = frac(sin(float4(dot(g, float2(12.99, 78.23)), dot(g + float2(1,0), float2(12.99, 78.23)), dot(g + float2(0,1), float2(12.99, 78.23)), dot(g + 1, float2(12.99, 78.23)))) * 43758.5); n += w * lerp(lerp(h.x, h.y, f.x), lerp(h.z, h.w, f.x), f.y); q *= 2.1; w *= .5; } return saturate(saturate(1 - length(p)) * 1.9 * n) * A;',
                   [('UV', uv, ''), ('R', ps[0], ''), ('B', ps[2], ''), ('A', ps[3], '')], F1)
        d = ex(m, mel.MaterialExpressionDepthFade, -150, 200, fade_distance_default=30.0); L.connect_material_expressions(a, '', d, 'Opacity')
        ro = ex(m, mel.MaterialExpressionConstant, -300, 400, r=1.0)
        L.connect_material_property(c, '', MP.MP_BASE_COLOR); L.connect_material_property(d, '', MP.MP_OPACITY); L.connect_material_property(ro, '', MP.MP_ROUGHNESS); done(m, 'M_Puff')

    if FORCE and wanted('M_Hazard') or not have('/Game/WC/Materials/M_Hazard'):
        m = base('M_Hazard'); wp = ex(m, mel.MaterialExpressionWorldPosition, -700, 0)
        c = custom(m, -400, 0, 'float s = frac((P.x + P.z) / 26.0); float3 y = float3(.42, .27, .035), k = float3(.022, .021, .02); float g = frac(sin(dot(floor(P.xy / 3), float2(12.9, 78.2))) * 43758.5); return lerp(k, y, step(.5, s)) * (.65 + .35 * g);', [('P', wp, '')], F3)
        ro = ex(m, mel.MaterialExpressionConstant, -300, 300, r=.62); L.connect_material_property(c, '', MP.MP_BASE_COLOR); L.connect_material_property(ro, '', MP.MP_ROUGHNESS); done(m, 'M_Hazard')


def ground_mats():
    """Tiling sets. The pile blends three by vertex color; the grounds fade their tiling out with a broad second sample."""
    for name, base, kind in (('M_Ground_Yard', 'Ground_Yard', 'uv'), ('M_Ground_Field', 'Ground_Field', 'uv'), ('M_Metal', 'Metal_Painted', 'world'), ('M_Hose', 'Hose', 'hose')):
        if not os.path.exists(f'{EXP}{base}/T_{base}_BaseColor.png'): problems.append('waiting for ' + base); continue
        t = textures(EXP + base, base)
        if have('/Game/WC/Materials/' + name) and not (FORCE and wanted(name)): continue
        m = new_mat(name); m.set_editor_property('used_with_spline_meshes', True); m.set_editor_property('used_with_nanite', True)
        ld = lambda k: E.load_asset(t[k])
        c = tex(m, 'BaseColor', -700, -200, ST.SAMPLERTYPE_COLOR, ld('BaseColor')); r = tex(m, 'RM', -700, 100, ST.SAMPLERTYPE_MASKS, ld('RM')); n = tex(m, 'Normal', -700, 400, ST.SAMPLERTYPE_NORMAL, ld('Normal'))
        if kind == 'world':
            wp = ex(m, unreal.MaterialExpressionWorldPosition, -1300, 0); k = ex(m, unreal.MaterialExpressionComponentMask, -1150, 0, r=True, g=True, b=False, a=False); L.connect_material_expressions(wp, '', k, '')
            d = ex(m, unreal.MaterialExpressionDivide, -1000, 0, const_b=200.0); L.connect_material_expressions(k, '', d, 'A')
            for q in (c, r, n): L.connect_material_expressions(d, '', q, 'UVs')
        if kind == 'hose':
            uv = ex(m, unreal.MaterialExpressionTextureCoordinate, -1100, 0, u_tiling=1.0, v_tiling=1.0)
            for q in (c, r, n): L.connect_material_expressions(uv, '', q, 'UVs')
        src, pin = c, 'RGB'
        if kind == 'uv':
            uv = ex(m, unreal.MaterialExpressionTextureCoordinate, -1300, -400, u_tiling=.137, v_tiling=.137); c2 = tex(m, 'BaseColor2', -1000, -450, ST.SAMPLERTYPE_COLOR, ld('BaseColor')); L.connect_material_expressions(uv, '', c2, 'UVs')
            de = ex(m, unreal.MaterialExpressionDesaturation, -800, -500); L.connect_material_expressions(c2, 'RGB', de, ''); k = ex(m, unreal.MaterialExpressionMultiply, -600, -450, const_b=1.5); L.connect_material_expressions(de, '', k, 'A')
            a = ex(m, unreal.MaterialExpressionAdd, -480, -450, const_b=.62); L.connect_material_expressions(k, '', a, 'A'); x = ex(m, unreal.MaterialExpressionMultiply, -350, -300); L.connect_material_expressions(c, 'RGB', x, 'A'); L.connect_material_expressions(a, '', x, 'B')
            tn = ex(m, unreal.MaterialExpressionVectorParameter, -350, -550, parameter_name='Tint', default_value=unreal.LinearColor(*((.17, .215, .115, 1) if 'Field' in name else (.62, .62, .60, 1)))); z = ex(m, unreal.MaterialExpressionMultiply, -200, -350)
            L.connect_material_expressions(x, '', z, 'A'); L.connect_material_expressions(tn, '', z, 'B'); src, pin = z, ''
        L.connect_material_property(src, pin, MP.MP_BASE_COLOR); L.connect_material_property(r, 'R', MP.MP_ROUGHNESS); L.connect_material_property(r, 'G', MP.MP_METALLIC); L.connect_material_property(n, 'RGB', MP.MP_NORMAL)
        if name == 'M_Ground_Field':                          # wet soil, not wet sand: keep the low sun from turning it white
            sp = ex(m, unreal.MaterialExpressionConstant, -300, 600, r=.05); L.connect_material_property(sp, '', MP.MP_SPECULAR); ro = ex(m, unreal.MaterialExpressionConstant, -300, 700, r=.96); L.connect_material_property(ro, '', MP.MP_ROUGHNESS)
        done(m, name)

    if all(os.path.exists(f'{EXP}PileGround_L{i}/T_PileGround_L{i}_BaseColor.png') for i in range(3)) and (not have('/Game/WC/Materials/M_Pile') or FORCE and wanted('M_Pile')):
        ts = [textures(f'{EXP}PileGround_L{i}', f'PileGround_L{i}') for i in range(3)]; m = new_mat('M_Pile'); vc = ex(m, unreal.MaterialExpressionVertexColor, -900, -500)
        for k, (kind, typ, prop) in enumerate((('BaseColor', ST.SAMPLERTYPE_COLOR, MP.MP_BASE_COLOR), ('RM', ST.SAMPLERTYPE_MASKS, None), ('Normal', ST.SAMPLERTYPE_NORMAL, MP.MP_NORMAL))):
            s = [tex(m, f'{kind}{i}', -700, k * 750 + i * 250 - 200, typ, E.load_asset(ts[i][kind])) for i in range(3)]
            a = ex(m, unreal.MaterialExpressionLinearInterpolate, -350, k * 750); b = ex(m, unreal.MaterialExpressionLinearInterpolate, -200, k * 750)
            L.connect_material_expressions(s[0], 'RGB', a, 'A'); L.connect_material_expressions(s[1], 'RGB', a, 'B'); L.connect_material_expressions(vc, 'R', a, 'Alpha'); L.connect_material_expressions(a, '', b, 'A'); L.connect_material_expressions(s[2], 'RGB', b, 'B'); L.connect_material_expressions(vc, 'G', b, 'Alpha')
            if prop: L.connect_material_property(b, '', prop)
            else:
                for ch, p in (('r', MP.MP_ROUGHNESS), ('g', MP.MP_METALLIC)):
                    q = ex(m, unreal.MaterialExpressionComponentMask, -50, k * 750 + (0 if ch == 'r' else 100), r=ch == 'r', g=ch == 'g', b=False, a=False); L.connect_material_expressions(b, '', q, ''); L.connect_material_property(q, '', p)
        done(m, 'M_Pile')


GLOW = {'Shed_Glass': ((1, .62, .28), 1.1), 'LightMast_Lens': ((1, .8, .5), 18), 'Terminal_Screen': ((.25, 1, .45), 5), 'Sorter_Beacon': ((1, .42, .05), 9), 'Rail_Coils': ((.25, .7, 1), 7)}


def instance(base, folder=None):
    p = '/Game/WC/Materials/MI_' + base
    if need(p, base):
        t = textures(folder or EXP + base, base)
        if have(p): E.delete_asset(p)
        mi = tools.create_asset('MI_' + base, '/Game/WC/Materials', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        parent = 'M_Glow' if base in GLOW else 'M_Grass' if base.startswith('Grass_') else 'M_BeltTop' if base.endswith('_Surface') else 'M_WC'
        L.set_material_instance_parent(mi, E.load_asset('/Game/WC/Materials/' + parent))
        for k, v in t.items():
            a = E.load_asset(v)
            if a: L.set_material_instance_texture_parameter_value(mi, k, a)
        if base in GLOW:
            c, s = GLOW[base]; L.set_material_instance_vector_parameter_value(mi, 'Glow', unreal.LinearColor(*c, 1)); L.set_material_instance_scalar_parameter_value(mi, 'Strength', s)
        E.save_loaded_asset(mi); made.append(p)
    return p


# ------------------------------------------------------------------ meshes
def static_options():
    o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = False; o.import_materials = False; o.import_textures = False; o.import_animations = False
    o.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH; o.automated_import_should_detect_type = False
    d = o.static_mesh_import_data; d.combine_meshes = True; d.convert_scene_unit = True; d.remove_degenerates = False; d.auto_generate_collision = False; d.generate_lightmap_u_vs = False
    d.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    return o


WALKED_AROUND = r'^(Bay|Belt|BeltCorner|BeltIncline|Hopper|Sorter|ReadyRack|Lift|Container|Shed|Barrel|Pallet|LightMast|Terminal|Crane_Base|Wall_T\d|Platform)$'


def meshes():
    names = sorted(d for d in os.listdir(EXP) if os.path.exists(f'{EXP}{d}/SM_{d}.fbx'))
    o = static_options()
    for d in names:
        p = '/Game/WC/Meshes/SM_' + d
        if not need(p, d): continue
        run([f'{EXP}{d}/SM_{d}.fbx'], '/Game/WC/Meshes', o, ['SM_' + d]); m = E.load_asset(p)
        if not m: problems.append('mesh failed ' + d); continue
        src = 'Ammo_' + d[7:] if d.startswith('Rounds_') else d
        mi = E.load_asset(instance(src)) if d != 'HoseTube' else E.load_asset('/Game/WC/Materials/M_Hose')
        for i in range(len(m.static_materials)): m.set_material(i, mi)
        ns = m.get_editor_property('nanite_settings'); ns.set_editor_property('enabled', m.get_num_triangles(0) > 400); m.set_editor_property('nanite_settings', ns)
        if re.match(WALKED_AROUND, d):
            sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
            sub.add_simple_collisions(m, unreal.ScriptCollisionShapeType.BOX)
        E.save_loaded_asset(m); b = m.get_bounding_box(); made.append(p)
        log('MESH', d, m.get_num_triangles(0), 'x %.0f:%.0f y %.0f:%.0f z %.0f:%.0f' % (b.min.x, b.max.x, b.min.y, b.max.y, b.min.z, b.max.z))


def characters():
    o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = True; o.import_materials = False; o.import_textures = False; o.import_animations = False; o.create_physics_asset = False
    o.mesh_type_to_import = unreal.FBXImportType.FBXIT_SKELETAL_MESH; o.automated_import_should_detect_type = False; o.skeletal_mesh_import_data.convert_scene_unit = True; o.skeletal_mesh_import_data.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    D = '/Game/WC/Characters'
    for v in ('Rifle', 'SMG', 'Shotgun'):
        n = f'Guard_{v}'; p = f'{D}/SK_{n}'
        if not need(p, n): continue
        run([f'{EXP}Guard/SK_{n}_LOD0.fbx'], D, o, ['SK_' + n]); m = E.load_asset(p)
        if not m: problems.append('character failed ' + n); continue
        mi = E.load_asset(instance(n + '_LOD0', f'{EXP}Guard/{n}_LOD0')); mats = m.get_editor_property('materials')
        for k in range(len(mats)): x = mats[k]; x.set_editor_property('material_interface', mi); mats[k] = x
        m.set_editor_property('materials', mats)
        sub = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
        for k in (1, 2):
            if sub.import_lod(m, k, f'{EXP}Guard/SK_{n}_LOD{k}.fbx') < 0: problems.append(f'{n} LOD{k} failed')
        E.save_loaded_asset(m); sk = m.get_editor_property('skeleton'); E.save_loaded_asset(sk); made.append(p)
        a = unreal.FbxImportUI(); a.import_mesh = False; a.import_as_skeletal = True; a.import_animations = True; a.import_materials = False; a.import_textures = False; a.skeleton = sk; a.anim_sequence_import_data.convert_scene_unit = False; a.anim_sequence_import_data.import_uniform_scale = 100.0; a.mesh_type_to_import = unreal.FBXImportType.FBXIT_ANIMATION; a.automated_import_should_detect_type = False
        for k in ('AimIdle', 'BoredIdle', 'Fire', 'Reload'):
            f = f'{EXP}Guard/A_{n}_{k}.fbx'
            if not os.path.exists(f): problems.append('no ' + f); continue
            if have(f'{D}/A_{n}_{k}'): E.delete_asset(f'{D}/A_{n}_{k}')      # a reimport would keep the old scale
            run([f], D, a, [f'A_{n}_{k}'])
            q = E.load_asset(f'{D}/A_{n}_{k}')
            if q: E.save_loaded_asset(q); log('ANIM', n, k, q.get_play_length())
            else: problems.append(f'animation failed {n} {k}')


# ------------------------------------------------------------------ the crowd, animated by its material
def crowd():
    man = json.load(open(EXP + 'Crowd/crowd.json', encoding='utf-8-sig')); D = '/Game/WC/Materials/M_Crowd'
    code = re.search(r'```hlsl\n(.*?)```', open(ROOT + 'Docs/CROWD-MATERIAL.md', encoding='utf-8-sig').read(), re.S).group(1)
    def data(name):
        p = '/Game/WC/Textures/' + name
        if need(p, 'Crowd'):
            run([f'{EXP}Crowd/{name}.exr'], '/Game/WC/Textures', names=[name]); t = E.load_asset(p)
            if not t: problems.append('no crowd texture ' + name); return None
            for k, v in (('srgb', False), ('compression_settings', unreal.TextureCompressionSettings.TC_HDR), ('filter', unreal.TextureFilter.TF_NEAREST), ('address_x', unreal.TextureAddress.TA_CLAMP), ('address_y', unreal.TextureAddress.TA_CLAMP), ('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS), ('never_stream', True)): t.set_editor_property(k, v)
            E.save_loaded_asset(t); made.append(p)
        return E.load_asset(p)
    first = man['meshes'][0]; P0, N0 = data(first['position'][:-4]), data(first['normal'][:-4]); za = textures(EXP + 'Zombie/Zombie_A_LOD0', 'Zombie_A_LOD0')
    if not have(D) or FORCE and wanted('M_Crowd'):
        m = new_mat('M_Crowd'); m.set_editor_property('used_with_instanced_static_meshes', True); m.set_editor_property('tangent_space_normal', False)
        c = tex(m, 'BaseColor', -700, -400, ST.SAMPLERTYPE_COLOR, E.load_asset(za['BaseColor'])); r = tex(m, 'RM', -700, -100, ST.SAMPLERTYPE_MASKS, E.load_asset(za['RM']))
        pt = ex(m, unreal.MaterialExpressionTextureObjectParameter, -1500, 0, parameter_name='PosTex', texture=P0, sampler_type=ST.SAMPLERTYPE_LINEAR_COLOR); nt = ex(m, unreal.MaterialExpressionTextureObjectParameter, -1500, 250, parameter_name='NrmTex', texture=N0, sampler_type=ST.SAMPLERTYPE_LINEAR_COLOR)
        uv = ex(m, unreal.MaterialExpressionTextureCoordinate, -1500, 500, coordinate_index=1); tm = ex(m, unreal.MaterialExpressionTime, -1500, 600)
        pc = [ex(m, unreal.MaterialExpressionPerInstanceCustomData, -1500, 700 + 100 * i, data_index=i, const_default_value=0.0 if i != 2 else 1.0) for i in range(4)]
        ax = []
        for i, v in enumerate(((1, 0, 0), (0, 1, 0), (0, 0, 1))):
            k = ex(m, unreal.MaterialExpressionConstant3Vector, -2000, 200 * i, constant=unreal.LinearColor(*v, 0))
            t = ex(m, unreal.MaterialExpressionTransform, -1800, 200 * i, transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_INSTANCE, transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
            L.connect_material_expressions(k, '', t, ''); ax.append(t)
        cu = ex(m, unreal.MaterialExpressionCustom, -1000, 400, code=code, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3)
        ins = [('PosTex', pt), ('NrmTex', nt), ('VAT', uv), ('NowSec', tm), ('StartSec', pc[0]), ('Anim', pc[1]), ('Rate', pc[2]), ('Dirt', pc[3]), ('AxisX', ax[0]), ('AxisY', ax[1]), ('AxisZ', ax[2])]; ci = []
        for nm, _ in ins:
            i = unreal.CustomInput(); i.set_editor_property('input_name', nm); ci.append(i)
        cu.set_editor_property('inputs', ci); outs = []
        for nm in ('LocalOffset', 'WorldNormal', 'Tint'):
            q = unreal.CustomOutput(); q.set_editor_property('output_name', nm); q.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3); outs.append(q)
        cu.set_editor_property('additional_outputs', outs)
        for nm, s in ins:
            if not L.connect_material_expressions(s, '', cu, nm): problems.append('crowd input ' + nm)
        vn = ex(m, unreal.MaterialExpressionVertexInterpolator, -600, 300); vt = ex(m, unreal.MaterialExpressionVertexInterpolator, -600, 450); L.connect_material_expressions(cu, 'WorldNormal', vn, ''); L.connect_material_expressions(cu, 'Tint', vt, '')
        nn = ex(m, unreal.MaterialExpressionNormalize, -400, 300); L.connect_material_expressions(vn, '', nn, ''); gr = ex(m, unreal.MaterialExpressionMultiply, -500, -300, const_b=.92); L.connect_material_expressions(c, 'RGB', gr, 'A'); x = ex(m, unreal.MaterialExpressionMultiply, -300, -300); L.connect_material_expressions(gr, '', x, 'A'); L.connect_material_expressions(vt, '', x, 'B')
        L.connect_material_property(cu, 'return', MP.MP_WORLD_POSITION_OFFSET); L.connect_material_property(nn, '', MP.MP_NORMAL); L.connect_material_property(x, '', MP.MP_BASE_COLOR); L.connect_material_property(r, 'R', MP.MP_ROUGHNESS); L.connect_material_property(r, 'G', MP.MP_METALLIC); done(m, 'M_Crowd')
    o = static_options()
    for e in man['meshes']:
        n = e['mesh'][3:-4]; p = '/Game/WC/Meshes/SM_' + n; v = n[6]
        if not need(p, n): continue
        t = textures(f'{EXP}Zombie/Zombie_{v}_LOD0', f'Zombie_{v}_LOD0'); mp = '/Game/WC/Materials/MI_' + n
        if have(mp): E.delete_asset(mp)
        mi = tools.create_asset('MI_' + n, '/Game/WC/Materials', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); L.set_material_instance_parent(mi, E.load_asset(D))
        for k, a in (('BaseColor', E.load_asset(t['BaseColor'])), ('RM', E.load_asset(t['RM'])), ('PosTex', data(e['position'][:-4])), ('NrmTex', data(e['normal'][:-4]))): L.set_material_instance_texture_parameter_value(mi, k, a)
        E.save_loaded_asset(mi)
        run([f"{EXP}Crowd/{e['mesh']}"], '/Game/WC/Meshes', o, ['SM_' + n]); m = E.load_asset(p)
        if not m: problems.append('crowd mesh failed ' + n); continue
        sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); bs = sub.get_lod_build_settings(m, 0); bs.set_editor_property('use_full_precision_u_vs', True); bs.set_editor_property('generate_lightmap_u_vs', False); sub.set_lod_build_settings(m, 0, bs)
        ns = m.get_editor_property('nanite_settings'); ns.set_editor_property('enabled', False); m.set_editor_property('nanite_settings', ns)
        b = m.get_bounding_box(); lo, hi = e['bounds_min_cm'], e['bounds_max_cm']
        m.set_editor_property('positive_bounds_extension', unreal.Vector(*[max(0, hi[i] - (b.max.x, b.max.y, b.max.z)[i]) + 5 for i in range(3)])); m.set_editor_property('negative_bounds_extension', unreal.Vector(*[max(0, (b.min.x, b.min.y, b.min.z)[i] - lo[i]) + 5 for i in range(3)]))
        for i in range(len(m.static_materials)): m.set_material(i, mi)
        E.save_loaded_asset(m); made.append(p); log('CROWD', n, m.get_num_triangles(0), 'x %.0f:%.0f y %.0f:%.0f z %.0f:%.0f' % (b.min.x, b.max.x, b.min.y, b.max.y, b.min.z, b.max.z))


def sounds():
    s = json.load(open(ROOT + 'Art/Audio/sounds.json', encoding='utf-8-sig'))['sounds']
    for e in s:
        p = '/Game/WC/Audio/' + e['name']
        if not need(p, e['name']): continue
        run([ROOT + 'Art/Audio/' + e['file']], '/Game/WC/Audio', names=[e['name']]); a = E.load_asset(p)
        if not a: problems.append('sound failed ' + e['name']); continue
        a.set_editor_property('looping', bool(e['loop'])); E.save_loaded_asset(a); made.append(p)


def level():
    p = '/Game/WC/Maps/Yard'
    if have(p) and not (FORCE and wanted('Yard_Map')): return
    ls = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ls.new_level(p)
    unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-2700, -320, 100), unreal.Rotator(0, 0, 180)); ls.save_current_level(); made.append(p)


unreal.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0')
t0 = time.time()
textures(EXP + 'Belt', 'Belt')
for step in (masters, ground_mats, meshes, characters, crowd, sounds, level):
    try: step(); log('STEP', step.__name__, 'done at %.0f s' % (time.time() - t0))
    except Exception as e:
        import traceback; problems.append(step.__name__ + ': ' + traceback.format_exc().replace('\n', ' | '))
log('MADE', len(made))
for p in problems: unreal.log_warning('WCIMPORT PROBLEM ' + p)
log('END')
unreal.SystemLibrary.quit_editor()
