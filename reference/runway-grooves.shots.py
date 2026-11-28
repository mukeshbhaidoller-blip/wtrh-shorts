# Shots for "Why Runways Are Covered in Tiny Grooves" (hydroplaning -> crown -> saw-cut grooves).
# Z up, metres. Runway runs along +Y (the jet lands toward +Y), X across. Grooves run ACROSS the runway (along X),
# repeating along Y every 1.5 in. Person faces -Y at rot_z=0 (rot_z = theta faces (sin theta, -cos theta)).
from mathutils import Matrix

def dur(a, b): return (b - a) / FPS

IN = 0.0254
GS, GW, GD = 1.5 * IN, 0.25 * IN, 0.25 * IN   # groove spacing, width, depth
V = 64.0          # ~145 mph in m/s
R = 0.56          # main tire radius
HW = 22.5         # runway half width
DUSK = 'qwantani_dusk_2_puresky'
OVC = 'kloofendal_overcast_puresky'
CONC = ['concrete_floor_02', 'concrete_floor_worn_001']

# ---------------------------------------------------------------- materials
def mat_rubber(name='Rubber', col=(0.022, 0.022, 0.024)):
    m, nt, p = nodes_mat(name)
    p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = 0.72
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 140; nz.inputs['Detail'].default_value = 6
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.002
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m

def mats():
    return dict(rub=mat_rubber(), alu=mat_simple('Alu', (0.75, 0.76, 0.78), 0.28, 1.0)[0],
                chrome=mat_simple('Chrome', (0.9, 0.9, 0.92), 0.08, 1.0)[0], grey=mat_simple('GearGrey', (0.32, 0.33, 0.35), 0.45, 0.6)[0],
                dark=mat_simple('Dark', (0.03, 0.03, 0.035), 0.5, 0.3)[0],
                paint=mat_simple('Paint', (0.78, 0.79, 0.8), 0.35, 0.15, coat=0.4)[0])

def mat_water(name='Water', d=4.0, ripple=0.25, scale=18.0, tint=(0.85, 0.92, 1.0), emit=None, estr=0.0, rough=0.02):
    """Clear water film: transmissive, glossy, with animated ripples (4D noise)."""
    m, nt, p = nodes_mat(name)
    p.inputs['Base Color'].default_value = (*tint, 1); p.inputs['Roughness'].default_value = rough
    inp(p, 'Transmission Weight', 'Transmission').default_value = 1.0; p.inputs['IOR'].default_value = 1.33
    if emit:
        inp(p, 'Emission Color', 'Emission').default_value = (*emit, 1); inp(p, 'Emission Strength').default_value = estr
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
    try: nz.noise_dimensions = '4D'
    except Exception: pass
    nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 3
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    if 'W' in nz.inputs: key_socket(nz.inputs['W'], [(0, 0.0), (d, d * 0.9)], 'LINEAR')
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = ripple; bp.inputs['Distance'].default_value = 0.003
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m, p

def mat_concrete(name='Concrete', grooved=False, wet=0.6, scale=0.18, dark=0.42):
    """Runway concrete (Poly Haven) with optional saw-cut grooves across the runway (bands along Y)."""
    m, p = mat_textured(name, CONC, scale, (0.42, 0.42, 0.4), rough=(0.5, 0.85), wet=wet, tint=(0.78, 0.82, 0.88))
    if not grooved: return m, p
    nt = m.node_tree
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sp.inputs['Vector'])
    dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = GS
    nt.links.new(sp.outputs['Y'], dv.inputs[0])
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; nt.links.new(dv.outputs['Value'], fr.inputs[0])
    lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = GW / GS
    nt.links.new(fr.outputs['Value'], lt.inputs[0])
    bc = p.inputs['Base Color'].links[0].from_socket if p.inputs['Base Color'].links else None
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    nt.links.new(lt.outputs['Value'], mix.inputs['Factor'])
    if bc: nt.links.new(bc, mix.inputs[6])
    else: mix.inputs[6].default_value = (0.42, 0.42, 0.4, 1)
    mix.inputs[7].default_value = (dark, dark, dark * 1.02, 1)
    nt.links.new(mix.outputs[2], p.inputs['Base Color'])
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(lt.outputs['Value'], inv.inputs[1])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; bp.inputs['Distance'].default_value = GD
    nt.links.new(inv.outputs['Value'], bp.inputs['Height'])
    old = p.inputs['Normal'].links[0].from_socket if p.inputs['Normal'].links else None
    if old: nt.links.new(old, bp.inputs['Normal'])
    nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m, p

def smoke_mat(strength=3.0, col=(0.92, 0.93, 0.95)):
    m = bpy.data.materials.new('Spray'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); v = nt.nodes.new('ShaderNodeVolumePrincipled')
    v.inputs['Color'].default_value = (*col, 1); v.inputs['Density'].default_value = strength
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 4
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.7; mr.inputs['To Max'].default_value = strength
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], v.inputs['Density'])
    nt.links.new(v.outputs['Volume'], o.inputs['Volume'])
    return m, mr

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

