# Brings everything in Art/ into the project: textures, materials, meshes, characters, crowd, sounds and the map.
# Run: Tools\import.bat [name-part ...]   (names arrive through the WC_IMPORT environment variable)
#    With no names only missing assets are imported. "force" redoes the ones named.
import json, os, re, sys, time
import unreal

ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()).replace('\\', '/')
EXP = ROOT + 'Art/Export/'
PACK = ROOT + 'Intermediate/Packed/'
# Names listed in Art/match.txt come from the set that was redone to match the guns. The first versions stay where they are.
MATCH = set(open(ROOT + 'Art/match.txt').read().split()) if os.path.exists(ROOT + 'Art/match.txt') else set()
# The eighteen guns and the finale have folders of their own.
KITS = {'GN_': ROOT + 'Art/ExportGuns18/', **{k: ROOT + 'Art/ExportFinale/' for k in ('FN_', 'FS_', 'FL_', 'FP_', 'FG_', 'FW_')}}
def src_of(d): return (KITS[d[:3]] if d[:3] in KITS else ROOT + 'Art/ExportMatch/' if d in MATCH else EXP) + d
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
    return bool(re.search(r'_Kit\d|_Mag|_Bolt|_Pump|_Strut|Ammo_|_Handle|_Gate|_MotorWeight|_Slide|_Plate|_Arm|_Beacon|_Lens|_Glass|_Screen|Pallet|Barrel$|Grass_|Crane_Cable|Rock_|DeadTree|Pylon', name))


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


# Three octaves of cheap noise, shared by every surface. h: hash, n: smooth noise at p.
NOISE = """struct F { float h(float3 p) { p = frac(p * .1031); p += dot(p, p.yzx + 33.33); return frac((p.x + p.y) * p.z); }
float n(float3 p) { float3 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(lerp(h(i), h(i + float3(1,0,0)), f.x), lerp(h(i + float3(0,1,0)), h(i + float3(1,1,0)), f.x), f.y), lerp(lerp(h(i + float3(0,0,1)), h(i + float3(1,0,1)), f.x), lerp(h(i + float3(0,1,1)), h(i + float3(1,1,1)), f.x), f.y), f.z); } } f;
"""
# Painted steel, wood, rubber, brass after a wet week. Out: rgb color, a roughness.
WEAR = NOISE + """float3 q = P + 71; float big = f.n(q / 190), mid = f.n(q / 47 + 9), fine = f.n(q / 5.5); float up = smoothstep(.55, .95, V.z), side = 1 - abs(V.z);
float cav = saturate((1 - N.z) * 2.6); float metal = M.g, r = M.r; float3 c = C * T;
c *= lerp(1, .72 + .56 * lerp(mid, big, .55), Grime); c *= lerp(float3(1,1,1), lerp(float3(1.05, .99, .90), float3(.93, 1.0, 1.07), big), Grime);
float soot = Grime * saturate(cav * .75 + smoothstep(.52, .85, mid * .6 + fine * .4) * .34) * (.45 + .55 * mid); c = lerp(c, c * float3(.42, .36, .30), soot); r = lerp(r, .86, soot * .6);
float run = Grime * side * smoothstep(.60, .86, f.n(float3(q.xy / 6, q.z / 85)) * .75 + .25 * mid); c = lerp(c, c * float3(.62, .50, .40), run * .55);
float dust = Dust * up * smoothstep(.25, .75, mid * .65 + fine * .35); c = lerp(c, float3(.20, .175, .14), dust * .42 * (1 - metal * .35)); r = lerp(r, .88, dust * .6);
float wet = Wet * up * smoothstep(.50, .62, big * .55 + mid * .35 + fine * .10); c *= lerp(1, .66, wet); r = lerp(r, .09, wet * .9); r += (fine - .5) * .14 * Grime;
return float4(c, clamp(r, .05, .97));"""


