# Shots for "That Thump on the Bridge Is Holding It Together" (bridge expansion joints).
# Z up, metres. The road runs along +Y, X across. Deck top at z = H. Person faces -Y at rot_z=0.

def dur(a, b): return (b - a) / FPS

H = 9.0            # deck top above water / ground
W = 11.0           # deck width between barriers
P, FW, LF, FT = 0.16, 0.07, 0.34, 0.06   # finger pitch, finger width, finger length, plate thickness
DUSK = 'qwantani_dusk_2_puresky'
OVC = 'kloofendal_overcast_puresky'
DAY = 'kloofendal_48d_partly_cloudy_puresky'
SNOW = 'snowy_field'

# ---------------------------------------------------------------- materials
def mats(cold=False):
    tint = (0.86, 0.9, 0.98) if cold else (1.0, 0.98, 0.95)
    M = dict(
        asph=mat_textured('Asphalt', ['asphalt_02'], 0.3, (0.16, 0.16, 0.165), tint=tint)[0],
        conc=mat_textured('Concrete', ['concrete_floor_02', 'concrete_floor_worn_001'], 0.35, (0.55, 0.55, 0.53), rough=(0.6, 0.9), tint=tint)[0],
        conc2=mat_textured('Concrete2', ['concrete_floor_worn_001', 'concrete_floor_02'], 0.25, (0.5, 0.5, 0.48), rough=(0.6, 0.9))[0],
        girder=mat_simple('Girder', (0.30, 0.34, 0.33), 0.55, 0.45)[0],
        dark=mat_simple('Dark', (0.02, 0.02, 0.022), 0.6)[0],
        paint=mat_simple('Lane', (0.85, 0.85, 0.82), 0.45, coat=0.3)[0],
        yel=mat_simple('LaneY', (0.85, 0.62, 0.08), 0.45, coat=0.3)[0],
        rub=mat_simple('RubberPad', (0.025, 0.025, 0.027), 0.75)[0],
        water=mat_simple('River', (0.02, 0.045, 0.05), 0.04, coat=1.0)[0],
    )
    sm, sp = mat_textured('Steel', ['metal_plate'], 1.2, (0.45, 0.46, 0.48), rough=(0.3, 0.55))
    sp.inputs['Metallic'].default_value = 0.85
    M['steel'] = sm
    M['bolt'] = mat_simple('Bolt', (0.5, 0.5, 0.52), 0.3, 1.0)[0]
    return M

def mat_rubber(name='Tire', col=(0.022, 0.022, 0.024)):
    m, nt, p = nodes_mat(name)
    p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = 0.72
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 140; nz.inputs['Detail'].default_value = 6
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.002
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m

def text(body, loc, size, mat, rot=(math.radians(90), 0, 0)):
    bpy.ops.object.text_add(location=loc, rotation=rot); t = bpy.context.active_object
    t.data.body = body; t.data.size = size; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'; t.data.extrude = 0.004
    t.data.materials.append(mat); return t

def pop_in(o, t, s=1.0):
    key(o, 'scale', [(0, Vector((0.001, 0.001, 0.001))), (t, Vector((0.001, 0.001, 0.001))), (t + 0.25, Vector((s, s, s)))])

def person_at(name, loc, face_to, outfit='worker', stance='relax'):
    v = Vector(face_to) - Vector(loc); th = math.atan2(v.x, -v.y)
    return person(name, loc=loc, rot_z=th, outfit=outfit, stance=stance)

def look(arm, t, deg): pose(arm, t, {'neck01': (deg, 0, 0)})

def group(objs, name):
    e = bpy.data.objects.new(name, None); link(e)
    for o in objs:
        if o.parent is None: o.parent = e
    return e

# ---------------------------------------------------------------- bridge parts
def span(M, y0, y1, dashes=True, girders=True):
    """One deck segment from y0 to y1 (road surface top at H)."""
    L = y1 - y0; yc = (y0 + y1) / 2; out = []
    out.append(box('Asphalt', (W, L, 0.08), (0, yc, H - 0.04), M['asph']))
    out.append(box('Slab', (W + 1.1, L, 0.26), (0, yc, H - 0.08 - 0.13), M['conc']))
    for s in (-1, 1):
        out.append(box('Barrier', (0.5, L, 0.95), (s * (W / 2 + 0.25), yc, H + 0.47), M['conc'], bevel=0.05))
        out.append(box('EdgeLine', (0.15, L, 0.004), (s * (W / 2 - 1.2), yc, H + 0.002), M['paint'] if s > 0 else M['yel']))
    if dashes:
        y = y0 + 4.0
        while y < y1 - 3.0:
            out.append(box('Dash', (0.15, 3.0, 0.004), (0, y + 1.5, H + 0.002), M['paint'])); y += 12.0
    if girders:
        for x in (-4.2, -1.4, 1.4, 4.2):
            out.append(box('Web', (0.3, L, 1.3), (x, yc, H - 0.34 - 0.65), M['girder']))
            out.append(box('Flange', (0.8, L, 0.06), (x, yc, H - 0.34 - 1.3), M['girder']))
    return out