# ---------------------------------------------------------------- parts
def tire(M, loc=(0, 0, 0), r=R, w=0.38, name='Wheel'):
    rig = bpy.data.objects.new(name, None); link(rig); rig.location = loc
    rot = (0, math.radians(90), 0); parts = [cyl('Casing', r - 0.014, w, (0, 0, 0), M['rub'], rot=rot, verts=96, bevel=0.07)]
    n = 4; gap = 0.016; rw = (w * 0.72 - gap * (n - 1)) / n
    for k in range(n):
        parts.append(cyl('Rib', r, rw, (-w * 0.36 + rw / 2 + k * (rw + gap), 0, 0), M['rub'], rot=rot, verts=96, bevel=0.004))
    for s in (-1, 1):
        parts.append(cyl('Rim', r * 0.56, 0.02, (s * w * 0.47, 0, 0), M['alu'], rot=rot, verts=64, bevel=0.006))
        parts.append(cyl('HubCap', r * 0.2, 0.04, (s * w * 0.5, 0, 0), M['alu'], rot=rot, verts=48, bevel=0.01))
        for k in range(10):
            a = k * 2 * math.pi / 10
            parts.append(cyl('Bolt', 0.016, 0.03, (s * w * 0.49, math.cos(a) * r * 0.32, math.sin(a) * r * 0.32), M['grey'], rot=rot, verts=6))
    for o in parts: o.parent = rig
    return rig

def gear(M, loc=(0, 0, 0)):
    rig = bpy.data.objects.new('Gear', None); link(rig); rig.location = loc
    ws = [tire(M, (-0.36, 0, 0), name='WheelL'), tire(M, (0.36, 0, 0), name='WheelR')]
    parts = [cyl('Axle', 0.06, 1.0, (0, 0, 0), M['grey'], rot=(0, math.radians(90), 0), verts=32),
             cyl('Piston', 0.085, 1.2, (0, 0, 0.6), M['chrome'], verts=48),
             cyl('Cylinder', 0.13, 2.4, (0, 0, 2.3), M['grey'], verts=48, bevel=0.01),
             cyl('Brace', 0.05, 2.6, (0, -0.9, 2.3), M['grey'], rot=(math.radians(-38), 0, 0), verts=24)]
    wing = box('Wing', (14, 4.2, 0.35), (-5.5, 0.2, 3.7), M['paint'], bevel=0.05, rot=(0, math.radians(-4), 0))
    nac = cyl('Nacelle', 0.95, 3.6, (-3.3, 1.2, 2.5), M['paint'], rot=(math.radians(90), 0, 0), verts=64, bevel=0.1)
    inlet = cyl('Inlet', 0.8, 0.05, (-3.3, 3.02, 2.5), M['dark'], rot=(math.radians(90), 0, 0), verts=64)
    fus = cyl('Fuselage', 1.95, 34, (3.6, -4.0, 3.9), M['paint'], rot=(math.radians(90), 0, 0), verts=96)
    belly = box('Fairing', (2.2, 6.0, 0.8), (2.4, 0.6, 2.4), M['paint'], bevel=0.3, segs=4)
    em, _ = mat_emit('LandingLight', (1, 0.95, 0.85), 60)
    ll = sphere('LLight', 0.12, (-1.6, 2.35, 3.55), em, sub=2)
    for o in parts + ws + [wing, nac, inlet, ll, fus, belly]: o.parent = rig
    return rig, ws

def runway(length=900, y0=-150, grooved=False, wet=0.7, water=True, d=4.0, crown=0.0):
    cm, cp = mat_concrete('Runway', grooved=grooved, wet=wet)
    if crown:
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=48, y_subdivisions=2, size=1, location=(0, 0, 0))
        r = bpy.context.active_object; r.name = 'Runway'
        for v in r.data.vertices:
            x = v.co.x * 2 * HW; y = y0 + (v.co.y + 0.5) * length
            v.co = Vector((x, y, crown * (1 - (x / HW) ** 2)))
        r.data.materials.append(cm)
    else:
        r = plane('Runway', 2 * HW, length, (0, y0 + length / 2, 0), cm)
    if water:
        wm, _ = mat_water('Sheet', d)
        plane('Water', 2 * HW, length, (0, y0 + length / 2, 0.004), wm)
    wmk, _ = mat_simple('Marking', (0.82, 0.82, 0.8), 0.4, coat=0.6)
    y = y0
    while y < y0 + length:
        box('Center', (0.9, 36, 0.004), (0, y + 18, 0.003 + crown), wmk); y += 60
    for yy in range(int(y0) + 40, int(y0) + 400, 150):
        for s in (-1, 1):
            for k in range(3):
                box('TDZ', (0.9, 22, 0.004), (s * (6 + k * 1.5), yy, 0.003 + crown * (1 - ((6 + k * 1.5) / HW) ** 2)), wmk)
    for s in (-1, 1): box('EdgeLine', (0.9, length, 0.004), (s * (HW - 1.5), y0 + length / 2, 0.003), wmk)
    gm, _ = mat_textured('Grass', ['aerial_grass_rock'], 0.05, (0.12, 0.15, 0.07), rough=(0.85, 1.0), tint=(0.6, 0.75, 0.5))
    for s in (-1, 1): plane('Infield', 200, length, (s * (HW + 100), y0 + length / 2, -0.03), gm)
    em, _ = mat_emit('EdgeLight', (1, 0.85, 0.6), 25)
    for yy in range(int(y0), int(y0 + length), 60):
        for s in (-1, 1): sphere('Edge', 0.12, (s * (HW + 1), yy, 0.25), em, sub=1)
    return r