# The player's paint. Only what the mask marks is touched, and only for a color that has been picked (its alpha says how far).
# The old color divided out leaves dirt, runs and fading, which are then laid over the new one.
PAINT = """float3 k = float3(.2126, .7152, .0722); float l = dot(C, k); float3 m = K.rgb * float3(A.a, B.a, D.a);
float3 o = C; o = lerp(o, A.rgb * min(l / dot(RA, k), 2.2), m.r); o = lerp(o, B.rgb * min(l / dot(RB, k), 2.2), m.g); o = lerp(o, D.rgb * min(l / dot(RD, k), 2.2), m.b);
return float4(saturate(o), lerp(1, G, saturate(K.r + K.g + K.b)));"""
FACTORY = {'main': (.031, .155, .150), 'trim': (.604, .258, .011), 'panel': (.72, .66, .44)}
REFS = json.load(open(PACK + 'paint.json')) if os.path.exists(PACK + 'paint.json') else {}


def rig_paint():
    p = '/Game/WC/Materials/MPC_Rig'
    if not have(p):
        c = tools.create_asset('MPC_Rig', '/Game/WC/Materials', unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew()); v = []
        for k in FACTORY:
            q = unreal.CollectionVectorParameter(); q.set_editor_property('parameter_name', k.capitalize()); q.set_editor_property('default_value', unreal.LinearColor(*FACTORY[k], 0)); v.append(q)
        g = unreal.CollectionScalarParameter(); g.set_editor_property('parameter_name', 'Finish'); g.set_editor_property('default_value', 1.0)
        c.set_editor_property('vector_parameters', v); c.set_editor_property('scalar_parameters', [g]); E.save_loaded_asset(c); made.append(p)
    return E.load_asset(p)


def painted(m, c, r):
    """Base color and roughness with the paint on them. Parts that take none skip it all."""
    mpc = rig_paint()
    def col(k, y): n = ex(m, unreal.MaterialExpressionCollectionParameter, -1500, y); n.set_editor_property('collection', mpc); n.set_editor_property('parameter_name', k); return n
    k = tex(m, 'Paint', -1500, -900, ST.SAMPLERTYPE_MASKS, E.load_asset('/Game/WC/Textures/T_Belt_RM')); ref = [ex(m, unreal.MaterialExpressionVectorParameter, -1500, 0 + i * 220, parameter_name=q.capitalize() + 'Ref', default_value=unreal.LinearColor(*FACTORY[q], 1)) for i, q in enumerate(FACTORY)]
    cols = [ex(m, unreal.MaterialExpressionAppendVector, -1300, -600 + i * 120) for i in range(3)]
    for i, q in enumerate(FACTORY): n = col(q.capitalize(), -600 + i * 120); L.connect_material_expressions(mask(m, n, -1400, -600 + i * 120, 'rgb'), '', cols[i], 'A'); L.connect_material_expressions(mask(m, n, -1400, -560 + i * 120, 'a'), '', cols[i], 'B')
    o = custom_node(m, -1100, -500, PAINT, [('C', c, 'RGB'), ('K', k, 'RGB'), ('A', cols[0], ''), ('B', cols[1], ''), ('D', cols[2], ''), ('RA', ref[0], ''), ('RB', ref[1], ''), ('RD', ref[2], ''), ('G', col('Finish', -200), '')])
    sc = ex(m, unreal.MaterialExpressionStaticSwitchParameter, -850, -500, parameter_name='Painted', default_value=False); L.connect_material_expressions(mask(m, o, -950, -520, 'rgb'), '', sc, 'True'); L.connect_material_expressions(c, 'RGB', sc, 'False')
    ro = custom_node(m, -950, -300, 'return float3(saturate(M.r * W.a), M.gb);', [('M', r, 'RGB'), ('W', o, '')], unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    sr = ex(m, unreal.MaterialExpressionStaticSwitchParameter, -850, -300, parameter_name='Painted', default_value=False); L.connect_material_expressions(ro, '', sr, 'True'); L.connect_material_expressions(r, 'RGB', sr, 'False')
    return sc, sr


def take_paint(mi, base):
    """Hands one ship part its mask and the color that mask was measured against."""
    ref = REFS.get(base); path = f'/Game/WC/Textures/T_{base}_Paint'; src = f'{PACK}T_{base}_Paint.png'
    if not ref or parent_of(base) != 'M_WC' or not os.path.exists(src): return
    if not have(path) or FORCE and (wanted(base) or 'PAINT' in args):
        run([src], '/Game/WC/Textures', names=[f'T_{base}_Paint']); t = E.load_asset(path)
        if not t: problems.append('texture failed ' + src); return
        t.set_editor_property('srgb', False); t.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_MASKS); t.set_editor_property('max_texture_size', 512 if small(base) else 1024); t.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_WORLD); E.save_loaded_asset(t); made.append(path)
    L.set_material_instance_texture_parameter_value(mi, 'Paint', E.load_asset(path)); L.set_material_instance_static_switch_parameter_value(mi, 'Painted', True)
    for k, v in ref.items(): L.set_material_instance_vector_parameter_value(mi, k.capitalize() + 'Ref', unreal.LinearColor(*v, 1))
    L.update_material_instance(mi)