def finger_side(M, ybase, sign, xoff=0.0):
    """Steel plate whose fingers stick out from ybase toward sign*Y (sign=+1 for the -Y side's plate)."""
    out = []
    pl = box('JointPlate', (W, 0.3, FT), (0, ybase - sign * 0.15, H - FT / 2 + 0.003), M['steel']); out.append(pl)
    n = int(W / P) - 1
    pr = box('Finger', (FW, LF, FT), (-W / 2 + P / 2 + xoff, ybase + sign * LF / 2, H - FT / 2 + 0.003), M['steel'], bevel=0.008)
    ar = pr.modifiers.new('arr', 'ARRAY'); ar.count = n; ar.use_relative_offset = False; ar.use_constant_offset = True
    ar.constant_offset_displace = (P, 0, 0); out.append(pr)
    bl = cyl('Bolt', 0.022, 0.012, (-W / 2 + 0.2, ybase - sign * 0.18, H + 0.004), M['bolt'], verts=6)
    ab = bl.modifiers.new('arr', 'ARRAY'); ab.count = int((W - 0.4) / 0.45); ab.use_relative_offset = False; ab.use_constant_offset = True
    ab.constant_offset_displace = (0.45, 0, 0); out.append(bl)
    return out

def pier(M, y, ground=0.0, cap_w=None):
    out = []
    zc = H - 0.34 - 1.3 - 0.06        # bottom of the girders
    out.append(box('PierCap', (cap_w or W * 0.9, 1.9, 1.3), (0, y, zc - 0.12 - 0.65), M['conc2'], bevel=0.04))
    for x in (-4.2, -1.4, 1.4, 4.2):
        for dy in (-0.45, 0.45):
            out.append(box('Bearing', (0.55, 0.4, 0.12), (x, y + dy, zc - 0.06), M['rub']))
    hcol = zc - 0.12 - 1.3 - ground
    for x in (-3.0, 3.0):
        out.append(cyl('Column', 0.8, hcol, (x, y, ground + hcol / 2), M['conc2'], verts=48))
    return out

def bridge(M, joints, y0=-60.0, y1=300.0, g=0.5, kind='finger', piers=True, ground=0.0):
    """Spans between joints (list of y). Returns list of span groups (empties) so a span can be moved."""
    cuts = [y0] + list(joints) + [y1]; groups = []
    for i in range(len(cuts) - 1):
        a = cuts[i] + (g / 2 if i > 0 else 0); b = cuts[i + 1] - (g / 2 if i < len(cuts) - 2 else 0)
        objs = span(M, a, b)
        if kind == 'finger':
            if i > 0: objs += finger_side(M, a, -1, P / 2)
            if i < len(cuts) - 2: objs += finger_side(M, b, +1, 0.0)
        groups.append(group(objs, 'Span%d' % i))
    for y in joints: box('JointPit', (W, g + 0.1, 0.4), (0, y, H - FT - 0.24), M['dark'])
    if piers:
        for y in joints: pier(M, y, ground)
    return groups

def ground_scene(M, river=True, z=0.0):
    if river: plane('River', 1200, 1200, (0, 100, z + 0.2), M['water'])
    gm, _ = mat_textured('Grass', ['sparse_grass'], 0.08, (0.18, 0.26, 0.09), rough=(0.85, 1.0), tint=(0.8, 0.9, 0.7))
    if river:
        for s in (-1, 1): plane('Bank', 600, 1200, (s * 360, 100, z + 0.25), gm)
    else:
        plane('Ground', 600, 600, (0, 100, z), gm)

