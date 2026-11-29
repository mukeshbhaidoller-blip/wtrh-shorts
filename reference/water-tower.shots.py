# Shots for "Why Your Town Keeps Its Water in the Sky" (water towers: morning peak, night filling, gravity head
# 2.31 ft per psi, 100 ft = 43 psi, power outage, wide tank keeps the level steady, high hill, NYC rooftop tanks).
# Z up, metres. Person faces -Y at rot_z=0. t = seconds from the shot start. One function per narration line.
import bmesh

def dur(a, b): return (b - a) / FPS
FT = 0.3048

# ---------------------------------------------------------------- materials
def siding_mat(col=(0.74, 0.77, 0.75), name='Siding'):
    m, nt, p = nodes_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave')
    wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'; wv.wave_profile = 'SAW'
    wv.inputs['Scale'].default_value = 2 * math.pi / (10 * 0.15)
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*[c * 0.72 for c in col], 1); ramp.color_ramp.elements[1].color = (*col, 1)
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[1].position = 0.25
    nt.links.new(wv.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.55
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.01
    nt.links.new(wv.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m

def tower_paint(name='TowerPaint', col=(0.80, 0.86, 0.90)):
    """Slightly weathered glossy tank paint (light sky blue) with faint streaks."""
    m, nt, p = nodes_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.5, 1.5, 0.12)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 4; nz.inputs['Detail'].default_value = 6
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); e0, e1 = ramp.color_ramp.elements
    e0.position = 0.35; e1.position = 0.75; e0.color = (*[c * 0.86 for c in col], 1); e1.color = (*col, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.38; inp(p, 'Coat Weight', 'Clearcoat').default_value = 0.25
    return m

def acrylic_mat():
    m, p = mat_simple('Acrylic', (0.95, 0.98, 1.0), 0.04, coat=1.0)
    p.inputs['Alpha'].default_value = 0.14
    try: m.blend_method = 'BLEND'
    except Exception: pass
    return m

def mats():
    M = {}
    M['grass'] = mat_textured('Lawn', ['leafy_grass'], 0.25, (0.15, 0.25, 0.08), rough=(0.85, 1.0), bump=0.8, tint=(0.8, 0.95, 0.7))[0]
    M['asphalt'] = mat_textured('Asphalt', ['asphalt_02'], 0.3, (0.16, 0.16, 0.165))[0]
    M['walk'] = mat_textured('Walk', ['concrete_pavement'], 0.4, (0.6, 0.6, 0.58), tint=(1.1, 1.1, 1.08))[0]
    M['conc'] = mat_textured('Concrete', ['concrete_floor_02'], 0.5, (0.55, 0.55, 0.53), rough=(0.6, 0.9), tint=(1.1, 1.1, 1.08))[0]
    M['slate'] = mat_textured('Slate', ['concrete_floor_02'], 1.2, (0.2, 0.2, 0.21), rough=(0.25, 0.45), tint=(0.42, 0.42, 0.44), wet=0.4)[0]
    M['gravel'] = mat_textured('Gravel', ['gravel_floor_02'], 0.5, (0.45, 0.43, 0.4), tint=(0.95, 0.95, 0.92))[0]
    M['brick'] = mat_textured('Brick', ['red_brick_03'], 0.5, (0.45, 0.2, 0.14))[0]
    M['wbrick'] = mat_textured('PaintBrick', ['painted_brick'], 0.6, (0.85, 0.85, 0.82))[0]
    M['plate'] = mat_textured('Plate', ['metal_plate'], 0.5, (0.35, 0.36, 0.37), rough=(0.35, 0.6), tint=(0.8, 0.8, 0.8))[0]
    M['rust'] = mat_textured('Rust', ['rusty_metal_02'], 1.2, (0.3, 0.2, 0.15), rough=(0.5, 0.85))[0]
    M['stave'] = mat_textured('Staves', ['rough_wood'], 1.6, (0.45, 0.36, 0.26), rough=(0.7, 0.95), tint=(0.95, 0.85, 0.72))[0]
    M['floorwood'] = mat_textured('FloorWood', ['rough_wood'], 1.0, (0.5, 0.36, 0.22), rough=(0.4, 0.7), tint=(1.05, 0.85, 0.65))[0]
    M['paint'] = tower_paint()
    M['steel'] = mat_simple('Steel', (0.6, 0.61, 0.62), 0.3, 1.0)[0]
    M['chrome'] = mat_simple('Chrome', (0.92, 0.92, 0.93), 0.06, 1.0)[0]
    M['black'] = mat_simple('Black', (0.025, 0.025, 0.027), 0.45, 0.3)[0]
    M['blue'] = mat_simple('PumpBlue', (0.05, 0.2, 0.55), 0.35, 0.0, coat=0.5)[0]
    M['white'] = mat_simple('GaugeFace', (0.92, 0.92, 0.9), 0.35)[0]
    M['red'] = mat_simple('Red', (0.75, 0.04, 0.03), 0.4)[0]
    M['wall'] = mat_simple('WallPaint', (0.86, 0.83, 0.77), 0.8)[0]
    M['cab'] = mat_simple('Cabinet', (0.9, 0.9, 0.88), 0.4)[0]
    M['stone'] = mat_textured('Counter', ['concrete_floor_02'], 2.0, (0.15, 0.15, 0.16), rough=(0.15, 0.3), tint=(0.35, 0.35, 0.37))[0]
    M['studio'] = mat_simple('StudioFloor', (0.32, 0.32, 0.34), 0.6)[0]
    M['water'] = mat_simple('Water', (0.55, 0.75, 0.9), 0.03, trans=0.95, ior=1.33)[0]
    M['bluewater'] = mat_simple('BlueWater', (0.06, 0.34, 0.66), 0.08, trans=0.35, ior=1.33)[0]
    M['acrylic'] = acrylic_mat()
    M['stream'] = mat_simple('Stream', (0.8, 0.9, 1.0), 0.08, trans=0.55, ior=1.33)[0]
    M['siding'] = siding_mat()
    M['siding2'] = siding_mat((0.82, 0.74, 0.6), 'Siding2')
    M['siding3'] = siding_mat((0.6, 0.68, 0.76), 'Siding3')
    M['trim'] = mat_simple('Trim', (0.9, 0.9, 0.88), 0.45)[0]
    M['door'] = mat_simple('DoorPaint', (0.3, 0.06, 0.05), 0.4, coat=0.1)[0]
    M['roof'] = mat_simple('Shingles', (0.11, 0.11, 0.12), 0.85)[0]
    M['glass'] = mat_simple('WinGlass', (0.02, 0.025, 0.03), 0.04, coat=1.0)[0]
    M['pane'] = mat_glass('Pane', (0.98, 0.99, 1.0), 0.0)[0]
    M['beacon'] = mat_emit('Beacon', (1, 0.05, 0.02), 30)[0]
    return M

# ---------------------------------------------------------------- geometry helpers
def lathe(name, prof, mat, th=(0.0, 2 * math.pi), n=72, close=False, solid=0.0, smooth=True):
    """Surface of revolution of a (r, z) profile around Z. close=True closes a part-revolution with flat end faces."""
    full = abs(th[1] - th[0] - 2 * math.pi) < 1e-6
    na = n if full else n + 1; npf = len(prof)
    verts, faces = [], []
    for j in range(na):
        a = th[0] + (th[1] - th[0]) * j / n
        for r, z in prof: verts.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(n):
        j1 = (j + 1) % na
        for i in range(npf - 1):
            faces.append((j * npf + i, j * npf + i + 1, j1 * npf + i + 1, j1 * npf + i))
    if close and not full:
        faces.append(tuple(range(npf))); faces.append(tuple((na - 1) * npf + i for i in reversed(range(npf))))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for poly in me.polygons: poly.use_smooth = smooth
    o = bpy.data.objects.new(name, me); link(o); o.data.materials.append(mat)
    if solid:
        so = o.modifiers.new('sol', 'SOLIDIFY'); so.thickness = solid; so.offset = -1.0
    return o

def strut(name, p0, p1, r, mat, verts=16):
    p0 = Vector(p0); p1 = Vector(p1); d = p1 - p0
    o = cyl(name, r, d.length, (p0 + p1) / 2, mat, verts=verts)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o

def txt(body, loc, size, mat, rot=(math.radians(90), 0, 0), align='CENTER', extrude=0.0):
    cu = bpy.data.curves.new('T', 'FONT'); cu.body = body; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    cu.extrude = extrude
    o = bpy.data.objects.new('Txt', cu); link(o); o.location = loc; o.rotation_euler = rot
    o.data.materials.append(mat); return o

def ground_plane(M, size=600, mat=None):
    return plane('Ground', size, size, (0, 0, 0), mat or M['grass'])

def prism(name, pts, length, loc, mat):
    n = len(pts); verts = []
    for x in (-length / 2, length / 2):
        for (y, z) in pts: verts.append((x, y, z))
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    for i in range(n):
        j = (i + 1) % n; faces.append((i, j, n + j, n + i))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o); o.location = loc
    if mat: o.data.materials.append(mat)
    return o