def custom_node(m, x, y, code, inputs, typ=unreal.CustomMaterialOutputType.CMOT_FLOAT4):
    cu = ex(m, unreal.MaterialExpressionCustom, x, y, code=code, output_type=typ); ci = []
    for nm, _, _ in inputs:
        i = unreal.CustomInput(); i.set_editor_property('input_name', nm); ci.append(i)
    cu.set_editor_property('inputs', ci)
    for nm, src, pin in inputs: L.connect_material_expressions(src, pin, cu, nm)
    return cu


def mask(m, src, x, y, ch):
    k = ex(m, unreal.MaterialExpressionComponentMask, x, y, r='r' in ch, g='g' in ch, b='b' in ch, a='a' in ch); L.connect_material_expressions(src, '', k, ''); return k


def wear(m, c, r, n, tint, pos, plain=None, pin='RGB'):
    """Adds the weathering to a texture set and wires color and roughness."""
    vn = ex(m, unreal.MaterialExpressionVertexNormalWS, -1000, 900); s = [ex(m, unreal.MaterialExpressionScalarParameter, -1000, 1000 + i * 90, parameter_name=k, default_value=v) for i, (k, v) in enumerate((('Grime', .8), ('Dust', .6), ('Wet', .7)))]
    w = custom_node(m, -350, 0, WEAR, [('C', c, pin), ('T', tint, ''), ('M', r, pin), ('N', n, 'RGB'), ('P', pos, ''), ('V', vn, ''), ('Grime', s[0], ''), ('Dust', s[1], ''), ('Wet', s[2], '')])
    col, ro = mask(m, w, -150, -100, 'rgb'), mask(m, w, -150, 100, 'a')
    if plain:                                                      # small and countless things skip all of it
        a = ex(m, unreal.MaterialExpressionStaticSwitchParameter, 0, -100, parameter_name='Worn', default_value=True); b = ex(m, unreal.MaterialExpressionStaticSwitchParameter, 0, 100, parameter_name='Worn', default_value=True)
        rr = mask(m, ex_pass(m, r, pin), -150, 220, 'r'); L.connect_material_expressions(col, '', a, 'True'); L.connect_material_expressions(plain, '', a, 'False'); L.connect_material_expressions(ro, '', b, 'True'); L.connect_material_expressions(rr, '', b, 'False'); col, ro = a, b
    L.connect_material_property(col, '', MP.MP_BASE_COLOR); L.connect_material_property(ro, '', MP.MP_ROUGHNESS)


