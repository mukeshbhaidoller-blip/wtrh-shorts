# Shots for "Why Concrete Trucks Never Let Their Drum Stop" (truck mixer: segregation, spinning drum, spiral blades,
# reverse discharge, hydration clock (ASTM C94 90 min / 300 rev), washout). One function per line.
# Z up, metres. Truck local frame: front = +Y. Person faces -Y at rot_z=0. t = seconds from the shot start.
import bmesh
from mathutils import Matrix

def dur(a, b): return (b - a) / FPS

TILT = math.radians(13)          # drum axis tilt (rear end up)
DL = 6.0                         # drum length (m)

def drum_r(s):
    """Drum radius along its axis, s = 0 (front, closed) .. 1 (rear opening)."""
    if s < 0.12: return 0.78 + 0.42 * math.sin(s / 0.12 * math.pi / 2)
    if s < 0.5: return 1.2
    return 1.2 - 0.76 * ((s - 0.5) / 0.5) ** 1.15

# ---------------------------------------------------------------- materials
def stripe_mat(name, base=(0.85, 0.85, 0.83), stripe=(0.75, 0.16, 0.04), k=1.15):
    """Glossy drum paint with two helical stripes (object coords, axis = local Z) so the spin is visible."""
    m, nt, p = nodes_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])
    at = nt.nodes.new('ShaderNodeMath'); at.operation = 'ARCTAN2'
    nt.links.new(sep.outputs['Y'], at.inputs[0]); nt.links.new(sep.outputs['X'], at.inputs[1])
    m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = 2.0
    nt.links.new(at.outputs['Value'], m2.inputs[0])
    mz = nt.nodes.new('ShaderNodeMath'); mz.operation = 'MULTIPLY'; mz.inputs[1].default_value = k
    nt.links.new(sep.outputs['Z'], mz.inputs[0])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'
    nt.links.new(m2.outputs['Value'], ad.inputs[0]); nt.links.new(mz.outputs['Value'], ad.inputs[1])
    sn = nt.nodes.new('ShaderNodeMath'); sn.operation = 'SINE'; nt.links.new(ad.outputs['Value'], sn.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); e0, e1 = ramp.color_ramp.elements
    e0.position = 0.80; e1.position = 0.82; e0.color = (*base, 1); e1.color = (*stripe, 1)
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1
    nt.links.new(sn.outputs['Value'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], ramp.inputs['Fac'])
    # a little road grime
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6; nz.inputs['Detail'].default_value = 8
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    gm = nt.nodes.new('ShaderNodeMix'); gm.data_type = 'RGBA'; gm.blend_type = 'MULTIPLY'
    fm = nt.nodes.new('ShaderNodeMath'); fm.operation = 'MULTIPLY'; fm.inputs[1].default_value = 0.35
    nt.links.new(nz.outputs['Fac'], fm.inputs[0]); nt.links.new(fm.outputs['Value'], gm.inputs['Factor'])
    nt.links.new(ramp.outputs['Color'], gm.inputs[6]); gm.inputs[7].default_value = (0.55, 0.52, 0.48, 1)
    nt.links.new(gm.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.32; inp(p, 'Coat Weight', 'Clearcoat').default_value = 0.4
    return m

def mats():
    M = {}
    M['asphalt'] = mat_textured('Asphalt', ['asphalt_02'], 0.35, (0.16, 0.16, 0.165))[0]
    M['walk'] = mat_textured('Sidewalk', ['concrete_pavement'], 0.4, (0.6, 0.6, 0.58), tint=(1.1, 1.1, 1.08))[0]
    M['dirt'] = mat_textured('Dirt', ['dry_ground_rocks'], 0.15, (0.4, 0.32, 0.25), rough=(0.8, 1.0), tint=(0.95, 0.85, 0.75))[0]
    M['fresh'] = mat_textured('FreshConc', ['concrete_floor_02'], 0.9, (0.42, 0.42, 0.41), rough=(0.25, 0.5), tint=(0.82, 0.84, 0.86), wet=0.55)[0]
    M['set'] = mat_textured('SetConc', ['concrete_floor_02'], 0.9, (0.6, 0.6, 0.58), tint=(1.25, 1.24, 1.2))[0]
    M['gravel'] = mat_textured('Gravel', ['gravel_floor_02'], 0.6, (0.45, 0.43, 0.4), tint=(0.8, 0.8, 0.78), wet=0.3)[0]
    M['steel'] = mat_simple('Steel', (0.55, 0.56, 0.57), 0.32, 1.0)[0]
    M['plate'] = mat_textured('DrumSteel', ['metal_plate'], 0.6, (0.3, 0.3, 0.3), rough=(0.4, 0.7), tint=(0.55, 0.55, 0.55))[0]
    M['inner'] = mat_textured('DrumInside', ['rusty_metal_02'], 0.9, (0.25, 0.22, 0.2), rough=(0.5, 0.85), tint=(0.5, 0.5, 0.5))[0]
    M['blade'] = mat_textured('Blade', ['rusty_metal_02'], 1.5, (0.3, 0.25, 0.2), rough=(0.45, 0.8), tint=(0.62, 0.6, 0.58))[0]
    M['black'] = mat_simple('Black', (0.025, 0.025, 0.027), 0.45, 0.3)[0]
    M['rubber'] = mat_simple('Tire', (0.018, 0.018, 0.02), 0.82)[0]
    M['rim'] = mat_simple('Rim', (0.7, 0.71, 0.72), 0.25, 1.0)[0]
    M['cab'] = mat_simple('CabPaint', (0.82, 0.82, 0.8), 0.28, 0.0, coat=0.8)[0]
    M['cabred'] = mat_simple('CabRed', (0.5, 0.06, 0.03), 0.3, 0.0, coat=0.8)[0]
    M['glass'] = mat_simple('CabGlass', (0.015, 0.02, 0.025), 0.04, 0.0, coat=1.0)[0]
    M['drum'] = stripe_mat('DrumPaint')
    M['wood'] = mat_textured('Forms', ['plywood'], 0.5, (0.7, 0.55, 0.38), rough=(0.6, 0.85), tint=(0.95, 0.85, 0.7))[0]
    M['studio'] = mat_simple('StudioFloor', (0.045, 0.045, 0.05), 0.55)[0]
    M['water'] = mat_simple('Water', (0.55, 0.6, 0.62), 0.03, trans=0.85, ior=1.33)[0]
    M['powder'] = mat_simple('Cement', (0.52, 0.52, 0.5), 0.95)[0]
    M['head'] = mat_emit('HeadLamp', (1, 0.95, 0.85), 12)[0]
    M['tail'] = mat_emit('TailLamp', (1, 0.05, 0.02), 5)[0]
    M['amber'] = mat_emit('Amber', (1, 0.45, 0.03), 4)[0]
    return M

# ---------------------------------------------------------------- geometry
def lathe(name, mat, axis='Z', L=DL, th=(0.0, 2 * math.pi), nth=72, ns=48, cap=True, shrink=0.0, solid=0.0, closed_rear=False):
    """Drum surface of revolution. axis 'Z': (r cos, r sin, s L); axis 'Y': (r cos, s L, r sin).
    th = angle range (full circle, or a half for a cut-away)."""
    full = abs(th[1] - th[0] - 2 * math.pi) < 1e-6
    na = nth if full else nth + 1
    verts, faces = [], []
    def P(r, s, a):
        x, y = r * math.cos(a), r * math.sin(a)
        return (x, y, s * L) if axis == 'Z' else (x, s * L, y)
    for i in range(ns + 1):
        s = i / ns; r = max(0.02, drum_r(s) - shrink)
        for j in range(na):
            a = th[0] + (th[1] - th[0]) * j / (nth if not full else nth)
            verts.append(P(r, s, a))
    for i in range(ns):
        for j in range(nth):
            j1 = (j + 1) % na if full else j + 1
            faces.append((i * na + j, i * na + j1, (i + 1) * na + j1, (i + 1) * na + j))
    if cap:
        c = len(verts); verts.append(P(0, 0, 0))
        for j in range(nth):
            j1 = (j + 1) % na if full else j + 1
            faces.append((c, j1, j))
    if closed_rear:
        c = len(verts); verts.append(P(0, 1, 0)); base = ns * na
        for j in range(nth):
            j1 = (j + 1) % na if full else j + 1
            faces.append((c, base + j, base + j1))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for poly in me.polygons: poly.use_smooth = True
    o = bpy.data.objects.new(name, me); link(o); o.data.materials.append(mat)
    if solid:
        so = o.modifiers.new('sol', 'SOLIDIFY'); so.thickness = solid; so.offset = 1.0
    return o

def blades(name, mat, axis='Z', L=DL, starts=2, turns=2.6, h=0.34, n=260, s0=0.05, s1=0.97, th0=0.0):
    """Two-start helical mixing blades welded to the inside of the drum."""
    verts, faces = [], []
    for k in range(starts):
        base = len(verts)
        for i in range(n + 1):
            u = i / n; s = s0 + (s1 - s0) * u; a = th0 + k * 2 * math.pi / starts + 2 * math.pi * turns * u
            R = drum_r(s) - 0.015; hh = h * min(1.0, drum_r(s) / 1.2) * (0.75 + 0.25 * min(1, u * 6))
            for r in (R, R - hh):
                x, y = r * math.cos(a), r * math.sin(a)
                verts.append((x, y, s * L) if axis == 'Z' else (x, s * L, y))
        for i in range(n):
            q = base + 2 * i
            faces.append((q, q + 1, q + 3, q + 2))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for poly in me.polygons: poly.use_smooth = True
    o = bpy.data.objects.new(name, me); link(o); o.data.materials.append(mat)
    so = o.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.03; so.offset = 0.0
    return o

def trough(name, mat, p0, p1, w=0.55, depth=0.22, n=12, solid=0.02):
    """Open half-pipe chute from p0 to p1 (opening up)."""
    p0 = Vector(p0); p1 = Vector(p1); d = p1 - p0; Ln = d.length
    verts, faces = [], []
    for e in (0, 1):
        for j in range(n + 1):
            a = math.pi * j / n
            verts.append((-(w / 2) * math.cos(a), e * Ln, -depth * math.sin(a)))
    for j in range(n): faces.append((j, j + 1, n + 1 + j + 1, n + 1 + j))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); link(o); o.data.materials.append(mat)
    so = o.modifiers.new('sol', 'SOLIDIFY'); so.thickness = solid
    o.location = p0
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Y', 'Z')
    return o