def tire(M, loc=(0, 0, 0), r=0.34, w=0.23, name='Wheel'):
    rig = bpy.data.objects.new(name, None); link(rig); rig.location = loc
    rm = M.get('tire') or mat_rubber(); M['tire'] = rm
    alu = M.get('alu') or mat_simple('Alu', (0.72, 0.73, 0.75), 0.25, 1.0)[0]; M['alu'] = alu
    rot = (0, math.radians(90), 0)
    parts = [cyl('Casing', r - 0.01, w, (0, 0, 0), rm, rot=rot, verts=96, bevel=0.05)]
    for k in range(3):
        parts.append(cyl('Rib', r, w * 0.24, (-w * 0.32 + k * w * 0.32, 0, 0), rm, rot=rot, verts=96, bevel=0.004))
    parts.append(cyl('Rim', r * 0.62, 0.02, (w * 0.49, 0, 0), alu, rot=rot, verts=64, bevel=0.006))
    for k in range(5):
        a = k * 2 * math.pi / 5
        parts.append(box('Spoke', (0.02, 0.05, r * 0.5), (w * 0.51, math.cos(a) * r * 0.3, math.sin(a) * r * 0.3), alu, rot=(-a + math.pi / 2, 0, 0)))
    parts.append(cyl('Hub', r * 0.13, 0.04, (w * 0.52, 0, 0), alu, rot=rot, verts=32))
    for o in parts: o.parent = rig
    return rig

def car(M, x, ypts, face=-1, col=(0.08, 0.09, 0.1), on=True, strength=700, bumps=()):
    """car_lights() car driving along Y; ypts = [(t, y_center)], face -1 = toward -Y. bumps: times of a small dip."""
    g = car_lights((0, 0, 0), on=on, strength=strength, color=col)
    keep = []
    for o in g:
        if o.name.startswith('Wheel'):
            loc = o.location.copy(); bpy.data.objects.remove(o, do_unlink=True)
            t = tire(M, (loc.x, loc.y, 0.34), name='CarWheel')
            if loc.x < 0: t.rotation_euler = (0, 0, math.pi)
            keep.append(t)
        else: keep.append(o)
    g = keep
    rig = parent_all(g, 'Car'); rig.rotation_euler = (0, 0, math.pi if face < 0 else 0)
    key(rig, 'location', [(t, Vector((x, y, H))) for t, y in ypts], interp='LINEAR')
    y0 = ypts[0][1]
    for o in g:
        if o.name.startswith('CarWheel'):
            sg = 1 if abs(o.rotation_euler.z) > 1 else -1
            key(o, 'rotation_euler', [(t, Vector((sg * abs(y - y0) / 0.34, 0, o.rotation_euler.z))) for t, y in ypts], interp='LINEAR')
    return rig

def rain(cam, tgt, dists=(2.5, 6, 14), strength=0.5, d=4.0):
    cam, tgt = Vector(cam), Vector(tgt); fw = (tgt - cam); fw.z = 0; fw.normalize()
    yaw = math.atan2(fw.y, fw.x) - math.pi / 2
    for i, k in enumerate(dists):
        c = cam + fw * k
        m = mat_rain('Rain%d' % i, strength * (1.0 - 0.15 * i), speed=26 + 6 * i, dur=d)
        pl = plane('Rain', 1.4 * k + 2, 1.0 * k + 3, (0, 0, 0), m)
        pl.rotation_euler = (math.radians(90), 0, yaw); pl.location = (c.x, c.y, cam.z)
        pl.visible_shadow = False
        try: pl.visible_glossy = False
        except Exception: pass

def studio(strength=0.35, floor=True):
    world_hdri('studio_small_09', strength, 0, 'studio')
    if floor:
        fm, _ = mat_simple('Backdrop', (0.05, 0.055, 0.06), 0.6)
        plane('Floor', 40, 40, (0, 0, -0.5), fm)
    light('AREA', (-2.0, -2.5, 3.5), 650, (1, 0.97, 0.92), 3.0, rot=(math.radians(38), 0, math.radians(-38)))
    light('AREA', (2.8, 1.5, 2.0), 220, (0.75, 0.85, 1.0), 2.0, rot=(math.radians(60), 0, math.radians(120)))