def ex_pass(m, t, pin='RGB'):
    a = ex(m, unreal.MaterialExpressionMultiply, -300, 260, const_b=1.0); L.connect_material_expressions(t, pin, a, 'A'); return a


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
        pc, pr = painted(m, c, r)
        x = ex(m, mel.MaterialExpressionMultiply, -350, -250); L.connect_material_expressions(pc, '', x, 'A'); L.connect_material_expressions(t, '', x, 'B')
        lp = ex(m, mel.MaterialExpressionLocalPosition, -1000, 750); wear(m, pc, pr, n, t, lp, x, '')
        L.connect_material_property(r, 'G', MP.MP_METALLIC); L.connect_material_property(n, 'RGB', MP.MP_NORMAL)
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

    if FORCE and wanted('M_Ghost') or not have('/Game/WC/Materials/M_Ghost'):
        m = base('M_Ghost', nanite=False); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
        cl = ex(m, mel.MaterialExpressionVectorParameter, -700, 0, parameter_name='Color', default_value=unreal.LinearColor(.3, .9, .5, .4)); fr = ex(m, mel.MaterialExpressionFresnel, -700, 250, exponent=2.0, base_reflect_fraction=.35)
        k = ex(m, mel.MaterialExpressionMultiply, -350, 0, const_b=.9); L.connect_material_expressions(cl, 'RGB', k, 'A'); o = ex(m, mel.MaterialExpressionMultiply, -350, 200); L.connect_material_expressions(cl, 'A', o, 'A'); L.connect_material_expressions(fr, '', o, 'B')
        o2 = ex(m, mel.MaterialExpressionMultiply, -200, 200, const_b=1.8); L.connect_material_expressions(o, '', o2, 'A'); L.connect_material_property(k, '', MP.MP_EMISSIVE_COLOR); L.connect_material_property(o2, '', MP.MP_OPACITY); done(m, 'M_Ghost')

    if FORCE and wanted('M_SourceGlow') or not have('/Game/WC/Materials/M_SourceGlow'):
        m = base('M_SourceGlow', nanite=False); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_ADDITIVE); m.set_editor_property('two_sided', True)
        try: m.set_editor_property('use_translucency_vertex_fog', False)
        except Exception as e: problems.append(f'glow fog: {e}')
        uv = ex(m, mel.MaterialExpressionTextureCoordinate, -900, 0); s = ex(m, mel.MaterialExpressionScalarParameter, -900, 200, parameter_name='Power', default_value=1.0)
        c = custom(m, -500, 0, 'float2 p = (UV - .5) * 2; float edge = saturate(1 - dot(p, p)); float halo = exp(-dot(p * float2(2.4, 2.9), p * float2(2.4, 2.9))); float core = exp(-abs(p.x) * 70) * exp(-abs(p.y) * 2.1); return (float3(.36, .80, .74) * halo * .55 + float3(.85, 1, .92) * core) * edge * edge * S;', [('UV', uv, ''), ('S', s, '')], F3); L.connect_material_property(c, '', MP.MP_EMISSIVE_COLOR); done(m, 'M_SourceGlow')

    if FORCE and wanted('M_RotorBlur') or not have('/Game/WC/Materials/M_RotorBlur'):
        m = base('M_RotorBlur', nanite=False); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('two_sided', True)
        c = ex(m, mel.MaterialExpressionConstant3Vector, -400, 0, constant=unreal.LinearColor(.045, .046, .042, 0)); o = ex(m, mel.MaterialExpressionScalarParameter, -400, 200, parameter_name='Fade', default_value=0.0); L.connect_material_property(c, '', MP.MP_EMISSIVE_COLOR); L.connect_material_property(o, '', MP.MP_OPACITY); done(m, 'M_RotorBlur')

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
        if kind == 'world': wp = ex(m, unreal.MaterialExpressionWorldPosition, -1300, 0)
        if kind == 'hose':
            uv = ex(m, unreal.MaterialExpressionTextureCoordinate, -1100, 0, u_tiling=1.0, v_tiling=1.0)
            for q in (c, r, n): L.connect_material_expressions(uv, '', q, 'UVs')
        if kind == 'world':
            vn = ex(m, unreal.MaterialExpressionVertexNormalWS, -1300, 150); d = custom_node(m, -1000, 0, 'float3 a = abs(V); return (a.z > .6 ? P.xy : a.x > a.y ? P.yz : P.xz) / 170.0;', [('P', wp, ''), ('V', vn, '')], unreal.CustomMaterialOutputType.CMOT_FLOAT2)
            for q in (c, r, n): L.connect_material_expressions(d, '', q, 'UVs')
            tn = ex(m, unreal.MaterialExpressionVectorParameter, -700, -400, parameter_name='Tint', default_value=unreal.LinearColor(1, 1, 1, 1)); wear(m, c, r, n, tn, wp)
            L.connect_material_property(r, 'G', MP.MP_METALLIC); L.connect_material_property(n, 'RGB', MP.MP_NORMAL)
        elif kind == 'uv':
            wp = ex(m, unreal.MaterialExpressionWorldPosition, -1300, 900); uv = ex(m, unreal.MaterialExpressionTextureCoordinate, -1300, -400, u_tiling=.237, v_tiling=.237); c2 = tex(m, 'BaseColor2', -1000, -450, ST.SAMPLERTYPE_COLOR, ld('BaseColor')); L.connect_material_expressions(uv, '', c2, 'UVs')
            io = [('C', c, 'RGB'), ('C2', c2, 'RGB'), ('M', r, 'RGB'), ('P', wp, '')]
            # mask: how deep the water stands here. Pools gather in broad hollows and find the low, dark parts of the surface first.
            pool = """float3 q = float3(P.xy, 0) + 5000; float a = f.n(q / 620), b = f.n(q / 210 + 7), d = f.n(q / 46 + 3); float low = 1 - saturate(dot(C, float3(.35, .4, .25)) * LOW); float w = a * .60 + b * .30 + d * .06 + low * .10;"""
            if 'Yard' in name:
                code = NOISE + pool.replace('LOW', '3.0') + """float damp = smoothstep(.44, .60, w), water = smoothstep(.605, .635, w); float3 c = lerp(C, C2, .35 * b) * lerp(float3(.50, .50, .49), float3(.60, .66, .71), a) * (.74 + .5 * f.n(q / 90 + 40));
float oil = smoothstep(.66, .80, f.n(q / 130 + 90)) * smoothstep(.4, .7, d); c = lerp(c, c * float3(.45, .40, .36), oil); float rust = smoothstep(.62, .82, f.n(q / 330 + 60)); c = lerp(c, c * float3(1.22, .93, .68), rust * .55);
c *= lerp(1, .60, damp); c = lerp(c, c * float3(.55, .58, .60), water); return float4(c, WHAT);"""
                rough = 'lerp(lerp(clamp(M.r + .06 * (d - .5), .55, .95), .36, damp * .85), .055, water)'; keep = '1 - .93 * water'; spec = .5
            else:
                code = NOISE + pool.replace('LOW', '4.0') + """float near = (1 - smoothstep(300, 2600, P.x)) * step(0, P.x); float track = smoothstep(.45, .75, f.n(float3(P.x / 900, P.y / 160, 2)) * .7 + b * .3) ; float mud = saturate(near * .75 + track * .55 + smoothstep(.55, .75, a) * .4 - .15); float water = smoothstep(.62, .66, w + near * .05) * mud * near;
float3 tex = lerp(C, C2, .4); float l = dot(tex, float3(.3, .5, .2)); tex = lerp(float3(l, l, l), tex, .25) * 1.15; float3 grass = tex * lerp(float3(.62, .78, .36), float3(1.45, 1.30, .74), b) * (.7 + .6 * d), soil = tex * lerp(float3(.72, .60, .46), float3(.46, .40, .33), b) * (.75 + .5 * d); float3 c = lerp(grass, soil, smoothstep(.35, .65, mud + (l - .3) * .5)); c = lerp(c, c * .5, water); return float4(c, WHAT);"""
                rough = 'lerp(lerp(.93, .70, mud * (.4 + .6 * a)), .08, water)'; keep = '1 - .9 * water'; spec = .22
            A = custom_node(m, -350, -100, code.replace('WHAT', rough), io); B = custom_node(m, -350, 300, code.replace('WHAT', keep), io); L.connect_material_property(mask(m, A, -150, -100, 'rgb'), '', MP.MP_BASE_COLOR); L.connect_material_property(mask(m, A, -150, 50, 'a'), '', MP.MP_ROUGHNESS)
            fl = ex(m, unreal.MaterialExpressionConstant3Vector, -350, 500, constant=unreal.LinearColor(0, 0, 1, 0)); nl = ex(m, unreal.MaterialExpressionLinearInterpolate, -50, 400); L.connect_material_expressions(fl, '', nl, 'A'); L.connect_material_expressions(n, 'RGB', nl, 'B'); L.connect_material_expressions(mask(m, B, -150, 300, 'a'), '', nl, 'Alpha'); L.connect_material_property(nl, '', MP.MP_NORMAL)
            sp = ex(m, unreal.MaterialExpressionConstant, -300, 650, r=spec); L.connect_material_property(sp, '', MP.MP_SPECULAR)
        else:
            L.connect_material_property(c, 'RGB', MP.MP_BASE_COLOR); L.connect_material_property(r, 'R', MP.MP_ROUGHNESS); L.connect_material_property(r, 'G', MP.MP_METALLIC); L.connect_material_property(n, 'RGB', MP.MP_NORMAL)
        done(m, name)

    if all(os.path.exists(f'{EXP}PileGround_L{i}/T_PileGround_L{i}_BaseColor.png') for i in range(3)) and (not have('/Game/WC/Materials/M_Pile') or FORCE and wanted('M_Pile')):
        ts = [textures(f'{EXP}PileGround_L{i}', f'PileGround_L{i}') for i in range(3)]; m = new_mat('M_Pile'); vc = ex(m, unreal.MaterialExpressionVertexColor, -900, -500)
        uv = custom_node(m, -900, 0, 'float3 n = abs(N); return n.z > .6 ? P.xy / 200 : n.x > n.y ? P.yz / 200 : P.xz / 200;', [('P', ex(m, unreal.MaterialExpressionWorldPosition, -1100, 0), ''), ('N', ex(m, unreal.MaterialExpressionVertexNormalWS, -1100, 100), '')], unreal.CustomMaterialOutputType.CMOT_FLOAT2)      # cut faces are as steep as walls
        for k, (kind, typ, prop) in enumerate((('BaseColor', ST.SAMPLERTYPE_COLOR, MP.MP_BASE_COLOR), ('RM', ST.SAMPLERTYPE_MASKS, None), ('Normal', ST.SAMPLERTYPE_NORMAL, MP.MP_NORMAL))):
            s = [tex(m, f'{kind}{i}', -700, k * 750 + i * 250 - 200, typ, E.load_asset(ts[i][kind])) for i in range(3)]
            for q in s: L.connect_material_expressions(uv, '', q, 'UVs')
            a = ex(m, unreal.MaterialExpressionLinearInterpolate, -350, k * 750); b = ex(m, unreal.MaterialExpressionLinearInterpolate, -200, k * 750)
            L.connect_material_expressions(s[0], 'RGB', a, 'A'); L.connect_material_expressions(s[1], 'RGB', a, 'B'); L.connect_material_expressions(vc, 'R', a, 'Alpha'); L.connect_material_expressions(a, '', b, 'A'); L.connect_material_expressions(s[2], 'RGB', b, 'B'); L.connect_material_expressions(vc, 'G', b, 'Alpha')
            if kind == 'BaseColor':
                wp = ex(m, unreal.MaterialExpressionWorldPosition, -900, 200); b = custom_node(m, -50, -200, NOISE + 'float a = f.n(P / 160), d = f.n(P / 34), e = f.n(P / 90 + 7), l = dot(C, float3(.3, .5, .2)); C = lerp(float3(l, l, l), C, .84); C *= lerp(.58, 1.12, smoothstep(.03, .22, l)); C = lerp(C, l * float3(.62, .66, .52), .55 * smoothstep(.56, .74, e)); float far = smoothstep(2500, 14000, D), g = f.n(P / 1900 + 3), h = f.n(P / 620); float s = f.n(P / 75), t = f.n(P / 260 + 9); C = lerp(C, float3(.150, .024, .012) * (.62 + .45 * g + .3 * h) * lerp(1, .55 + .55 * s + .35 * t, 1 - .7 * smoothstep(20000, 60000, D)), .9 * far); return C * lerp(.62 + .5 * a + .28 * d, 1, far) * lerp(float3(1.08, .98, .84), float3(.92, 1.0, 1.06), a * (1 - far));', [('C', b, ''), ('P', wp, ''), ('D', ex(m, unreal.MaterialExpressionPixelDepth, -250, 0), '')], unreal.CustomMaterialOutputType.CMOT_FLOAT3)
            if kind == 'Normal': b = custom_node(m, -50, k * 750, 'return normalize(lerp(N, float3(0, 0, 1), .9 * smoothstep(1500, 9000, D)));', [('N', b, ''), ('D', ex(m, unreal.MaterialExpressionPixelDepth, -250, k * 750 + 200), '')], unreal.CustomMaterialOutputType.CMOT_FLOAT3)      # no tiling furrows in the distance
            if prop: L.connect_material_property(b, '', prop)
            else:
                for ch, p in (('r', MP.MP_ROUGHNESS), ('g', MP.MP_METALLIC)):
                    q = ex(m, unreal.MaterialExpressionComponentMask, -50, k * 750 + (0 if ch == 'r' else 100), r=ch == 'r', g=ch == 'g', b=False, a=False); L.connect_material_expressions(b, '', q, '')
                    pd = ex(m, unreal.MaterialExpressionPixelDepth, -250, k * 750 + 200); q = custom_node(m, 60, k * 750 + (0 if ch == 'r' else 100), 'float far = smoothstep(500, 3200, D); return ' + ('lerp(lerp(V, .72, far * .8), .93, smoothstep(6000, 16000, D));' if ch == 'r' else 'V * (1 - .45 * far) * (1 - .9 * smoothstep(6000, 16000, D));'), [('V', q, ''), ('D', pd, '')], unreal.CustomMaterialOutputType.CMOT_FLOAT1); L.connect_material_property(q, '', p)      # single glints average out with distance
        done(m, 'M_Pile')