def rain(cam, tgt, dists=(2.5, 6, 14), strength=0.5, d=4.0):
    """Curtains of falling streaks between the camera and the subject."""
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

def puffs(points, t0, t1, mat, seed=4, n=16, carry=V, size=0.25, grow=(2.6, 6.0, 2.0), side=0.6, life=1.3, z=0.15):
    random.seed(seed)
    for i in range(n):
        tb = t0 + (t1 - t0) * i / max(1, n - 1)
        px, py = random.choice(points)(tb)
        s = sphere('Puff', size, (px, py, z), mat, sub=2)
        key(s, 'scale', [(tb - 0.02, Vector((0.01, 0.01, 0.01))), (tb, Vector((0.8, 1.4, 0.6))), (tb + life, Vector(grow))])
        sx = random.uniform(-side, side)
        key(s, 'location', [(tb, Vector((px, py - 0.4, z))), (tb + life, Vector((px + sx, py + carry * life - random.uniform(4, 8), 0.9)))])

def landing(a, b, cam, tc=-1, grooved=False, spin=True, spray=1.0, speed=V, rainy=True, lens=30, yaw=0.0, hdri=OVC, hs=0.9):
    """Gear (+ wing) running along a wet runway. tc>0: touchdown at tc. spin=False: locked wheels (hydroplaning)."""
    sc = new_scene(a, b); d = dur(a, b)
    world_hdri(hdri, hs, 1.2, 'overcast'); sun(1.4, 18, 230, (0.85, 0.9, 1.0), 6)
    random.seed(2); runway(1300, -200, grooved=grooved, d=d, water=not grooved, wet=0.9)
    M = mats()
    rig, ws = gear(M, (0, 0, R)); rig.rotation_euler = (0, 0, yaw)
    def gy(t): return speed * t
    h0 = 1.0
    pts = [(0, Vector((0, gy(0), R + (h0 if tc > 0 else 0))))]
    if tc > 0: pts.append((tc, Vector((0, gy(tc), R))))
    pts.append((d, Vector((0, gy(d), R))))
    key(rig, 'location', pts, interp='LINEAR')
    if spin:
        for w in ws:
            key(w, 'rotation_euler', [(0, Vector((0, 0, 0))), (max(tc, 0) + 0.001, Vector((0, 0, 0))), (d, Vector((-speed * (d - max(tc, 0)) / R, 0, 0)))], interp='LINEAR')
    if spray > 0:
        m, mr = smoke_mat(14.0 * spray)
        t0 = max(tc, 0.0)
        pf = [lambda t: (-0.36, gy(t)), lambda t: (0.36, gy(t))]
        if grooved:   # less spray, thrown low and sideways
            puffs(pf, t0, d, m, n=int(10 + 8 * spray), size=0.16, grow=(2.4, 3.0, 0.8), side=2.2, life=0.9, z=0.08)
        else:         # big rooster tails behind and a bow wave to the sides
            puffs(pf, t0, d, m, n=int(14 + 14 * spray), size=0.3, grow=(3.4, 7.0, 2.8), side=1.2, life=1.5)
    cp = [(t, (cam(t)[0][0], gy(t) + cam(t)[0][1], cam(t)[0][2]), (cam(t)[1][0], gy(t) + cam(t)[1][1], cam(t)[1][2])) for t in (0, d)]
    camera(cp, lens=lens, fstop=4, interp='LINEAR')
    if rainy:
        c0 = Vector(cp[0][1]); t0v = Vector(cp[0][2])
        # rain curtains travel with the camera
        before = set(bpy.data.objects)
        rain((0, 0, c0.z), (t0v.x - c0.x, t0v.y - c0.y, t0v.z), d=d, strength=0.35)
        rr = bpy.data.objects.new('RainRig', None); link(rr)
        for o in bpy.data.objects:
            if o not in before and o.name.startswith('Rain') and o is not rr: o.parent = rr
        key(rr, 'location', [(0, Vector((c0.x, c0.y, 0))), (d, Vector((c0.x, c0.y + gy(d), 0)))], interp='LINEAR')
    return rig, ws

def studio(strength=0.35, floor=True):
    world_hdri('studio_small_09', strength, 0, 'studio')
    if floor:
        fm, _ = mat_simple('Backdrop', (0.05, 0.055, 0.06), 0.6)
        plane('Floor', 40, 40, (0, 0, -0.5), fm)
    light('AREA', (-2.0, -2.5, 3.5), 650, (1, 0.97, 0.92), 3.0, rot=(math.radians(38), 0, math.radians(-38)))
    light('AREA', (2.8, 1.5, 2.0), 220, (0.75, 0.85, 1.0), 2.0, rot=(math.radians(60), 0, math.radians(120)))