def beam(name, mat, p, q, w=0.12):
    p = Vector(p); q = Vector(q); d = q - p
    o = box(name, (w, w, d.length), (0, 0, 0), mat)
    o.location = (p + q) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); return o

def wheel(M, loc, r=0.53, w=0.32, spin=None, parent=None, dual=False):
    hub = bpy.data.objects.new('Hub', None); link(hub); hub.location = loc
    if parent: hub.parent = parent
    xs = (-w * 0.52, w * 0.52) if dual else (0.0,)
    for dx in xs:
        t = cyl('Tire', r, w, (dx, 0, 0), M['rubber'], rot=(0, math.radians(90), 0), verts=48, bevel=0.07); t.parent = hub
        side = 1 if loc[0] > 0 else -1
        rm = cyl('Rim', r * 0.6, w + 0.012, (dx, 0, 0), M['rim'], rot=(0, math.radians(90), 0), verts=40); rm.parent = hub
    side = 1 if loc[0] > 0 else -1
    ox = (max(xs) if side > 0 else min(xs)) + side * (w / 2 + 0.012)
    for k in range(8):   # lug nuts / holes so the spin reads
        a = 2 * math.pi * k / 8
        nb = box('Lug', (0.03, 0.05, 0.05), (ox, 0.2 * r * math.cos(a), 0.2 * r * math.sin(a)), M['black']); nb.parent = hub
        hb = box('Hole', (0.02, 0.07, 0.09), (ox, 0.42 * r * math.cos(a), 0.42 * r * math.sin(a)), M['black'])
        hb.rotation_euler = (a, 0, 0); hb.parent = hub
    cap = cyl('HubCap', 0.08, 0.04, (ox, 0, 0), M['steel'], rot=(0, math.radians(90), 0), verts=24); cap.parent = hub
    if spin: key(hub, 'rotation_euler', [(t, Vector((ang, 0, 0))) for t, ang in spin], interp='LINEAR')
    return hub

