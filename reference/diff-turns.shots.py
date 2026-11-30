# Shots for "Your Car's Wheels Secretly Spin at Different Speeds" (how a car differential works). One function per line.
# Z up, metres. Cars drive along +Y; wheel axles along X. Person faces -Y at rot_z=0 (his right hand is on -X).
def dur(a, b): return (b - a) / FPS

_cyl = cyl
def cyl(*args, **kw):
    o = _cyl(*args, **kw)
    try: o.data.set_sharp_from_angle(angle=math.radians(35))
    except Exception:
        for p in o.data.polygons: p.use_smooth = False
    return o

# ---------------------------------------------------------------- materials
def mats():
    M = {}
    M['asphalt'] = mat_textured('Asphalt', ['asphalt_02', 'asphalt_04'], 0.35, (0.16, 0.16, 0.165))[0]
    M['floor'] = mat_textured('GarageFloor', ['concrete_floor_02'], 0.45, (0.45, 0.45, 0.44), rough=(0.35, 0.75), tint=(0.85, 0.85, 0.84))[0]
    M['brick'] = mat_textured('Brick', ['painted_brick'], 0.5, (0.7, 0.7, 0.68), rough=(0.8, 0.95))[0]
    M['rubber'] = tire_mat()
    M['rim'] = mat_simple('Rim', (0.62, 0.63, 0.65), 0.22, 1.0)[0]
    M['dark'] = mat_simple('DarkMetal', (0.03, 0.03, 0.032), 0.45, 0.6)[0]
    M['red'] = mat_simple('CaliperRed', (0.42, 0.025, 0.018), 0.42, 0.1, coat=0.25)[0]
    M['pad'] = mat_simple('PadFriction', (0.09, 0.08, 0.07), 0.9)[0]
    M['steel'] = mat_simple('Steel', (0.55, 0.56, 0.58), 0.3, 1.0)[0]
    M['glass'] = mat_glass('Glass', (0.96, 0.98, 1.0), 0.02)[0]
    M['fluid'] = mat_simple('BrakeFluid', (0.85, 0.5, 0.1), 0.05, trans=0.85, ior=1.45)[0]
    M['studio'] = mat_simple('StudioFloor', (0.04, 0.04, 0.045), 0.5)[0]
    M['cabglass'] = mat_simple('CarGlass', (0.015, 0.017, 0.02), 0.04, coat=1.0)[0]
    M['grass'] = mat_textured('Grass', ['aerial_grass_rock'], 0.12, (0.18, 0.26, 0.09), rough=(0.85, 1.0), bump=0.8, tint=(0.55, 0.85, 0.45))[0]
    return M

def tire_mat():
    m, nt, p = nodes_mat('Tire')
    p.inputs['Base Color'].default_value = (0.025, 0.025, 0.027, 1); p.inputs['Roughness'].default_value = 0.78
    tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 300
    nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.15
    nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m