def slab(size=(1.6, 1.6, 0.3), grooved=False, top=0.0, mat=None):
    """Concrete block whose top is at z=top. Grooved: real saw-cut ridges (geometry) across X, every GS along Y."""
    cm = mat or mat_concrete('Slab', wet=0.3, scale=2.0)[0]
    sx, sy, sz = size
    if not grooved:
        return [box('Slab', size, (0, 0, top - sz / 2), cm)]
    out = [box('Slab', (sx, sy, sz - GD), (0, 0, top - GD - (sz - GD) / 2), cm)]
    n = int(sy / GS)
    proto = box('Ridge', (sx, GS - GW, GD), (0, -sy / 2 + (GS - GW) / 2, top - GD / 2), cm)
    ar = proto.modifiers.new('arr', 'ARRAY'); ar.count = n; ar.use_relative_offset = False; ar.use_constant_offset = True
    ar.constant_offset_displace = (0, GS, 0)
    out.append(proto)
    return out

def grooving_machine(M, loc):
    """Self-propelled runway grooving machine: yellow body, cab rail, saw-drum housing at the back, 4 wheels."""
    rig = bpy.data.objects.new('Groover', None); link(rig); rig.location = loc
    ym, _ = mat_simple('MachineYellow', (0.9, 0.42, 0.0), 0.4, 0.1, coat=0.3)
    st, _ = mat_simple('Steel', (0.3, 0.31, 0.32), 0.4, 0.8)
    parts = [box('Body', (2.6, 3.4, 1.3), (0, 0, 1.15), ym, bevel=0.06),
             box('Hood', (2.2, 1.2, 0.5), (0, 1.0, 2.05), ym, bevel=0.05),
             box('Drum', (2.4, 1.0, 0.55), (0, -1.9, 0.45), st, bevel=0.04),
             box('Tank', (1.6, 1.4, 0.8), (0, -0.4, 2.2), mat_simple('Tank', (0.9, 0.9, 0.88), 0.4)[0], bevel=0.08),
             box('Rail', (2.4, 0.05, 0.05), (0, 1.6, 2.6), st),
             cyl('Exhaust', 0.06, 0.9, (1.0, 1.3, 2.6), st, verts=16)]
    for dx in (-1.25, 1.25):
        for dy in (-0.9, 1.2):
            parts.append(cyl('Wheel', 0.42, 0.4, (dx, dy, 0.42), M['rub'], rot=(0, math.radians(90), 0), verts=48, bevel=0.04))
    dk, _ = mat_simple('MachDark', (0.03, 0.03, 0.03), 0.5, 0.2)
    gl, _ = mat_simple('CabGlass', (0.05, 0.06, 0.07), 0.05, 0.0, coat=1.0)
    parts += [box('Grille', (1.8, 0.04, 0.6), (0, 1.72, 1.2), dk), box('Stripe', (2.62, 3.0, 0.08), (0, 0, 0.75), dk),
              box('Panel', (0.02, 1.2, 0.5), (1.31, 0.2, 1.3), dk), box('Panel', (0.02, 1.2, 0.5), (-1.31, 0.2, 1.3), dk),
              cyl('Hose', 0.05, 2.0, (-1.35, -0.8, 1.4), dk, rot=(math.radians(90), 0, 0), verts=16),
              box('Guard', (2.5, 0.4, 0.25), (0, -1.45, 0.85), st, bevel=0.02)]
    bm, _ = mat_emit('Beacon', (1, 0.55, 0.05), 20)
    parts.append(sphere('Beacon', 0.1, (0.9, -0.4, 2.7), bm, sub=2))
    for o in parts: o.parent = rig
    return rig

# ================================================================ shots
def S00(a, b):  # hook: the gear touches down on a rain-soaked runway, a wall of spray
    def cam(t): return ((3.0, -4.6 + 0.6 * t / 4.4, 0.55), (-0.3, 1.5, 1.1))
    landing(a, b, cam, tc=1.5, spin=False, spray=1.0, lens=28)

def S01(a, b):  # cut-away: tire rides up onto a blue wedge of water, a gap opens under it
    sc = new_scene(a, b); studio(0.3); d = dur(a, b); M = mats()
    slab((3.0, 2.2, 0.4))
    wm, _ = mat_water('Film', d, ripple=0.1, tint=(0.35, 0.65, 1.0), emit=(0.1, 0.45, 1.0), estr=0.15)
    film = box('Film', (3.0, 2.2, 0.012), (0, 0, 0.006), wm)
    # wedge in front of the tire (tire rolls toward +Y): thin at the front, thick under the leading edge
    bpy.ops.mesh.primitive_cube_add(size=1); wd = bpy.context.active_object; wd.name = 'Wedge'
    for v in wd.data.vertices:
        x = v.co.x * 0.42; y = v.co.y; z = v.co.z
        v.co = Vector((x, 0.05 + (y + 0.5) * 0.55, 0.012 + (z + 0.5) * (0.075 * (0.5 - y))))
    wd.data.materials.append(wm)
    key(wd, 'scale', [(0, Vector((1, 1, 0.05))), (0.9, Vector((1, 1, 0.05))), (2.4, Vector((1, 1, 1)))])
    w = tire(M, (0, 0, R), name='Tire'); w.rotation_euler = (0, 0, 0)
    key(w, 'location', [(0, Vector((0, -0.25, R))), (1.2, Vector((0, -0.1, R))), (2.6, Vector((0, 0.05, R + 0.035))), (d, Vector((0, 0.12, R + 0.04)))])
    key(w, 'rotation_euler', [(0, Vector((0, 0, 0))), (d, Vector((-0.65, 0, 0)))], interp='LINEAR')
    am, _ = mat_emit('Arrow', (1, 1, 1), 5)
    ar = box('LiftArrow', (0.025, 0.025, 0.22), (-0.34, 0.08, 0.2), am); pop_in(ar, 2.6)
    tip = cyl('ArrowTip', 0.05, 0.08, (-0.34, 0.08, 0.34), am, verts=3); tip.rotation_euler = (0, 0, 0); pop_in(tip, 2.6)
    camera([(0, (-3.4, 0.25, 0.5), (0, 0.15, 0.42)), (d, (-3.1, 0.25, 0.46), (0, 0.15, 0.42))], lens=35, fstop=6)