# ================================================================ shots
def S00(a, b):  # hook: one solid deck baking in the summer sun, a crack rips across it, a worker looks down at it
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DAY, 0.85, 2.4, 'day'); sun(2.6, 52, 200, (1, 0.94, 0.84), 1.2)
    ground_scene(M); bridge(M, [], y0=-60, y1=420, piers=False)
    for y in (60, 160, 260):
        pier(M, y)
    km, _ = mat_simple('Crack', (0.012, 0.011, 0.01), 0.9)
    random.seed(5); x = -W / 2; y = 3.2; k = 0
    while x < W / 2:
        seg = random.uniform(0.25, 0.5); ang = random.uniform(-0.5, 0.5)
        nx = x + seg * math.cos(ang); ny = y + seg * math.sin(ang) * 0.6
        c = box('Crack', (seg + 0.04, random.uniform(0.07, 0.11), 0.014), ((x + nx) / 2, (y + ny) / 2, H + 0.002), km, rot=(0, 0, math.atan2(ny - y, nx - x)))
        for sd in (-1, 1):
            lip = box('CrackLip', (seg + 0.04, 0.05, 0.03), ((x + nx) / 2, (y + ny) / 2 + sd * 0.07, H + 0.006), M['asph'], rot=(0, 0, math.atan2(ny - y, nx - x)))
            key(lip, 'scale', [(0, Vector((0.001, 1, 1))), (1.7 + k * 0.045, Vector((0.001, 1, 1))), (1.82 + k * 0.045, Vector((1, 1, 1)))])
        tb = 1.7 + k * 0.045
        key(c, 'scale', [(0, Vector((0.001, 1, 1))), (tb, Vector((0.001, 1, 1))), (tb + 0.12, Vector((1, 1, 1)))])
        x, y, k = nx, max(2.6, min(3.8, ny)), k + 1
    arm = person_at('Worker', (2.6, 5.2, H), (1.0, 3.2, H))
    pose(arm, 0.0, STANCES['relax']); look(arm, 0.0, 14); pose(arm, 2.2, STANCES['relax']); pose(arm, 2.9, STANCES['point_r']); pose(arm, d, STANCES['point_r'])
    camera([(0, (-1.0, -3.2, H + 0.9), (0.9, 4.0, H - 0.2)), (d, (-0.8, -2.4, H + 0.8), (0.9, 4.0, H - 0.25))], lens=24, fstop=4)

def S01(a, b):  # studio: a steel I-beam and a concrete beam heat up, glow and grow longer
    sc = new_scene(a, b); studio(0.3); d = dur(a, b); M = mats()
    sm, sp = mat_simple('HotSteel', (0.45, 0.46, 0.48), 0.32, 1.0, emit=(1.0, 0.32, 0.05), estr=0.0)
    cm, cp = mat_textured('HotConc', ['concrete_floor_02'], 1.5, (0.55, 0.55, 0.53))
    inp(cp, 'Emission Color', 'Emission').default_value = (1.0, 0.3, 0.05, 1)
    L = 2.4
    beam = [box('TopFl', (0.3, L, 0.03), (-0.35, 0, 0.27), sm), box('Web', (0.025, L, 0.24), (-0.35, 0, 0.14), sm), box('BotFl', (0.3, L, 0.03), (-0.35, 0, 0.015), sm)]
    cb = box('ConcBeam', (0.3, L, 0.3), (0.35, 0, 0.15), cm, bevel=0.01)
    for o in beam + [cb]: o.location.z -= 0.5
    gb = group(beam, 'Beam'); gb.location = (0, 0, 0)
    for o in (gb, cb):
        key(o, 'scale', [(0, Vector((1, 1, 1))), (0.4, Vector((1, 1, 1))), (d, Vector((1, 1.07, 1)))])
    key_socket(inp(sp, 'Emission Strength'), [(0, 0.0), (0.4, 0.0), (d, 1.6)])
    key_socket(inp(cp, 'Emission Strength'), [(0, 0.0), (0.4, 0.0), (d, 0.5)])
    am, _ = mat_emit('Arrow', (1, 1, 1), 5)
    for s in (-1, 1):
        ar = box('Arrow', (0.02, 0.22, 0.02), (0, s * (L / 2 + 0.25), -0.36), am); pop_in(ar, 0.8)
        tip = box('Head', (0.07, 0.07, 0.02), (0, s * (L / 2 + 0.37), -0.36), am, rot=(0, 0, math.radians(45))); pop_in(tip, 0.8)
    camera([(0, (2.2, -2.6, 0.75), (0, 0.1, -0.3)), (d, (2.0, -2.3, 0.7), (0, 0.1, -0.3))], lens=32, fstop=6)

