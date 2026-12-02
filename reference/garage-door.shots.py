# Shots for "Your Garage Door Weighs 200 Pounds" (sectional door + torsion spring + opener + photo eyes).
# Z up, metres. House front wall face at y = 0 (wall y 0..0.2), garage inside is +Y, driveway/street is -Y.
# The door runs on a path: straight up at y = YD, a quarter curve (radius R), then flat under the ceiling.

def dur(a, b): return (b - a) / FPS

DAY = 'kloofendal_48d_partly_cloudy_puresky'
OVC = 'kloofendal_overcast_puresky'
DUSK = 'qwantani_dusk_2_puresky'

W = 4.88            # 16 ft door
H = 2.13            # 7 ft door
NS = 4              # sections
PH = H / NS
YD = 0.26           # door plane (just inside the wall)
R = 0.38            # track curve radius
TH = 0.045          # door thickness
ZS = H + R + 0.12   # torsion shaft height
YS = YD + 0.10      # torsion shaft y
RD = 0.055          # cable drum radius
XT = W / 2 + 0.035  # track x
ZR = 2.72           # opener rail height
CEIL = 2.98
ARC = math.pi * R / 2
EX = XT + 0.1       # photo eye x

def path_pt(p):
    if p <= H: return Vector((0, YD, p))
    q = p - H
    if q <= ARC:
        th = q / R; return Vector((0, YD + R - R * math.cos(th), H + R * math.sin(th)))
    return Vector((0, YD + R + (q - ARC), H + R))

def smooth(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def sched_val(sched, t):
    if t <= sched[0][0]: return sched[0][1]
    for (t0, v0), (t1, v1) in zip(sched, sched[1:]):
        if t <= t1: return v0 + (v1 - v0) * smooth((t - t0) / max(1e-6, t1 - t0))
    return sched[-1][1]

# ---------------------------------------------------------------- materials
def mats():
    M = dict(
        door=mat_simple('DoorWhite', (0.82, 0.82, 0.8), 0.38, 0.1, coat=0.25)[0],
        steel=mat_simple('Galv', (0.6, 0.61, 0.63), 0.3, 0.9)[0],
        dark=mat_simple('DarkSteel', (0.05, 0.05, 0.055), 0.45, 0.8)[0],
        rubber=mat_simple('Rubber', (0.02, 0.02, 0.022), 0.75)[0],
        nylon=mat_simple('Nylon', (0.85, 0.85, 0.82), 0.35, emit=(1.0, 0.75, 0.15), estr=0.0)[0],
        cable=mat_simple('Cable', (0.5, 0.5, 0.52), 0.35, 0.9)[0],
        wall=mat_simple('Drywall', (0.52, 0.51, 0.48), 0.88)[0],
        trim=mat_simple('Trim', (0.9, 0.9, 0.88), 0.5)[0],
        roof=mat_textured('Shingles', [], 3.0, (0.12, 0.12, 0.13), rough=(0.75, 0.95), bump=0.9)[0],
        brick=mat_textured('Brick', ['red_brick_03', 'brick_wall_001'], 0.55, (0.45, 0.2, 0.15))[0],
        floor=mat_textured('GarageFloor', ['concrete_floor_02'], 0.35, (0.5, 0.5, 0.48), rough=(0.4, 0.8), tint=(0.62, 0.66, 0.72))[0],
        drive=mat_textured('Driveway', ['concrete_pavement'], 0.4, (0.55, 0.55, 0.53), rough=(0.6, 0.9))[0],
        grass=mat_textured('Lawn', ['sparse_grass'], 0.3, (0.18, 0.26, 0.09), rough=(0.85, 1.0), tint=(0.75, 0.95, 0.65))[0],
        asph=mat_textured('Street', ['asphalt_02'], 0.3, (0.16, 0.16, 0.165))[0],
        ply=mat_textured('Shelf', ['plywood'], 0.6, (0.6, 0.45, 0.3))[0],
        motor=mat_simple('OpenerBody', (0.8, 0.8, 0.78), 0.45)[0],
    )
    sm, sp = mat_simple('Spring', (0.07, 0.07, 0.075), 0.32, 1.0, emit=(1.0, 0.45, 0.06), estr=0.0)
    M['spring'] = sm; M['spring_p'] = sp
    return M

def stick(name, r, mat, verts=12):
    """unit-length cylinder along local +Z starting at its origin (scale z = length)"""
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=1.0, location=(0, 0, 0.5), vertices=verts)
    o = bpy.context.active_object; o.name = name
    me = o.data
    for v in me.vertices: v.co.z += 0.5   # base at z = 0 in local space after we reset location
    o.location = (0, 0, 0)
    if mat: me.materials.append(mat)
    bpy.ops.object.shade_smooth(); return o

def place_stick(o, p0, p1):
    v = Vector(p1) - Vector(p0); o.location = Vector(p0)
    o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); o.scale = (1, 1, max(1e-4, v.length))

def key_stick(o, p0, p1, t):
    place_stick(o, p0, p1)
    for pth in ('location', 'rotation_euler', 'scale'): o.keyframe_insert(pth, frame=F(t))