def S02(a, b):  # locked wheels skate on the water, the gear yawing slightly, spray everywhere
    def cam(t): return ((-2.8, 1.8 - 0.3 * t / 3.2, 0.5), (0.2, -0.4, 0.75))
    landing(a, b, cam, tc=-1, spin=False, spray=0.8, speed=48.0, lens=26, yaw=math.radians(4))

def S03(a, b):  # hangar: a mechanic by a big main-gear tire; 200 PSI then about 145 MPH light up
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri('studio_small_09', 0.3, 0, 'studio')
    fm, _ = mat_textured('HangarFloor', ['concrete_floor_02', 'concrete_floor_worn_001'], 0.6, (0.35, 0.35, 0.34), rough=(0.4, 0.8), wet=0.15)
    plane('Floor', 60, 60, (0, 0, 0), fm)
    wallm, _ = mat_simple('HangarWall', (0.32, 0.34, 0.36), 0.6, 0.3)
    box('BackWall', (40, 0.3, 14), (0, 9, 7), wallm)
    for x in range(-18, 19, 4): box('Rib', (0.3, 0.5, 14), (x, 8.7, 7), M['grey'])
    light('AREA', (-2.5, -3.0, 4.0), 900, (1, 0.97, 0.92), 3.0, rot=(math.radians(40), 0, math.radians(-38)))
    light('AREA', (3.0, 2.0, 3.0), 300, (0.75, 0.85, 1.0), 2.5, rot=(math.radians(60), 0, math.radians(120)))
    jt = tire(M, (-0.2, 0.4, R), name='Jet'); jt.rotation_euler = (0, 0, math.radians(-30))
    cyl('Stand', 0.05, R, (-0.2, 0.4, R / 2), M['grey'], verts=16)
    gm, _ = mat_emit('LabelHot', (1, 0.55, 0.1), 8); em, _ = mat_emit('Label', (1, 1, 1), 6)
    t1 = text('200 PSI', (-0.25, 0.05, 1.45), 0.2, gm); pop_in(t1, 1.0)
    t2 = text('≈ 145 MPH', (-0.25, 0.05, 1.75), 0.22, em); pop_in(t2, 3.4)
    arm = person_at('Mechanic', (0.85, 0.2, 0), (-0.2, 0.4, 0.8))
    pose(arm, 0.0, STANCES['relax']); pose(arm, 0.8, STANCES['relax']); pose(arm, 1.5, STANCES['point_r']); pose(arm, d, STANCES['point_r'])
    camera([(0, (0.55, -3.6, 1.2), (0.2, 0.3, 1.0)), (d, (0.35, -3.2, 1.15), (0.15, 0.3, 1.0))], lens=30, fstop=5)

def S04(a, b):  # under the wing: the gear and fuselage race over the wet runway at landing speed
    def cam(t): return ((-4.6, -2.2, 0.75), (0.6, 1.2, 1.5))
    landing(a, b, cam, tc=-1, spin=True, spray=0.0, lens=22)

def S05(a, b):  # low across the runway: the crown (exaggerated hump) rises to the middle, a worker stands on the crest
    sc = new_scene(a, b); d = dur(a, b)
    world_hdri(OVC, 0.9, 1.0, 'overcast'); sun(1.4, 20, 200, (0.95, 0.95, 1.0), 4)
    random.seed(2); runway(700, -300, water=False, crown=2.0, wet=0.35)
    arm = person_at('Worker', (0.0, 36.0, 2.0), (HW + 10, 20.0, 0.5))
    pose(arm, 0.0, STANCES['relax']); pose(arm, 1.6, STANCES['relax']); pose(arm, 2.3, STANCES['point_r']); pose(arm, d, STANCES['point_r'])
    wm, _ = mat_water('Rivulet', d, ripple=0.3, scale=60)
    random.seed(21)
    for i in range(40):   # thin films of rain water sliding down the slope toward the edge (+X)
        y = random.uniform(27.5, 40); x0 = random.uniform(4, 12); L = random.uniform(1.5, 4); tb = random.uniform(-1.0, d)
        rv = box('Rivulet', (L, random.uniform(0.05, 0.15), 0.004), (0, 0, 0), wm)
        def zc(x): return 2.0 * (1 - (x / HW) ** 2) + 0.004
        key(rv, 'location', [(tb, Vector((x0, y, zc(x0)))), (tb + 3.0, Vector((x0 + 9, y, zc(x0 + 9))))], interp='LINEAR')
        rv.rotation_euler = (0, math.atan(2 * 2.0 * (x0 + 4.5) / HW ** 2), 0)
    camera([(0, (HW + 5.0, 24.0, 0.45), (0, 36.0, 2.6)), (d, (HW + 4.4, 24.6, 0.45), (0, 36.0, 2.6))], lens=55, fstop=11)