def S02(a, b):  # golden hour, from the river bank: a long bridge; the far deck end slides; "8 INCHES" label
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DUSK, 0.7, 2.0, 'dusk'); sun(2.2, 9, 245, (1, 0.72, 0.48), 1.5)
    ground_scene(M)
    gs = bridge(M, [0, 45, 90, 135], y0=-80, y1=240, g=0.5, kind='none')
    for y in range(-60, 240, 30):
        car(M, -1.85 if (y // 30) % 2 else 1.85, [(0, y), (d, y + (-14 if (y // 30) % 2 else 14) * d)], face=-1 if (y // 30) % 2 else 1, strength=300)
    em, _ = mat_emit('Label', (1, 1, 1), 6); ym, _ = mat_emit('LabelY', (1, 0.82, 0.1), 7)
    t1 = None
    t1 = text('1,000 FT', (4, 42, H + 8.5), 3.4, em, rot=(math.radians(90), 0, math.radians(26))); pop_in(t1, 0.5)
    t2 = text('+ 8 INCHES', (4, 42, H + 4.6), 3.0, ym, rot=(math.radians(90), 0, math.radians(26))); pop_in(t2, 2.3)
    for o in (t1, t2):
        try: o.visible_glossy = False
        except Exception: pass
    camera([(0, (34, -22, 2.2), (0, 40, H + 3.0)), (d, (32, -19, 2.5), (0, 40, H + 3.0))], lens=24, fstop=None)

def S03(a, b):  # the road is cut into pieces: a gap opens between two deck segments, a worker points at it
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DAY, 0.8, 1.0, 'day'); sun(2.2, 40, 220)
    ground_scene(M)
    gs = bridge(M, [0.0], y0=-80, y1=200, g=0.02, kind='none')
    key(gs[1], 'location', [(0, Vector((0, 0, 0))), (0.4, Vector((0, 0, 0))), (1.6, Vector((0, 0.5, 0)))])
    zm, _ = mat_emit('CutLine', (1, 0.85, 0.25), 0.0)
    arm = person_at('Worker', (3.6, 1.4, H), (0.5, 0.2, H))
    pose(arm, 0.0, STANCES['relax']); look(arm, 0.0, 18); pose(arm, 1.0, STANCES['relax']); pose(arm, 1.7, STANCES['point_r']); pose(arm, d, STANCES['point_r'])
    camera([(0, (-2.0, -4.0, H + 1.9), (0.8, 0.4, H + 0.4)), (d, (-1.8, -3.5, H + 1.75), (0.8, 0.4, H + 0.4))], lens=28, fstop=5)

def S04(a, b):  # winter: the deck has shrunk, the gap is wide, a car tire rolls up and drops into its edge
    sc = new_scene(a, b); d = dur(a, b); M = mats(cold=True)
    world_hdri(SNOW, 0.9, 0.5, 'overcast'); sun(0.9, 18, 200, (0.85, 0.9, 1.0), 4)
    ground_scene(M, river=False, z=H - 30)
    G = 0.36
    bridge(M, [0.0], y0=-80, y1=200, g=G, kind='none')
    snm, _ = mat_simple('Snow', (0.9, 0.92, 0.95), 0.6, sss=0.2)
    random.seed(4)
    for i in range(26):
        y = random.uniform(-14, 14); s = random.choice((-1, 1))
        sphere('SnowPile', random.uniform(0.25, 0.5), (s * (W / 2 - 0.15), y, H), snm, sub=3).scale = (1.2, 2.5, 0.4)
    # a car creeps up to the wide winter gap; its front wheel reaches the edge and dips
    def yy(t): return -3.6 + 3.55 * min(1.0, t / 2.6)
    ts_ = [0, 0.8, 1.6, 2.2, 2.6, d]
    rig = car(M, -1.85, [(t, yy(t) - 1.45 - G / 2) for t in ts_], face=1, col=(0.3, 0.02, 0.02), on=False, strength=0)
    key(rig, 'rotation_euler', [(0, Vector((0, 0, 0))), (2.5, Vector((0, 0, 0))), (2.8, Vector((math.radians(-1.0), 0, 0))), (d, Vector((math.radians(-1.0), 0, 0)))])
    camera([(0, (0.6, 2.3, H + 1.0), (-1.4, -0.4, H + 0.2)), (d, (0.5, 2.1, H + 0.95), (-1.4, -0.4, H + 0.2))], lens=28, fstop=4)

def S05(a, b):  # close-up of a finger joint: steel teeth mesh and slide apart, then a tire rolls smoothly across
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DAY, 0.75, 3.0, 'day'); sun(2.4, 30, 160, (1, 0.93, 0.84), 1.2)
    ground_scene(M)
    gs = bridge(M, [0.0], y0=-60, y1=200, g=0.44, kind='finger')
    key(gs[1], 'location', [(t, Vector((0, 0.08 * math.sin(t * 2.2), 0))) for t in [i * d / 12 for i in range(13)]])
    R = 0.34; tr = tire(M, (0, 0, 0), r=R, name='Tire')
    y0, y1 = -3.5, 3.0; t0 = 2.4
    key(tr, 'location', [(0, Vector((-0.6, y0, H + R))), (t0, Vector((-0.6, y0, H + R))), (d, Vector((-0.6, y1, H + R)))], interp='LINEAR')
    key(tr, 'rotation_euler', [(0, Vector((0, 0, 0))), (t0, Vector((0, 0, 0))), (d, Vector((-(y1 - y0) / R, 0, 0)))], interp='LINEAR')
    camera([(0, (1.1, -1.3, H + 0.45), (-0.1, 0.05, H)), (d, (0.95, -1.15, H + 0.42), (-0.1, 0.05, H))], lens=28, fstop=4)