def house(M, loc=(0, 0, 0), yaw=0.0, w=8.0, d=7.0, h=2.8, floors=1, siding='siding', gm=None, name='House'):
    """Simple wood-frame US house, front (door) faces -Y before yaw."""
    rig = bpy.data.objects.new(name, None); link(rig); P = []
    H = h * floors
    P.append(box('Walls', (w, d, H), (0, 0, H / 2), M[siding]))
    for sx in (-1, 1):
        for sy in (-1, 1): P.append(box('Corner', (0.14, 0.14, H), (sx * w / 2, sy * d / 2, H / 2), M['trim']))
    rh = d / 2 * math.tan(math.radians(30))
    P.append(prism('Gable', [(-d / 2, 0), (d / 2, 0), (0, rh)], w, (0, 0, H), M[siding]))
    ov = 0.45; L = (d / 2 + ov) / math.cos(math.radians(30))
    for sy in (-1, 1):
        r = box('Roof', (w + 0.6, L, 0.12), (0, sy * (d / 2 + ov) / 2, H + (rh - ov * math.tan(math.radians(30))) / 2 + 0.08), M['roof'])
        r.rotation_euler = (-sy * math.radians(30), 0, 0); P.append(r)
    gm = gm or M['glass']
    for f in range(floors):
        z = 1.5 + f * h
        for x in (-w * 0.3, w * 0.3):
            for y, s in ((-d / 2, -1), (d / 2, 1)):
                P.append(box('WinTrim', (1.2, 0.06, 1.4), (x, y, z), M['trim']))
                P.append(box('Win', (1.0, 0.09, 1.2), (x, y, z), gm))
    P.append(box('Door', (0.95, 0.09, 2.08), (0, -d / 2, 1.04), M['door']))
    for o in P: o.parent = rig
    rig.location = loc; rig.rotation_euler = (0, 0, yaw)
    return rig

def town(M, n=10, seed=3, region=((-60, 60), (20, 120)), avoid=None, gm=None):
    random.seed(seed); out = []
    sid = ['siding', 'siding2', 'siding3']
    for i in range(n):
        for _ in range(20):
            x = random.uniform(*region[0]); y = random.uniform(*region[1])
            if not avoid or (Vector((x, y)) - Vector(avoid[0])).length > avoid[1]: break
        out.append(house(M, (x, y, 0), random.uniform(-0.3, 0.3) + random.choice((0, math.pi / 2)),
                         random.uniform(7, 10), random.uniform(6, 8), 2.8, random.choice((1, 1, 2)), random.choice(sid), gm))
    return out

# ---------------------------------------------------------------- water tower
def tank_profile(R, H, n=14):
    pts = []
    for i in range(n + 1):
        a = math.pi / 2 * i / n; pts.append((R * math.sin(a), 0.35 * H * (1 - math.cos(a))))
    for i in range(n + 1):
        a = math.pi / 2 * i / n; pts.append((R * math.cos(a), 0.6 * H + 0.4 * H * math.sin(a)))
    pts[0] = (0.0, 0.0); pts[-1] = (0.0, H)
    return pts

def water_profile(R, H, lev, shrink=0.12):
    pts = [(max(0.0, r - shrink), z + shrink * 0.6) for r, z in tank_profile(R, H, 20) if z <= lev]
    zl = lev; rl = R - shrink
    if zl < 0.35 * H:
        a = math.acos(max(-1, min(1, 1 - zl / (0.35 * H)))); rl = R * math.sin(a) - shrink
    elif zl > 0.6 * H:
        a = math.asin(max(-1, min(1, (zl - 0.6 * H) / (0.4 * H)))); rl = R * math.cos(a) - shrink
    pts.append((max(0.05, rl), zl)); pts.append((0.0, zl))
    return pts