def S06(a, b):  # studio cross-section of the crowned runway slab: rain lands and runs off both sides
    sc = new_scene(a, b); studio(0.35); d = dur(a, b)
    cm, _ = mat_concrete('Section', wet=0.4, scale=1.5)
    L, Hc, T = 1.5, 0.09, 0.16
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=2, size=1); s = bpy.context.active_object; s.name = 'Crown'
    for v in s.data.vertices:
        x = v.co.x * L; v.co = Vector((x, v.co.y * 0.6, Hc * (1 - (2 * x / L) ** 2)))
    sol = s.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = T; sol.offset = -1; sol.use_even_offset = False
    s.data.materials.append(cm)
    gm, _ = mat_textured('Soil', ['aerial_grass_rock'], 0.8, (0.2, 0.18, 0.12))
    box('Base', (L + 0.6, 0.6, 0.2), (0, 0, -T - 0.1), gm)
    box('SubBase', (L - 0.02, 0.58, Hc), (0, 0, -T + Hc / 2 - 0.002), gm)
    wm, _ = mat_simple('Drop', (0.2, 0.55, 1.0), 0.05, emit=(0.15, 0.5, 1.0), estr=1.2)
    random.seed(9)
    for i in range(36):
        x0 = random.uniform(-0.55, 0.55); y0 = random.uniform(-0.25, 0.2); tb = random.uniform(0.0, max(0.2, d - 1.0))
        z0 = Hc * (1 - (2 * x0 / L) ** 2) + 0.008
        dr = sphere('Drop', 0.011, (x0, y0, z0), wm, sub=2)
        sx = 1 if x0 > 0 else -1; x1 = sx * L / 2 * 0.98; z1 = Hc * (1 - (2 * x1 / L) ** 2) + 0.008
        xm = (x0 + x1) / 2; zm = Hc * (1 - (2 * xm / L) ** 2) + 0.009
        key(dr, 'scale', [(0, Vector((0.01, 0.01, 0.01))), (tb, Vector((0.01, 0.01, 0.01))), (tb + 0.1, Vector((1.5, 1, 0.7)))])
        key(dr, 'location', [(tb, Vector((x0, y0, z0))), (tb + 0.5, Vector((xm, y0, zm))), (tb + 0.9, Vector((x1, y0, z1)))], interp='LINEAR')
    am, _ = mat_emit('Arrow', (1, 1, 1), 5)
    for sx in (-1, 1):
        ar = box('Arrow', (0.3, 0.012, 0.012), (sx * 0.42, -0.32, Hc * 0.55 + 0.05), am, rot=(0, sx * math.radians(12), 0)); pop_in(ar, 0.3)
        tip = box('ArrowHead', (0.05, 0.012, 0.05), (sx * 0.58, -0.32, Hc * 0.3 + 0.04), am, rot=(0, math.radians(45), 0)); pop_in(tip, 0.3)
    camera([(0, (0.0, -3.0, 0.42), (0, 0, -0.02)), (d, (0.0, -2.8, 0.4), (0, 0, -0.02))], lens=40, fstop=8)

def S07(a, b):  # downpour: a sheet of water rippling on the runway, worker in rain looks down at it
    sc = new_scene(a, b); d = dur(a, b)
    world_hdri(OVC, 0.45, 1.0, 'overcast'); sun(0.4, 20, 200, (0.9, 0.95, 1.0), 6)
    random.seed(2); runway(600, -200, water=True, wet=0.9, d=d)
    wm, _ = mat_water('Puddle', d, ripple=0.6, scale=40)
    plane('Sheet2', 30, 60, (2, 10, 0.01), wm)
    arm = person_at('Worker', (1.4, 4.2, 0.01), (0.2, 1.5, 0))
    pose(arm, 0.0, STANCES['relax']); look(arm, 0.0, 10); look(arm, d, 22)
    cp = (-0.8, -2.6, 0.5); tg = (0.9, 3.6, 0.7)
    camera([(0, cp, tg), (d, (-0.7, -2.2, 0.48), tg)], lens=30, fstop=4)
    rain(cp, tg, strength=0.6, d=d)