def text(body, loc, size, mat, rot=(math.radians(90), 0, 0)):
    bpy.ops.object.text_add(location=loc, rotation=rot); t = bpy.context.active_object
    t.data.body = body; t.data.size = size; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'; t.data.extrude = 0.004
    t.data.materials.append(mat); return t

def person_at(name, loc, face_to, outfit='casual', stance='relax'):
    v = Vector(face_to) - Vector(loc); th = math.atan2(v.x, -v.y)
    return person(name, loc=loc, rot_z=th, outfit=outfit, stance=stance)

# ---------------------------------------------------------------- house
def house(M, inside=True, outside=True, dusk=False):
    WT = 0.2
    # front wall with the garage opening
    box('WallL', (5.0, WT, 3.1), (-W / 2 - 2.5, WT / 2, 1.55), M['brick'])
    box('WallR', (2.2, WT, 3.1), (W / 2 + 1.1, WT / 2, 1.55), M['brick'])
    box('Header', (W, WT, 3.1 - H), (0, WT / 2, H + (3.1 - H) / 2), M['brick'])
    # white trim around the opening (outside)
    for s in (-1, 1): box('Jamb', (0.12, 0.05, H + 0.12), (s * (W / 2 + 0.06), -0.02, (H + 0.12) / 2), M['trim'])
    box('TrimTop', (W + 0.24, 0.05, 0.12), (0, -0.02, H + 0.06), M['trim'])
    # weatherstrip along the bottom of the opening
    if outside:
        # roof: eave over the garage + gable
        rf = box('Roof', (15.5, 4.6, 0.12), (-1.6, 1.75, 4.05), M['roof'], rot=(math.radians(24), 0, 0))
        box('Fascia', (15.5, 0.06, 0.22), (-1.6, -0.36, 3.02), M['trim'])
        box('Soffit', (15.5, 0.5, 0.03), (-1.6, -0.12, 3.06), M['trim'])
        # the living part of the house to the left: a window and the front door
        win, wp = mat_emit('WinGlow', (1, 0.78, 0.48), 3.0 if dusk else 0.0)
        gl, _ = mat_simple('WinGlass', (0.03, 0.035, 0.04), 0.05, coat=1.0)
        for x in (-4.4, -6.6):
            box('Win', (1.1, 0.04, 1.3), (x, -0.01, 1.55), win if dusk else gl)
            box('WinTrim', (1.26, 0.05, 1.46), (x, 0.0, 1.55), M['trim'])
        # wall lamps beside the garage
        lm, _ = mat_emit('Sconce', (1, 0.8, 0.5), 25 if dusk else 0.5)
        for s in (-1, 1):
            x = s * (W / 2 + 0.55)
            box('SconceBack', (0.14, 0.05, 0.3), (x, -0.03, 2.0), M['dark'])
            box('SconceGlass', (0.1, 0.1, 0.18), (x, -0.1, 2.0), lm)
            if dusk:
                l = light('POINT', (x, -0.25, 2.0), 60, (1, 0.75, 0.45), 0.1)
                try: l.visible_glossy = False
                except Exception: pass
        # driveway, lawn, street
        plane('Driveway', W + 1.2, 9.0, (0, -4.5, -0.005), M['drive'])
        for s in (-1, 1): plane('Lawn', 14, 9.0, (s * (W / 2 + 0.6 + 7), -4.5, -0.01), M['grass'])
        plane('Street', 40, 8, (0, -13, -0.02), M['asph'])
        box('Curb', (40, 0.2, 0.12), (0, -9.05, 0.0), M['trim'])
        # far houses across the street (silhouettes, for depth)
        for i, x in enumerate((-12, -3, 7, 16)):
            box('FarHouse', (7, 6, 4.5), (x, -24, 2.25), M['brick'])
            box('FarRoof', (7.6, 6.6, 0.2), (x, -24, 4.7), M['roof'])
    if inside:
        box('SideL', (WT, 6.6, CEIL), (-3.3, 3.4, CEIL / 2), M['wall'])
        box('SideR', (WT, 6.6, CEIL), (3.3, 3.4, CEIL / 2), M['wall'])
        box('Back', (6.8, WT, CEIL), (0, 6.6, CEIL / 2), M['wall'])
        box('Ceiling', (6.8, 6.6, 0.1), (0, 3.4, CEIL + 0.05), M['wall'])
        for sg in (-1, 1): box('CladIn', (3.3 - W / 2, 0.02, CEIL), (sg * (W / 2 + (3.3 - W / 2) / 2), WT + 0.011, CEIL / 2), M['wall'])
        box('HeaderIn', (W, 0.02, 3.1 - H), (0, WT + 0.011, H + (3.1 - H) / 2), M['wall'])
        plane('Floor', 6.6, 6.6, (0, 3.4, 0.0), M['floor'])
        # shelving + bins along the right wall, a workbench at the back
        for z in (0.4, 1.1, 1.8): box('Shelf', (0.5, 2.2, 0.03), (2.95, 3.6, z), M['ply'])
        for k, (y, c) in enumerate(((2.9, (0.1, 0.2, 0.5)), (3.5, (0.5, 0.08, 0.05)), (4.1, (0.12, 0.3, 0.12)))):
            box('Bin', (0.42, 0.5, 0.3), (2.95, y, 0.57), mat_simple('Bin%d' % k, c, 0.45)[0], bevel=0.02)
        box('Bench', (2.2, 0.7, 0.9), (-0.8, 6.15, 0.45), M['ply'])
        # ceiling light
        cm, _ = mat_emit('CeilLamp', (1, 0.95, 0.85), 12)
        box('CeilLampPanel', (1.2, 0.3, 0.03), (0, 4.6, CEIL - 0.02), cm)
        l = light('AREA', (0, 4.6, CEIL - 0.08), 150, (1, 0.94, 0.84), 1.2, rot=(0, 0, 0))
        try: l.visible_glossy = False
        except Exception: pass