def tower(M, loc=(0, 0, 0), leg_h=26.0, R=7.5, H=9.5, legs=6, cut=False, level=0.7, beacon=True):
    """Classic US multi-leg water tower. Returns dict(legs=rig, tank=rig, water=obj, top=z)."""
    x0, y0, z0 = loc
    lr = bpy.data.objects.new('LegsRig', None); link(lr); lr.location = (x0, y0, z0)
    tr = bpy.data.objects.new('TankRig', None); link(tr); tr.location = (x0, y0, z0 + leg_h)
    LP, TP = [], []
    zt = 0.3 * H; Rg, Rt = R * 1.12, R * 0.97
    def leg_xy(a, z):   # along the leg from ground (z=0) to the tank (z=leg_h + zt)
        f = z / (leg_h + zt); r = Rg + (Rt - Rg) * f; return (r * math.cos(a), r * math.sin(a), z)
    angs = [2 * math.pi * k / legs + math.pi / legs for k in range(legs)]
    for a in angs:
        LP.append(strut('Leg', leg_xy(a, 0), leg_xy(a, leg_h + zt), 0.42, M['paint'], 20))
        LP.append(cyl('Foot', 0.9, 2.2, (*leg_xy(a, 0)[:2], -0.6), M['conc'], verts=24))
    levels = [0.0, leg_h * 0.36, leg_h * 0.7, leg_h + zt * 0.2]
    for li, z in enumerate(levels):
        for k in range(legs):
            a0, a1 = angs[k], angs[(k + 1) % legs]
            if 0 < li < len(levels) - 1:
                LP.append(strut('Ring', leg_xy(a0, z), leg_xy(a1, z), 0.16, M['paint'], 12))
            if li < len(levels) - 1:
                zb, zt2 = (2.5 if li == 0 else z), levels[li + 1]
                LP.append(strut('Rod', leg_xy(a0, zb), leg_xy(a1, zt2), 0.05, M['steel'], 8))
                LP.append(strut('Rod', leg_xy(a1, zb), leg_xy(a0, zt2), 0.05, M['steel'], 8))
    LP.append(cyl('Riser', 0.9, leg_h + 0.5, (0, 0, (leg_h + 0.5) / 2), M['paint'], verts=32))
    LP.append(cyl('RiserBase', 1.6, 0.5, (0, 0, 0.25), M['conc'], verts=32))
    for o in LP: o.parent = lr; o.location = o.location - Vector((0, 0, 0))
    prof = tank_profile(R, H)
    th = (0.0, math.pi) if cut else (0.0, 2 * math.pi)
    shell = lathe('Tank', prof, M['paint'], th, 96, solid=0.12); TP.append(shell)
    # balcony at the equator
    zb = 0.35 * H + 0.15
    TP.append(lathe('Deck', [(R + 0.02, zb), (R + 1.2, zb), (R + 1.2, zb + 0.12), (R + 0.02, zb + 0.12)], M['plate'], th, 96, close=cut))
    bpy.ops.mesh.primitive_torus_add(major_radius=R + 1.15, minor_radius=0.04, location=(0, 0, zb + 1.1))
    rail = bpy.context.active_object; rail.name = 'Rail'; rail.data.materials.append(M['paint']); TP.append(rail)
    for k in range(48):
        a = 2 * math.pi * k / 48
        if cut and math.sin(a) < -0.01: continue
        TP.append(cyl('Post', 0.035, 1.0, ((R + 1.15) * math.cos(a), (R + 1.15) * math.sin(a), zb + 0.6), M['paint'], verts=8))
    if cut: rail.hide_render = True
    TP.append(cyl('Finial', 0.35, 1.2, (0, 0, H + 0.5), M['paint'], verts=24))
    if beacon: TP.append(sphere('Beacon', 0.22, (0, 0, H + 1.25), M['beacon'], sub=2))
    water = None
    if cut:
        water = lathe('TankWater', water_profile(R, H, level * H), M['bluewater'], th, 96, close=True)
        TP.append(water)
    for o in TP: o.parent = tr
    return dict(legs=lr, tank=tr, water=water, top=leg_h + H, R=R, H=H, leg_h=leg_h)

def ground_tank(M, loc, R=8.0, h=10.0, cut=False, level=0.5, mat=None):
    th = (0.0, math.pi) if cut else (0.0, 2 * math.pi)
    rig = bpy.data.objects.new('GTank', None); link(rig); rig.location = loc
    prof = [(0.0, 0.0), (R, 0.0), (R, h), (R * 0.97, h + 0.25), (0.0, h + 0.9)]
    s = lathe('GShell', prof, mat or M['paint'], th, 96, solid=0.12, smooth=False); s.parent = rig
    for z in (h * 0.33, h * 0.66):
        rr = lathe('Seam', [(R + 0.005, z - 0.03), (R + 0.03, z), (R + 0.005, z + 0.03)], M['steel'], th, 96); rr.parent = rig
    w = None
    if cut:
        w = lathe('GWater', [(0.0, 0.05), (R - 0.12, 0.05), (R - 0.12, h - 0.1), (0.0, h - 0.1)], M['bluewater'], th, 96, close=True, smooth=False)
        w.parent = rig; w.scale = (1, 1, level)
    return rig, w

# ---------------------------------------------------------------- gauge
def gauge(M, loc, rot=(0, 0, 0), r=0.15, pts=((0, 0.5),), label='PSI', maxv=None, nlab=5):
    """Round pressure gauge whose face looks along -Y (before rot). pts: [(t, value 0..1)]."""
    rig = bpy.data.objects.new('Gauge', None); link(rig); P = []
    P.append(cyl('GBody', r * 1.08, r * 0.5, (0, r * 0.25, 0), M['black'], rot=(math.radians(90), 0, 0), verts=48))
    P.append(cyl('GFace', r, 0.01, (0, -0.005, 0), M['white'], rot=(math.radians(90), 0, 0), verts=48))
    bpy.ops.mesh.primitive_torus_add(major_radius=r * 1.04, minor_radius=r * 0.07, location=(0, -0.01, 0), rotation=(math.radians(90), 0, 0))
    bz = bpy.context.active_object; bz.data.materials.append(M['chrome']); P.append(bz)
    ntk = (nlab - 1) * 4
    for i in range(ntk + 1):
        th = math.radians(-135 + 270 * i / ntk); big = i % 4 == 0
        L = r * (0.16 if big else 0.08)
        rr = r * 0.86 - L / 2
        tk = box('Tick', (r * (0.035 if big else 0.02), 0.004, L), (rr * math.sin(th), -0.013, rr * math.cos(th)), M['red'] if i < ntk * 0.2 else M['black'])
        tk.rotation_euler = (0, th, 0); P.append(tk)
    if maxv:
        for i in range(nlab):
            th = math.radians(-135 + 270 * i / (nlab - 1)); rr = r * 0.6
            P.append(txt(str(round(maxv * i / (nlab - 1))), (rr * math.sin(th), -0.014, rr * math.cos(th)), r * 0.2, M['black']))
    P.append(txt(label, (0, -0.014, -r * 0.42), r * 0.2, M['black']))
    piv = bpy.data.objects.new('Needle', None); link(piv); piv.location = (0, -0.02, 0); P.append(piv)
    nd = box('NeedleBar', (r * 0.045, 0.006, r * 0.82), (0, 0, r * 0.3), M['red']); nd.parent = piv
    hub = cyl('Hub', r * 0.08, 0.02, (0, -0.022, 0), M['black'], rot=(math.radians(90), 0, 0), verts=24); P.append(hub)
    for o in P: o.parent = rig
    key(piv, 'rotation_euler', [(t, Vector((0, math.radians(-135 + 270 * v), 0))) for t, v in pts])
    rig.location = loc; rig.rotation_euler = rot
    return rig

# ---------------------------------------------------------------- lighting presets
def day(rot=30, sun_e=2.2, elev=42, azim=150, hdri=0.8):
    world_hdri('kloofendal_48d_partly_cloudy_puresky', hdri, math.radians(rot)); sun(sun_e, elev, azim)

def dusk(rot=0, sun_e=1.8, elev=9, azim=210, hdri=0.85):
    world_hdri('qwantani_dusk_2_puresky', hdri, math.radians(rot)); sun(sun_e, elev, azim, color=(1, 0.72, 0.48))

def studio_lights(key_e=500, rim_e=300, c=(0, 0, 0), s=1.0):
    k = light('AREA', (c[0] - 2.4 * s, c[1] - 3.2 * s, c[2] + 2.6 * s), key_e, (1, 0.96, 0.9), 2.5 * s); aim(k, c)
    r = light('AREA', (c[0] + 2.8 * s, c[1] + 2.0 * s, c[2] + 2.2 * s), rim_e, (0.85, 0.9, 1.0), 2.0 * s); aim(r, c)
    f = light('AREA', (c[0] + 1.5 * s, c[1] - 3.8 * s, c[2] + 0.3 * s), key_e * 0.3, (1, 1, 1), 2.0 * s); aim(f, c)
    for o in (k, r, f):
        try: o.visible_camera = False; o.visible_glossy = False
        except Exception: pass

def studio_set(M, back_y=3.0):
    plane('Floor', 40, 40, (0, 0, 0), M['studio'])
    bd = plane('Backdrop', 40, 20, (0, back_y, 10), M['studio']); bd.rotation_euler = (math.radians(90), 0, 0)