def S08(a, b):  # the grooving machine crawls across the runway, fresh grooves behind it, a worker walks alongside
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri('kloofendal_48d_partly_cloudy_puresky', 0.8, 1.0, 'day'); sun(2.2, 35, 210)
    random.seed(2); runway(500, -200, water=False, wet=0.25)
    gm, _ = mat_concrete('Grooved', grooved=True, wet=0.6)
    # freshly cut strip behind the machine (the machine drives along -X here, across the runway)
    x0 = 3.0; x1 = x0 - 0.9 * d
    strip = box('Cut', (1.0, 2.4, 0.002), (0, 0, 0.0015), gm); strip.data.transform(Matrix.Translation((0.5, 0, 0)))
    strip.location = (x0, 0, 0); key(strip, 'scale', [(0, Vector((12, 1, 1))), (d, Vector((12 + 0.9 * d, 1, 1)))], interp='LINEAR')
    key(strip, 'location', [(0, Vector((x0, 0, 0.0))), (d, Vector((x1, 0, 0.0)))], interp='LINEAR')
    sl, _ = mat_simple('Slurry', (0.55, 0.55, 0.52), 0.15, coat=1.0)
    sstrip = box('Slurry', (1.0, 2.2, 0.003), (0, 0, 0.003), sl); sstrip.data.transform(Matrix.Translation((0.5, 0, 0)))
    key(sstrip, 'location', [(0, Vector((x0 + 2.1, 0, 0))), (d, Vector((x1 + 2.1, 0, 0)))], interp='LINEAR')
    key(sstrip, 'scale', [(0, Vector((2.5, 1, 1))), (d, Vector((2.5, 1, 1)))])
    mach = grooving_machine(M, (x0 - 0.5, 0, 0)); mach.rotation_euler = (0, 0, math.radians(90)); mach.scale = (1.3, 1.3, 1.3)
    key(mach, 'location', [(0, Vector((x0 - 2.5, 0, 0))), (d, Vector((x1 - 2.5, 0, 0)))], interp='LINEAR')
    m, mr = smoke_mat(1.5, (0.8, 0.8, 0.78))
    puffs([lambda t: (x0 + 0.4 - 0.9 * t, -1.1), lambda t: (x0 + 0.4 - 0.9 * t, 1.1)], 0.0, d, m, n=10, carry=0.0, size=0.12, grow=(1.5, 1.5, 1.2), side=0.3, life=1.6, z=0.2)
    arm = person_at('Worker', (x0 - 1.4, -2.6, 0), (x0 - 10, -2.6, 0))
    if arm:
        key(arm, 'location', [(0, Vector((x0 - 1.4, -2.6, 0))), (d, Vector((x1 - 1.4, -2.6, 0)))], interp='LINEAR')
        walk(arm, 0.0, d, step=0.7)
    camera([(0, (-7.0, -10.5, 1.3), (x0 - 2.5, 0, 1.0)), (d, (-7.3, -10.2, 1.3), (x1 - 2.5, 0, 1.0))], lens=35, fstop=8)

def S09(a, b):  # macro of the real saw-cut grooves; three white dimension labels pop on their words
    sc = new_scene(a, b); d = dur(a, b)
    world_hdri(OVC, 0.6, 1.0, 'overcast')
    light('AREA', (-0.6, -0.4, 0.8), 40, (1, 0.97, 0.92), 0.8, rot=(math.radians(40), 0, math.radians(-50)))
    cm, _ = mat_concrete('Macro', wet=0.25, scale=6.0)
    slab((0.7, 0.7, 0.2), grooved=True, mat=cm)
    em, _ = mat_emit('Dim', (1, 1, 1), 6)
    yg = 4 * GS                        # one groove's near wall at y = -0.35 + yg - GW ... use groove k=9
    k = 9; yg0 = -0.35 + k * GS - GW; yg1 = yg0 + GW
    # depth bar (vertical, at the groove's front face) + label
    b1 = box('DepthBar', (0.0015, 0.0015, GD), (-0.06, yg1 + 0.0008, -GD / 2), em); pop_in(b1, 0.8)
    l1 = text('1/4" DEEP', (0.0, yg0 - 0.03, 0.03), 0.012, em, rot=(math.radians(60), 0, 0)); pop_in(l1, 0.8)
    b2 = box('WidthBar', (0.0015, GW, 0.0015), (0.0, (yg0 + yg1) / 2, 0.003), em); pop_in(b2, 2.2)
    l2 = text('1/4" WIDE', (0.0, yg0 - 0.03, 0.045), 0.012, em, rot=(math.radians(60), 0, 0)); pop_in(l2, 2.2)
    b3 = box('SpaceBar', (0.0015, GS, 0.0015), (0.06, yg0 + GS / 2, 0.003), em); pop_in(b3, 3.5)
    l3 = text('1.5" APART', (0.0, yg0 - 0.03, 0.06), 0.012, em, rot=(math.radians(60), 0, 0)); pop_in(l3, 3.5)
    camera([(0, (0.03, yg0 - 0.2, 0.11), (0.0, yg0 + 0.01, 0.0)), (d, (0.0, yg0 - 0.17, 0.1), (0.0, yg0 + 0.01, 0.0))], lens=55, fstop=11)