GLOW = {'Beacon_Lens': ((1, .35, .08), 14), 'Courier_Skiff_Lens': ((1, .8, .5), 9), 'Fuel_Pump_Lens': ((1, .5, .15), 10), 'Parts_Crate_Lens': ((.35, .8, 1), 12), 'BeltGate_Lens': ((1, 1, 1), 5), 'Shed_Glass': ((1, .62, .28), 1.1), 'LightMast_Lens': ((1, .8, .5), 18), 'Terminal_Screen': ((.25, 1, .45), 5), 'Sorter_Beacon': ((1, .42, .05), 9), 'Rail_Coils': ((.25, .7, 1), 7), 'TK_LampBar_Lens': ((1, .8, .5), 14)}
for K in set(KITS.values()):
    for d in os.listdir(K) if os.path.isdir(K) else []:
        if d.endswith('_Lens') and d not in GLOW: GLOW[d] = ((.45, 1, .85), 10) if d[:3] in ('FN_', 'FL_', 'FP_', 'FG_', 'FW_') or 'Ring_Lens' in d else ((.6, .75, 1), 9) if 'Camera_Lens' in d else ((1, .5, .15), 9)


def parent_of(base): return 'M_Glow' if base in GLOW else 'M_Grass' if base.startswith('Grass_') else 'M_BeltTop' if base.endswith('_Surface') else 'M_WC'