def stream(name, top, bottom, r, mat, wobble=0.0):
    o = strut(name, top, bottom, r, mat, 12); return o

# ---------------------------------------------------------------- kitchen (S06, S07)
def kitchen(M, lit=True, closed=False, tw_loc=(55, 150, 0)):
    WY = 1.2
    plane('Floor', 6, 6, (0, -1.0, 0), M['floorwood'])
    plane('Ceil', 6, 6, (0, -1.0, 2.7), M['wall']).rotation_euler = (math.pi, 0, 0)
    # back wall with a window hole x -0.75..0.75, z 1.2..2.2
    box('WallL', (1.75, 0.15, 2.7), (-1.625, WY, 1.35), M['wall']); box('WallR', (1.75, 0.15, 2.7), (1.625, WY, 1.35), M['wall'])
    box('WallB', (1.5, 0.15, 1.2), (0, WY, 0.6), M['wall']); box('WallT', (1.5, 0.15, 0.5), (0, WY, 2.45), M['wall'])
    box('SideL', (0.15, 6, 2.7), (-2.5, -1.0, 1.35), M['wall'])
    if closed:
        box('SideR', (0.15, 6, 2.7), (2.5, -1.0, 1.35), M['wall']); box('Front', (5.2, 0.15, 2.7), (0, -2.6, 1.35), M['wall'])
    for (sx, sz, x, z) in ((1.62, 0.07, 0, 1.165), (1.62, 0.07, 0, 2.235), (0.07, 1.1, -0.775, 1.7), (0.07, 1.1, 0.775, 1.7), (0.04, 1.0, 0, 1.7)):
        box('WinFrame', (sx, 0.12, sz), (x, WY, z), M['trim'])
    box('Pane', (1.5, 0.01, 1.0), (0, WY + 0.02, 1.7), M['pane'])
    box('Sill', (1.7, 0.2, 0.04), (0, WY - 0.12, 1.13), M['trim'])
    # counter + sink
    box('Cabinets', (4.8, 0.62, 0.86), (0, WY - 0.39, 0.43), M['cab'])
    for x in (-1.6, -0.8, 0.8, 1.6): box('Seam', (0.01, 0.01, 0.8), (x, WY - 0.705, 0.43), M['black'])
    top = 0.92
    box('TopL', (1.97, 0.66, 0.05), (-1.415, WY - 0.39, top - 0.025), M['stone']); box('TopR', (1.97, 0.66, 0.05), (1.415, WY - 0.39, top - 0.025), M['stone'])
    box('TopF', (0.86, 0.1, 0.05), (0, WY - 0.67, top - 0.025), M['stone']); box('TopB', (0.86, 0.12, 0.05), (0, WY - 0.1, top - 0.025), M['stone'])
    bx, by = 0, WY - 0.39
    box('BasinF', (0.82, 0.02, 0.22), (bx, by - 0.22, top - 0.11), M['steel']); box('BasinB', (0.82, 0.02, 0.22), (bx, by + 0.22, top - 0.11), M['steel'])
    box('BasinL', (0.02, 0.46, 0.22), (bx - 0.41, by, top - 0.11), M['steel']); box('BasinR', (0.02, 0.46, 0.22), (bx + 0.41, by, top - 0.11), M['steel'])
    box('BasinBot', (0.82, 0.46, 0.02), (bx, by, top - 0.22), M['steel'])
    cyl('Drain', 0.04, 0.005, (bx, by, top - 0.208), M['black'], verts=24)
    # faucet: base, column, gooseneck arm, spout
    fy = WY - 0.13
    cyl('FBase', 0.035, 0.04, (0, fy, top + 0.02), M['chrome'], verts=32)
    cyl('FCol', 0.017, 0.32, (0, fy, top + 0.18), M['chrome'], verts=24)
    strut('FArm', (0, fy, top + 0.34), (0, fy - 0.24, top + 0.34), 0.016, M['chrome'], 24)
    sphere('FElbow', 0.017, (0, fy, top + 0.34), M['chrome'], sub=2)
    strut('FSpout', (0, fy - 0.24, top + 0.345), (0, fy - 0.24, top + 0.28), 0.018, M['chrome'], 24)
    strut('FHandle', (0.05, fy, top + 0.12), (0.12, fy - 0.03, top + 0.16), 0.008, M['chrome'], 12)
    s = stream('Stream', (0, fy - 0.24, top + 0.28), (0, fy - 0.24, top - 0.21), 0.011, M['stream'])
    for k in range(3): bpy.ops.mesh.primitive_torus_add(major_radius=0.02 + 0.015 * k, minor_radius=0.003, location=(0, fy - 0.24, top - 0.205)); bpy.context.active_object.data.materials.append(M['stream'])
    # a mug and a plant on the counter for life
    cyl('Mug', 0.045, 0.1, (-0.8, WY - 0.35, top + 0.05), mat_simple('MugPaint', (0.75, 0.2, 0.1), 0.3)[0], verts=32)
    cyl('Pot', 0.08, 0.14, (1.0, WY - 0.25, top + 0.07), mat_simple('Terracotta', (0.6, 0.28, 0.16), 0.8)[0], verts=32)
    sphere('Plant', 0.13, (1.0, WY - 0.25, top + 0.24), mat_simple('Leaves', (0.08, 0.25, 0.06), 0.7)[0], sub=2)
    # outside: lawn, houses, trees, the water tower in the distance
    plane('Outside', 600, 500, (0, 250, -0.6), M['grass'])
    tw = tower(M, tw_loc, beacon=True)
    town(M, 9, 5, ((-110, 90), (25, 120)), avoid=(tw_loc[:2], 18), gm=M.get('litwin'))
    trees(18, (10, 90), (30, 220), 6)
    ceil = light('AREA', (0, -0.3, 2.6), 160 if lit else 0, (1, 0.93, 0.82), 1.6, rot=(0, 0, 0))
    try: ceil.visible_glossy = False
    except Exception: pass
    return ceil, s