# ---------------------------------------------------------------- door hardware
def door(M, slab=False):
    """Returns dict with the door sections (each an empty with children) and the hardware."""
    D = {}
    secs = []
    if slab:
        e = bpy.data.objects.new('SlabPivot', None); link(e); e.location = (-W / 2, YD, 0)
        s = box('Slab', (W, 0.06, H), (W / 2, 0, H / 2), M['door'], bevel=0.01)
        s.parent = e
        for k in range(5):   # long shallow grooves so it reads as one big steel door
            g = box('Groove', (W - 0.3, 0.012, 0.02), (W / 2, -0.033, 0.3 + k * 0.38), M['door']); g.parent = e
        D['slab'] = e; return D
    pw = (W - 0.12 - 7 * 0.08) / 8
    for i in range(NS):
        e = bpy.data.objects.new('Sec%d' % i, None); link(e)
        parts = [box('SecSlab', (W, TH, PH - 0.008), (0, 0, 0), M['door'], bevel=0.006, segs=2)]
        for k in range(8):   # raised short panels on the outside face (-Y)
            x = -W / 2 + 0.06 + pw / 2 + k * (pw + 0.08)
            parts.append(box('Panel', (pw, 0.016, PH * 0.6), (x, -TH / 2 - 0.006, 0), M['door'], bevel=0.008, segs=2))
        for x in (-W / 2 + 0.25, 0.0, W / 2 - 0.25):   # hinges on the inside face
            parts.append(box('Hinge', (0.09, 0.012, 0.12), (x, TH / 2 + 0.006, -PH / 2 + 0.03), M['steel']))
        rollers = []
        for s in (-1, 1):
            parts.append(box('Stile', (0.05, 0.03, PH - 0.02), (s * (W / 2 - 0.03), TH / 2 + 0.015, 0), M['steel']))
            st = cyl('RollerStem', 0.006, 0.07, (s * (W / 2 + 0.0), 0, -PH / 2 + 0.06), M['steel'], rot=(0, math.radians(90), 0), verts=8)
            ro = cyl('Roller', 0.024, 0.016, (s * XT, 0, -PH / 2 + 0.06), M['nylon'], rot=(0, math.radians(90), 0), verts=20)
            parts += [st, ro]; rollers.append(ro)
        if i == 0:
            parts.append(box('BottomSeal', (W, 0.05, 0.02), (0, 0, -PH / 2 - 0.004), M['rubber']))
            for s in (-1, 1): parts.append(box('BottomBracket', (0.06, 0.03, 0.12), (s * (W / 2 - 0.04), TH / 2 + 0.02, -PH / 2 + 0.07), M['steel']))
            parts.append(box('Handle', (0.16, 0.03, 0.03), (0.0, TH / 2 + 0.03, -PH / 2 + 0.32), M['dark']))
        if i == NS - 1:
            parts.append(box('TopBracket', (0.1, 0.05, 0.08), (0, TH / 2 + 0.03, PH / 2 - 0.06), M['steel']))
            for s in (-1, 1):
                ro = cyl('TopRoller', 0.024, 0.016, (s * XT, 0, PH / 2 - 0.04), M['nylon'], rot=(0, math.radians(90), 0), verts=20); parts.append(ro)
        for p in parts: p.parent = e
        secs.append(e)
    D['secs'] = secs
    # tracks: vertical, curve, horizontal (both sides)
    for s in (-1, 1):
        ps = [0.0, H * 0.5, H] + [H + ARC * j / 8 for j in range(1, 9)] + [H + ARC + 1.6, H + ARC + 3.2]
        for p0, p1 in zip(ps, ps[1:]):
            a, b = path_pt(p0), path_pt(p1); c = (a + b) / 2; v = b - a
            tr = box('Track', (0.012, 0.07, v.length + 0.004), (0, 0, 0), M['steel'])
            tr.location = (s * (XT + 0.018), c.y, c.z); tr.rotation_euler = (math.atan2(-v.y, v.z), 0, 0)
            tr2 = box('TrackLip', (0.045, 0.012, v.length + 0.004), (0, 0, 0), M['steel'])
            tr2.rotation_euler = (math.atan2(-v.y, v.z), 0, 0)
            tr2.location = (s * (XT + 0.0), c.y, c.z)
        # hanger from the ceiling at the back end of the horizontal track
        e2 = path_pt(H + ARC + 3.1); box('Hanger', (0.03, 0.03, CEIL - e2.z), (s * (XT + 0.02), e2.y, (CEIL + e2.z) / 2), M['steel'])
        box('JambBracket', (0.03, 0.12, 0.04), (s * (XT + 0.03), YD - 0.02, 0.9), M['steel'])
    # torsion shaft, springs, drums, bearing plates, centre bracket
    sh = cyl('Shaft', 0.0125, W + 0.24, (0, YS, ZS), M['steel'], rot=(0, math.radians(90), 0), verts=16)
    box('CenterBracket', (0.12, YS - 0.2, 0.16), (0, (YS + 0.2) / 2, ZS), M['steel'])
    for s in (-1, 1): box('EndPlate', (0.012, YS - 0.18, 0.12), (s * (XT + 0.06), (YS + 0.2) / 2, ZS), M['steel'])
    springs = []
    for s in (-1, 1):
        cu = bpy.data.curves.new('Helix', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0034; cu.bevel_resolution = 2
        sp = cu.splines.new('POLY'); turns = 70; per = 14; Ls = 0.72; rr = 0.046
        N = turns * per; sp.points.add(N)
        for j in range(N + 1):
            a = 2 * math.pi * j / per; x = Ls * j / N - Ls / 2
            sp.points[j].co = (x, rr * math.cos(a), rr * math.sin(a), 1)
        o = bpy.data.objects.new('Spring', cu); link(o); cu.materials.append(M['spring'])
        o.location = (s * (0.1 + Ls / 2 + 0.04), YS, ZS); springs.append(o)
        for xx in (s * 0.12, s * (0.1 + Ls + 0.1)):   # winding cone + stationary cone
            cyl('Cone', 0.05, 0.06, (xx, YS, ZS), M['dark'], rot=(0, math.radians(90), 0), verts=16)
    D['springs'] = springs
    drums, cables = [], []
    for s in (-1, 1):
        dr = cyl('Drum', RD, 0.075, (s * (XT + 0.0), YS, ZS), M['steel'], rot=(0, math.radians(90), 0), verts=24)
        bpy.context.view_layer.objects.active = dr; dr.select_set(True)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
        # groove marks so the turning shows
        for k in range(4):
            g = box('DrumMark', (0.078, 0.006, 0.02), (0, 0, 0), M['dark']); g.parent = dr
            a = k * math.pi / 2; g.location = (0, (RD + 0.001) * math.cos(a), (RD + 0.001) * math.sin(a)); g.rotation_euler = (a, 0, 0)
        drums.append(dr)
        c = stick('LiftCable', 0.004, M['cable'], 8); cables.append(c)
    D['drums'] = drums; D['cables'] = cables; D['shaft'] = sh
    return D

def opener(M, light_on=True):
    O = {}
    box('Rail', (0.035, 3.3, 0.035), (0, 0.3 + 1.65, ZR), M['steel'])
    box('HeaderBracket', (0.1, 0.06, 0.12), (0, 0.24, ZR), M['steel'])
    mo = box('Opener', (0.34, 0.46, 0.18), (0, 3.75, ZR - 0.02), M['motor'], bevel=0.02)
    lm, lp = mat_emit('OpenerLight', (1, 0.92, 0.75), 6.0 if light_on else 0.0)
    box('OpenerLens', (0.26, 0.18, 0.02), (0, 3.75, ZR - 0.115), lm)
    for x in (-0.35, 0.35):
        box('Strap', (0.03, 0.03, CEIL - ZR), (x * 0.5, 3.75, (CEIL + ZR) / 2), M['steel'])
    if light_on:
        l = light('POINT', (0, 3.75, ZR - 0.25), 40, (1, 0.9, 0.7), 0.1)
        try: l.visible_glossy = False
        except Exception: pass
    O['trolley'] = box('Trolley', (0.07, 0.16, 0.06), (0, 0.6, ZR - 0.04), M['dark'])
    O['arm'] = stick('OpenerArm', 0.012, M['steel'], 8)
    O['chain'] = box('Chain', (0.012, 3.3, 0.012), (0.03, 1.95, ZR + 0.022), M['dark'])
    return O

def photo_eyes(M):
    E = {}
    for s in (-1, 1):
        x = s * EX
        box('EyeMount', (0.02, 0.08, 0.16), (x + s * 0.04, YD + 0.06, 0.12), M['steel'])
        box('EyeBody', (0.06, 0.07, 0.06), (x, YD + 0.06, 0.15), M['motor'], bevel=0.008)
        cyl('EyeLens', 0.014, 0.02, (x - s * 0.035, YD + 0.06, 0.15), M['dark'], rot=(0, math.radians(90), 0), verts=16)
    rm, rp = mat_emit('LedAmber', (1.0, 0.45, 0.05), 25)
    gm, gp = mat_emit('LedGreen', (0.1, 1.0, 0.25), 25)
    sphere('LedL', 0.007, (-EX, YD + 0.022, 0.19), rm, sub=2)
    sphere('LedR', 0.007, (EX, YD + 0.022, 0.19), gm, sub=2)
    E['green'] = gp
    bm, bp = mat_emit('Beam', (1.0, 0.08, 0.04), 0.0)
    beam = stick('Beam', 0.0035, bm, 8); place_stick(beam, (-(EX - 0.045), YD + 0.06, 0.15), ((EX - 0.045), YD + 0.06, 0.15))
    E['beam'] = beam; E['beam_p'] = bp
    return E

def run_door(D, sched, d, O=None, step=2, glow=None):
    """Animate everything that follows the door travel s(t) (s = metres of travel along the track)."""
    s_max = 1.85
    n = int(d * FPS) + 1
    for f in list(range(0, n, step)) + [n - 1]:
        t = f / FPS; s = sched_val(sched, t)
        for i, e in enumerate(D['secs']):
            b = path_pt(s + i * PH); tp = path_pt(s + (i + 1) * PH); c = (b + tp) / 2; v = tp - b
            e.location = c; e.rotation_euler = (math.atan2(-v.y, v.z), 0, 0)
            e.keyframe_insert('location', frame=F(t)); e.keyframe_insert('rotation_euler', frame=F(t))
        bz = path_pt(s).z
        for k, sg in enumerate((-1, 1)):
            x = sg * (W / 2 + 0.02)
            key_stick(D['cables'][k], (x, YS - RD, ZS), (x, YD + TH / 2 + 0.02, bz + 0.05), t)
            D['drums'][k].rotation_euler = (s / RD, 0, 0); D['drums'][k].keyframe_insert('rotation_euler', frame=F(t))
            D['springs'][k].rotation_euler = (sg * s * 2.2, 0, 0); D['springs'][k].keyframe_insert('rotation_euler', frame=F(t))
        if glow is not None:
            g = glow * max(0.0, 1.0 - s / s_max) ** 1.5
            sp = D['spring_p']; inp(sp, 'Emission Strength').default_value = g; inp(sp, 'Emission Strength').keyframe_insert('default_value', frame=F(t))
        if O:
            top = path_pt(s + NS * PH) + Vector((0, 0.0, 0))
            ty = max(0.62, top.y + 0.42)
            O['trolley'].location = (0, ty, ZR - 0.04); O['trolley'].keyframe_insert('location', frame=F(t))
            key_stick(O['arm'], (0, ty, ZR - 0.07), (0, top.y + 0.04, top.z - 0.08 if s < 0.2 else top.z - 0.02), t)
    objs = D['secs'] + D['cables'] + D['drums'] + D['springs'] + ([O['trolley'], O['arm']] if O else [])
    for o in objs:
        if o.animation_data and o.animation_data.action:
            for fc in fcurves_of(o.animation_data.action):
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

def build(M, sched, d, outside=True, inside=True, dusk=False, glow=None, op=True, eyes=True, light_on=True):
    house(M, inside=inside, outside=outside, dusk=dusk)
    D = door(M); D['spring_p'] = M['spring_p']
    O = opener(M, light_on) if op else None
    E = photo_eyes(M) if eyes else None
    run_door(D, sched, d, O, glow=glow)
    return D, O, E

def look(arm, t, deg): pose(arm, t, {'neck01': (deg, 0, 0)})

# ================================================================ shots
def S00(a, b):  # hook: sunny morning, brick house, a man lifts the big white two-car door with one raised hand; it glides up
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DAY, 0.8, 2.4, 'day'); sun(2.2, 32, 205, (1, 0.95, 0.86), 1.5)
    D, O, E = build(M, [(0, 0.0), (1.3, 0.0), (4.6, 1.35)], d, glow=None)
    arm = person_at('Owner', (0.9, -0.45, 0), (0.9, 1.0, 1.0), outfit='casual')
    pose(arm, 0.0, STANCES['work_low']); pose(arm, 1.0, STANCES['work_low'])
    pose(arm, 2.6, {'spine02': (5, 0, 0), 'upperarm01.L': (0, 0, -55), 'upperarm01.R': (60, 0, 25), 'lowerarm01.R': (25, 0, 0), 'lowerarm01.L': (10, 0, 0)})
    pose(arm, d, {'spine02': (0, 0, 0), 'upperarm01.L': (0, 0, -55), 'upperarm01.R': (80, 0, 28), 'lowerarm01.R': (8, 0, 0), 'lowerarm01.L': (10, 0, 0)})
    camera([(0, (-2.6, -5.6, 0.75), (0.3, 0.0, 1.15)), (d, (-2.2, -4.8, 0.8), (0.4, 0.0, 1.2))], lens=26, fstop=4.0)