def disc_mat(name='Disc', glow=0.0):
    """Cast-iron rotor with concentric machining rings; returns (material, emission-strength socket) for the heat glow."""
    m, nt, p = nodes_mat(name)
    p.inputs['Metallic'].default_value = 1.0
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sx.inputs[0])
    cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(sx.outputs['Y'], cb.inputs['Y']); nt.links.new(sx.outputs['Z'], cb.inputs['Z'])
    ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; nt.links.new(cb.outputs[0], ln.inputs[0])
    # rings: sin of radius
    mr = nt.nodes.new('ShaderNodeMath'); mr.operation = 'MULTIPLY'; mr.inputs[1].default_value = 2400.0; nt.links.new(ln.outputs['Value'], mr.inputs[0])
    sn = nt.nodes.new('ShaderNodeMath'); sn.operation = 'SINE'; nt.links.new(mr.outputs[0], sn.inputs[0])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 18; n.inputs['Detail'].default_value = 4
    nt.links.new(ln.outputs['Value'], n.inputs['W']) if 'W' in n.inputs else None
    nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.08; ad.inputs[2].default_value = 0.3
    nt.links.new(sn.outputs[0], ad.inputs[0]); nt.links.new(ad.outputs[0], p.inputs['Roughness'])
    hat = nt.nodes.new('ShaderNodeMapRange'); hat.inputs['From Min'].default_value = 0.068; hat.inputs['From Max'].default_value = 0.072
    nt.links.new(ln.outputs['Value'], hat.inputs['Value'])
    cm = nt.nodes.new('ShaderNodeMix'); cm.data_type = 'RGBA'; nt.links.new(hat.outputs['Result'], cm.inputs['Factor'])
    cm.inputs[6].default_value = (0.12, 0.11, 0.1, 1); cm.inputs[7].default_value = (0.36, 0.36, 0.37, 1)
    nt.links.new(cm.outputs[2], p.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.08; bp.inputs['Distance'].default_value = 0.0005
    nt.links.new(sn.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])
    rm = nt.nodes.new('ShaderNodeMapRange'); rm.inputs['From Min'].default_value = 0.08; rm.inputs['From Max'].default_value = 0.11
    nt.links.new(ln.outputs['Value'], rm.inputs['Value'])
    gm = nt.nodes.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; nt.links.new(rm.outputs['Result'], gm.inputs[0]); nt.links.new(n.outputs['Fac'], gm.inputs[1])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(gm.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = (0, 0, 0, 1); mx.inputs[7].default_value = (1.0, 0.16, 0.01, 1)
    nt.links.new(mx.outputs[2], inp(p, 'Emission Color', 'Emission'))
    es = inp(p, 'Emission Strength'); es.default_value = glow
    return m, es

def key_glow(es, pts): key_socket(es, pts)

# ---------------------------------------------------------------- brake / wheel kit
def tube(name, pts, r, mat, verts=12):
    out = []
    for p0, p1 in zip(pts[:-1], pts[1:]):
        p0 = Vector(p0); p1 = Vector(p1); L = (p1 - p0).length
        c = cyl(name, r, L, (0, 0, 0), mat, verts=verts)
        c.location = (p0 + p1) / 2; c.rotation_euler = (p1 - p0).to_track_quat('Z', 'Y').to_euler(); out.append(c)
        out.append(sphere(name + 'J', r, tuple(p1), mat, sub=1))
    return out

def rotor(M, dm, r=0.165, th=0.028, vented=True, cut=False):
    """Vented disc, axle along X, centred at the origin of the returned rig."""
    rig = bpy.data.objects.new('Rotor', None); link(rig); P = []
    pt = th * 0.3
    for s in (-1, 1):
        P.append(cyl('Plate', r, pt, (s * (th / 2 - pt / 2), 0, 0), dm, rot=(0, math.radians(90), 0), verts=96))
    P.append(cyl('Hat', r * 0.48, th * 1.6, (0.02, 0, 0), dm, rot=(0, math.radians(90), 0), verts=64))
    if vented:
        n = 36
        for k in range(n):
            a = 2 * math.pi * k / n
            v = box('Vane', (th - 2 * pt, r * 0.42, 0.006), (0, 0, 0), M['dark'])
            rr = r * 0.74; v.location = (0, rr * math.cos(a), rr * math.sin(a)); v.rotation_euler = (a + math.radians(90 + 18), 0, 0)
            P.append(v)
    for k in range(5):
        a = 2 * math.pi * k / 5
        P.append(cyl('Stud', 0.007, 0.07, (0.05, 0.055 * math.cos(a), 0.055 * math.sin(a)), M['steel'], rot=(0, math.radians(90), 0), verts=12))
    for o in P: o.parent = rig
    return rig

def caliper(M, side=1, r=0.165, ang=120, pads=True):
    """Red floating caliper straddling the rotor rim at angle ang (deg, 90 = top). Returns (rig, [pad objects])."""
    rig = bpy.data.objects.new('Caliper', None); link(rig)
    a = math.radians(ang); rc = r - 0.035
    rig.location = (0, rc * math.cos(a), rc * math.sin(a)); rig.rotation_euler = (a - math.radians(90), 0, 0)
    P = []
    P.append(box('CalBody', (0.035, 0.13, 0.075), (side * 0.035, 0, 0.012), M['red'], bevel=0.012))
    P.append(box('CalBack', (0.03, 0.12, 0.07), (-side * 0.032, 0, 0.012), M['red'], bevel=0.01))
    P.append(box('CalBridge', (0.1, 0.1, 0.03), (0, 0, 0.055), M['red'], bevel=0.01))
    P.append(cyl('Bleeder', 0.005, 0.03, (side * 0.03, 0.05, 0.06), M['steel'], verts=8))
    pl = []
    if pads:
        for s in (-1, 1):
            pd = box('Pad', (0.012, 0.11, 0.05), (s * 0.022, 0, 0.0), M['pad'], bevel=0.003); pl.append((pd, s)); P.append(pd)
    for o in P: o.parent = rig
    return rig, pl

def squeeze(pads, t0, t1, gap=0.022, closed=0.0155, pulses=None):
    for pd, s in pads:
        if pulses:
            pts = [(0, Vector((s * gap, 0, 0)))]
            for (ta, tb) in pulses: pts += [(ta, Vector((s * gap, 0, 0))), (ta + 0.04, Vector((s * closed, 0, 0))), (tb, Vector((s * closed, 0, 0))), (tb + 0.04, Vector((s * gap, 0, 0)))]
            key(pd, 'location', pts, interp='LINEAR')
        else:
            key(pd, 'location', [(0, Vector((s * gap, 0, 0))), (t0, Vector((s * gap, 0, 0))), (t1, Vector((s * closed, 0, 0)))])

def wheel(M, loc, side=1, r=0.33, w=0.22, dm=None, cal_ang=110, name='Wheel'):
    """Road wheel; outer face towards side*X. Returns (rig, spin) — rotate spin about X (negative = rolling +Y)."""
    rig = bpy.data.objects.new(name, None); link(rig); rig.location = loc
    spin = bpy.data.objects.new('Spin', None); link(spin); spin.parent = rig
    tr = 0.075
    bpy.ops.mesh.primitive_torus_add(major_radius=r - tr, minor_radius=tr, major_segments=96, minor_segments=24)
    t = bpy.context.active_object; t.name = 'Tire'; t.rotation_euler = (0, math.radians(90), 0); t.scale = (1, 1, w / (2 * tr))
    bpy.ops.object.shade_smooth(); t.data.materials.append(M['rubber']); t.parent = spin
    bpy.ops.mesh.primitive_torus_add(major_radius=r - 2 * tr + 0.01, minor_radius=0.012, major_segments=96, minor_segments=12)
    lip = bpy.context.active_object; lip.rotation_euler = (0, math.radians(90), 0); lip.location = (side * w * 0.3, 0, 0)
    bpy.ops.object.shade_smooth(); lip.data.materials.append(M['rim']); lip.parent = spin
    rb = cyl('Barrel', r - 2 * tr + 0.005, w * 0.85, (0, 0, 0), M['rim'], rot=(0, math.radians(90), 0), verts=96)
    rb.parent = spin
    for o in [rb]:
        # hollow out the barrel so the rotor shows between the spokes
        c = cyl('BarrelCut', r - 2 * tr - 0.008, w * 0.9, (0, 0, 0), None, rot=(0, math.radians(90), 0), verts=96); c.hide_render = True; c.display_type = 'WIRE'
        c.parent = spin
        md = o.modifiers.new('hollow', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = c
    rr = r - 2 * tr
    for k in range(5):
        a = 2 * math.pi * k / 5
        s_ = box('Spoke', (0.02, 0.045, rr - 0.04), (0, 0, 0), M['rim'], bevel=0.006)
        s_.parent = spin; s_.location = (side * w * 0.33, (rr / 2 + 0.02) * math.cos(a), (rr / 2 + 0.02) * math.sin(a)); s_.rotation_euler = (a - math.radians(90), 0, 0)
    hc = cyl('HubCap', 0.05, 0.03, (side * w * 0.35, 0, 0), M['rim'], rot=(0, math.radians(90), 0), verts=32); hc.parent = spin
    dm = dm or disc_mat()[0]
    rt = rotor(M, dm, r=rr * 0.85); rt.parent = spin; rt.location = (-side * 0.0, 0, 0)
    rt.scale = (side, 1, 1)
    cr, pads = caliper(M, side, r=rr * 0.85, ang=cal_ang)
    cr.parent = rig
    bp = cyl('Backplate', rr * 0.8, 0.004, (-side * 0.06, 0, 0), M['dark'], rot=(0, math.radians(90), 0), verts=64); bp.parent = rig
    return rig, spin

def roll(spin, pts_y, r=0.33):
    """Key the wheel spin from a list of (t, distance travelled)."""
    key(spin, 'rotation_euler', [(t, Vector((-y / r, 0, 0))) for t, y in pts_y], interp='LINEAR')

TAIL = {}
def car(M, color=(0.03, 0.045, 0.07), dm=None, name='Car', lights=True):
    """Simple hatchback; origin on the ground at the body centre, nose +Y. Returns (rig, body, wheels{fl,fr,rl,rr})."""
    rig = bpy.data.objects.new(name, None); link(rig)
    body = bpy.data.objects.new('Body', None); link(body); body.parent = rig
    pm, _ = mat_simple('CarPaint', color, 0.25, 0.55, coat=1.0)
    lo = box('Lower', (1.8, 4.3, 0.62), (0, 0, 0.64), pm, bevel=0.12, segs=5)
    for y in (-1.33, 1.38):
        c = cyl('ArchCut', 0.385, 2.4, (0, y, 0.33), None, rot=(0, math.radians(90), 0), verts=64); c.hide_render = True; c.display_type = 'WIRE'
        md = lo.modifiers.new('arch', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = c; c.parent = body
    cab = box('Cabin', (1.62, 2.4, 0.56), (0, -0.25, 1.2), M['cabglass'], bevel=0.16, segs=5)
    tp_ = cab.modifiers.new('taper', 'SIMPLE_DEFORM'); tp_.deform_method = 'TAPER'; tp_.factor = -0.55; tp_.deform_axis = 'Z'
    cab.modifiers.move(len(cab.modifiers) - 1, 0)
    roof = box('Roof', (1.22, 1.55, 0.06), (0, -0.28, 1.47), pm, bevel=0.03)
    for o in (lo, cab, roof): o.parent = body
    for sx in (-1, 1):
        box('Mirror', (0.18, 0.08, 0.1), (sx * 0.95, 0.75, 1.05), pm, bevel=0.03).parent = body
    if lights:
        hm, _ = mat_emit('Head', (1, 0.95, 0.85), 6); tm, tp = mat_emit('Tail', (1, 0.03, 0.02), 1.5)
        for sx in (-1, 1):
            box('HeadL', (0.4, 0.05, 0.1), (sx * 0.6, 2.14, 0.8), hm).parent = body
            box('TailL', (0.38, 0.05, 0.1), (sx * 0.62, -2.14, 0.86), tm).parent = body
        TAIL[body.name] = tp.inputs['Strength']
    W = {}
    for k, (x, y) in dict(fl=(-0.8, 1.38), fr=(0.8, 1.38), rl=(-0.8, -1.33), rr=(0.8, -1.33)).items():
        rg, sp = wheel(M, (x, y, 0.33), side=(1 if x > 0 else -1), dm=dm, name='W' + k)
        rg.parent = rig; W[k] = (rg, sp)
    return rig, body, W

def garage(M, lamp=900):
    plane('Floor', 30, 30, (0, 0, 0), M['floor'])
    box('BackWall', (14, 0.25, 4), (0, 4.0, 2), M['brick']); box('SideWall', (0.25, 14, 4), (-4.5, 0, 2), M['brick'])
    lm = mat_emit('Tube', (1, 0.97, 0.92), 18)[0]
    for x in (-1.2, 1.2):
        box('Fixture', (0.12, 1.4, 0.05), (x, 0.5, 3.2), lm); light('AREA', (x, 0.5, 3.15), lamp, (1, 0.96, 0.9), 1.4)
    bench = box('Bench', (2.2, 0.7, 0.9), (2.2, 3.4, 0.45), mat_simple('BenchPaint', (0.12, 0.2, 0.32), 0.5, 0.3)[0], bevel=0.01)
    box('Toolboard', (2.0, 0.04, 1.0), (2.2, 3.85, 1.6), mat_simple('Pegboard', (0.45, 0.35, 0.25), 0.8)[0])
    world_hdri('studio_small_09', 0.25, 0, 'studio')

def studio(M, key_e=420):
    global _hide
    world_hdri('studio_small_09', 0.3, 0, 'studio')
    plane('Floor', 30, 30, (0, 0, 0), M['studio'])
    for (loc, rot) in (((-3.0, 0, 3), (0, math.radians(90), 0)), ((0, 3.0, 3), (math.radians(90), 0, 0)), ((3.0, 0, 3), (0, math.radians(90), 0))):
        w_ = plane('Backdrop', 12, 12, loc, M['studio']); w_.rotation_euler = rot
    k = light('AREA', (-1.6, -2.2, 1.9), key_e, (1, 0.96, 0.9), 2.0); aim(k, (0, 0, 0.2))
    rl = light('AREA', (1.8, 1.8, 1.6), key_e * 0.6, (0.85, 0.9, 1.0), 1.6); aim(rl, (0, 0, 0.2))
    for l in (k, rl):
        try: l.visible_camera = False
        except Exception: pass

def smoke(loc, t0, t1, n=10, seed=1, rise=0.6, size=0.12, col=(0.75, 0.75, 0.75), dens=1.2):
    random.seed(seed)
    m = bpy.data.materials.new('Smoke'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); v = nt.nodes.new('ShaderNodeVolumePrincipled')
    v.inputs['Color'].default_value = (*col, 1); v.inputs['Density'].default_value = dens; nt.links.new(v.outputs['Volume'], o.inputs['Volume'])
    for i in range(n):
        tb = t0 + (t1 - t0) * i / n
        s = sphere('Puff', size, loc, m, sub=2)
        p0 = Vector(loc) + Vector((random.uniform(-0.03, 0.03), random.uniform(-0.05, 0.05), 0))
        p1 = p0 + Vector((random.uniform(-0.15, 0.15), random.uniform(-0.3, 0.1), rise))
        key(s, 'location', [(tb, p0), (tb + 1.2, p1)], interp='LINEAR')
        key(s, 'scale', [(0, Vector((0, 0, 0))), (tb - 0.01, Vector((0, 0, 0))), (tb, Vector((0.4, 0.4, 0.4))), (tb + 1.2, Vector((1.8, 1.8, 1.8))), (tb + 1.25, Vector((0, 0, 0)))])

def brake_y(t, y0, v0, tb, dec):
    """Distance along Y: constant v0 until tb, then constant deceleration dec until stop."""
    if t <= tb: return y0 + v0 * t
    ts = v0 / dec; dt = min(t - tb, ts)
    return y0 + v0 * tb + v0 * dt - 0.5 * dec * dt * dt

def spin(o, t0, t1, rev, axis=0, start=0.0):
    for t, v in ((t0, start), (t1, start + rev * 2 * math.pi)):
        o.rotation_euler[axis] = v; o.keyframe_insert('rotation_euler', index=axis, frame=F(t))
    for fc in fcurves_of(o.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'


# ================================================================ differential kit
# Axles along X, driveshaft along -Y, Z up. Everything of one assembly hangs under a root empty.
def gmats(M):
    M['gear'] = mat_simple('GearSteel', (0.62, 0.62, 0.64), 0.22, 1.0)[0]
    M['case'] = mat_simple('CastIron', (0.16, 0.16, 0.17), 0.48, 0.85)[0]
    M['axle'] = mat_simple('AxleSteel', (0.5, 0.5, 0.52), 0.3, 1.0)[0]
    M['ylw'] = mat_simple('MarkYellow', (0.9, 0.62, 0.04), 0.4, 0.0, coat=0.3)[0]
    M['blu'] = mat_simple('MarkBlue', (0.05, 0.3, 0.85), 0.4, 0.0, coat=0.3)[0]
    return M

def emp(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); link(e); e.parent = parent; e.location = loc; e.rotation_euler = rot; return e

def spur(name, parent, r, width, n, mat, h=0.009, phase=0.0, face=False):
    """Gear whose axis is the parent's local Z. face=True: teeth stand on the +Z face (crown/ring gear)."""
    P = []
    if face:
        P.append(cyl(name + 'Body', r, width, (0, 0, -width / 2), mat, verts=128))
        for k in range(n):
            a = phase + 2 * math.pi * k / n
            t = box(name + 'T', (r * 0.26, 2 * math.pi * r * 0.87 / n * 0.5, h), (r * 0.86 * math.cos(a), r * 0.86 * math.sin(a), h / 2), mat, bevel=0.0015)
            t.rotation_euler = (0, 0, a); P.append(t)
    else:
        P.append(cyl(name + 'Body', r - h * 0.5, width, (0, 0, 0), mat, verts=64))
        for k in range(n):
            a = phase + 2 * math.pi * k / n
            t = box(name + 'T', (h * 1.2, 2 * math.pi * r / n * 0.5, width), (r * math.cos(a), r * math.sin(a), 0), mat, bevel=0.0012)
            t.rotation_euler = (0, 0, a); P.append(t)
    for o in P: o.parent = parent
    return P

def bevel(name, parent, rb, rs, width, n, mat, h=0.008, phase=0.0):
    """Bevel gear on the parent's local Z: big end (radius rb) at z=0, small end (rs) at z=width."""
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=rb - h * 0.5, radius2=rs - h * 0.5, depth=width, location=(0, 0, width / 2))
    c = bpy.context.active_object; c.name = name + 'Cone'; c.data.materials.append(mat); c.parent = parent
    beta = math.atan2(rb - rs, width); L = math.hypot(rb - rs, width); rm = (rb + rs) / 2
    for k in range(n):
        a = phase + 2 * math.pi * k / n
        t = box(name + 'T', (h, 2 * math.pi * rm / n * 0.48, L * 0.98), (rm * math.cos(a), rm * math.sin(a), width / 2), mat, bevel=0.001)
        t.rotation_euler = (0, -beta, a); t.parent = parent
    hub = cyl(name + 'Hub', rs * 0.6, 0.02, (0, 0, width + 0.008), mat, verts=32); hub.parent = parent
    return c

def diff(M, loc=(0, 0, 0.33), wheels=True, axle_len=0.66, pinion=True, ring=True, locker=False, wheel_x=0.76, shaft=0.35):
    """Open differential. Returns dict of the parts to animate (see drive())."""
    gmats(M)
    D = {}
    root = emp('DiffRoot', None, loc); D['root'] = root
    case = emp('Case', root); D['case'] = case
    # case: two flanges + four diagonal bars + the cross pin
    for s in (-1, 1):
        f = cyl('Flange', 0.15, 0.016, (s * 0.102, 0, 0), M['case'], rot=(0, math.radians(90), 0), verts=96, bevel=0.003); f.parent = case
        hb = cyl('Boss', 0.04, 0.05, (s * 0.13, 0, 0), M['case'], rot=(0, math.radians(90), 0), verts=48); hb.parent = case
    for k in range(4):
        a = math.radians(45 + 90 * k)
        b_ = cyl('Bar', 0.013, 0.2, (0, 0.14 * math.cos(a), 0.14 * math.sin(a)), M['case'], rot=(0, math.radians(90), 0), verts=24); b_.parent = case
    pn = cyl('CrossPin', 0.012, 0.23, (0, 0, 0), M['axle'], verts=24); pn.parent = case
    for s in (-1, 1):
        pb = box('PinBridge', (0.05, 0.22, 0.024), (0, 0, s * 0.112), M['case'], bevel=0.004); pb.parent = case
    # spider gears (on the cross pin, children of the case)
    sp = []
    for s, rot in ((1, (math.pi, 0, 0)), (-1, (0, 0, 0))):
        rg = emp('SpiderRig', case, (0, 0, s * 0.08), rot); spn = emp('Spider', rg)
        bevel('Spider', spn, 0.08, 0.05, 0.03, 14, M['gear'], phase=math.pi / 14); sp.append(spn)
    D['spiders'] = sp
    # side gears + half axles (NOT children of the case)
    side = {}
    for s, rot in ((1, (0, math.radians(-90), 0)), (-1, (0, math.radians(90), 0))):
        rg = emp('SideRig', root, (s * 0.08, 0, 0), rot); spn = emp('Side', rg)
        bevel('Side', spn, 0.08, 0.05, 0.03, 14, M['gear'])
        ax = cyl('HalfAxle', 0.022, axle_len, (0, 0, -axle_len / 2), M['axle'], verts=32); ax.parent = spn
        fl = cyl('AxleFlange', 0.07, 0.014, (0, 0, -axle_len), M['axle'], verts=48); fl.parent = spn
        mk = box('Mark', (0.05, 0.016, 0.018), (0.035, 0, -axle_len + 0.002), M['ylw' if s > 0 else 'blu']); mk.parent = spn
        side[s] = spn
    D['side'] = side
    if ring:
        rr = emp('RingRig', case, (0.112, 0, 0), (0, math.radians(90), 0))
        P = spur('Ring', rr, 0.2, 0.026, 45, M['gear'], h=0.012, phase=-math.pi / 2, face=True)
        cut = cyl('RingHole', 0.118, 0.1, (0, 0, 0), None, verts=96); cut.parent = rr; cut.hide_render = True; cut.display_type = 'WIRE'
        md = P[0].modifiers.new('hole', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = cut
        for k in range(12):
            a = 2 * math.pi * k / 12
            bt = cyl('RingBolt', 0.008, 0.012, (0.14 * math.cos(a), 0.14 * math.sin(a), 0.004), M['axle'], verts=6); bt.parent = rr
    if pinion:
        pr = emp('PinionRig', root, (0.156, -0.175, 0), (math.radians(-90), 0, 0)); ps = emp('Pinion', pr)
        spur('Pinion', ps, 0.036, 0.05, 9, M['gear'], h=0.012)
        sh = cyl('Driveshaft', 0.026, shaft, (0, 0, -0.025 - shaft / 2), M['axle'], verts=32); sh.parent = ps
        yk = box('Yoke', (0.09, 0.03, 0.05), (0, 0, -0.03 - shaft), M['axle'], bevel=0.008); yk.parent = ps
        D['pinion'] = ps
    if locker:
        lk = emp('LockRig', side[-1], (0, 0, 0)); D['locker'] = lk
        c = cyl('LockCollar', 0.05, 0.05, (0, 0, 0), M['gear'], verts=64, bevel=0.004); c.parent = lk
        for k in range(8):
            a = 2 * math.pi * k / 8
            t = box('Dog', (0.014, 0.014, 0.018), (0.036 * math.cos(a), 0.036 * math.sin(a), 0.032), M['gear']); t.parent = lk
    D['wheels'] = {}
    if wheels:
        for s in (1, -1):
            rg, spn = wheel(M, (s * wheel_x, 0, 0), side=s, name='DW')
            rg.parent = root; rg.location = (s * wheel_x, 0, 0)
            D['wheels'][s] = spn
    return D

def drive(D, d, thc, phi, n=48):
    """Key the whole train. thc(t): case angle about +X; phi(t): spider spin (right wheel = thc + phi, left = thc - phi)."""
    ts = [d * i / n for i in range(n + 1)]
    key(D['case'], 'rotation_euler', [(t, Vector((thc(t), 0, 0))) for t in ts], interp='LINEAR')
    for s in D['spiders']: key(s, 'rotation_euler', [(t, Vector((0, 0, phi(t)))) for t in ts], interp='LINEAR')
    key(D['side'][1], 'rotation_euler', [(t, Vector((0, 0, -(thc(t) + phi(t))))) for t in ts], interp='LINEAR')
    key(D['side'][-1], 'rotation_euler', [(t, Vector((0, 0, thc(t) - phi(t)))) for t in ts], interp='LINEAR')
    if 'pinion' in D: key(D['pinion'], 'rotation_euler', [(t, Vector((0, 0, -5 * thc(t)))) for t in ts], interp='LINEAR')
    for s, spn in D['wheels'].items():
        key(spn, 'rotation_euler', [(t, Vector((thc(t) + s * phi(t), 0, 0))) for t in ts], interp='LINEAR')

def lot(M):
    """Empty asphalt parking lot with a few faded stall lines."""
    world_hdri('kloofendal_48d_partly_cloudy_puresky', 0.8, math.radians(60)); sun(2.2, 38, 140)
    plane('Lot', 120, 120, (0, 0, 0), M['asphalt'])
    pm = mat_paint('Stall', worn=0.25)[0]
    for k in range(-6, 7):
        box('Stall', (0.12, 5.0, 0.003), (k * 2.8, 16.5, 0.0015), pm)
        box('Stall', (0.12, 5.0, 0.003), (k * 2.8, -16.5, 0.0015), pm)
    box('Curb', (40, 0.3, 0.15), (0, 19.2, 0.075), mat_textured('Curb', ['concrete_pavement'], 0.5, (0.6, 0.6, 0.58))[0])
    trees(16, xr=(16, 40), yr=(22, 70), seed=5)

def circle_car(M, rig, W, Rr, alpha, ts, steer=True, solid=False, cx=0.0, cy=0.0):
    """Drive car() CCW around (cx, cy); Rr = radius of the rear-axle midpoint; alpha(t) = angle (rad)."""
    def pose_at(t):
        a = alpha(t); rm = Vector((cx + Rr * math.cos(a), cy + Rr * math.sin(a), 0)); hd = Vector((-math.sin(a), math.cos(a), 0))
        return rm + 1.33 * hd, a
    key(rig, 'location', [(t, pose_at(t)[0]) for t in ts], interp='LINEAR')
    key(rig, 'rotation_euler', [(t, Vector((0, 0, pose_at(t)[1]))) for t in ts], interp='LINEAR')
    wb = 2.71
    R = dict(rl=Rr - 0.8, rr=Rr + 0.8, fl=math.hypot(Rr - 0.8, wb), fr=math.hypot(Rr + 0.8, wb))
    if steer:
        for k in ('fl', 'fr'):
            W[k][0].rotation_euler = (0, 0, math.atan2(wb, Rr + (-0.8 if k == 'fl' else 0.8)))
    a0 = alpha(0)
    for k, (rg, sp) in W.items():
        rk = Rr if (solid and k in ('rl', 'rr')) else R[k]
        roll(sp, [(t, rk * (alpha(t) - a0)) for t in ts])
    return lambda t, lx, ly: (lambda p, a: Vector((p.x + lx * math.cos(a) - ly * math.sin(a), p.y + lx * math.sin(a) + ly * math.cos(a), 0)))(*pose_at(t))

def solid_axle(M, body_lift=0.12):
    def add(rig, body):
        body.location.z = body_lift
        ax = cyl('SolidAxle', 0.04, 1.5, (0, -1.33, 0.33), M['axle'], rot=(0, math.radians(90), 0), verts=32); ax.parent = rig
        for s in (-1, 1):
            lf = box('LeafSpring', (0.07, 1.1, 0.04), (s * 0.55, -1.33, 0.4), M['dark'], bevel=0.01); lf.parent = rig
    return add

def bench_scene(M, lamp=800):
    garage(M, lamp)
    bm = mat_simple('BenchTop', (0.28, 0.2, 0.13), 0.7)[0]
    box('BenchTop', (2.2, 0.9, 0.06), (0, 0.6, 0.9), bm, bevel=0.005)
    for x in (-1.0, 1.0):
        for y in (0.25, 0.95): box('BenchLeg', (0.07, 0.07, 0.87), (x, y, 0.435), M['dark'])
    for x in (-0.38, 0.38):
        box('VBlock', (0.08, 0.16, 0.2), (x, 0.6, 1.03), M['dark'], bevel=0.01)

# ================================================================ shots
def S00(a, b):  # hook: low chase cam behind a car with one solid rear axle, turning hard in a lot; inner rear tire smokes
    sc = new_scene(a, b); d = dur(a, b); M = gmats(mats()); lot(M)
    rig, body, W = car(M, (0.55, 0.06, 0.05))
    solid_axle(M)(rig, body)
    N = 30; ts = [d * i / N for i in range(N + 1)]
    Rr = 5.0; v = 3.4
    alpha = lambda t: -0.25 + v * t / Rr
    at = circle_car(M, rig, W, Rr, alpha, ts, solid=True, cx=-5.0)
    for k in range(9):
        t0 = 0.3 + k * (d - 0.9) / 9
        smoke(tuple(at(t0, -0.92, -1.33)), t0, t0 + 0.5, n=2, seed=10 + k, rise=0.35, size=0.16, dens=0.35)
    cam, tgt = camera([(0, (-1.55, -4.4, 0.42), (-0.25, -1.2, 0.36)), (d, (-1.4, -4.1, 0.4), (-0.25, -1.2, 0.36))], lens=24, fstop=4)
    cam.parent = rig; tgt.parent = rig

def S01(a, b):  # parking lot from above: the car circles a man; blue dots trace the inner wheel, yellow dots the longer outer path
    sc = new_scene(a, b); d = dur(a, b); M = gmats(mats()); lot(M)
    rig, body, W = car(M, (0.55, 0.06, 0.05))
    N = 40; ts = [d * i / N for i in range(N + 1)]
    Rr = 4.8; a0 = math.radians(-120); a1 = a0 + math.radians(330)
    alpha = lambda t: a0 + (a1 - a0) * min(1, t / (d - 0.2))
    circle_car(M, rig, W, Rr, alpha, ts)
    for rad, col, glow in ((Rr - 0.8, (0.1, 0.45, 1.0), 6), (Rr + 0.8, (1.0, 0.7, 0.08), 6)):
        em = mat_emit('Trail', col, glow)[0]
        proto = cyl('Dot', 0.075, 0.006, (0, 0, -5), em, verts=16)
        for k in range(84):
            ang = a0 + (a1 - a0) * k / 84
            o = dup(proto, (rad * math.cos(ang), rad * math.sin(ang), 0.004))
            tk = (d - 0.2) * k / 84 + 0.05
            key(o, 'scale', [(0, Vector((0, 0, 0))), (tk, Vector((0, 0, 0))), (tk + 0.1, Vector((1, 1, 1)))], interp='LINEAR')
    arm = person('Watcher', loc=(0, 0, 0), rot_z=math.radians(10), outfit='casual')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 1.4, {'neck01': (0, 0, 18)}); pose(arm, 3.2, {'neck01': (0, 0, -16)}); pose(arm, d, {'neck01': (0, 0, 8)})
    camera([(0, (0.6, -10.5, 8.2), (0, 0.6, 0)), (d, (-0.6, -10.0, 7.9), (0, 0.6, 0))], lens=20, fstop=11)

def S02(a, b):  # low macro beside the inner rear tire on the solid axle: it is dragged sideways, smoke and a black scuff
    sc = new_scene(a, b); d = dur(a, b); M = gmats(mats()); lot(M)
    rig, body, W = car(M, (0.55, 0.06, 0.05))
    solid_axle(M)(rig, body)
    N = 30; ts = [d * i / N for i in range(N + 1)]
    Rr = 4.6; v = 2.6
    alpha = lambda t: v * t / Rr
    at = circle_car(M, rig, W, Rr, alpha, ts, solid=True, cx=-4.6)
    sk = mat_simple('Scuff', (0.012, 0.012, 0.012), 0.7)[0]
    for k in range(26):
        tk = 0.25 + (d - 0.4) * k / 26
        p = at(tk, -0.8, -1.33)
        m = box('Scuff', (0.17, 0.16, 0.002), (p.x, p.y, 0.002), sk); m.rotation_euler = (0, 0, alpha(tk))
        key(m, 'scale', [(0, Vector((0, 0, 0))), (tk, Vector((0, 0, 0))), (tk + 0.05, Vector((1, 1, 1)))], interp='LINEAR')
    for k in range(8):
        t0 = 0.3 + k * (d - 0.8) / 8
        smoke(tuple(at(t0, -0.92, -1.25)), t0, t0 + 0.45, n=2, seed=30 + k, rise=0.3, size=0.13, dens=0.4)
    cam, tgt = camera([(0, (-2.55, -0.2, 0.22), (-0.85, -1.4, 0.16)), (d, (-2.45, -0.4, 0.21), (-0.85, -1.4, 0.16))], lens=30, fstop=3.5)
    cam.parent = rig; tgt.parent = rig

def S03(a, b):  # garage: the axle is cut in two; a spinning driveshaft from the engine ends in the gap, touching nothing
    sc = new_scene(a, b); d = dur(a, b); M = gmats(mats()); garage(M, 800)
    halves = []
    for s in (1, -1):
        rg, spn = wheel(M, (s * 0.76, 0.5, 0.33), side=s, name='CW')
        ax = cyl('HalfAxle', 0.035, 0.7, (s * 0.38, 0.5, 0.33), M['axle'], rot=(0, math.radians(90), 0), verts=32)
        st = box('JackStand', (0.12, 0.25, 0.27), (s * 0.45, 0.5, 0.135), mat_simple('StandRed', (0.5, 0.05, 0.03), 0.5, 0.3)[0], bevel=0.01)
        for o in (ax, rg):
            key(o, 'location', [(0, Vector(o.location)), (0.35, Vector(o.location)), (0.9, Vector(o.location) + Vector((s * 0.06, 0, 0)))])
    ds = emp('DS', None, (0, 0.42, 0.33), (math.radians(-90), 0, 0))
    cyl('Driveshaft', 0.03, 1.4, (0, 0, -0.62), M['axle'], verts=32).parent = ds
    for k in range(4):
        a_ = k * math.pi / 2
        box('UJoint', (0.03, 0.03, 0.08), (0.03 * math.cos(a_), 0.03 * math.sin(a_), 0.04), M['axle']).parent = ds
    key(ds, 'rotation_euler', [(0, Vector((math.radians(-90), 0, 0))), (d, Vector((math.radians(-90), -6 * 2 * math.pi, 0)))], interp='LINEAR')
    sk = mat_emit('Spark', (1, 0.55, 0.12), 30)[0]
    random.seed(4)
    for k in range(14):
        sp_ = sphere('Spark', 0.006, (0, 0.5, 0.33), sk, sub=1)
        v_ = Vector((random.uniform(-0.3, 0.3), random.uniform(-0.6, -0.1), random.uniform(-0.1, 0.5)))
        t0 = 0.05 + random.uniform(0, 0.4)
        key(sp_, 'location', [(t0, Vector((0, 0.5, 0.33))), (t0 + 0.4, Vector((0, 0.5, 0.33)) + v_)], interp='LINEAR')
        key(sp_, 'scale', [(0, Vector((0, 0, 0))), (t0 - 0.01, Vector((0, 0, 0))), (t0, Vector((1, 1, 1))), (t0 + 0.4, Vector((1, 1, 1))), (t0 + 0.42, Vector((0, 0, 0)))], interp='CONSTANT')
    arm = person('Mechanic', loc=(0.55, 1.45, 0), rot_z=math.radians(15), outfit='worker')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 0.8, STANCES['relax']); pose(arm, 1.7, STANCES['point_r'])
    camera([(0, (0.75, -2.3, 0.95), (0.05, 0.5, 0.55)), (d, (0.55, -2.05, 0.9), (0.05, 0.5, 0.55))], lens=28, fstop=4)

def S04(a, b):  # studio: the driveshaft pinion spins the big ring gear, which carries the steel cage around between the axles
    sc = new_scene(a, b); d = dur(a, b); M = gmats(mats()); studio(M, 360)
    D = diff(M)
    drive(D, d, lambda t: -0.9 * t, lambda t: 0.0)
    camera([(0, (0.78, -0.5, 0.66), (0.08, -0.08, 0.33)), (d, (0.7, -0.62, 0.62), (0.06, -0.06, 0.33))], lens=30, fstop=4)

def S05(a, b):  # studio macro inside the cage: two spider gears on the cross pin mesh with the side gear on each half axle
    sc = new_scene(a, b); d = dur(a, b); M = gmats(mats()); studio(M, 300)
    D = diff(M, ring=False, pinion=False)
    pl = light('POINT', (-0.12, 0.32, 0.38), 5, (1, 0.95, 0.88), 0.05)
    try: pl.visible_glossy = False
    except Exception: pass
    drive(D, d, lambda t: -0.25 * t, lambda t: 0.35 * math.sin(t * 1.1))
    camera([(0, (-0.16, 0.5, 0.37), (0, 0, 0.33)), (d, (-0.06, 0.46, 0.35), (0, 0, 0.33))], lens=36, fstop=4.5)

def S06(a, b):  # garage bench: the mechanic stands behind a differential on the bench and looks at it (question)
    sc = new_scene(a, b); d = dur(a, b); M = gmats(mats()); bench_scene(M)
    D = diff(M, loc=(0, 0.6, 1.16), wheels=False, axle_len=0.42)
    drive(D, d, lambda t: -0.35 * t, lambda t: 0.0)
    rig, body, W = car(M, (0.55, 0.06, 0.05)); rig.location = (-2.4, 1.6, 0); rig.rotation_euler = (0, 0, math.radians(-20))
    arm = person('Mechanic', loc=(0.75, 1.7, 0), rot_z=math.radians(-30), outfit='worker')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 1.0, {'neck01': (0, 0, -8)}); pose(arm, 2.2, STANCES['point_r']); pose(arm, d, STANCES['point_r'])
    camera([(0, (0.55, -1.5, 1.55), (0.05, 0.6, 1.2)), (d, (0.4, -1.3, 1.5), (0.05, 0.6, 1.2))], lens=26, fstop=4)

def S07(a, b):  # studio, driving straight: the whole train turns as one, spiders still on their pin, both wheels in step
    sc = new_scene(a, b); d = dur(a, b); M = gmats(mats()); studio(M, 420)
    D = diff(M)
    drive(D, d, lambda t: -1.3 * t, lambda t: 0.0)
    camera([(0, (-0.25, 2.05, 1.05), (0, 0, 0.3)), (d, (0.2, 2.0, 1.0), (0, 0, 0.3))], lens=30, fstop=6)

def S08(a, b):  # studio, turning: the spiders start to roll, the right (outside) wheel runs ahead, the left falls behind
    sc = new_scene(a, b); d = dur(a, b); M = gmats(mats()); studio(M, 420)
    D = diff(M)
    drive(D, d, lambda t: -1.1 * t, lambda t: -0.55 * max(0.0, t - 0.6))
    camera([(0, (-0.3, 0.62, 0.6), (0, 0, 0.33)), (1.2, (-0.3, 0.62, 0.6), (0, 0, 0.33)), (d, (-0.1, 1.85, 1.0), (0, 0, 0.3))], lens=30, fstop=5)

def S09(a, b):  # snowy road: the right rear wheel sits on ice and spins, throwing snow; the left one stands still; a man watches
    sc = new_scene(a, b); d = dur(a, b); M = gmats(mats())
    world_hdri('snowy_field', 0.9, math.radians(30)); sun(1.4, 22, 200, color=(0.95, 0.97, 1.0))
    snow = mat_textured('Snow', ['snow_02'], 0.6, (0.85, 0.87, 0.9), rough=(0.5, 0.8), bump=0.8)[0]
    plane('Snow', 120, 120, (0, 0, 0), snow)
    pk = mat_textured('PackedSnow', ['snow_02'], 0.4, (0.6, 0.62, 0.66), rough=(0.3, 0.6), bump=0.5, tint=(0.62, 0.64, 0.68))[0]
    plane('Road', 6.0, 120, (0.0, 0, 0.003), pk)
    ice = mat_simple('Ice', (0.42, 0.5, 0.58), 0.06, 0.0, coat=1.0)[0]
    ip = plane('IcePatch', 1.0, 1.8, (0.85, -1.4, 0.006), ice)
    rig, body, W = car(M, (0.55, 0.06, 0.05))
    roll(W['rr'][1], [(0, 0.0), (d, 4.5 * d * 2 * math.pi * 0.33)])
    roll(W['rl'][1], [(0, 0.0), (d, 0.0)])
    key(rig, 'location', [(0, Vector((0, 0, 0))), (d * 0.5, Vector((0.01, 0.0, 0))), (d, Vector((0, 0, 0)))])
    wm = mat_simple('SnowSpray', (0.92, 0.94, 0.97), 0.5, sss=0.2)[0]
    random.seed(7)
    for k in range(80):
        o = sphere('Spray', random.uniform(0.02, 0.045), (0.85, -1.6, 0.05), wm, sub=1)
        t0 = 0.15 + random.uniform(0, d - 0.6); p0 = Vector((0.85 + random.uniform(-0.08, 0.08), -1.62, 0.04))
        p1 = p0 + Vector((random.uniform(-0.25, 0.25), random.uniform(-1.6, -0.8), random.uniform(0.25, 0.7)))
        pm_ = (p0 + p1) / 2 + Vector((0, 0, 0.15))
        key(o, 'location', [(t0, p0), (t0 + 0.25, pm_), (t0 + 0.5, p1 - Vector((0, 0, 0.3)))], interp='LINEAR')
        key(o, 'scale', [(0, Vector((0, 0, 0))), (t0 - 0.01, Vector((0, 0, 0))), (t0, Vector((1, 1, 1))), (t0 + 0.5, Vector((1, 1, 1))), (t0 + 0.52, Vector((0, 0, 0)))], interp='CONSTANT')
    arm = person('Driver', loc=(-1.3, 0.0, 0), rot_z=math.radians(57), outfit='casual')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 1.0, {'neck01': (0, 0, -12)}); pose(arm, 2.6, {'neck01': (0, 0, -18)})
    camera([(0, (-2.7, -5.0, 0.75), (-0.4, -1.0, 0.6)), (d, (-2.5, -4.6, 0.72), (-0.35, -1.0, 0.6))], lens=28, fstop=5)