def S06(a, b):  # question: dusk, a man on the bridge shoulder by a finger joint, cars crossing it with lights on
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DUSK, 0.55, 2.0, 'dusk'); sun(1.6, 5, 235, (1, 0.62, 0.38), 2)
    ground_scene(M)
    bridge(M, [0.0, 50.0], y0=-80, y1=260, g=0.44, kind='finger')
    st, _ = mat_simple('Pole', (0.4, 0.41, 0.42), 0.4, 0.7); lm, _ = mat_emit('Lamp', (1, 0.8, 0.5), 25)
    for y in range(-30, 260, 45):
        cyl('Pole', 0.09, 9, (W / 2 + 0.25, y, H + 0.95 + 4.5), st, verts=12); box('Arm', (2.2, 0.12, 0.12), (W / 2 - 0.85, y, H + 9.9), st)
        box('LampHead', (0.6, 0.25, 0.1), (W / 2 - 1.85, y, H + 9.85), lm)
    car(M, -1.85, [(0, 40), (d, 40 - 15 * d)], face=-1, strength=700)
    car(M, 1.85, [(0, 2), (d, 2 + 14 * d)], face=1, col=(0.5, 0.52, 0.55), strength=500)
    arm = person_at('Man', (4.4, 1.6, H), (2.0, -4.0, H), outfit='casual')
    pose(arm, 0.0, STANCES['relax']); look(arm, 0.0, 8)
    camera([(0, (3.4, -5.0, H + 1.45), (3.4, 1.0, H + 0.9)), (d, (3.5, -4.4, H + 1.4), (3.4, 1.0, H + 0.9))], lens=30, fstop=3.2)

def S07(a, b):  # under the bridge: the deck span slides and shoves on the pier cap (red arrow), an inspector looks up
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(OVC, 0.9, 1.0, 'overcast'); sun(1.2, 30, 200, (0.95, 0.95, 1.0), 4)
    ground_scene(M, river=False)
    gs = bridge(M, [0.0, 45.0], y0=-80, y1=200, g=0.1, kind='none', ground=0.0)
    key(gs[0], 'location', [(0, Vector((0, 0, 0))), (0.6, Vector((0, 0, 0))), (2.2, Vector((0, 0.18, 0)))])
    rm, _ = mat_emit('Push', (1, 0.12, 0.05), 6)
    zc = H - 0.34 - 1.3
    ar = box('PushArrow', (0.12, 1.4, 0.12), (6.2, -1.6, zc - 0.5), rm); pop_in(ar, 1.0)
    tip = box('PushHead', (0.32, 0.32, 0.12), (6.2, -0.8, zc - 0.5), rm, rot=(0, 0, math.radians(45))); pop_in(tip, 1.0)
    arm = person_at('Inspector', (5.2, -6.5, 0), (2.0, 0.0, 0))
    pose(arm, 0.0, STANCES['relax']); look(arm, 0.0, -18); pose(arm, 1.2, STANCES['relax']); pose(arm, 2.0, STANCES['point_r']); pose(arm, d, STANCES['point_r'])
    camera([(0, (10.5, -13.0, 1.6), (2.5, -0.5, H - 3.0)), (d, (10.0, -12.2, 1.7), (2.5, -0.5, H - 3.0))], lens=24, fstop=None)