# ================================================================== shots
def S00(a, b):  # hook: morning bathroom, a strong shower stream sputters out to drips; a digital clock reads 7:00
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri('studio_small_09', 0.25, 0, 'studio')
    plane('Floor', 4, 4, (0, -0.8, 0), M['slate'])
    w = plane('Wall', 4, 3.2, (0, 0.6, 1.6), M['slate']); w.rotation_euler = (math.radians(90), 0, 0)
    w2 = plane('Wall2', 4, 3.2, (-0.95, -0.8, 1.6), M['slate']); w2.rotation_euler = (math.radians(90), 0, math.radians(90))
    for z in [0.3 * i for i in range(1, 11)]: box('Grout', (4, 0.004, 0.006), (0, 0.598, z), M['black'])
    # shower arm + head
    strut('Arm', (0, 0.6, 2.05), (0, 0.32, 2.0), 0.012, M['chrome'], 24)
    cyl('Flange', 0.035, 0.012, (0, 0.594, 2.05), M['chrome'], rot=(math.radians(90), 0, 0), verts=32)
    head = cyl('Head', 0.11, 0.035, (0, 0.27, 1.97), M['chrome'], rot=(math.radians(-28), 0, 0), verts=64, bevel=0.008)
    face = cyl('HeadFace', 0.095, 0.004, (0, 0.262, 1.952), M['black'], rot=(math.radians(-28), 0, 0), verts=64)
    hc = Vector((0, 0.262, 1.950)); nrm = Vector((0, -math.sin(math.radians(28)), -math.cos(math.radians(28))))
    random.seed(4); jets = []
    rings = [(0.0, 1), (0.03, 8), (0.058, 14), (0.083, 20)]
    for rr, cnt in rings:
        for k in range(cnt):
            ang = 2 * math.pi * k / cnt + rr * 7
            off = Vector((rr * math.cos(ang), rr * math.sin(ang) * math.cos(math.radians(28)), rr * math.sin(ang) * math.sin(math.radians(28)) * -1))
            p0 = hc + off
            dirv = (nrm + off * 2.2).normalized()
            piv = bpy.data.objects.new('JetPiv', None); link(piv); piv.location = p0
            piv.rotation_euler = dirv.to_track_quat('-Z', 'Y').to_euler()
            L = 1.75
            j = cyl('Jet', 0.0022, L, (0, 0, -L / 2), M['water'], verts=8); j.parent = piv
            t0 = random.uniform(2.3, 3.0); t1 = t0 + random.uniform(0.4, 0.8)
            key(piv, 'scale', [(0, Vector((1, 1, 1))), (t0, Vector((1, 1, 1))), (t1, Vector((0.6, 0.6, random.uniform(0.0, 0.12))))])
            jets.append(piv)
    # drips after the stream dies
    for k in range(5):
        dr = sphere('Drip', 0.006, hc + Vector((random.uniform(-0.06, 0.06), random.uniform(-0.03, 0.03), -0.01)), M['water'], sub=2)
        dr.scale = (1, 1, 1.5)
        t = 3.4 + k * 0.38; z0 = dr.location.z
        key(dr, 'scale', [(0, Vector((0, 0, 0))), (t - 0.01, Vector((0, 0, 0))), (t, Vector((1, 1, 1.5)))])
        key(dr, 'location', [(t, Vector((dr.location.x, dr.location.y, z0))), (t + 0.6, Vector((dr.location.x, dr.location.y - 0.05, z0 - 1.9)))], interp='LINEAR')
    # shelf with a digital clock: 7:00
    box('Shelf', (0.4, 0.16, 0.025), (0.42, 0.52, 1.22), M['chrome'])
    box('Clock', (0.2, 0.06, 0.09), (0.42, 0.5, 1.278), M['black'], bevel=0.01)
    txt('7:00', (0.42, 0.468, 1.28), 0.055, mat_emit('LED', (1, 0.12, 0.05), 25)[0])
    k = light('AREA', (-0.8, -0.6, 2.4), 70, (1, 0.9, 0.75), 1.2); aim(k, (0, 0.3, 1.5))
    rim = light('AREA', (0.6, 0.45, 2.5), 45, (0.85, 0.92, 1.0), 0.6); aim(rim, (0, 0.2, 1.2))
    win = light('AREA', (1.2, -0.4, 1.8), 90, (1, 0.85, 0.65), 1.0); aim(win, (0, 0.3, 1.5))
    for o in (k, rim, win):
        try: o.visible_glossy = False
        except Exception: pass
    camera([(0, (0.62, -1.35, 1.62), (0.06, 0.25, 1.55)), (d, (0.52, -1.15, 1.6), (0.04, 0.25, 1.58))], lens=30, fstop=3.2)

def pump_room(M, gauge_pts):
    world_hdri('studio_small_09', 0.35, 0, 'studio')
    plane('Floor', 30, 30, (0, 0, 0), M['conc'])
    w = plane('BackWall', 30, 10, (0, 5.0, 5), M['brick']); w.rotation_euler = (math.radians(90), 0, 0)
    w2 = plane('SideWall', 30, 10, (-4.5, 0, 5), M['brick']); w2.rotation_euler = (math.radians(90), 0, math.radians(90))
    pumps = []
    for i, x in enumerate((-2.6, 0.0, 2.6)):
        y = 2.4
        box('Pad', (1.6, 2.6, 0.2), (x, y, 0.1), M['conc'])
        mo = cyl('Motor', 0.42, 1.1, (x, y + 0.55, 0.75), M['blue'], rot=(math.radians(90), 0, 0), verts=48, bevel=0.03)
        for k in range(10): cyl('Fin', 0.45, 0.025, (x, y + 0.15 + k * 0.09, 0.75), M['blue'], rot=(math.radians(90), 0, 0), verts=48)
        cyl('Coupling', 0.2, 0.35, (x, y - 0.18, 0.75), M['steel'], rot=(math.radians(90), 0, 0), verts=32)
        vol = cyl('Volute', 0.5, 0.45, (x, y - 0.6, 0.75), M['blue'], rot=(math.radians(90), 0, 0), verts=48, bevel=0.04)
        cyl('Suction', 0.18, 1.4, (x, y - 0.6, 0.0 + 0.4), M['steel'], verts=32).location.z = 0.2
        strut('Discharge', (x, y - 0.6, 1.2), (x, y - 0.6, 3.2), 0.16, M['blue'], 32)
        cyl('Flange', 0.24, 0.05, (x, y - 0.6, 1.4), M['steel'], verts=32)
        pumps.append(mo)
        random.seed(i)
        key(mo, 'location', [(t * 0.08, Vector((x + random.uniform(-0.004, 0.004), y + 0.55, 0.75 + random.uniform(-0.004, 0.004)))) for t in range(60)], interp='LINEAR')
    strut('Header', (-4.5, 1.8, 3.2), (4.5, 1.8, 3.2), 0.28, M['blue'], 48)
    strut('Out', (3.5, 1.8, 3.2), (3.5, -4.0, 3.2), 0.28, M['blue'], 48)
    # big gauge on a riser near the camera
    strut('GaugePipe', (-1.4, -0.6, 0.0), (-1.4, -0.6, 1.75), 0.05, M['steel'], 16)
    g = gauge(M, (-1.4, -0.68, 1.95), (0, 0, math.radians(-15)), 0.2, gauge_pts, 'PSI', 80)
    for x in (-2.5, 0.0, 2.5):
        L = light('AREA', (x, 0.5, 4.6), 260, (1, 0.97, 0.92), 1.4)
        try: L.visible_glossy = False
        except Exception: pass
    fl = light('AREA', (2.5, -4.0, 2.0), 260, (1, 0.98, 0.95), 3.0); aim(fl, (0, 1.5, 1.2))
    return g

def S01(a, b):  # pump house: three pumps hum, the pressure gauge needle falls into the red; a worker frowns at it
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    pump_room(M, [(0, 0.72), (0.6, 0.7), (1.6, 0.45), (2.6, 0.2), (d, 0.15)])
    arm = person('Worker', loc=(-0.1, 0.9, 0), rot_z=math.radians(-39), outfit='worker')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 1.4, {'neck01': (0, 0, 10)}); pose(arm, d, STANCES['point_r'])
    camera([(0, (-2.3, -2.3, 1.95), (-0.6, 1.4, 1.5)), (d, (-2.15, -2.05, 1.95), (-0.6, 1.4, 1.5))], lens=26, fstop=5.6)