def S10(a, b):  # garage bench: a locker collar slides in and locks both halves; the mechanic points; pull back to the car
    sc = new_scene(a, b); d = dur(a, b); M = gmats(mats()); bench_scene(M)
    D = diff(M, loc=(0, 0.6, 1.16), wheels=False, axle_len=0.42, locker=True)
    tl = 1.35
    drive(D, d, lambda t: -0.8 * t, lambda t: (0.6 * math.sin(t * 2.0)) if t < tl else 0.6 * math.sin(tl * 2.0))
    key(D['locker'], 'location', [(0, Vector((0, 0, -0.2))), (0.5, Vector((0, 0, -0.2))), (tl, Vector((0, 0, -0.1)))])
    rig, body, W = car(M, (0.55, 0.06, 0.05)); rig.location = (-2.4, 1.6, 0); rig.rotation_euler = (0, 0, math.radians(-20))
    arm = person('Mechanic', loc=(0.75, 1.7, 0), rot_z=math.radians(-30), outfit='worker')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 1.6, {'neck01': (0, 0, -10)}); pose(arm, 4.0, {'neck01': (0, 0, 6)})
    camera([(0, (-0.42, -0.25, 1.32), (-0.18, 0.6, 1.16)), (1.8, (-0.4, -0.35, 1.34), (-0.16, 0.6, 1.16)), (d, (-0.7, -3.3, 1.65), (-0.6, 0.9, 1.0))], lens=28, fstop=4)

SHOTS = [S00, S01, S02, S03, S04, S05, S06, S07, S08, S09, S10]