def S01(a, b):  # one solid slab door hinged at the side swings out over the driveway and shudders to a stop
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DAY, 0.8, 2.4, 'day'); sun(2.2, 32, 205, (1, 0.95, 0.86), 1.5)
    house(M, inside=True, outside=True)
    D = door(M, slab=True); e = D['slab']
    key(e, 'rotation_euler', [(0, Vector((0, 0, 0))), (0.5, Vector((0, 0, 0))), (2.6, Vector((0, 0, math.radians(-62)))),
                              (2.8, Vector((0, 0, math.radians(-58)))), (3.0, Vector((0, 0, math.radians(-61)))), (d, Vector((0, 0, math.radians(-60))))])
    arm = person_at('Owner', (-1.2, -1.2, 0), (0.6, -2.2, 0.8), outfit='casual')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 2.2, STANCES['relax']); pose(arm, 2.9, STANCES['point_r'])
    camera([(0, (4.2, -7.6, 3.0), (-0.6, -1.4, 0.9)), (d, (3.8, -7.0, 2.8), (-0.6, -1.4, 0.9))], lens=26, fstop=None)

def S02(a, b):  # inside the garage: the door splits into hinged panels that roll up the curved track to the ceiling
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DAY, 0.9, 2.4, 'day'); sun(2.2, 32, 205, (1, 0.95, 0.86), 1.5)
    sp = M['door'].node_tree.nodes['Principled BSDF']
    np_ = M['nylon'].node_tree.nodes['Principled BSDF']
    key_socket(inp(np_, 'Emission Strength'), [(0, 0.0), (1.2, 0.0), (1.6, 4.0), (d, 4.0)])
    build(M, [(0, 0.0), (0.4, 0.0), (3.9, 1.75)], d, op=True, eyes=True)
    camera([(0, (1.9, 4.3, 0.85), (-0.2, 0.4, 1.55)), (d, (1.7, 3.9, 0.95), (-0.1, 0.4, 1.75))], lens=22, fstop=None)