def S02(a, b):  # night: a big ground tank (cut away) next to the pump house slowly fills up; floodlights, stars
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri('dikhololo_night', 0.9, math.radians(40), 'night')
    moon = sun(0.35, 35, 60, color=(0.7, 0.8, 1.0))
    ground_plane(M, 500, M['gravel'])
    rig, w = ground_tank(M, (0, 6, 0), 8.0, 10.0, cut=True, level=0.25)
    key(w, 'scale', [(0, Vector((1, 1, 0.25))), (d, Vector((1, 1, 0.62)))], interp='LINEAR')
    # pump house with a lit window and the fill pipe into the tank
    box('PumpHouse', (5, 4, 3.6), (-12, -2, 1.8), M['brick'])
    prism('PHRoof', [(-2.3, 0), (2.3, 0), (0, 1.0)], 5.4, (-12, -2, 3.6), M['roof']).rotation_euler = (0, 0, 0)
    box('PHWin', (0.06, 1.2, 1.0), (-9.48, -2, 1.9), mat_emit('Lamp', (1, 0.75, 0.42), 6)[0])
    strut('FillPipe', (-9.5, 0.5, 0.6), (-0.5, 0.5, 0.6), 0.3, M['blue'], 24)
    strut('FillUp', (-0.5, 0.5, 0.6), (-0.5, 6.0, 0.6), 0.3, M['blue'], 24)
    inflow = cyl('Inflow', 0.25, 0.4, (0.0, 5.0, 1.0), M['bluewater'], verts=24)
    for (x, y) in ((-9, -3), (12, 1)):
        strut('Pole', (x, y, 0), (x, y, 7), 0.08, M['steel'])
        L = light('SPOT', (x, y, 7), 9000, (1, 0.9, 0.75), 0.3, spot=70, blend=0.5); aim(L, (0, 6, 4))
        try: L.visible_glossy = False
        except Exception: pass
        box('Lamp', (0.5, 0.3, 0.2), (x, y, 7.05), mat_emit('Flood', (1, 0.92, 0.8), 30)[0])
    inner = light('AREA', (0, 3.0, 9.0), 1500, (0.9, 0.95, 1.0), 6.0); aim(inner, (0, 6, 2))
    try: inner.visible_glossy = False
    except Exception: pass
    camera([(0, (-3.5, -19.0, 2.0), (-2.0, 4.0, 4.2)), (d, (-3.0, -17.5, 2.1), (-2.0, 4.0, 4.2))], lens=24, fstop=8)

def S03(a, b):  # day: a low tank on the ground; a glass pipe runs up the house wall, the water stops halfway; owner looks up
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(20, elev=40, azim=140)
    ground_plane(M)
    rig, w = ground_tank(M, (-7.5, 9, 0), 6.0, 3.0, cut=False)
    hs = house(M, (4.5, 5.5, 0), 0.0, 9.0, 7.0, 2.8, 2, 'siding2')
    trees(10, (12, 40), (25, 90), 3)
    # pipe: from the tank, across the lawn, up the front wall to a dry tap on the upper floor
    pm = M['steel']
    strut('PipeA', (-1.9, 6.2, 0.25), (1.0, 1.6, 0.25), 0.07, pm); strut('PipeB', (1.0, 1.6, 0.25), (1.6, 1.6, 0.25), 0.07, pm)
    gp = strut('GlassPipe', (1.6, 1.6, 0.25), (1.6, 1.6, 4.6), 0.11, M['acrylic'], 32)
    for z in (0.25, 4.6): sphere('Elbow', 0.085, (1.6, 1.6, z), pm, sub=2)
    strut('TapArm', (1.6, 1.6, 4.6), (1.6, 1.2, 4.6), 0.05, pm); strut('Tap', (1.6, 1.2, 4.6), (1.6, 1.2, 4.42), 0.04, M['chrome'])
    col = cyl('PipeWater', 0.095, 1.0, (1.6, 1.6, 0.25), M['bluewater'], verts=24)
    me = col.data
    for v in me.vertices: v.co.z += 0.5
    lev = 2.6   # the tank's water level
    key(col, 'scale', [(0, Vector((1, 1, 0.01))), (0.3, Vector((1, 1, 0.01))), (1.8, Vector((1, 1, lev - 0.25 + 0.06))), (2.2, Vector((1, 1, lev - 0.25)))])
    box('LevelMark', (1.2, 0.02, 0.03), (1.6, 1.52, lev), mat_emit('Mark', (1, 0.85, 0.1), 3)[0])
    arm = person('Owner', loc=(-0.5, -1.5, 0), rot_z=math.radians(146), outfit='casual')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 1.2, {'neck01': (-18, 0, 15)}); pose(arm, d, {'neck01': (-22, 0, 20)})
    camera([(0, (-5.5, -9.5, 1.7), (-1.2, 3.0, 2.4)), (d, (-5.0, -8.7, 1.7), (-1.0, 3.0, 2.4))], lens=22, fstop=8)

def S04(a, b):  # the tank rises up on steel legs into the sky; a worker below points up at it
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(60, elev=45, azim=120)
    ground_plane(M)
    T = tower(M, (0, 0, 0), 26.0)
    s0 = 3.5 / 26.0
    key(T['legs'], 'scale', [(0, Vector((1, 1, s0))), (0.25, Vector((1, 1, s0))), (3.2, Vector((1, 1, 1)))])
    key(T['tank'], 'location', [(0, Vector((0, 0, 3.5))), (0.25, Vector((0, 0, 3.5))), (3.2, Vector((0, 0, 26.0)))])
    town(M, 8, 9, ((-80, 80), (30, 140)))
    trees(14, (15, 70), (20, 150), 8)
    arm = person('Worker', loc=(3.2, -27.5, 0), rot_z=math.radians(185), outfit='worker')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 0.8, STANCES['relax'])
    pose(arm, 1.8, {'upperarm01.R': (95, 0, 25), 'lowerarm01.R': (5, 0, 0), 'neck01': (-25, 0, 0)})
    camera([(0, (7.5, -38.0, 1.3), (0, 0, 10.0)), (d, (7.0, -36.5, 1.3), (0, 0, 16.0))], lens=26, fstop=11)

def S05(a, b):  # studio: a 3 m clear column fills with water; at every 2.3 ft ring the gauge at its foot clicks up 1 psi
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri('studio_small_09', 0.5, 0, 'studio'); studio_lights(900, 600, (0, 0, 1.5), 1.6); studio_set(M, 3.0)
    H = 3.1; R = 0.16
    box('Base', (0.8, 0.8, 0.12), (0, 0, 0.06), M['black'])
    tube = lathe('Tube', [(R, 0.12), (R, 0.12 + H)], M['acrylic'], n=64, solid=0.012)
    water = cyl('Col', R - 0.015, 1.0, (0, 0, 0.12), M['bluewater'], verts=48)
    for v in water.data.vertices: v.co.z += 0.5
    marks = [0.12 + i * 2.3 * FT for i in range(1, 5)]
    pts = [(0, Vector((1, 1, 0.01)))]
    t = 0.2
    for i, m in enumerate(marks):
        pts.append((t + 0.75, Vector((1, 1, m - 0.12)))); t += 0.82
    key(water, 'scale', pts, interp='LINEAR')
    gpts = [(0, 0.0)] + [(0.2 + 0.82 * (i + 1) - 0.07, (i + 1) / 5) for i in range(4)]
    for i, m in enumerate(marks):
        bpy.ops.mesh.primitive_torus_add(major_radius=R + 0.012, minor_radius=0.008, location=(0, 0, m))
        rg = bpy.context.active_object; rg.data.materials.append(M['red'])
        txt('+1 psi', (R + 0.33, -0.02, m), 0.09, M['white'], align='CENTER')
        box('Tick', (0.14, 0.01, 0.012), (R + 0.09, -0.0, m), M['white'])
    strut('Feed', (0, 0, 0.18), (-0.6, 0, 0.18), 0.03, M['chrome'])
    strut('GStem', (-0.6, 0, 0.18), (-0.6, 0, 0.6), 0.03, M['chrome'])
    gauge(M, (-0.6, -0.08, 0.85), (0, 0, math.radians(10)), 0.24, gpts, 'PSI', 5, 6)
    arm = person('Tech', loc=(0.95, 0.35, 0), rot_z=math.radians(-70), outfit='casual')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 2.0, {'neck01': (-12, 0, 10)})
    camera([(0, (0.2, -4.6, 1.55), (0.1, 0, 1.6)), (d, (0.2, -4.3, 1.6), (0.1, 0, 1.6))], lens=34, fstop=8)