def S10(a, b):  # cut-away: tire presses on the grooved block, water squirts out sideways along the grooves
    sc = new_scene(a, b); studio(0.3); d = dur(a, b); M = mats()
    slab((1.6, 1.6, 0.3), grooved=True, mat=mat_concrete('Block', wet=0.4, scale=2.0)[0])
    w = tire(M, (0, 0, R - 0.003), name='Tire')
    key(w, 'rotation_euler', [(0, Vector((0, 0, 0))), (d, Vector((-0.5, 0, 0)))], interp='LINEAR')
    wm, _ = mat_simple('Jet', (0.25, 0.6, 1.0), 0.05, emit=(0.15, 0.5, 1.0), estr=1.0)
    random.seed(12)
    for i in range(110):
        k = random.randint(-6, 6); y = k * GS + GW / 2; s = random.choice((-1, 1))
        tb = random.uniform(0.2, d - 0.5)
        dr = sphere('Squirt', 0.01, (s * 0.15, y, -GD / 2), wm, sub=2)
        key(dr, 'scale', [(0, Vector((0.01, 0.01, 0.01))), (tb, Vector((0.01, 0.01, 0.01))), (tb + 0.05, Vector((3.0, 0.7, 0.7)))])
        key(dr, 'location', [(tb, Vector((s * 0.15, y, -GD / 2))), (tb + 0.5, Vector((s * random.uniform(0.75, 0.95), y, random.uniform(0.01, 0.06))))], interp='LINEAR')
    camera([(0, (1.5, -2.2, 0.6), (0, 0, 0.25)), (d, (1.35, -2.0, 0.55), (0, 0, 0.25))], lens=35, fstop=6)

def S11(a, b):  # same landing on a grooved runway: wheels spin, spray is low and thin, brakes grip
    def cam(t): return ((3.0, -3.6 + 0.4 * t / 3.6, 0.55), (-0.2, 1.0, 0.9))
    landing(a, b, cam, tc=0.6, grooved=True, spin=True, spray=0.5, speed=40.0, lens=28)

def S12(a, b):  # light rain: a worker crouches and runs his hand over the grooves, water flowing in them
    sc = new_scene(a, b); d = dur(a, b)
    world_hdri(OVC, 0.55, 1.0, 'overcast'); sun(0.6, 20, 200, (0.9, 0.95, 1.0), 6)
    random.seed(2); runway(600, -200, grooved=True, water=False, wet=0.9)
    arm = person_at('Worker', (1.2, 2.6, 0), (0.0, 0.6, 0))
    pose(arm, 0.0, STANCES['relax']); look(arm, 0.0, 16); pose(arm, 1.0, STANCES['relax']); pose(arm, 1.7, STANCES['point_r']); pose(arm, d, STANCES['point_r'])
    cp = (-1.3, -1.6, 0.45); tg = (0.4, 1.0, 0.55)
    camera([(0, cp, tg), (d, (-1.15, -1.4, 0.42), tg)], lens=32, fstop=3.2)
    rain(cp, tg, strength=0.3, d=d)

def S13(a, b):  # dusk highway bridge: a grooved, wet concrete deck, cars' headlights coming toward the camera
    sc = new_scene(a, b); d = dur(a, b)
    world_hdri(DUSK, 0.5, 2.0, 'dusk'); sun(1.5, 4, 235, (1, 0.65, 0.4), 2)
    gm, _ = mat_concrete('Deck', grooved=True, wet=0.8)
    plane('Deck', 16, 600, (0, 250, 0), gm)
    bm, _ = mat_textured('Barrier', ['concrete_floor_02'], 1.0, (0.5, 0.5, 0.48), rough=(0.6, 0.9))
    for x in (-8.2, 8.2): box('Barrier', (0.5, 600, 0.85), (x, 250, 0.42), bm, bevel=0.05)
    pm, _ = mat_simple('Lane', (0.85, 0.85, 0.82), 0.4, coat=0.5)
    for y in range(-20, 560, 12): box('Dash', (0.15, 3.0, 0.004), (0, y, 0.002), pm)
    st, _ = mat_simple('Pole', (0.4, 0.41, 0.42), 0.4, 0.7); lm, _ = mat_emit('Lamp', (1, 0.8, 0.5), 25)
    for y in range(10, 560, 45):
        cyl('Pole', 0.09, 9, (8.2, y, 4.5), st, verts=12); box('Arm', (2.2, 0.12, 0.12), (7.1, y, 9.0), st)
        box('LampHead', (0.6, 0.25, 0.1), (6.1, y, 8.95), lm)
    wtr, _ = mat_simple('River', (0.02, 0.04, 0.05), 0.05, coat=1.0)
    plane('River', 600, 800, (0, 250, -30), wtr)
    for i, (x, y0, v) in enumerate([(-2.0, 70, 26.0), (2.0, 220, -24.0), (-2.0, 190, 26.0)]):
        g = car_lights((0, 0, 0), on=True, strength=700)
        rig = parent_all(g, 'Car%d' % i)
        if v > 0:   # oncoming lane: drives toward the camera (-Y)
            rig.rotation_euler = (0, 0, math.pi)
            key(rig, 'location', [(0, Vector((x, y0, 0))), (d, Vector((x, y0 - v * d, 0)))], interp='LINEAR')
        else:
            key(rig, 'location', [(0, Vector((x, y0 - 160, 0))), (d, Vector((x, y0 - 160 - v * d, 0)))], interp='LINEAR')
    camera([(0, (0.6, -4.0, 0.35), (-0.4, 12.0, 0.2)), (d, (0.6, -3.4, 0.35), (-0.4, 12.0, 0.2))], lens=26, fstop=4)

SHOTS = [S00, S01, S02, S03, S04, S05, S06, S07, S08, S09, S10, S11, S12, S13]