def S03(a, b):  # inside: a man bends and heaves on the bottom handle; the closed door barely twitches
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DAY, 0.6, 2.4, 'day'); sun(1.6, 32, 205, (1, 0.95, 0.86), 1.5)
    D, O, E = build(M, [(0, 0.0), (0.7, 0.0), (0.9, 0.012), (1.1, 0.0), (1.4, 0.015), (1.6, 0.0)], d, outside=False)
    l = light('AREA', (1.8, 1.8, 2.2), 120, (1, 0.95, 0.88), 1.5); aim(l, (0, 0.4, 0.6))
    arm = person_at('Owner', (0.15, 0.78, 0), (0.15, 0.2, 0.4), outfit='casual')
    pose(arm, 0.0, STANCES['work_low'])
    pose(arm, 0.8, {'spine02': (12, 0, 0), 'upperarm01.L': (55, 0, -30), 'upperarm01.R': (45, 0, 30), 'lowerarm01.L': (30, 0, 0), 'lowerarm01.R': (30, 0, 0)})
    pose(arm, 1.3, STANCES['work_low']); pose(arm, d, {'spine02': (12, 0, 0), 'upperarm01.L': (55, 0, -30), 'upperarm01.R': (45, 0, 30), 'lowerarm01.L': (30, 0, 0), 'lowerarm01.R': (30, 0, 0)})
    camera([(0, (2.3, 2.1, 1.05), (-0.1, 0.4, 0.75)), (d, (2.15, 1.95, 1.0), (-0.1, 0.4, 0.75))], lens=26, fstop=4.0)