def S08(a, b):  # close-up: a laminated rubber-and-steel bearing under a girder shears as the girder slides
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(OVC, 0.6, 1.0, 'overcast')
    light('AREA', (-1.2, -1.5, 1.4), 120, (1, 0.97, 0.92), 1.2, rot=(math.radians(45), 0, math.radians(-40)))
    light('AREA', (1.5, -0.5, 0.6), 40, (0.75, 0.85, 1.0), 1.0, rot=(math.radians(70), 0, math.radians(110)))
    box('PierCap', (2.4, 1.6, 1.0), (0, 0, -0.5), M['conc2'], bevel=0.02)
    plane('Ground', 60, 60, (0, 0, -6), M['conc2'])
    n = 5; tr, ts = 0.04, 0.006; z = 0.0; layers = []
    box('SolePlateB', (0.62, 0.5, 0.025), (0, 0, 0.0125), M['steel']); z = 0.025
    for k in range(n):
        layers.append((box('Rub', (0.55, 0.42, tr), (0, 0, z + tr / 2), M['rub'], bevel=0.008), z + tr / 2)); z += tr
        if k < n - 1:
            layers.append((box('Shim', (0.53, 0.40, ts), (0, 0, z + ts / 2), M['steel']), z + ts / 2)); z += ts
    top = box('SolePlateT', (0.62, 0.5, 0.025), (0, 0, z + 0.0125), M['steel']); z += 0.025
    gird = [box('Flange', (0.9, 3.0, 0.05), (0, 0, z + 0.025), M['girder']), box('Web', (0.05, 3.0, 1.2), (0, 0, z + 0.05 + 0.6), M['girder'])]
    gg = group(gird + [top], 'Girder')
    D = 0.07; zt = z
    def sh(t): return D * math.sin(min(1.0, max(0.0, (t - 0.5) / 2.0)) * math.pi / 2)
    ts_ = [0, 0.5, 1.0, 1.5, 2.0, 2.5, d]
    key(gg, 'location', [(t, Vector((0, sh(t), 0))) for t in ts_])
    for o, zz in layers:
        key(o, 'location', [(t, Vector((0, sh(t) * zz / zt, zz))) for t in ts_])
    am, _ = mat_emit('Arrow', (1, 1, 1), 5)
    ar = box('Arrow', (0.015, 0.3, 0.015), (0.36, 0.25, zt + 0.12), am); pop_in(ar, 0.6)
    tip = box('Head', (0.05, 0.05, 0.015), (0.36, 0.42, zt + 0.12), am, rot=(0, 0, math.radians(45))); pop_in(tip, 0.6)
    camera([(0, (1.15, -1.05, 0.3), (0, 0.05, 0.17)), (d, (1.05, -0.95, 0.28), (0, 0.05, 0.17))], lens=40, fstop=5)