def S06(a, b):  # kitchen: strong stream from the faucet; through the window, the water tower stands over the town
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(150, elev=35, azim=200, sun_e=2.4)
    ceil, s = kitchen(M, lit=True, tw_loc=(-100, 150, 0))
    arm = person('Cook', loc=(0.9, 0.35, 0), rot_z=math.radians(200), outfit='casual', extra=())
    pose(arm, 0.0, {'upperarm01.L': (0, 0, -55), 'upperarm01.R': (38, 0, 30), 'lowerarm01.R': (45, 0, 0), 'lowerarm01.L': (10, 0, 0)})
    pose(arm, 2.2, {'neck01': (-6, 0, 12)}); pose(arm, d, {'neck01': (-8, 0, 15)})
    camera([(0, (1.6, -1.05, 1.5), (-0.1, 1.0, 1.35)), (d, (1.45, -0.85, 1.48), (-0.1, 1.0, 1.4))], lens=24, fstop=5.6)

def S07(a, b):  # dusk, power cut: the kitchen light and the houses' windows go dark, but the faucet keeps running
    sc = new_scene(a, b); d = dur(a, b); M = mats(); dusk(40, sun_e=1.4, elev=6, azim=180, hdri=0.7)
    lw, lp = mat_simple('LitWin', (0.05, 0.04, 0.03), 0.1, emit=(1, 0.72, 0.4), estr=6.0)
    M['litwin'] = lw
    es = inp(lp, 'Emission Strength')
    key_socket(es, [(0, 6.0), (0.7, 6.0), (0.78, 0.0)], 'CONSTANT')
    ceil, s = kitchen(M, lit=True, closed=True)
    ceil.data.energy = 160; key_light(ceil.data, 'energy', [(0, 160), (0.7, 160), (0.75, 0)])
    lan = light('POINT', (-1.0, 0.85, 1.1), 0, (1, 0.8, 0.55), 0.05)
    key_light(lan.data, 'energy', [(0, 0), (1.3, 0), (1.5, 30)])
    cyl('Lantern', 0.06, 0.16, (-1.0, 0.85, 1.0), mat_simple('LanternBody', (0.1, 0.1, 0.1), 0.5)[0], verts=24)
    fill = light('AREA', (0.0, 0.4, 2.0), 25, (0.6, 0.7, 1.0), 2.0); aim(fill, (0, 0.8, 1.0))
    arm = person('Cook', loc=(0.1, 0.45, 0), rot_z=math.radians(175), outfit='casual', extra=())
    pose(arm, 0.0, STANCES['relax']); pose(arm, 0.8, STANCES['relax']); pose(arm, 1.6, {'neck01': (-15, 0, -10)})
    camera([(0, (-1.0, -0.6, 1.35), (0.0, 0.95, 1.15)), (d, (-0.9, -0.45, 1.33), (0.0, 0.95, 1.15))], lens=26, fstop=4)

def S08(a, b):  # cut-away tank up high: the water level drops; the altitude gauge on the riser below falls with it
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(100, elev=40, azim=160)
    ground_plane(M)
    T = tower(M, (0, 0, 0), 26.0, cut=True, level=0.85)
    w = T['water']
    key(w, 'scale', [(0, Vector((1, 1, 1))), (0.3, Vector((1, 1, 1))), (d, Vector((1, 1, 0.4)))])
    inner = light('AREA', (0, -6, 31), 4000, (1, 0.98, 0.95), 6.0); aim(inner, (0, 2, 29))
    try: inner.visible_glossy = False; inner.visible_camera = False
    except Exception: pass
    strut('GPipe', (0.0, -0.85, 21.0), (0.0, -1.3, 21.0), 0.08, M['steel'])
    gauge(M, (0.0, -1.4, 21.0), (0, 0, 0), 1.0, [(0, 0.72), (0.3, 0.72), (d, 0.42)], 'PSI', 80)
    trees(10, (15, 60), (25, 120), 2)
    town(M, 8, 4, ((-90, 90), (35, 160)))
    camera([(0, (7.0, -25.0, 25.5), (0, 0, 27.0)), (d, (6.0, -23.5, 25.5), (0, 0, 27.0))], lens=26, fstop=11)

def S09(a, b):  # studio: a tall thin tank and a wide one drain the same amount; the tall one drops far, the wide one barely
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri('studio_small_09', 0.5, 0, 'studio'); studio_lights(800, 500, (0, 0, 0.8), 1.2); studio_set(M, 2.5)
    rt, ht, rw, hw = 0.13, 1.5, 0.6, 0.55
    drop = 0.95; wdrop = drop * (rt * rt) / (rw * rw)
    for x, R, H, lev, dl in ((-0.6, rt, ht, 1.35, drop), (0.45, rw, hw, 0.45, wdrop)):
        box('Stand', (2 * R + 0.2, 2 * R + 0.2, 0.3), (x, 0, 0.15), M['black'])
        lathe('Vessel', [(R, 0.3), (R, 0.3 + H)], M['acrylic'], n=64, solid=0.01).location = (x, 0, 0)
        wt = cyl('W', R - 0.012, 1.0, (x, 0, 0.3), M['bluewater'], verts=64)
        for v in wt.data.vertices: v.co.z += 0.5
        wt.location = (x, 0, 0.3)
        key(wt, 'scale', [(0, Vector((1, 1, lev))), (0.4, Vector((1, 1, lev))), (d, Vector((1, 1, lev - dl)))])
        bpy.ops.mesh.primitive_torus_add(major_radius=R + 0.01, minor_radius=0.007, location=(x, 0, 0.3 + lev))
        bpy.context.active_object.data.materials.append(M['red'])
        strut('Spout', (x, -R + 0.01, 0.38), (x, -R - 0.12, 0.38), 0.015, M['chrome'])
        strut('Drain', (x, -R - 0.12, 0.38), (x, -R - 0.14, 0.0), 0.008, M['water'])
    camera([(0, (0.15, -4.8, 1.25), (0.15, 0, 0.75)), (d, (0.15, -4.5, 1.25), (0.15, 0, 0.75))], lens=40, fstop=8)