def S04(a, b):  # close-up above the door: the fat torsion spring on its bar, it winds and glows with stored force
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DAY, 0.5, 2.4, 'day')
    D, O, E = build(M, [(0, 0.0), (d, 0.0)], d, outside=False, glow=None)
    sp = M['spring_p']
    key_socket(inp(sp, 'Emission Strength'), [(0, 0.0), (0.9, 0.0), (1.8, 0.6), (d, 0.8)])
    for k, s in enumerate((-1, 1)):
        D['springs'][k].animation_data_clear()
        key(D['springs'][k], 'rotation_euler', [(0, Vector((0, 0, 0))), (0.9, Vector((0, 0, 0))), (d, Vector((s * 3.0, 0, 0)))])
    l = light('AREA', (0.6, 1.4, 1.9), 90, (1, 0.95, 0.88), 0.8); aim(l, (0.5, YS, ZS))
    camera([(0, (1.55, 2.25, 1.55), (0.45, YS, ZS - 0.05)), (d, (1.35, 1.95, 1.65), (0.45, YS, ZS - 0.05))], lens=28, fstop=2.8)

def S05(a, b):  # by the cable drum: the cable runs down to the bottom corner; the door comes down, drum turns, spring glows hotter
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DAY, 0.6, 2.4, 'day'); sun(1.6, 32, 205, (1, 0.95, 0.86), 1.5)
    D, O, E = build(M, [(0, 1.5), (2.6, 1.5), (6.0, 0.0)], d, outside=True, glow=0.9)
    cm = D['cables'][1].data.materials[0]; cp = cm.node_tree.nodes['Principled BSDF']
    inp(cp, 'Emission Color').default_value = (1, 0.75, 0.15, 1)
    key_socket(inp(cp, 'Emission Strength'), [(0, 0.0), (0.6, 0.0), (1.0, 3.0), (2.4, 3.0), (2.8, 0.6)])
    l = light('AREA', (1.4, 1.3, 1.6), 90, (1, 0.95, 0.88), 1.0); aim(l, (W / 2, YS, 1.6))
    camera([(0, (W / 2 - 0.95, 1.35, 2.15), (W / 2 - 0.05, YS - 0.05, 2.1)), (2.6, (W / 2 - 0.95, 1.35, 2.1), (W / 2 - 0.05, YS - 0.05, 2.0)),
            (d, (W / 2 - 1.05, 1.5, 1.7), (W / 2 - 0.1, YS - 0.05, 1.25))], lens=24, fstop=None)