def S09(a, b):  # cut-away in rain: salty drops fall through the gap onto a rusty girder, then a rubber seal catches them
    sc = new_scene(a, b); studio(0.3, floor=False); d = dur(a, b); M = mats()
    bdm = mat_simple('Backdrop', (0.05, 0.055, 0.06), 0.6)[0]
    plane('Floor', 40, 40, (0, 0, -1.46), bdm)
    bd = plane('Wall', 40, 40, (-2.5, 0, 0), bdm); bd.rotation_euler = (0, math.radians(90), 0)
    rust, _ = mat_textured('Rust', ['rusty_metal_02'], 1.5, (0.35, 0.18, 0.08), rough=(0.6, 0.9))
    G = 0.12; L = 0.9
    for s in (-1, 1):
        box('Asph', (1.2, L, 0.06), (0, s * (G / 2 + L / 2), -0.03), M['asph'])
        box('Slab', (1.2, L, 0.22), (0, s * (G / 2 + L / 2), -0.06 - 0.11), M['conc'])
        box('EdgeRail', (1.2, 0.05, 0.09), (0, s * (G / 2 + 0.025), -0.045), M['steel'])
    box('Girder', (0.25, 2.2, 0.08), (0, 0, -0.62), rust)
    box('GirderWeb', (0.03, 2.2, 0.5), (0, 0, -0.91), rust)
    box('PierCapTop', (1.2, 0.8, 0.3), (0, 0, -1.31), M['conc2'])
    T = 2.1
    # rubber strip seal (a V of rubber between the rails), pops in at T
    seal = []
    for s in (-1, 1):
        o = box('Gland', (1.19, 0.085, 0.008), (0, s * 0.03, -0.04), M['rub'], rot=(s * math.radians(45), 0, 0)); seal.append(o)
    gs = group(seal, 'Seal')
    key(gs, 'scale', [(0, Vector((1, 0.001, 0.001))), (T, Vector((1, 0.001, 0.001))), (T + 0.3, Vector((1, 1, 1)))])
    wm, _ = mat_simple('Drop', (0.55, 0.75, 0.95), 0.05, emit=(0.4, 0.65, 1.0), estr=0.6, trans=0.4)
    random.seed(9)
    for i in range(70):
        x = random.uniform(-0.5, 0.5); tb = random.uniform(-0.3, d - 0.4)
        dr = sphere('Drop', 0.012, (x, 0, 0.6), wm, sub=2)
        if tb < T:     # through the open gap down to the girder, then splash flat
            y0 = random.uniform(-0.04, 0.04)
            key(dr, 'location', [(tb, Vector((x, y0, 0.7))), (tb + 0.55, Vector((x, y0, -0.57)))], interp='LINEAR')
            key(dr, 'scale', [(tb - 0.02, Vector((0.001, 0.001, 0.001))), (tb, Vector((1, 1, 1.6))), (tb + 0.55, Vector((1, 1, 1.6))), (tb + 0.62, Vector((2.4, 2.4, 0.3))), (tb + 0.9, Vector((0.001, 0.001, 0.001)))])
        else:          # caught by the seal
            key(dr, 'location', [(tb, Vector((x, 0, 0.7))), (tb + 0.4, Vector((x, 0, -0.065)))], interp='LINEAR')
            key(dr, 'scale', [(tb - 0.02, Vector((0.001, 0.001, 0.001))), (tb, Vector((1, 1, 1.6))), (tb + 0.4, Vector((1, 1, 1.6))), (tb + 0.47, Vector((2.2, 1.4, 0.3))), (tb + 0.8, Vector((0.001, 0.001, 0.001)))])
    pool = box('Pool', (1.15, 0.03, 0.01), (0, 0, -0.068), wm); pop_in(pool, T + 0.8)
    camera([(0, (2.0, -0.35, 0.0), (0, 0, -0.38)), (d, (1.85, -0.3, -0.02), (0, 0, -0.38))], lens=35, fstop=8)

def S10(a, b):  # dusk, camera at road level by a finger joint: a car thumps over it, front then back wheels
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DUSK, 0.5, 2.6, 'dusk'); sun(1.5, 4, 235, (1, 0.62, 0.38), 2)
    ground_scene(M)
    bridge(M, [0.0], y0=-80, y1=260, g=0.44, kind='finger')
    v = 8.0; tf = 0.32
    def cy(t): return 1.45 - v * (t - tf)
    car(M, -1.85, [(0, cy(0)), (d, cy(d))], face=-1, col=(0.12, 0.2, 0.36), strength=600)
    t2 = 1.9
    car(M, -1.85, [(0, 1.45 + v * (t2 - 0) * 1.0 + 0.0), (d, 1.45 - v * (d - t2))], face=-1, col=(0.55, 0.55, 0.56), strength=600)
    camera([(0, (-4.3, -2.6, H + 0.35), (-1.6, 1.2, H + 0.4)), (d, (-4.2, -2.4, H + 0.35), (-1.6, 1.2, H + 0.4))], lens=26, fstop=4)

def S11(a, b):  # golden hour finale: a man walks the bridge shoulder toward the joints, cars glide over them
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DUSK, 0.7, 2.0, 'dusk'); sun(2.0, 7, 215, (1, 0.7, 0.45), 1.5)
    ground_scene(M)
    bridge(M, [10.0, 50.0, 90.0], y0=-60, y1=300, g=0.44, kind='finger')
    for y in (130, 170, 210):
        pier(M, y)
    car(M, -1.85, [(0, 70), (d, 70 - 13 * d)], face=-1, strength=500)
    car(M, 1.85, [(0, 5), (d, 5 + 13 * d)], face=1, col=(0.6, 0.6, 0.62), strength=400)
    arm = person_at('Man', (4.0, 3.0, H), (4.0, 20.0, H), outfit='casual')
    if arm:
        key(arm, 'location', [(0, Vector((4.0, 3.0, H))), (d, Vector((4.0, 3.0 + 1.25 * d, H)))], interp='LINEAR')
        walk(arm, 0.0, d, step=0.55)
    camera([(0, (2.2, -3.0, H + 1.5), (2.0, 20.0, H + 1.2)), (d, (2.4, -4.6, H + 2.2), (2.0, 20.0, H + 1.0))], lens=28, fstop=5)

SHOTS = [S00, S01, S02, S03, S04, S05, S06, S07, S08, S09, S10, S11]