def hill_ground(M, peak=(0, 40), h=22.0, rad=45.0, size=360, n=150):
    me = bpy.data.meshes.new('Hill'); verts = []; faces = []
    for i in range(n + 1):
        for j in range(n + 1):
            x = -size / 2 + size * i / n; y = -size / 2 + size * j / n + 60
            r2 = (x - peak[0]) ** 2 + (y - peak[1]) ** 2
            verts.append((x, y, h * math.exp(-r2 / (2 * (rad / 1.6) ** 2))))
    for i in range(n):
        for j in range(n):
            q = i * (n + 1) + j; faces.append((q, q + n + 1, q + n + 2, q + 1))
    me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('Hill', me); link(o); o.data.materials.append(M['grass']); return o, h

def S10(a, b):  # low from the town street: the water tower stands on the top of the highest hill above the houses
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(200, elev=38, azim=230)
    g, hh = hill_ground(M, (0, 70), 24.0, 50.0)
    tower(M, (0, 70, hh - 0.3), 24.0)
    plane('Street', 10, 120, (0, -20, 0.03), M['asphalt'])
    for (x, y, yaw, s) in ((-11, -18, math.pi / 2, 'siding'), (11, -15, -math.pi / 2, 'siding2'), (-11, -30, math.pi / 2, 'siding3'),
                           (11, -28, -math.pi / 2, 'siding')):
        house(M, (x, y, 0), yaw, 9.0, 7.5, 2.8, 1, s)
    trees(14, (16, 50), (-60, -12), 12)
    camera([(0, (3.0, -45.0, 1.6), (0, 60, 22.0)), (d, (3.0, -43.5, 1.6), (0, 60, 23.0))], lens=30, fstop=11)

def S11(a, b):  # hero at golden hour: the full water tower, slow low orbit; a worker stands at its foot looking up
    sc = new_scene(a, b); d = dur(a, b); M = mats(); dusk(120, sun_e=2.2, elev=10, azim=250)
    ground_plane(M)
    tower(M, (0, 0, 0), 26.0)
    box('Fence', (24, 0.04, 2.0), (0, -12.5, 1.0), mat_simple('FenceWire', (0.5, 0.5, 0.5), 0.4, 1.0)[0]).hide_render = True
    for x in range(-12, 13, 3): strut('FencePost', (x, -12.5, 0), (x, -12.5, 2.0), 0.04, M['steel'], 8)
    strut('FenceTop', (-12, -12.5, 2.0), (12, -12.5, 2.0), 0.03, M['steel'], 8)
    trees(16, (15, 70), (15, 140), 4)
    town(M, 7, 11, ((-90, 90), (40, 160)))
    arm = person('Worker', loc=(-2.2, -10.0, 0), rot_z=math.radians(190), outfit='worker')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 0.5, {'neck01': (-28, 0, 0)})
    c0 = Vector((-12.0, -30.0, 1.4)); c1 = Vector((-4.0, -32.0, 1.6))
    camera([(0, tuple(c0), (0, 0, 15.0)), (d, tuple(c1), (0, 0, 16.0))], lens=24, fstop=11)

def nyc_roof(M, loc, w, dpt, h, mat, win=True):
    box('Bldg', (w, dpt, h), (loc[0], loc[1], h / 2), mat)
    for sx, sy, x, y in ((w, 0.35, 0, -dpt / 2), (w, 0.35, 0, dpt / 2), (0.35, dpt, -w / 2, 0), (0.35, dpt, w / 2, 0)):
        box('Parapet', (sx, sy, 1.0), (loc[0] + x, loc[1] + y, h + 0.5), mat)
    plane('Tar', w - 0.4, dpt - 0.4, (loc[0], loc[1], h + 0.01), M['asphalt'])
    if win:
        gm = M['glass']
        for r in range(int(h // 3.2)):
            for c in range(int(w // 2.6)):
                box('Win', (1.2, 0.08, 1.6), (loc[0] - w / 2 + 1.3 + c * 2.6, loc[1] - dpt / 2 - 0.02, 2.0 + r * 3.2), gm)

def wood_tank(M, loc, R=2.6, h=4.0, stand=3.0):
    x, y, z = loc
    for sx in (-1, 1):
        for sy in (-1, 1): strut('TLeg', (x + sx * R * 0.7, y + sy * R * 0.7, z), (x + sx * R * 0.7, y + sy * R * 0.7, z + stand), 0.12, M['rust'], 12)
    for sy in (-0.45, 0, 0.45): box('Beam', (2 * R, 0.25, 0.3), (x, y + sy * R, z + stand), M['rust'])
    zt = z + stand + 0.15
    lathe('Staves', [(R, zt), (R * 1.03, zt + h * 0.5), (R, zt + h)], M['stave'], n=64, solid=0.1, smooth=True).location = (x, y, 0)
    for k in range(6):
        zz = zt + 0.35 + k * (h - 0.6) / 5; rr = R * (1.0 + 0.03 * math.sin(math.pi * (zz - zt) / h)) + 0.03
        bpy.ops.mesh.primitive_torus_add(major_radius=rr, minor_radius=0.025, location=(x, y, zz))
        bpy.context.active_object.data.materials.append(M['rust'])
    cone = lathe('TRoof', [(R + 0.12, zt + h), (0.05, zt + h + 1.3)], M['stave'], n=64, solid=0.06)
    cone.location = (x, y, 0)
    cyl('Cap', 0.12, 0.3, (x, y, zt + h + 1.4), M['rust'], verts=16)
    strut('Ladder1', (x + R * 0.3, y - R - 0.12, zt), (x + R * 0.3, y - R - 0.05, zt + h), 0.02, M['rust'], 8)
    strut('Ladder2', (x + R * 0.3 + 0.45, y - R - 0.12, zt), (x + R * 0.3 + 0.45, y - R - 0.05, zt + h), 0.02, M['rust'], 8)

def S12(a, b):  # New York rooftop at golden hour: a wooden water tank on its steel stand; more tanks on roofs behind; worker
    sc = new_scene(a, b); d = dur(a, b); M = mats(); dusk(300, sun_e=2.4, elev=12, azim=240, hdri=0.9)
    H = 24.0
    nyc_roof(M, (0, 0), 30, 30, H, M['brick'], win=False)
    wood_tank(M, (2.0, 6.0, H))
    for (x, y, h, mt) in ((-26, 30, 30, 'wbrick'), (8, 38, 27, 'brick'), (34, 20, 21, 'wbrick'), (-34, -8, 20, 'brick'), (30, -18, 28, 'brick'), (-6, 70, 40, 'wbrick')):
        nyc_roof(M, (x, y), 18, 18, h, M[mt])
        wood_tank(M, (x + 3, y + 2, h), 2.2, 3.6, 2.6)
    plane('Street', 600, 600, (0, 0, 0), M['asphalt'])
    box('Bulkhead', (4, 3.5, 3.0), (-8, 8, H + 1.5), M['brick'])
    box('BHDoor', (1.0, 0.06, 2.1), (-7.0, 6.22, H + 1.05), M['door'])
    arm = person('Worker', loc=(-1.2, 0.6, H), rot_z=math.radians(170), outfit='worker')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 1.4, STANCES['relax']); pose(arm, 2.6, STANCES['point_r']); pose(arm, d, STANCES['point_r'])
    camera([(0, (-5.0, -5.5, H + 1.5), (1.8, 6.0, H + 4.6)), (d, (-3.6, -6.4, H + 1.6), (1.8, 6.0, H + 4.8))], lens=24, fstop=8)

SHOTS = [S00, S01, S02, S03, S04, S05, S06, S07, S08, S09, S10, S11, S12]