def S06(a, b):  # the man lifts the door with one hand; it floats up while the spring unwinds and its glow fades
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DAY, 0.8, 2.4, 'day'); sun(2.0, 32, 205, (1, 0.95, 0.86), 1.5)
    D, O, E = build(M, [(0, 0.0), (0.8, 0.0), (5.2, 1.55)], d, outside=True, glow=0.9)
    l = light('AREA', (2.2, 2.4, 2.4), 100, (1, 0.95, 0.88), 1.5); aim(l, (0, 0.4, 1.0))
    arm = person_at('Owner', (-0.7, 0.75, 0), (-0.7, 0.2, 1.0), outfit='casual')
    pose(arm, 0.0, STANCES['work_low'])
    pose(arm, 1.0, {'spine02': (14, 0, 0), 'upperarm01.L': (0, 0, -55), 'upperarm01.R': (40, 0, 28), 'lowerarm01.R': (30, 0, 0), 'lowerarm01.L': (10, 0, 0)})
    pose(arm, 3.0, {'spine02': (3, 0, 0), 'upperarm01.R': (75, 0, 28), 'lowerarm01.R': (15, 0, 0)})
    pose(arm, 4.6, {'spine02': (0, 0, 0), 'upperarm01.R': (100, 0, 26), 'lowerarm01.R': (5, 0, 0)}); pose(arm, d, {'upperarm01.R': (100, 0, 26)})
    camera([(0, (2.4, 3.1, 1.35), (-0.4, 0.4, 1.35)), (d, (2.2, 2.8, 1.45), (-0.4, 0.4, 1.5))], lens=22, fstop=None)

def S07(a, b):  # question: dusk, the house with the closed garage door, wall lamps glowing, slow push-in
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DUSK, 0.5, 2.0, 'dusk'); sun(1.2, 5, 215, (1, 0.6, 0.38), 2)
    D, O, E = build(M, [(0, 0.0), (d, 0.0)], d, dusk=True, light_on=False)
    camera([(0, (1.6, -7.2, 1.0), (-0.3, 0.0, 1.45)), (d, (1.3, -6.0, 1.05), (-0.3, 0.0, 1.45))], lens=28, fstop=None)

def S08(a, b):  # looking up at the ceiling: the opener motor pulls the trolley along the rail, the door rises overhead
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DAY, 0.7, 2.4, 'day'); sun(1.8, 32, 205, (1, 0.95, 0.86), 1.5)
    D, O, E = build(M, [(0, 0.15), (0.3, 0.15), (d, 1.6)], d, outside=True)
    camera([(0, (0.95, 1.1, 1.35), (0.0, 3.1, 2.62)), (d, (0.85, 1.0, 1.4), (0.0, 2.8, 2.62))], lens=20, fstop=None)

def S09(a, b):  # low outside: a kid's bike stands right in the doorway while the heavy door comes down toward it
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(OVC, 0.8, 2.4, 'overcast'); sun(1.0, 40, 205, (1, 0.97, 0.92), 3)
    D, O, E = build(M, [(0, 1.7), (d, 0.72)], d)
    bike((0.45, YD - 0.05, 0), math.radians(8))
    camera([(0, (1.55, -1.75, 0.3), (0.3, 0.3, 0.75)), (d, (1.45, -1.55, 0.3), (0.3, 0.3, 0.7))], lens=22, fstop=4.0)