def weather(mi, base):
    if parent_of(base) == 'M_WC':
        tiny = bool(re.match(r'(Ammo|Case|Rounds)_', base)); held = bool(re.match(r'(H9|H556|H12|Bare|Rifle|SMG|Shotgun|Hand)', base)); gun = bool(re.match(r'(Auto|Emp|MG762|HeavyGun|Rail|GL40)', base))
        L.set_material_instance_static_switch_parameter_value(mi, 'Worn', not tiny)
        for k, v in zip(('Grime', 'Dust', 'Wet'), (.35, 0, 0) if held else (.6, .3, .25) if gun else (.85, .55, .75)): L.set_material_instance_scalar_parameter_value(mi, k, v)
        L.update_material_instance(mi)


def relink():
    """After a master material is rebuilt its instances have to be told who their parent is again."""
    n = 0
    for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game/WC/Materials'):
        name = str(a.asset_name)
        if not name.startswith('MI_') or name.startswith('MI_Crowd'): continue
        mi = a.get_asset(); base = name[3:]
        if mi.get_editor_property('parent') and not (FORCE and (wanted('M_WC') or 'PAINT' in args and base in REFS)): continue
        L.set_material_instance_parent(mi, E.load_asset('/Game/WC/Materials/' + parent_of(base))); weather(mi, base); take_paint(mi, base); E.save_loaded_asset(mi); n += 1
    log('RELINKED', n)