def mixer_truck(M, loc=(0, 0, 0), yaw=0.0, drum_spin=None, wheel_spin=None, chute='stow', lights=False, hopper=True):
    """Concrete truck mixer from primitives. drum_spin: [(t, angle_rad)] about the drum axis. Returns dict."""
    root = bpy.data.objects.new('Truck', None); link(root)
    def P(o): o.parent = root; return o
    # chassis
    for sx in (-0.45, 0.45): P(box('Rail', (0.14, 9.2, 0.32), (sx, 0.4, 1.0), M['black']))
    P(box('Bumper', (2.5, 0.28, 0.32), (0, 5.85, 0.75), M['steel'], bevel=0.04))
    # cab + hood
    P(box('Cab', (2.45, 2.05, 1.95), (0, 3.5, 2.05), M['cab'], bevel=0.12, segs=4))
    P(box('CabRoof', (2.35, 1.9, 0.1), (0, 3.45, 3.05), M['cab'], bevel=0.04))
    P(box('Hood', (1.95, 1.25, 0.95), (0, 5.1, 1.62), M['cab'], bevel=0.12, segs=4))
    P(box('Grille', (1.25, 0.06, 0.8), (0, 5.73, 1.6), M['black'], bevel=0.02))
    for k in range(6): P(box('GrilleBar', (1.2, 0.07, 0.03), (0, 5.75, 1.3 + k * 0.12), M['steel']))
    P(box('Stripe', (2.47, 2.07, 0.16), (0, 3.5, 1.55), M['cabred']))
    ws = P(box('Windshield', (2.25, 0.05, 0.85), (0, 4.54, 2.5), M['glass'])); ws.rotation_euler = (math.radians(-12), 0, 0)
    for sx in (-1.23, 1.23):
        P(box('SideWin', (0.04, 1.05, 0.72), (sx, 3.85, 2.45), M['glass']))
        P(box('Door', (0.03, 1.1, 1.1), (sx * 1.005, 3.85, 1.55), M['cab']))
        P(box('Mirror', (0.06, 0.22, 0.42), (sx * 1.2, 4.55, 2.55), M['black']))
        P(beam('MirrorArm', M['steel'], (sx * 1.0, 4.45, 2.3), (sx * 1.2, 4.55, 2.4), 0.03))
        P(box('Step', (0.35, 0.5, 0.06), (sx * 1.05, 3.9, 0.7), M['steel']))
        P(box('Fender', (0.42, 1.25, 0.12), (sx * 0.98, 4.75, 1.12), M['black'], bevel=0.04))
        P(box('Head', (0.3, 0.04, 0.16), (sx * 0.62, 5.74, 2.0), M['head'] if lights else M['steel']))
        P(box('Tail', (0.22, 0.04, 0.14), (sx * 1.05, -4.42, 1.0), M['tail'] if lights else M['cabred']))
        P(box('MudFlap', (0.5, 0.03, 0.6), (sx * 1.1, -3.6, 0.55), M['black']))
        P(box('RearFender', (0.62, 2.4, 0.06), (sx * 1.12, -2.1, 1.18), M['black']))
    P(cyl('Tank', 0.3, 1.1, (1.0, 2.6, 1.5), M['steel'], rot=(math.radians(90), 0, 0), verts=32))   # water tank
    P(box('Beacon', (0.22, 0.14, 0.1), (0, 3.4, 3.16), M['amber'] if lights else M['steel']))
    # wheels
    wheels = []
    for (y, dual) in ((4.72, False), (-1.45, True), (-2.85, True)):
        for sx in (-1, 1):
            x = sx * (1.08 if not dual else 1.0)
            wheels.append(wheel(M, (x, y, 0.53), spin=wheel_spin, parent=root, dual=dual))
    # drum on a tilted rig: local Z = drum axis (rear up)
    P0 = (0, 2.05, 2.25)
    rig = bpy.data.objects.new('DrumRig', None); link(rig); rig.parent = root
    rig.location = P0; rig.rotation_euler = (math.pi / 2 - TILT, 0, 0)   # +Z -> (0, -cos, sin): towards the rear, up
    spinner = bpy.data.objects.new('DrumSpin', None); link(spinner); spinner.parent = rig
    dr = lathe('Drum', M['drum'], 'Z', solid=0.0); dr.parent = spinner
    ring = cyl('DrumRing', drum_r(0.8) + 0.04, 0.18, (0, 0, 0.8 * DL), M['steel'], verts=64); ring.parent = spinner
    mouth = cyl('Mouth', drum_r(1.0) - 0.01, 0.02, (0, 0, DL - 0.02), M['black'], verts=48); mouth.parent = spinner
    lip = cyl('Lip', drum_r(1.0) + 0.03, 0.08, (0, 0, DL - 0.04), M['steel'], verts=48); lip.parent = spinner
    if drum_spin: key(spinner, 'rotation_euler', [(t, Vector((0, 0, a))) for t, a in drum_spin], interp='LINEAR')
    # drum supports
    P(box('FrontPed', (0.9, 0.5, 1.05), (0, 2.1, 1.55), M['black'], bevel=0.03))
    P(cyl('Gearbox', 0.36, 0.4, (0, 2.0, 2.15), M['steel'], rot=(math.radians(90 - 13), 0, 0), verts=32))
    sz = 0.8 * DL; ry = P0[1] - sz * math.cos(TILT); rz = P0[2] + sz * math.sin(TILT) - drum_r(0.8) - 0.05
    for sx in (-0.75, 0.75):
        P(beam('RearPost', M['black'], (sx, ry, 1.15), (sx * 0.6, ry, rz), 0.16))
        P(cyl('Roller', 0.14, 0.2, (sx * 0.55, ry, rz + 0.1), M['steel'], rot=(math.radians(90 - 13), 0, 0), verts=24))
    P(box('RearDeck', (1.6, 0.5, 0.08), (0, ry - 0.6, rz - 0.2), M['steel']))
    # rear end: hopper above the opening, chute below
    rear = Vector((0, P0[1] - DL * math.cos(TILT), P0[2] + DL * math.sin(TILT)))
    if hopper:
        bpy.ops.mesh.primitive_cone_add(radius1=0.32, radius2=0.85, depth=0.75, vertices=40, end_fill_type='NOTHING',
                                        location=(0, rear.y - 0.35, rear.z + 0.55))
        hp = bpy.context.active_object; hp.name = 'Hopper'; hp.data.materials.append(M['plate'])
        so = hp.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.02; P(hp)
        for sx in (-0.7, 0.7): P(beam('HopperArm', M['black'], (sx, rear.y - 0.2, 1.2), (sx * 0.8, rear.y - 0.35, rear.z + 0.4), 0.1))
    c0 = (0, rear.y - 0.45, rear.z - 0.55)
    if chute == 'stow':
        c1 = (0.9, rear.y - 0.9, rear.z - 1.4)
    elif chute == 'pour':
        c1 = (0, rear.y - 2.6, rear.z - 2.1)
    else:
        c1 = chute
    ch = P(trough('Chute', M['plate'], c0, c1, w=0.58, depth=0.24))
    # ladder
    for sx in (0.55, 0.85): P(beam('LadderRail', M['steel'], (sx, -4.45, 0.6), (sx, -4.1, 3.4), 0.04))
    for k in range(9):
        z = 0.75 + k * 0.32; yy = -4.45 + 0.35 * (z - 0.6) / 2.8
        P(beam('Rung', M['steel'], (0.55, yy, z), (0.85, yy, z), 0.03))
    root.location = loc; root.rotation_euler = (0, 0, yaw)
    return dict(root=root, spin=spinner, rig=rig, rear=rear, chute=(c0, c1), wheels=wheels)

def street(M, L=400, y0=-150, curb=True, side=1, walk_w=4.0):
    plane('Road', 14, L, (0, y0 + L / 2, 0), M['asphalt'])
    pm, pp, padd = mat_paint('Paint', worn=0.1)
    for y in range(int(y0), int(y0 + L), 12): box('Dash', (0.15, 3.0, 0.004), (0, y, 0.002), pm)
    if curb:
        for s in ((-1, 1) if side == 0 else (side,)):
            box('Curb', (0.3, L, 0.16), (s * 7.15, y0 + L / 2, 0.08), M['walk'])
            plane('Walk', walk_w, L, (s * (7.3 + walk_w / 2), y0 + L / 2, 0.16), M['walk'])
            plane('Lot', 200, L, (s * (7.3 + walk_w + 100), y0 + L / 2, 0.0), M['dirt'])