def S10(a, b):  # inside low: the photo eye shoots a red beam across; a ball rolls through it and the closing door goes back up
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DAY, 0.7, 2.4, 'day'); sun(1.6, 32, 205, (1, 0.95, 0.86), 1.5)
    D, O, E = build(M, [(0, 1.5), (3.25, 0.62), (3.45, 0.62), (d, 1.5)], d, outside=True)
    bp = E['beam_p']; key_socket(bp.inputs['Strength'], [(0, 0.0), (0.5, 0.0), (1.1, 6.0), (d, 6.0)])
    gp = E['green']; key_socket(gp.inputs['Strength'], [(0, 25.0), (3.1, 25.0), (3.15, 0.0), (d, 0.0)])
    # ball rolls out of the garage toward the street, through the beam at ~3.1 s
    bm, _ = mat_simple('Ball', (0.6, 0.03, 0.02), 0.45, coat=0.4)
    BX = 1.5
    ball = sphere('Ball', 0.11, (BX, 1.6, 0.11), bm, sub=4)
    stripe = mat_simple('BallStripe', (0.95, 0.85, 0.1), 0.45)[0]
    st = cyl('Stripe', 0.1105, 0.04, (0, 0, 0), stripe, verts=32); st.parent = ball; st.location = (0, 0, 0)
    key(ball, 'location', [(0, Vector((BX, 1.5, 0.11))), (2.3, Vector((BX, 1.5, 0.11))), (3.1, Vector((BX, YD + 0.06, 0.11))), (d, Vector((BX, YD - 1.4, 0.11)))], interp='LINEAR')
    key(ball, 'rotation_euler', [(0, Vector((0, 0, 0))), (2.2, Vector((0, 0, 0))), (d, Vector((math.radians(-900), 0, 0)))], interp='LINEAR')
    # the beam gets cut at the ball
    full = 2 * (EX - 0.045); cutl = (EX - 0.045) + BX - 0.11
    key(E['beam'], 'scale', [(0, Vector((1, 1, full))), (3.0, Vector((1, 1, full))), (3.05, Vector((1, 1, cutl))), (3.45, Vector((1, 1, cutl))), (3.5, Vector((1, 1, full)))])
    camera([(0, (-0.35, 1.55, 0.42), (2.55, 0.3, 0.3)), (d, (-0.25, 1.45, 0.5), (2.55, 0.3, 0.42))], lens=20, fstop=None)

def S11(a, b):  # dusk wide from the street: the door rises, warm garage light spills out, a man walks up the driveway
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DUSK, 0.45, 2.0, 'dusk'); sun(1.0, 5, 215, (1, 0.6, 0.38), 2)
    D, O, E = build(M, [(0, 0.0), (0.6, 0.0), (4.2, 1.8)], d, dusk=True, light_on=True)
    arm = person_at('Owner', (1.1, -6.5, 0), (1.1, 0.0, 0), outfit='casual')
    if arm:
        key(arm, 'location', [(0, Vector((1.1, -6.5, 0))), (d, Vector((1.1, -6.5 + 0.95 * d, 0)))], interp='LINEAR')
        walk(arm, 0.0, d, step=0.55)
    camera([(0, (2.6, -12.0, 1.1), (-0.2, 0.0, 1.5)), (d, (2.2, -10.4, 1.15), (-0.2, 0.0, 1.5))], lens=30, fstop=None)

def bike(loc, lean=0.0):
    fm, _ = mat_simple('BikeRed', (0.55, 0.02, 0.02), 0.3, 0.3, coat=0.6)
    tm, _ = mat_simple('BikeTire', (0.02, 0.02, 0.02), 0.8)
    cm, _ = mat_simple('BikeChrome', (0.8, 0.8, 0.82), 0.15, 1.0)
    sm, _ = mat_simple('BikeSeat', (0.03, 0.03, 0.03), 0.6)
    root = bpy.data.objects.new('Bike', None); link(root)
    parts = []
    for x in (-0.33, 0.33):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.025, location=(x, 0, 0.215), rotation=(math.radians(90), 0, 0), major_segments=48, minor_segments=12)
        t = bpy.context.active_object; t.data.materials.append(tm); bpy.ops.object.shade_smooth(); parts.append(t)
        parts.append(cyl('Rim', 0.16, 0.02, (x, 0, 0.215), cm, rot=(math.radians(90), 0, 0), verts=32))
        parts.append(cyl('Hub', 0.03, 0.08, (x, 0, 0.215), cm, rot=(math.radians(90), 0, 0), verts=16))
    P = dict(R=(-0.33, 0, 0.215), F=(0.33, 0, 0.215), B=(-0.05, 0, 0.17), S=(-0.13, 0, 0.47), Hh=(0.22, 0, 0.47), Hb=(0.26, 0, 0.36), St=(0.21, 0, 0.6))
    for p0, p1, r in (('B', 'S', 0.016), ('S', 'Hh', 0.016), ('B', 'Hb', 0.018), ('R', 'B', 0.012), ('R', 'S', 0.011), ('Hb', 'F', 0.013), ('Hh', 'St', 0.013), ('Hb', 'Hh', 0.02)):
        s = stick('Tube', r, fm, 12); place_stick(s, P[p0], P[p1]); parts.append(s)
    hb = cyl('Bar', 0.011, 0.46, (0.21, 0, 0.6), cm, rot=(math.radians(90), 0, 0), verts=12); parts.append(hb)
    for y in (-0.21, 0.21): parts.append(cyl('Grip', 0.017, 0.09, (0.21, y, 0.6), sm, rot=(math.radians(90), 0, 0), verts=12))
    parts.append(box('Seat', (0.2, 0.09, 0.04), (-0.15, 0, 0.5), sm, bevel=0.015))
    parts.append(cyl('Chainring', 0.07, 0.01, (-0.05, 0.03, 0.17), cm, rot=(math.radians(90), 0, 0), verts=24))
    for o in parts: o.parent = root
    root.location = loc; root.rotation_euler = (lean, 0, 0)
    return root

SHOTS = [S00, S01, S02, S03, S04, S05, S06, S07, S08, S09, S10, S11]