def instance(base, folder=None):
    p = '/Game/WC/Materials/MI_' + base
    if need(p, base):
        t = textures(folder or src_of(base), base)
        if have(p): E.delete_asset(p)
        mi = tools.create_asset('MI_' + base, '/Game/WC/Materials', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        parent = 'M_Glow' if base in GLOW else 'M_Grass' if base.startswith('Grass_') else 'M_BeltTop' if base.endswith('_Surface') else 'M_WC'
        L.set_material_instance_parent(mi, E.load_asset('/Game/WC/Materials/' + parent))
        for k, v in t.items():
            a = E.load_asset(v)
            if a: L.set_material_instance_texture_parameter_value(mi, k, a)
        if base in GLOW:
            c, s = GLOW[base]; L.set_material_instance_vector_parameter_value(mi, 'Glow', unreal.LinearColor(*c, 1)); L.set_material_instance_scalar_parameter_value(mi, 'Strength', s)
        weather(mi, base); take_paint(mi, base)
        E.save_loaded_asset(mi); made.append(p)
    return p


# ------------------------------------------------------------------ meshes
def static_options():
    o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = False; o.import_materials = False; o.import_textures = False; o.import_animations = False
    o.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH; o.automated_import_should_detect_type = False
    d = o.static_mesh_import_data; d.combine_meshes = True; d.convert_scene_unit = True; d.remove_degenerates = False; d.auto_generate_collision = False; d.generate_lightmap_u_vs = False
    d.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    return o


WALKED_AROUND = r'^(Bay|AmmoHopper|ScrapBin|Belt|BeltCorner|BeltIncline|Hopper|Sorter|ReadyRack|Lift|Container|Shed|Barrel|Pallet|LightMast|Terminal|Crane_Base|Wall_T\d|Platform)$'


def meshes():
    names = sorted({d for d in os.listdir(EXP) if os.path.exists(f'{EXP}{d}/SM_{d}.fbx')} | {d for d in MATCH if os.path.exists(f'{src_of(d)}/SM_{d}.fbx')} | {d for K in set(KITS.values()) if os.path.isdir(K) for d in os.listdir(K) if d[:3] in KITS and os.path.exists(f'{K}{d}/SM_{d}.fbx')})
    o = static_options()
    for d in names:
        p = '/Game/WC/Meshes/SM_' + d
        if not need(p, d): continue
        run([f'{src_of(d)}/SM_{d}.fbx'], '/Game/WC/Meshes', o, ['SM_' + d]); m = E.load_asset(p)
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
    man = json.load(open(EXP + 'Crowd/crowd.json', encoding='utf-8-sig')); more = EXP + 'Crowd/crowd_sv16.json'; man['meshes'] += json.load(open(more, encoding='utf-8-sig'))['meshes'] if os.path.exists(more) else []; D = '/Game/WC/Materials/M_Crowd'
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
        nn = ex(m, unreal.MaterialExpressionNormalize, -400, 300); L.connect_material_expressions(vn, '', nn, ''); gr = ex(m, unreal.MaterialExpressionMultiply, -500, -300, const_b=1.0); L.connect_material_expressions(c, 'RGB', gr, 'A'); x = ex(m, unreal.MaterialExpressionMultiply, -300, -300); L.connect_material_expressions(gr, '', x, 'A'); L.connect_material_expressions(vt, '', x, 'B')
        L.connect_material_property(cu, 'return', MP.MP_WORLD_POSITION_OFFSET); L.connect_material_property(nn, '', MP.MP_NORMAL); L.connect_material_property(x, '', MP.MP_BASE_COLOR); L.connect_material_property(r, 'R', MP.MP_ROUGHNESS); L.connect_material_property(r, 'G', MP.MP_METALLIC)
        # A thin cool edge, so a body reads as a body against the grass.
        fr = ex(m, unreal.MaterialExpressionFresnel, -400, 700, exponent=2.6, base_reflect_fraction=.0); pd = ex(m, unreal.MaterialExpressionPixelDepth, -400, 850); rim = custom_node(m, -150, 700, 'return F * float3(.34, .42, .50) * smoothstep(2200, 7000, D);', [('F', fr, ''), ('D', pd, '')], unreal.CustomMaterialOutputType.CMOT_FLOAT3); L.connect_material_property(rim, '', MP.MP_EMISSIVE_COLOR); done(m, 'M_Crowd')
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
for step in (masters, ground_mats, relink, meshes, characters, crowd, sounds, level):
    try: step(); log('STEP', step.__name__, 'done at %.0f s' % (time.time() - t0))
    except Exception as e:
        import traceback; problems.append(step.__name__ + ': ' + traceback.format_exc().replace('\n', ' | '))
log('MADE', len(made))
for p in problems: unreal.log_warning('WCIMPORT PROBLEM ' + p)
log('END')
unreal.SystemLibrary.quit_editor()