def buildings(M, side=1, x0=14, n=10, y0=-40, seed=4):
    random.seed(seed)
    cols = [(0.55, 0.5, 0.45), (0.42, 0.4, 0.38), (0.62, 0.6, 0.56), (0.35, 0.28, 0.24)]
    y = y0
    for i in range(n):
        w = random.uniform(10, 22); h = random.uniform(8, 26); dd = random.uniform(10, 18)
        m = mat_simple('Bldg%d' % i, random.choice(cols), 0.8)[0]
        box('Bldg', (dd, w, h), (side * (x0 + dd / 2), y + w / 2, h / 2), m)
        win = mat_simple('Win%d' % i, (0.05, 0.06, 0.07), 0.08, coat=1.0)[0]
        for r in range(int(h // 3.4)):
            box('WinRow', (0.05, w * 0.8, 1.3), (side * x0 - side * 0.03, y + w / 2, 2.2 + r * 3.4), win)
        y += w + random.uniform(1, 4)

def day(rot=30, sun_e=2.2, elev=42, azim=150, hdri=0.8):
    world_hdri('kloofendal_48d_partly_cloudy_puresky', hdri, math.radians(rot)); sun(sun_e, elev, azim)

def overcast(rot=0, sun_e=0.8):
    world_hdri('kloofendal_overcast_puresky', 1.0, math.radians(rot)); sun(sun_e, 45, 150)

def dusk(rot=0, sun_e=1.6, elev=7, azim=210):
    world_hdri('qwantani_dusk_2_puresky', 0.75, math.radians(rot)); sun(sun_e, elev, azim, color=(1, 0.7, 0.45))

def studio_lights(key_e=500, rim_e=300, c=(0, 0, 0)):
    k = light('AREA', (c[0] - 2.4, c[1] - 3.2, c[2] + 2.6), key_e, (1, 0.96, 0.9), 2.5); aim(k, c)
    r = light('AREA', (c[0] + 2.8, c[1] + 2.0, c[2] + 2.2), rim_e, (0.85, 0.9, 1.0), 2.0); aim(r, c)
    f = light('AREA', (c[0] + 1.5, c[1] - 3.8, c[2] + 0.3), key_e * 0.25, (1, 1, 1), 2.0); aim(f, c)
    for o in (k, r, f):
        try: o.visible_camera = False
        except Exception: pass

def stones(M, n, region, r=(0.03, 0.06), seed=1, mat=None):
    random.seed(seed); out = []
    (x0, x1), (y0, y1), (z0, z1) = region
    for i in range(n):
        s = random.uniform(*r)
        o = sphere('Stone', s, (random.uniform(x0, x1), random.uniform(y0, y1), random.uniform(z0, z1)), mat or M['gravel'], sub=1)
        o.scale = (1, random.uniform(0.7, 1.1), random.uniform(0.6, 0.9))
        o.rotation_euler = (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3))
        out.append(o)
    return out

def slosh_surface(name, mat, sx, sy, loc, amp_pts, scale=0.6, move=(0, 0, 0)):
    """Subdivided plane displaced by clouds noise; amplitude + noise offset animated (wobbling wet concrete)."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=60, size=1, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = (sx, sy, 1); bpy.ops.object.transform_apply(scale=True)
    tex = bpy.data.textures.new(name + 'N', 'CLOUDS'); tex.noise_scale = scale
    em = bpy.data.objects.new(name + 'TexCo', None); link(em)
    d = o.modifiers.new('disp', 'DISPLACE'); d.texture = tex; d.texture_coords = 'OBJECT'; d.texture_coords_object = em
    d.mid_level = 0.5
    key(d, 'strength', amp_pts) if False else None
    for t, v in amp_pts:
        d.strength = v; d.keyframe_insert('strength', frame=F(t))
    key(em, 'location', [(0, Vector((0, 0, 0))), (8, Vector(move))], interp='LINEAR')
    o.data.materials.append(mat); bpy.ops.object.shade_smooth()
    return o

def counter_text(text, loc, size, mat, rot=(math.radians(90), 0, 0), align='CENTER', extrude=0.004):
    cu = bpy.data.curves.new('Txt', 'FONT'); cu.body = text; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    cu.extrude = extrude
    o = bpy.data.objects.new('Txt', cu); link(o); o.location = loc; o.rotation_euler = rot; o.data.materials.append(mat)
    return o

def show_between(o, t0, t1):
    o.hide_render = True; o.keyframe_insert('hide_render', frame=F(0) - 1)
    if t0 > 0:
        o.hide_render = True; o.keyframe_insert('hide_render', frame=F(t0) - 1)
    o.hide_render = False; o.keyframe_insert('hide_render', frame=F(t0))
    o.hide_render = True; o.keyframe_insert('hide_render', frame=F(t1))
    ad = o.animation_data
    for fc in fcurves_of(ad.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def backdrop(M):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -6.0, 3.0)); o = bpy.context.active_object
    o.scale = (40, 20, 1); o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(mat_simple('Backdrop', (0.03, 0.03, 0.034), 0.7)[0])

def cutaway_drum(M, d, blades_on=True, blade_pts=None, spin_pts=None, pool_level=-0.55, pool_tilt=0.0, seams=False):
    """Studio cut-away: half shell (far half, x>0) of a drum lying along +Y (front y=0, opening y=DL, rear raised),
    rotating parts cut by a static box, a pool of wet concrete in the bottom."""
    rig = bpy.data.objects.new('CutRig', None); link(rig); rig.rotation_euler = (TILT, 0, 0)
    shell = lathe('Shell', M['inner'], 'Y', th=(-math.pi / 2, math.pi / 2), nth=48, solid=0.05); shell.parent = rig
    outer = lathe('ShellOut', M['drum'], 'Y', th=(-math.pi / 2, math.pi / 2), nth=48, shrink=-0.055, cap=True); outer.parent = rig
    # cutter: everything at x<0 (in the rig space) of the rotating parts is removed
    cut = box('Cutter', (6, 12, 6), (-3.0, 3.0, 0), None); cut.parent = rig; cut.hide_render = True; cut.display_type = 'WIRE'
    spin = bpy.data.objects.new('CutSpin', None); link(spin); spin.parent = rig
    parts = []
    if blades_on:
        bl = blades('Blades', M['blade'], 'Y'); bl.parent = spin; parts.append(bl)
        if blade_pts:   # welded in: grow the blades from the front towards the opening
            bv = bl.modifiers.new('mask', 'BOOLEAN'); bv.operation = 'INTERSECT'
            grow = box('Grow', (4, 1, 4), (0, 0, 0), None); grow.parent = rig; grow.hide_render = True; grow.display_type = 'WIRE'
            key(grow, 'location', [(t, Vector((0, y / 2, 0))) for t, y in blade_pts])
            key(grow, 'scale', [(t, Vector((1, max(0.01, y + 0.2), 1))) for t, y in blade_pts])
            bv.object = grow; bv.solver = 'EXACT'
    if seams:
        for k in range(8):
            a = 2 * math.pi * k / 8
            o = bpy.data.objects.new('Seam', None)
            for i in range(10):
                s = 0.08 + 0.85 * i / 10; r = drum_r(s) - 0.03
                b = box('Seam', (0.05, 0.55, 0.05), (r * math.cos(a), s * DL, r * math.sin(a)), M['steel'], rot=(0, -a, 0))
                b.parent = spin; parts.append(b)
    for o in parts:
        bm_ = o.modifiers.new('cut', 'BOOLEAN'); bm_.operation = 'DIFFERENCE'; bm_.object = cut; bm_.solver = 'EXACT'
    if spin_pts: key(spin, 'rotation_euler', [(t, Vector((0, a, 0))) for t, a in spin_pts], interp='LINEAR')
    # concrete pool: half-space x>=0 below the level, intersected with the drum volume
    vol = lathe('Vol', M['fresh'], 'Y', nth=48, shrink=0.04, cap=True, closed_rear=True); vol.parent = rig; vol.hide_render = True
    vol.display_type = 'WIRE'
    pool = box('Pool', (1.5, DL * 0.95, 1.4), (0.75, DL * 0.47, pool_level - 0.7), M['fresh'])
    pool.parent = rig
    if pool_tilt: pool.rotation_euler = (pool_tilt, 0, 0)
    pb = pool.modifiers.new('in', 'BOOLEAN'); pb.operation = 'INTERSECT'; pb.object = vol; pb.solver = 'EXACT'
    return dict(rig=rig, spin=spin, pool=pool)

# ================================================================ shots
def S00(a, b):  # hook: an open dump truck full of wet concrete bounces down a street; the grey load wobbles and splits
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(40, elev=38, azim=120)
    street(M, side=0)
    buildings(M, side=1, x0=13.5, n=14, y0=-60); buildings(M, side=-1, x0=13.5, n=14, y0=-60, seed=8)
    road_move = bpy.data.objects.new('World', None); link(road_move)
    tr = bpy.data.objects.new('Dump', None); link(tr)
    parts = []
    parts.append(box('DCab', (2.4, 2.0, 1.9), (0, 4.4, 2.0), M['cab'], bevel=0.12, segs=4))
    parts.append(box('DHood', (1.95, 1.2, 0.9), (0, 5.95, 1.6), M['cab'], bevel=0.12))
    parts.append(box('DGlassR', (2.2, 0.04, 0.8), (0, 3.38, 2.45), M['glass']))
    for sx in (-1.22, 1.22): parts.append(box('DSideWin', (0.04, 1.0, 0.7), (sx, 4.6, 2.4), M['glass']))
    for sx in (-0.45, 0.45): parts.append(box('DRail', (0.14, 8.5, 0.3), (sx, 1.0, 1.0), M['black']))
    # open bed
    parts.append(box('BedFloor', (2.4, 5.2, 0.12), (0, 0.4, 1.3), M['plate']))
    for sx in (-1.2, 1.2): parts.append(box('BedSide', (0.08, 5.2, 1.0), (sx, 0.4, 1.8), M['plate']))
    parts.append(box('BedFront', (2.4, 0.08, 1.2), (0, 3.0, 1.9), M['plate']))
    parts.append(box('BedGate', (2.4, 0.08, 1.0), (0, -2.2, 1.8), M['plate']))
    surf = slosh_surface('Load', M['fresh'], 2.3, 5.1, (0, 0.4, 2.05), [(0, 0.05), (1.0, 0.12), (2.5, 0.22), (d, 0.28)], 0.5, (0.4, 2.0, 0.6))
    parts.append(surf)
    parts.append(box('LoadBody', (2.3, 5.1, 0.7), (0, 0.4, 1.7), M['fresh']))
    water = plane('Puddles', 2.2, 5.0, (0, 0.4, 2.06), mat_simple('Bleed', (0.25, 0.27, 0.28), 0.02, coat=1.0, trans=0.6)[0])
    key(water, 'scale', [(0, Vector((0.2, 0.2, 1))), (1.5, Vector((0.2, 0.2, 1))), (d, Vector((1, 1, 1)))])
    parts.append(water)
    rocks = stones(M, 30, ((-1.0, 1.0), (-2.0, 2.8), (2.0, 2.12)), (0.04, 0.08), seed=3)
    parts += rocks
    for (y, dual) in ((5.3, False), (-0.6, True), (-1.9, True)):
        for sx in (-1, 1):
            spin = [(0, 0.0), (d, -d * 7.5 / 0.53)]
            wheel(M, (sx * (1.08 if not dual else 1.0), y, 0.53), spin=spin, parent=tr, dual=dual)
    for o in parts: o.parent = tr
    # bumps: the whole truck jolts, the load lags
    random.seed(7); pts = []; t = 0.0
    while t < d + 0.2:
        pts.append((t, Vector((0, 0, random.uniform(-0.03, 0.05))))); t += random.uniform(0.18, 0.32)
    key(tr, 'location', pts)
    rp = []; t = 0.0
    while t < d + 0.2:
        rp.append((t, Vector((random.uniform(-0.012, 0.012), random.uniform(-0.02, 0.02), 0)))); t += 0.25
    key(tr, 'rotation_euler', rp)
    # the street moves past (truck drives at ~27 km/h)
    for o in list(bpy.data.objects):
        if o.name.startswith(('Road', 'Dash', 'Curb', 'Walk', 'Lot', 'Bldg', 'WinRow')) and o.parent is None: o.parent = road_move
    key(road_move, 'location', [(0, Vector((0, 0, 0))), (d, Vector((0, -7.5 * d, 0)))], interp='LINEAR')
    arm = person('Worker', loc=(-9.6, 17.0, 0.16), rot_z=math.radians(80), outfit='worker')
    if arm: arm.parent = road_move
    pose(arm, 0.0, STANCES['relax']); pose(arm, 2.0, {'neck01': (0, 0, 20)})
    camera([(0, (5.2, -7.5, 3.9), (0, 0.6, 1.9)), (d, (4.6, -6.6, 3.7), (0, 0.8, 1.9))], lens=28, fstop=5.6)

def S01(a, b):  # studio: a glass tank of fresh concrete; the stones sink to the bottom and grey water rises on top
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri('studio_small_09', 0.4, 0, 'studio'); studio_lights(450, 300, (0, 0, 0.5))
    plane('Floor', 30, 30, (0, 0, 0), M['studio'])
    W, D, H = 1.0, 0.36, 1.0
    gl = mat_glass('TankGlass')[0]
    box('Base', (W + 0.1, D + 0.1, 0.04), (0, 0, 0.02), M['black'])
    for (sx, sy, x, y) in ((W, 0.01, 0, -D / 2), (W, 0.01, 0, D / 2), (0.01, D, -W / 2, 0), (0.01, D, W / 2, 0)):
        box('Glass', (sx, sy, H), (x, y, 0.04 + H / 2), gl)
    paste_m = mat_simple('Paste', (0.36, 0.36, 0.35), 0.35, coat=0.3)[0]
    fill = 0.8
    paste = box('PasteBody', (W - 0.02, D - 0.02, fill), (0, 0, 0.04 + fill / 2), paste_m)
    bleed = box('BleedWater', (W - 0.02, D - 0.02, 0.01), (0, 0, 0.04 + fill), mat_simple('BleedW', (0.3, 0.32, 0.3), 0.02, trans=0.75, ior=1.33)[0])
    hw = 0.12   # final water layer height; paste top drops a little as water separates
    key(paste, 'scale', [(0, Vector((1, 1, 1))), (0.6, Vector((1, 1, 1))), (d, Vector((1, 1, (fill - hw) / fill)))])
    key(paste, 'location', [(0, Vector((0, 0, 0.04 + fill / 2))), (0.6, Vector((0, 0, 0.04 + fill / 2))), (d, Vector((0, 0, 0.04 + (fill - hw) / 2)))])
    key(bleed, 'scale', [(0, Vector((1, 1, 1))), (0.6, Vector((1, 1, 1))), (d, Vector((1, 1, hw / 0.01)))])
    key(bleed, 'location', [(0, Vector((0, 0, 0.04 + fill))), (0.6, Vector((0, 0, 0.04 + fill))), (d, Vector((0, 0, 0.04 + fill - hw / 2)))])
    # stones pressed against the front glass, spread out at first, then sinking into a pile
    random.seed(11)
    for i in range(46):
        s = random.uniform(0.03, 0.055)
        x = random.uniform(-0.45, 0.45); z0 = random.uniform(0.12, 0.75)
        z1 = 0.06 + s + random.uniform(0, 0.1) * (1 - abs(x))
        o = sphere('Stone', s, (x, -D / 2 + 0.01 + s * 0.5, z0), M['gravel'], sub=2)
        o.scale = (1, 0.8, random.uniform(0.65, 0.9))
        t0 = random.uniform(0.2, 0.8)
        key(o, 'location', [(0, Vector((x, -D / 2 + 0.01 + s * 0.5, z0))), (t0, Vector((x, -D / 2 + 0.01 + s * 0.5, z0))),
                            (min(d, t0 + random.uniform(1.8, 2.8)), Vector((x, -D / 2 + 0.01 + s * 0.5, z1)))])
    camera([(0, (0.35, -2.4, 0.75), (0, 0, 0.45)), (d, (0.25, -2.15, 0.7), (0, 0, 0.42))], lens=45, fstop=5.6)

def S02(a, b):  # a mixer truck on a city street, drum turning; a worker walks up beside it and points at the drum
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(80, elev=40, azim=200)
    street(M, side=0); buildings(M, side=1, x0=13.5, n=12, y0=-80); buildings(M, side=-1, x0=13.5, n=12, y0=-80, seed=6)
    T = mixer_truck(M, (3.2, 0, 0), 0.0, drum_spin=[(0, 0.0), (d, 2 * math.pi * 0.3 * d)])
    arm = person('Worker', loc=(5.8, -3.0, 0), rot_z=math.radians(60), outfit='worker')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 1.3, STANCES['relax']); pose(arm, 2.3, STANCES['point_r'])
    camera([(0, (10.5, -9.5, 1.6), (3.0, 0.0, 2.6)), (d, (10.0, -8.6, 1.6), (3.0, 0.2, 2.6))], lens=24, fstop=8)

def S03(a, b):  # studio cut-away of a smooth drum: it turns but the concrete just lies in the bottom and slides
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri('studio_small_09', 0.35, 0, 'studio'); studio_lights(600, 380, (0, 3.0, 0.6))
    plane('Floor', 40, 40, (0, 0, -1.6), M['studio'])
    backdrop(M)
    C = cutaway_drum(M, d, blades_on=False, seams=True, spin_pts=[(0, 0.0), (d, 2 * math.pi * 0.28 * d)], pool_level=-0.6)
    camera([(0, (-1.9, 8.6, 1.9), (0.35, 3.0, 0.45)), (d, (-1.7, 8.1, 1.8), (0.35, 2.8, 0.4))], lens=27, fstop=8)

def S04(a, b):  # same cut-away: spiral blades are welded in, front to back, with sparks; a worker inside welds
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri('studio_small_09', 0.3, 0, 'studio'); studio_lights(520, 320, (0, 3.0, 0.6))
    plane('Floor', 40, 40, (0, 0, -1.6), M['studio'])
    pts = [(0, 0.0), (0.3, 0.1), (d - 0.3, DL), (d, DL)]
    backdrop(M)
    C = cutaway_drum(M, d, blades_on=True, blade_pts=pts, pool_level=-1.6)
    sp = light('POINT', (0.6, 0.3, -0.6), 0, (0.6, 0.75, 1.0), 0.05)
    spk = mat_emit('Spark', (0.7, 0.85, 1.0), 40)[0]
    s = sphere('SparkBall', 0.04, (0.6, 0.3, -0.6), spk, sub=1)
    s.parent = C['rig']; sp.parent = C['rig']
    for o in (sp, s):
        pts2 = []
        for t, y in pts:
            ang = 2 * math.pi * 2.6 * max(0.0, (y / DL - 0.05) / 0.92)
            if math.cos(ang) < 0: ang += math.pi
            r = drum_r(max(0.0, min(1.0, y / DL))) - 0.25
            pts2.append((t, Vector((r * math.cos(ang), y, r * math.sin(ang)))))
        key(o, 'location', pts2)
    flick = []
    for k in range(int(d / 0.08)): flick.append((k * 0.08, 400.0 if k % 2 == 0 else 120.0))
    key_light(sp.data, 'energy', flick)
    camera([(0, (-1.9, 8.6, 1.9), (0.35, 3.0, 0.45)), (d, (-1.7, 8.1, 1.8), (0.35, 2.8, 0.4))], lens=27, fstop=8)

def S05(a, b):  # cut-away with blades and concrete: it turns, the blades fold the mix over and push the stones deeper
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri('studio_small_09', 0.35, 0, 'studio'); studio_lights(600, 380, (0, 3.0, 0.6))
    plane('Floor', 40, 40, (0, 0, -1.6), M['studio'])
    backdrop(M)
    C = cutaway_drum(M, d, blades_on=True, spin_pts=[(0, 0.0), (d, 2 * math.pi * 0.25 * d)], pool_level=-0.5, pool_tilt=math.radians(-3))
    random.seed(5)
    for i in range(22):
        y0 = random.uniform(2.0, 4.6); x = random.uniform(0.05, 0.6)
        o = sphere('Lump', random.uniform(0.05, 0.09), (x, y0, -0.5), M['fresh'], sub=2); o.parent = C['rig']
        o.scale = (1, 1.3, 0.6)
        key(o, 'location', [(0, Vector((x, y0, -0.47))), (d, Vector((x, y0 - random.uniform(1.0, 1.8), -0.47 - 0.05)))])
        key(o, 'rotation_euler', [(0, Vector((0, 0, 0))), (d, Vector((random.uniform(-2, 2), 0, 0)))])
    camera([(0, (-1.9, 8.6, 1.9), (0.35, 3.0, 0.45)), (d, (-1.7, 8.1, 1.8), (0.35, 2.8, 0.4))], lens=27, fstop=8)

def site_ground(M):
    plane('Ground', 300, 300, (0, 0, 0), M['dirt'])

def form(M, x, y, w, l, h=0.45, fill=None):
    for (bx, by, sx, sy) in ((x, y - l / 2, w, 0.05), (x, y + l / 2, w, 0.05), (x - w / 2, y, 0.05, l), (x + w / 2, y, 0.05, l)):
        box('Form', (sx + 0.05, sy + 0.05, h), (bx, by, h / 2), M['wood'])
    for k in range(int(l / 1.2)):
        box('Stake', (0.06, 0.06, h + 0.2), (x - w / 2 - 0.07, y - l / 2 + 0.6 + k * 1.2, (h + 0.2) / 2), M['wood'])
    if fill is not None:
        f = box('FormFill', (w - 0.03, l - 0.03, 0.02), (x, y, 0.02), M['fresh'])
        return f

def S06(a, b):  # job site: the truck backs up to a house foundation form; a worker waves it in
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(150, elev=35, azim=60)
    site_ground(M)
    form(M, 0, -10.5, 7.0, 9.0)
    for k in range(12): cyl('Rebar', 0.012, 6.8, (0, -14.5 + k * 0.7, 0.2), mat_simple('RebarM', (0.22, 0.1, 0.05), 0.7, 0.4)[0], rot=(0, math.radians(90), 0), verts=8)
    T = mixer_truck(M, (0, 0, 0), 0.0, drum_spin=[(0, 0.0), (d, 2 * math.pi * 0.25 * d)],
                    wheel_spin=[(0, 0.0), (d * 0.8, 1.2), (d, 1.2)])
    key(T['root'], 'location', [(0, Vector((0.3, 2.2, 0))), (d * 0.8, Vector((0.1, 0.4, 0))), (d, Vector((0.1, 0.4, 0)))])
    arm = person('Worker', loc=(-3.2, -6.0, 0), rot_z=math.radians(200), outfit='worker')
    pose(arm, 0.0, STANCES['wave_r']); pose(arm, 0.8, {'lowerarm01.R': (35, 0, 0)}); pose(arm, 1.6, {'lowerarm01.R': (5, 0, 0)})
    pose(arm, 2.4, {'lowerarm01.R': (35, 0, 0)})
    camera([(0, (-6.8, -11.5, 1.8), (0, -3.0, 2.4)), (d, (-6.4, -10.8, 1.8), (0, -3.0, 2.4))], lens=24, fstop=8)

def S07(a, b):  # rear close-up: the drum spins backwards, grey concrete slides down the chute into the form; worker guides it
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(150, elev=35, azim=60)
    site_ground(M)
    T = mixer_truck(M, (0, 0, 0), 0.0, drum_spin=[(0, 0.0), (d, -2 * math.pi * 0.35 * d)], chute='pour')
    c0, c1 = T['chute']; c0 = Vector(c0); c1 = Vector(c1)
    fy = c1.y - 3.5
    form(M, 0, fy, 4.0, 7.0)
    # concrete stream in the chute: a wet ribbon growing from the top of the chute to the end, then pouring off
    dv = c1 - c0
    flow = trough('Flow', M['fresh'], c0 + Vector((0, 0, -0.06)), c1 + Vector((0, 0, -0.06)), w=0.4, depth=0.16, solid=0.06)
    flow.modifiers['sol'].offset = 1.0
    key(flow, 'scale', [(0, Vector((1, 0.02, 1))), (0.5, Vector((1, 0.02, 1))), (1.6, Vector((1, 1, 1)))])
    bpy.ops.mesh.primitive_cone_add(radius1=0.2, radius2=0.13, depth=1.0, vertices=24, location=(c1.x, c1.y - 0.15, c1.z - 0.5))
    fall = bpy.context.active_object; fall.name = 'Fall'; fall.data.materials.append(M['fresh']); bpy.ops.object.shade_smooth()
    key(fall, 'scale', [(0, Vector((1, 1, 0.01))), (1.6, Vector((1, 1, 0.01))), (2.0, Vector((1, 1, 1)))])
    pile = sphere('Pile', 1.0, (c1.x, c1.y - 0.25, 0.0), M['fresh'], sub=4)
    key(pile, 'scale', [(0, Vector((0.01, 0.01, 0.01))), (1.9, Vector((0.01, 0.01, 0.01))), (d, Vector((1.3, 1.6, 0.42)))])
    arm = person('Worker', loc=(1.0, c1.y + 0.6, 0), rot_z=math.radians(-110), outfit='worker')
    pose(arm, 0.0, {'upperarm01.R': (50, 0, 20), 'lowerarm01.R': (30, 0, 0), 'upperarm01.L': (40, 0, -25), 'lowerarm01.L': (35, 0, 0)})
    pose(arm, d, {'spine02': (8, 0, 0)})
    camera([(0, (5.2, -10.2, 2.0), (0, -4.6, 2.2)), (d, (4.7, -9.6, 2.1), (0, -4.6, 2.1))], lens=26, fstop=6)

def S08(a, b):  # macro: water pours onto grey cement powder; it darkens and turns into a stiff stony lump
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri('studio_small_09', 0.4, 0, 'studio'); studio_lights(380, 260, (0, 0, 0.1))
    plane('Floor', 30, 30, (0, 0, 0), mat_textured('Board', ['plywood'], 1.5, (0.6, 0.45, 0.3))[0])
    bpy.ops.mesh.primitive_cone_add(radius1=0.32, radius2=0.0, depth=0.22, vertices=64, location=(0, 0, 0.11))
    pile = bpy.context.active_object; pile.name = 'Powder'; bpy.ops.object.shade_smooth()
    tex = bpy.data.textures.new('powN', 'CLOUDS'); tex.noise_scale = 0.05
    dm = pile.modifiers.new('sub', 'SUBSURF'); dm.levels = 3; dm.render_levels = 3
    dd = pile.modifiers.new('disp', 'DISPLACE'); dd.texture = tex; dd.strength = 0.012
    # one material that goes dry powder -> dark wet paste -> lighter hardened stone
    m, nt, p = nodes_mat('PowderMix')
    p.inputs['Base Color'].default_value = (0.55, 0.55, 0.53, 1)
    key_socket(p.inputs['Base Color'], [(0, (0.55, 0.55, 0.53, 1)), (0.9, (0.55, 0.55, 0.53, 1)), (2.0, (0.1, 0.1, 0.1, 1)), (3.4, (0.12, 0.12, 0.118, 1)), (d, (0.5, 0.5, 0.48, 1))])
    key_socket(p.inputs['Roughness'], [(0, 0.95), (0.9, 0.95), (2.0, 0.12), (3.4, 0.25), (d, 0.85)])
    pile.data.materials.append(m)
    key(dd, 'strength', [(0, 0.012), (0.9, 0.012), (2.2, 0.004)]) if False else None
    # water stream from a cup above
    cup = cyl('Cup', 0.09, 0.16, (0.18, -0.05, 0.62), mat_simple('CupSteel', (0.7, 0.7, 0.72), 0.2, 1.0)[0], rot=(0, math.radians(-115), 0), verts=40)
    st = cyl('Stream', 0.012, 0.5, (0.04, -0.05, 0.36), M['water'], verts=16)
    st.rotation_euler = (0, math.radians(-12), 0)
    key(st, 'scale', [(0, Vector((1, 1, 0.01))), (0.4, Vector((1, 1, 0.01))), (0.7, Vector((1, 1, 1))), (2.1, Vector((1, 1, 1))), (2.3, Vector((0.01, 0.01, 1)))])
    camera([(0, (0.55, -1.25, 0.45), (0, 0, 0.12)), (d, (0.45, -1.05, 0.38), (0, 0, 0.1))], lens=60, fstop=3.5)

def S09(a, b):  # the clock: the drum's revolution counter on the truck counts up toward 300; the clock sweeps to 90 minutes
    sc = new_scene(a, b); d = dur(a, b); M = mats(); overcast(30)
    site_ground(M)
    T = mixer_truck(M, (0, 0, 0), math.radians(90), drum_spin=[(0, 0.0), (d, 2 * math.pi * 0.3 * d)])
    # control box on the truck's side (truck yawed 90: its local +X side faces world -Y)
    px, py, pz = 2.2, -1.28, 1.7
    box('CtrlBox', (0.9, 0.18, 0.7), (px, py, pz), M['black'], bevel=0.02)
    box('Screen', (0.62, 0.02, 0.26), (px, py - 0.1, pz + 0.12), mat_simple('ScreenBg', (0.01, 0.015, 0.01), 0.2)[0])
    lcd = mat_emit('LCD', (1.0, 0.55, 0.08), 6)[0]
    lab = mat_emit('Lab', (0.85, 0.85, 0.85), 2)[0]
    counter_text('DRUM REV', (px, py - 0.115, pz - 0.12), 0.07, lab)
    vals = list(range(286, 301)); dt = (d - 0.6) / len(vals)
    for k, v in enumerate(vals):
        o = counter_text(str(v), (px, py - 0.115, pz + 0.12), 0.19, lcd)
        show_between(o, k * dt, (k + 1) * dt if k < len(vals) - 1 else d + 1)
    # clock face next to it
    cx = px - 1.05
    cyl('ClockFace', 0.28, 0.03, (cx, py - 0.02, pz), mat_simple('Face', (0.92, 0.92, 0.9), 0.4)[0], rot=(math.radians(90), 0, 0), verts=64)
    cyl('ClockRim', 0.3, 0.025, (cx, py + 0.005, pz), M['black'], rot=(math.radians(90), 0, 0), verts=64)
    for k in range(12):
        ang = 2 * math.pi * k / 12
        box('Tick', (0.015, 0.01, 0.05 if k % 3 else 0.08), (cx + 0.23 * math.sin(ang), py - 0.04, pz + 0.23 * math.cos(ang)), M['black'], rot=(0, ang, 0))
    hand = bpy.data.objects.new('Hand', None); link(hand); hand.location = (cx, py - 0.05, pz)
    hb = box('HandBar', (0.02, 0.01, 0.22), (0, 0, 0.1), mat_simple('HandRed', (0.7, 0.05, 0.03), 0.4)[0]); hb.parent = hand
    key(hand, 'rotation_euler', [(0, Vector((0, math.radians(200), 0))), (d - 0.4, Vector((0, math.radians(355), 0))), (d, Vector((0, math.radians(355), 0)))])
    counter_text('90 MIN', (cx, py - 0.05, pz - 0.38), 0.06, mat_emit('Lab2', (0.9, 0.9, 0.9), 1.2)[0])
    arm = person('Driver', loc=(px + 1.3, py - 1.0, 0), rot_z=math.radians(-30), outfit='casual')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 1.4, {'neck01': (-10, 0, 0)})
    camera([(0, (px - 0.6, py - 2.3, pz + 0.15), (px - 0.5, py, pz)), (d, (px - 0.5, py - 2.0, pz + 0.12), (px - 0.5, py, pz))], lens=32, fstop=4)

def spray_cone(p0, p1, r1=0.25, t_on=0.0, seed=1):
    p0 = Vector(p0); p1 = Vector(p1); dv = p1 - p0
    bpy.ops.mesh.primitive_cone_add(radius1=0.02, radius2=r1, depth=dv.length, vertices=32, end_fill_type='NOTHING')
    c = bpy.context.active_object; c.name = 'Spray'; bpy.ops.object.shade_smooth()
    c.location = (p0 + p1) / 2; c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = dv.to_track_quat('Z', 'Y')
    m = bpy.data.materials.new('SprayMat'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (8, 8, 2); nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    key_socket(mp.inputs['Location'], [(0, Vector((0, 0, 0))), (8, Vector((0, 0, 50)))], 'LINEAR')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 6
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    rp = nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = 0.45; rp.color_ramp.elements[1].position = 0.7
    rp.color_ramp.elements[0].color = (0, 0, 0, 1); rp.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(nz.outputs['Fac'], rp.inputs['Fac'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); gl = nt.nodes.new('ShaderNodeBsdfPrincipled')
    gl.inputs['Base Color'].default_value = (0.85, 0.9, 0.95, 1); gl.inputs['Roughness'].default_value = 0.1
    inp(gl, 'Emission Color', 'Emission').default_value = (0.8, 0.85, 0.9, 1); inp(gl, 'Emission Strength').default_value = 0.25
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(rp.outputs['Color'], mx.inputs['Fac']); nt.links.new(tr.outputs['BSDF'], mx.inputs[1]); nt.links.new(gl.outputs['BSDF'], mx.inputs[2])
    nt.links.new(mx.outputs['Shader'], o.inputs['Surface'])
    c.data.materials.append(m)
    if t_on: key(c, 'scale', [(0, Vector((1, 1, 0.01))), (t_on, Vector((1, 1, 0.01))), (t_on + 0.3, Vector((1, 1, 1)))])
    return c

def S10(a, b):  # dusk washout: a worker on the rear deck hoses water into the drum mouth; grey water runs down the chute
    sc = new_scene(a, b); d = dur(a, b); M = mats(); dusk(rot=math.radians(40), elev=9, azim=230)
    site_ground(M)
    box('WashPit', (4.0, 3.0, 0.1), (0, -7.2, 0.05), mat_simple('Slurry', (0.12, 0.12, 0.115), 0.9)[0])
    T = mixer_truck(M, (0, 0, 0), 0.0, drum_spin=[(0, 0.0), (d, 2 * math.pi * 0.3 * d)], chute='pour', lights=True)
    rear = T['rear']
    deck = Vector((0.9, rear.y + 0.2, 1.15))
    arm = person('Worker', loc=(1.5, -5.2, 0), rot_z=math.radians(150), outfit='worker')
    pose(arm, 0.0, {'upperarm01.R': (60, 0, 20), 'lowerarm01.R': (25, 0, 0), 'upperarm01.L': (50, 0, -20), 'lowerarm01.L': (35, 0, 0)})
    pose(arm, d, {'spine02': (-4, 0, 0)})
    nozzle = Vector((1.15, -5.0, 1.65))
    hose = bpy.data.curves.new('Hose', 'CURVE'); hose.dimensions = '3D'; hose.bevel_depth = 0.025
    spn = hose.splines.new('BEZIER'); spn.bezier_points.add(2)
    for k, pt in enumerate([(1.15, -5.0, 1.65), (1.7, -5.6, 0.2), (3.5, -4.0, 0.03)]):
        bp = spn.bezier_points[k]; bp.co = pt; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    ho = bpy.data.objects.new('Hose', hose); link(ho); ho.data.materials.append(mat_simple('HoseG', (0.05, 0.25, 0.08), 0.5)[0])
    spray_cone(nozzle, rear + Vector((0, 0.1, 0.1)), r1=0.22, t_on=0.3)
    c0, c1 = T['chute']
    rill = trough('Rinse', mat_simple('Rinse', (0.42, 0.43, 0.42), 0.04, coat=1.0, trans=0.4)[0], Vector(c0) + Vector((0, 0, -0.07)), Vector(c1) + Vector((0, 0, -0.07)), w=0.36, depth=0.15, solid=0.03)
    key(rill, 'scale', [(0, Vector((1, 0.02, 1))), (1.0, Vector((1, 0.02, 1))), (2.0, Vector((1, 1, 1)))])
    work = light('AREA', (3.5, -8.0, 4.0), 250, (1, 0.9, 0.75), 2.5); aim(work, (0.5, -4.5, 2.0))
    camera([(0, (5.6, -10.8, 2.0), (0.4, -4.2, 2.3)), (d, (5.0, -10.0, 2.0), (0.4, -4.2, 2.3))], lens=26, fstop=6)

def S11(a, b):  # hero: the whole mixer rolls down a road at golden hour, wheels and drum turning, low tracking camera
    sc = new_scene(a, b); d = dur(a, b); M = mats(); dusk(rot=math.radians(-20), sun_e=2.0, elev=10, azim=250)
    street(M, side=1); buildings(M, side=1, x0=14, n=14, y0=-60, seed=9)
    v = 9.0
    T = mixer_truck(M, (1.9, 0, 0), 0.0, drum_spin=[(0, 0.0), (d, 2 * math.pi * 0.3 * d)],
                    wheel_spin=[(0, 0.0), (d, v * d / 0.53)], lights=True)
    key(T['root'], 'location', [(0, Vector((1.9, 0, 0))), (d, Vector((1.9, v * d, 0)))], interp='LINEAR')
    camera([(0, (-4.4, -4.0, 0.9), (1.9, 1.5, 2.2)), (d, (-4.4, -4.0 + v * d * 0.92, 0.95), (1.9, 1.5 + v * d, 2.2))], lens=22, fstop=8, interp='LINEAR')

def traffic_light(M, loc, red=True):
    x, y, z = loc
    cyl('Pole', 0.09, 6.0, (x, y, 3.0), M['black'], verts=16)
    beam('Arm', M['black'], (x, y, 5.6), (x - 5.0, y, 5.6), 0.12)
    hx = x - 3.6
    box('Head', (0.4, 0.35, 1.1), (hx, y, 5.0), M['black'], bevel=0.03)
    for k, col in enumerate(((1, 0.05, 0.02), (1, 0.55, 0.02), (0.1, 1, 0.3))):
        on = (k == 0) == red if k != 1 else False
        m = mat_emit('Lamp%d' % k, col, 25 if (k == 0 and red) or (k == 2 and not red) else 0.03)[0]
        cyl('Lamp', 0.13, 0.05, (hx, y - 0.19, 5.35 - k * 0.35), m, rot=(math.radians(90), 0, 0), verts=24)
    if red:
        l = light('POINT', (hx, y - 0.5, 5.35), 60, (1, 0.1, 0.03), 0.1)

def S12(a, b):  # dusk, red light: the loaded mixer waits at the stop line, its drum still turning; a man waits on the corner
    sc = new_scene(a, b); d = dur(a, b); M = mats(); dusk(rot=math.radians(60), sun_e=1.0, elev=4, azim=240)
    street(M, side=1); buildings(M, side=1, x0=14, n=14, y0=-40, seed=12)
    pm, pp, padd = mat_paint('Stop', worn=0.1)
    box('StopLine', (6.5, 0.4, 0.004), (3.4, 7.5, 0.003), pm)
    for k in range(13): box('Zebra', (0.5, 3.0, 0.004), (-6.0 + k * 1.0, 9.6, 0.003), pm)
    traffic_light(M, (7.6, 11.5, 0))
    T = mixer_truck(M, (1.9, 0.6, 0), 0.0, drum_spin=[(0, 0.0), (d, 2 * math.pi * 0.3 * d)], lights=True)
    arm = person('Walker', loc=(8.8, 9.8, 0.16), rot_z=math.radians(100), outfit='casual')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 2.0, {'neck01': (0, 0, -15)})
    camera([(0, (-4.6, -7.5, 2.0), (2.1, 8.0, 3.2)), (d, (-4.3, -6.8, 2.0), (2.1, 8.0, 3.2))], lens=22, fstop=8)

SHOTS = [S00, S01, S02, S03, S04, S05, S06, S07, S08, S09, S10, S11, S12]
