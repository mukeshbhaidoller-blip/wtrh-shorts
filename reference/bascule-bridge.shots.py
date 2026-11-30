# Shots for "This Bridge Splits in Half So Ships Can Pass" (Chicago-type bascule bridge: a low bridge blocks tall
# boats, a high bridge needs huge ramps, so the road is cut in two leaves that tilt up; each leaf is heavy, so a
# counterweight on the short back end swings down into a pit; balanced like a seesaw so a small motor lifts it; it
# turns on a trunnion; locks join the tips; Chicago 1902, most movable bridges; bascule = seesaw).
# Z up, metres. Road runs along X, river along Y. Person faces -Y at rot_z=0. t = seconds from the shot start.
import bmesh, random

def dur(a, b): return (b - a) / FPS
HW = 24.0      # river half width (sea wall face at x = +-HW)
PX = 30.0      # trunnion x (left leaf at -PX, right leaf at +PX)
PZ = -1.3      # trunnion height (deck top = 0)
LW = 18.0      # leaf width (Y)
WZ = -5.0      # water level
BACK = 9.0     # leaf length behind the trunnion

# ---------------------------------------------------------------- materials
def facade_mat(name, glass=(0.05, 0.08, 0.11), frame=(0.55, 0.55, 0.52), bw=1.6, bh=1.4, mortar=0.18, stone=None):
    """Curtain wall / punched windows on box buildings: brick texture in the facade plane (u = x|ny| + y|nx|, v = z)."""
    m, nt, p = nodes_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord'); geo = nt.nodes.new('ShaderNodeNewGeometry')
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); sn = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sp.inputs[0]); nt.links.new(geo.outputs['Normal'], sn.inputs[0])
    def math(op, a, b):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    u = math('ADD', math('MULTIPLY', sp.outputs['X'], math('ABSOLUTE', sn.outputs['Y'], 0)),
             math('MULTIPLY', sp.outputs['Y'], math('ABSOLUTE', sn.outputs['X'], 0)))
    cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(u, cb.inputs[0]); nt.links.new(sp.outputs['Z'], cb.inputs[1])
    br = nt.nodes.new('ShaderNodeTexBrick'); br.offset = 0.0; br.squash = 1.0
    br.inputs['Scale'].default_value = 1.0; br.inputs['Brick Width'].default_value = bw; br.inputs['Row Height'].default_value = bh
    br.inputs['Mortar Size'].default_value = mortar; br.inputs['Mortar Smooth'].default_value = 0.02
    br.inputs['Color1'].default_value = (*glass, 1); br.inputs['Color2'].default_value = (*[c * 1.4 for c in glass], 1)
    br.inputs['Mortar'].default_value = (*(stone or frame), 1)
    nt.links.new(cb.outputs[0], br.inputs['Vector'])
    nt.links.new(br.outputs['Color'], p.inputs['Base Color'])
    rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.05; rr.inputs['To Max'].default_value = 0.6
    nt.links.new(br.outputs['Fac'], rr.inputs['Value']); nt.links.new(rr.outputs['Result'], p.inputs['Roughness'])
    mt = nt.nodes.new('ShaderNodeMapRange'); mt.inputs['To Min'].default_value = 0.7; mt.inputs['To Max'].default_value = 0.0
    nt.links.new(br.outputs['Fac'], mt.inputs['Value']); nt.links.new(mt.outputs['Result'], p.inputs['Metallic'])
    return m

def river_mat():
    m, nt, p = nodes_mat('River')
    p.inputs['Base Color'].default_value = (0.03, 0.09, 0.07, 1); p.inputs['Roughness'].default_value = 0.06
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.35, 0.12, 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 8
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12; bp.inputs['Distance'].default_value = 0.05
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m

def mats():
    M = {}
    M['asphalt'] = mat_textured('Asphalt', ['asphalt_02'], 0.25, (0.16, 0.16, 0.165))[0]
    M['walk'] = mat_textured('Walk', ['concrete_pavement'], 0.35, (0.6, 0.6, 0.58), tint=(1.05, 1.05, 1.03))[0]
    M['cw'] = mat_simple('CWConcrete', (0.24, 0.25, 0.27), 0.75)[0]
    M['conc'] = mat_textured('Concrete', ['concrete_floor_02'], 0.4, (0.55, 0.55, 0.53), rough=(0.6, 0.9), tint=(1.08, 1.07, 1.04))[0]
    M['oldconc'] = mat_textured('OldConcrete', ['concrete_floor_worn_001'], 0.35, (0.5, 0.5, 0.48), tint=(0.95, 0.95, 0.92))[0]
    M['brick'] = mat_textured('Brick', ['red_brick_03'], 0.45, (0.45, 0.2, 0.14))[0]
    M['plate'] = mat_textured('Plate', ['metal_plate'], 0.5, (0.35, 0.36, 0.37), rough=(0.35, 0.6), tint=(0.8, 0.8, 0.8))[0]
    M['rust'] = mat_textured('Rust', ['rusty_metal_02'], 0.8, (0.3, 0.2, 0.15), rough=(0.5, 0.85))[0]
    M['bridge'] = mat_simple('BridgePaint', (0.17, 0.2, 0.2), 0.42, 0.35)[0]
    M['steel'] = mat_simple('Steel', (0.6, 0.61, 0.62), 0.28, 1.0)[0]
    M['shaft'] = mat_simple('Shaft', (0.72, 0.72, 0.73), 0.18, 1.0)[0]
    M['black'] = mat_simple('Black', (0.025, 0.025, 0.027), 0.45, 0.3)[0]
    M['rail'] = mat_simple('RailPaint', (0.12, 0.14, 0.14), 0.4, 0.4)[0]
    M['motor'] = mat_simple('MotorPaint', (0.08, 0.2, 0.42), 0.35, 0.2, coat=0.4)[0]
    M['yellow'] = mat_simple('Yellow', (0.85, 0.6, 0.05), 0.4, 0.0, coat=0.3)[0]
    M['soil'] = mat_textured('Soil', ['concrete_floor_worn_001'], 0.6, (0.22, 0.16, 0.1), tint=(0.42, 0.3, 0.2))[0]
    M['river'] = river_mat()
    M['hull'] = mat_simple('Hull', (0.9, 0.9, 0.88), 0.2, coat=0.8)[0]
    M['sail'] = mat_simple('Sail', (0.93, 0.92, 0.88), 0.7, sss=0.05)[0]
    M['teak'] = mat_textured('Teak', ['rough_wood'], 1.2, (0.45, 0.32, 0.2), tint=(1.0, 0.85, 0.7))[0]
    M['glassA'] = facade_mat('GlassTower', (0.04, 0.07, 0.1), (0.25, 0.27, 0.29), 1.5, 3.8, 0.06)
    M['glassB'] = facade_mat('GlassTower2', (0.07, 0.09, 0.1), (0.6, 0.6, 0.58), 3.0, 3.8, 0.1)
    M['stone'] = facade_mat('StoneTower', (0.05, 0.06, 0.07), None, 1.6, 3.6, 0.42, stone=(0.62, 0.56, 0.46))
    M['stone2'] = facade_mat('StoneTower2', (0.05, 0.06, 0.07), None, 1.4, 3.4, 0.5, stone=(0.42, 0.25, 0.18))
    M['roof'] = mat_simple('Roof', (0.12, 0.13, 0.13), 0.6, 0.3)[0]
    M['lamp'] = mat_emit('Lamp', (1, 0.85, 0.6), 6)[0]
    M['redlamp'] = mat_emit('RedLamp', (1, 0.05, 0.02), 25)[0]
    M['studio'] = mat_simple('StudioFloor', (0.3, 0.3, 0.31), 0.6)[0]
    return M

def day(rot=0, sun_e=2.2, elev=38, azim=140, hdri=0.8):
    world_hdri('kloofendal_48d_partly_cloudy_puresky', hdri, math.radians(rot)); sun(sun_e, elev, azim)

def dusk(rot=0, sun_e=1.8, elev=8, azim=210, hdri=0.85):
    world_hdri('qwantani_dusk_2_puresky', hdri, math.radians(rot)); sun(sun_e, elev, azim, color=(1, 0.72, 0.48))

# ---------------------------------------------------------------- geometry helpers
def prism_xz(name, pts, y0, y1, mat):
    """Extrude a polygon given in (x, z) along Y from y0 to y1."""
    n = len(pts); verts = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o)
    if mat: o.data.materials.append(mat)
    return o

def strut(name, p0, p1, r, mat, verts=12):
    p0 = Vector(p0); p1 = Vector(p1); d = p1 - p0
    o = cyl(name, r, d.length, (p0 + p1) / 2, mat, verts=verts)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o

def railing(M, x0, x1, y, z, parent=None, post=2.0):
    objs = [box('RailTop', (abs(x1 - x0), 0.08, 0.1), ((x0 + x1) / 2, y, z + 1.1), M['rail']),
            box('RailMid', (abs(x1 - x0), 0.04, 0.05), ((x0 + x1) / 2, y, z + 0.6), M['rail'])]
    n = max(2, int(abs(x1 - x0) / post))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        objs.append(box('Post', (0.08, 0.08, 1.1), (x, y, z + 0.55), M['rail']))
    if parent:
        for o in objs: o.parent = parent
    return objs

def tender_house(M, loc, yaw=0.0):
    """Small stone bridge-tender house with a hip roof and lit windows."""
    rig = bpy.data.objects.new('TenderHouse', None); link(rig)
    P = [box('THBody', (5.5, 5.5, 6.0), (0, 0, 3.0), M['oldconc']),
         box('THBand', (5.9, 5.9, 0.4), (0, 0, 6.2), M['oldconc']),
         box('THRoof', (6.3, 6.3, 0.5), (0, 0, 6.6), M['roof'])]
    pr = bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=4.3, radius2=0.2, depth=2.2, location=(0, 0, 7.9), rotation=(0, 0, math.radians(45)))
    c = bpy.context.active_object; c.data.materials.append(M['roof']); P.append(c)
    for sx, sy in ((0, -1), (1, 0), (-1, 0), (0, 1)):
        w = box('THWin', (1.6 if sy else 0.05, 0.05 if sy else 1.6, 2.0), (sx * 2.76, sy * 2.76, 3.8), M['lamp']); P.append(w)
    for o in P: o.parent = rig
    rig.location = loc; rig.rotation_euler = (0, 0, yaw); return rig

# ---------------------------------------------------------------- the bascule leaf
def leaf(M, s=1, cw=True, rack=False, lockbar=False, socket=False, lamps=True):
    """One Chicago-type leaf. s=+1: left leaf (pivot at x=-PX, reaches +X to the river centre); s=-1: right leaf.
    Returns the pivot rig (rotate rotation_euler[1] by -s*angle to lift the tip)."""
    rig = bpy.data.objects.new('Leaf', None); link(rig); rig.location = (-s * PX, 0, PZ)
    zt = -PZ   # deck top in rig space
    L = PX     # pivot -> tip
    P = []
    def X(a): return s * a
    def bx(name, x0, x1, ys, zc, sz, mat):
        o = box(name, (abs(x1 - x0), ys, sz), (X((x0 + x1) / 2), 0, zc), mat); P.append(o); return o
    bx('Deck', -BACK, L - 0.05, LW - 4.4, zt - 0.2, 0.4, M['asphalt'])
    for sy in (-1, 1):
        o = box('Sidewalk', (L + BACK - 0.05, 2.2, 0.55), (X((L - BACK) / 2), sy * (LW / 2 - 1.1), zt - 0.17), M['walk']); P.append(o)
        # tapered plate girder under each sidewalk: deep at the trunnion, shallow at the tip
        g = prism_xz('Girder', [(X(-BACK), zt - 0.4), (X(L - 0.05), zt - 0.4), (X(L - 0.05), zt - 1.5), (X(4), zt - 3.0), (X(-BACK), zt - 3.0)],
                     sy * (LW / 2 - 0.4) - 0.3, sy * (LW / 2 - 0.4) + 0.3, M['bridge']); P.append(g)
        for i in range(10):   # stiffeners on the girder web
            x = -BACK + 1 + i * (L + BACK - 2) / 9
            depth = 2.6 if x < 4 else 2.6 - 1.5 * (x - 4) / (L - 4)
            o = box('Stiff', (0.12, 0.7, depth), (X(x), sy * (LW / 2 - 0.4), zt - 0.4 - depth / 2), M['bridge']); P.append(o)
        P += railing(M, X(-BACK + 0.3), X(L - 0.3), sy * (LW / 2 - 0.1), zt + 0.1)
        if lamps:
            for xl in (6.0, 20.0):
                pole = cyl('Pole', 0.08, 5.5, (X(xl), sy * (LW / 2 - 0.3), zt + 2.85), M['rail'], verts=12); P.append(pole)
                hd = box('LampHead', (0.7, 0.3, 0.2), (X(xl), sy * (LW / 2 - 0.65), zt + 5.6), M['rail']); P.append(hd)
                lg = box('LampGlow', (0.5, 0.2, 0.04), (X(xl), sy * (LW / 2 - 0.65), zt + 5.48), M['lamp']); P.append(lg)
    for i in range(7):   # floor beams under the deck
        x = -BACK + 2 + i * (L + BACK - 4) / 6
        o = box('FloorBeam', (0.4, LW - 1.4, 0.9), (X(x), 0, zt - 0.85), M['bridge']); P.append(o)
    # lane lines
    for i in range(int((L + BACK) / 6)):
        x = -BACK + 2 + i * 6
        o = box('Dash', (3.0, 0.14, 0.01), (X(x), 0, zt + 0.005), M['walk']); P.append(o)
    if cw:   # concrete counterweight box on the short back end
        o = box('Counterweight', (BACK - 3.5, LW - 6.0, 4.5), (X(-(BACK + 3.5) / 2), 0, zt - 0.5 - 2.25), M['cw'], bevel=0.05); P.append(o)
    # trunnion shaft through the girders
    sh = flat_caps(cyl('Trunnion', 0.55, LW + 1.6, (0, 0, 0), M['shaft'], rot=(math.radians(90), 0, 0), verts=48)); P.append(sh)
    for sy in (-1, 1):
        hub = flat_caps(cyl('Hub', 1.0, 0.3, (0, sy * (LW / 2 - 0.05), 0), M['bridge'], rot=(math.radians(90), 0, 0), verts=48)); P.append(hub)
    if rack:   # curved rack segment centred on the trunnion, behind it and below the deck
        R = 4.2
        for sy in (-1, 1):
            for k in range(34):
                a = math.radians(200 + k * 2.3)
                x, z = R * math.cos(a), R * math.sin(a)
                th = box('Tooth', (0.16, 0.4, 0.32), (X(x), sy * (LW / 2 - 1.8), z), M['steel'])
                th.rotation_euler = (0, -s * a + (math.pi / 2 if s > 0 else -math.pi / 2), 0); P.append(th)
            # rack back plate
            arc = [(X((R + r) * math.cos(math.radians(a))), (R + r) * math.sin(math.radians(a))) for r, rng in ((0.15, range(198, 282, 4)), (0.8, range(282, 196, -4))) for a in rng]
            pl = prism_xz('RackPlate', arc, sy * (LW / 2 - 1.8) - 0.15, sy * (LW / 2 - 1.8) + 0.15, M['bridge']); P.append(pl)
            st = strut('RackArm', (X(-3.4), sy * (LW / 2 - 1.8), -3.2), (X(-1.2), sy * (LW / 2 - 1.8), zt - 3.0), 0.18, M['bridge']); P.append(st)
    yl = -(LW / 2 + 0.25)
    if lockbar:
        o = box('LockBox', (1.4, 0.5, 0.7), (X(L - 0.75), yl, zt - 1.05), M['yellow'], bevel=0.03); P.append(o)
        bar = box('LockBar', (1.6, 0.3, 0.3), (X(L - 0.85), yl - 0.05, zt - 1.05), M['shaft']); P.append(bar); rig['bar'] = bar.name
    if socket:
        o = box('LockSocket', (1.4, 0.5, 0.7), (X(L - 0.75), yl, zt - 1.05), M['yellow'], bevel=0.03); P.append(o)
        hole = box('SocketHole', (0.04, 0.34, 0.34), (X(L - 0.06), yl - 0.05, zt - 1.05), M['black']); P.append(hole)
    for o in P:
        o.parent = rig
    return rig

def flat_caps(o, ang=40):
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    try: bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang))
    except Exception:
        try: bpy.ops.object.shade_auto_smooth(angle=math.radians(ang))
        except Exception: bpy.ops.object.shade_flat()
    return o

def lift(rig, s, pts):
    """pts: [(t, angle_deg)] -> keys on the leaf pivot."""
    key(rig, 'rotation_euler', [(t, -s * math.radians(a)) for t, a in pts], idx=1)

# ---------------------------------------------------------------- river, banks, city
def river(M, y0=-300, y1=300, pit=True, riverwalk=True, cut=False, both=True):
    plane('River', 2 * HW + 2, y1 - y0, (0, (y0 + y1) / 2, WZ), M['river'])
    plane('RiverBed', 2 * HW + 2, y1 - y0, (0, (y0 + y1) / 2, WZ - 6), M['soil'])
    for s in ((-1, 1) if both else (-1,)):
        # sea wall face
        ya = -(LW / 2 + 0.6) if cut else y0
        box('SeaWall', (0.8, y1 - ya, 9.0), (s * (HW + 0.4), (ya + y1) / 2, -4.5), M['oldconc'])
        ext = 260
        if pit:
            # land around the pit: behind the pit, and beside the leaf (|y| > LW/2 + 0.6)
            yb0 = -(LW / 2 + 0.6) if cut else y0
            box('LandBack', (ext, y1 - yb0, 14), (s * (PX + BACK + 0.6 + ext / 2), (yb0 + y1) / 2, -7), M['soil'])
            yin = LW / 2 + 0.6
            for sy in ((1,) if cut else (-1, 1)):
                y_a, y_b = (yin, y1) if sy > 0 else (y0, -yin)
                box('LandSide', (PX + BACK + 0.6 - HW - 0.8, y_b - y_a, 14), (s * ((HW + 0.8 + PX + BACK + 0.6) / 2), (y_a + y_b) / 2, -7), M['soil'])
            # pit liner
            xin, xout = HW + 0.8, PX + BACK + 0.6
            box('PitFloor', (xout - xin, 2 * yin, 0.6), (s * (xin + xout) / 2, 0, -12.3), M['conc'])
            box('PitBack', (0.6, 2 * yin, 12), (s * (xout - 0.3), 0, -6), M['conc'])
            box('PitSideFar', (xout - xin, 0.6, 12), (s * (xin + xout) / 2, yin - 0.3, -6), M['conc'])
            if not cut:
                box('PitSideNear', (xout - xin, 0.6, 12), (s * (xin + xout) / 2, -yin + 0.3, -6), M['conc'])
            box('SoilUnder', (xout - xin, 2 * yin + 2, 6), (s * (xin + xout) / 2, 0, -15.6), M['soil'])
            for sy in ((1,) if cut else (-1, 1)):   # trunnion piers
                box('Pier', (2.4, 1.0, 11.0), (s * PX, sy * (LW / 2 + 0.35), -6.8), M['conc'])
        else:
            box('Land', (ext, y1 - y0, 14), (s * (HW + 0.8 + ext / 2), (y0 + y1) / 2, -7), M['soil'])
        # street surface on top of the land (sidewalks + road continue the bridge)
        x_in = PX + BACK + 0.6 if pit else HW + 0.8
        plane('Street', ext - 2, LW - 4.4, (s * (x_in + ext / 2), 0, 0.01), M['asphalt'])
        yin = LW / 2 + 0.6 if pit else LW / 2 - 2.2
        for sy in ((1,) if cut else (-1, 1)):
            w = (y1 - y0) / 2 - yin
            plane('Plaza', ext, w, (s * (HW + 0.8 + ext / 2), sy * (yin + w / 2), 0.02), M['walk'])
            if pit:
                plane('StreetWalk', ext - 2, 2.8, (s * (x_in + ext / 2), sy * (LW / 2 - 0.8), 0.02), M['walk'])
        if riverwalk:
            for sy in (-1, 1):
                ya, yb = (LW / 2 + 2, y1) if sy > 0 else (y0, -LW / 2 - 2)
                box('Riverwalk', (5.0, yb - ya, 0.4), (s * (HW - 2.5), (ya + yb) / 2, WZ + 1.6), M['walk'])
                for zz, th in ((WZ + 2.95, 0.07), (WZ + 2.4, 0.04)):   # open railing on the river edge
                    box('RWRail', (0.06, yb - ya, th), (s * (HW - 4.85), (ya + yb) / 2, zz), M['rail'])
                n = int((yb - ya) / 2.5)
                for i in range(n + 1):
                    box('RWPost', (0.07, 0.07, 1.1), (s * (HW - 4.85), ya + i * 2.5, WZ + 2.35), M['rail'])

def city(M, s, y0, y1, x0=36, seed=1, hmin=30, hmax=140, depth=30, gaps=(0,)):
    rnd = random.Random(seed); y = y0
    facs = ['glassA', 'glassB', 'stone', 'stone2']
    while y < y1:
        w = rnd.uniform(18, 34); h = rnd.uniform(hmin, hmax)
        g = next((g for g in gaps if y + w > g - 15 and y < g + 15), None)
        if g is not None:   # keep the street open
            y = g + 15; continue
        f = M[rnd.choice(facs)]
        xs = x0 + rnd.uniform(0, 6)
        box('Bldg', (depth, w - 1.5, h), (s * (xs + depth / 2), y + w / 2, h / 2), f)
        box('BldgRoof', (depth + 0.4, w - 1.1, 1.2), (s * (xs + depth / 2), y + w / 2, h + 0.6), M['roof'])
        y += w

def sailboat(M, loc, yaw=0.0, mast=14.0):
    rig = bpy.data.objects.new('Boat', None); link(rig)
    P = []
    h = sphere('Hull', 1.0, (0, 0, 0), M['hull'], sub=4); h.scale = (1.35, 5.2, 0.9); P.append(h)
    cut = box('HullCut', (4, 12, 2), (0, 0, 1.0), None)
    bm_ = h.modifiers.new('cut', 'BOOLEAN'); bm_.object = cut; bm_.operation = 'DIFFERENCE'; cut.hide_render = True; cut.hide_viewport = True
    d = box('Deck', (2.3, 8.6, 0.06), (0, 0, 0.02), M['teak']); P.append(d)
    c = box('Cabin', (1.6, 3.0, 0.55), (0, 0.4, 0.3), M['hull'], bevel=0.08); P.append(c)
    m = cyl('Mast', 0.07, mast, (0, 1.0, mast / 2), M['steel'], verts=12); P.append(m)
    bo = cyl('Boom', 0.06, 3.6, (0, -0.8, 1.4), M['steel'], rot=(math.radians(90), 0, 0), verts=12); P.append(bo)
    # mainsail (triangle) and jib
    for nm, pts in (('Main', [(0, 0.95, 1.45), (0, 0.95, mast - 0.4), (0, -2.55, 1.45)]),
                    ('Jib', [(0, 1.15, mast - 2.0), (0, 4.6, 0.6), (0, 1.15, 1.0)])):
        me = bpy.data.meshes.new(nm); me.from_pydata(pts, [], [(0, 1, 2)]); me.update()
        o = bpy.data.objects.new(nm, me); link(o); o.data.materials.append(M['sail'])
        so = o.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.02; P.append(o)
    for o in P + [cut]: o.parent = rig
    rig.location = loc; rig.rotation_euler = (0, 0, yaw); return rig

# ---------------------------------------------------------------- shots
def S00(a, b):  # hook: a LOW fixed bridge over the river; a sailboat with a tall mast glides up and stops short of it
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(rot=30)
    river(M, pit=False)
    # low fixed bridge (concrete deck on two piers), deck top at z=0
    box('LowDeck', (2 * HW + 2, LW, 1.2), (0, 0, -0.6), M['conc'])
    box('LowRoad', (2 * HW + 2, LW - 4.4, 0.02), (0, 0, 0.01), M['asphalt'])
    for sy in (-1, 1):
        railing(M, -HW, HW, sy * (LW / 2 - 0.1), 0.0)
        box('Beam', (2 * HW + 2, 0.8, 1.6), (0, sy * (LW / 2 - 1.5), -1.8), M['conc'])
    for x in (-8, 8):
        box('LowPier', (2.0, LW - 2, 3.5), (x, 0, -3.4), M['conc'])
    city(M, -1, -250, 250, seed=3); city(M, 1, -250, 250, seed=4)
    boat = sailboat(M, (6, -60, WZ + 0.1), 0.0, mast=15)
    key(boat, 'location', [(0, (6, -48, WZ + 0.1)), (d * 0.75, (6, -27, WZ + 0.1)), (d, (6, -25.8, WZ + 0.1))])
    arm = person('Watcher', loc=(-HW + 3.0, -50, WZ + 1.8), rot_z=math.radians(80), outfit='casual')
    pose(arm, 0.0, STANCES['relax']); pose(arm, d * 0.6, {'neck01': (0, 0, -15)})
    camera([(0, (-4, -72, WZ + 2.0), (4, 0, 2.5)), (d, (-3.5, -66, WZ + 2.0), (4, 0, 2.0))], lens=28, fstop=11)

def S01(a, b):  # street level: a HIGH fixed bridge's ramp climbs on concrete columns across whole city blocks
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(rot=200, azim=230)
    plane('Ground', 600, 600, (0, 0, 0), M['walk'])
    plane('Street', 600, 14, (0, 0, 0.01), M['asphalt'])
    # long ramp: rises from z=0 at x=-260 to z=22 at x=+40, deck 16 m wide, on columns
    def zr(x): return max(0.0, min(22.0, (x + 260) * 22.0 / 300.0))
    prism_xz('Ramp', [(-260, 0.0), (40, 22.0), (60, 22.0), (60, 20.6), (40, 20.6), (-250, 0.0)], -8, 8, M['conc'])
    for x in range(-220, 60, 22):
        zz = zr(x) - 1.4
        if zz > 1.0:
            box('Column', (1.6, 1.6, zz), (x, -4.5, zz / 2), M['conc']); box('Column', (1.6, 1.6, zz), (x, 4.5, zz / 2), M['conc'])
    # cross streets and buildings squeezed beside and under the ramp
    for x0 in (-200, -120, -40):
        for sy in (-1, 1):
            h = 14 + (x0 % 7) * 3
            box('OldBldg', (50, 22, h), (x0 + 35, sy * 22.5, h / 2), M['stone2' if sy > 0 else 'stone'])
    box('Shadowed', (40, 18, 9), (20, 25, 4.5), M['brick'])
    arm = person('Walker', loc=(-44, -9.0, 0), rot_z=math.radians(115), outfit='office')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 1.0, {'neck01': (-20, 0, 10)}); pose(arm, d, {'neck01': (-26, 0, 14)})
    camera([(0, (-58, -10.0, 1.6), (20, 0, 13)), (d, (-55, -9.8, 1.6), (20, 0, 15))], lens=22, fstop=11)

def S02(a, b):  # day, from the riverwalk: the road splits in the middle and both leaves tilt up into the sky
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(rot=60)
    river(M)
    L1 = leaf(M, 1); L2 = leaf(M, -1)
    for rg, s in ((L1, 1), (L2, -1)):
        lift(rg, s, [(0, 0), (0.5, 0), (d, 34)])
    city(M, -1, -260, 260, seed=5); city(M, 1, -260, 260, seed=6)
    tender_house(M, (-PX - 3, -LW / 2 - 5, 0)); tender_house(M, (PX + 3, LW / 2 + 5, 0))
    camera([(0, (-7, -66, WZ + 2.2), (0, 0, 7)), (d, (-6.5, -61, WZ + 2.2), (0, 0, 10))], lens=20, fstop=11)

def S03(a, b):  # under one leaf: a giant slab of steel girders hanging over a worker on the riverwalk; it barely trembles
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(rot=100, elev=30)
    river(M)
    L1 = leaf(M, 1, cw=False); L2 = leaf(M, -1)
    key(L1, 'rotation_euler', [(0, 0), (1.2, math.radians(-0.6)), (1.5, 0), (2.6, math.radians(-0.7)), (2.9, 0)], idx=1)
    city(M, -1, -260, 260, seed=7)
    arm = person('Worker', loc=(-HW + 3.4, -LW / 2 - 2.8, WZ + 1.8), rot_z=math.radians(170), outfit='worker')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 0.8, {'neck01': (-25, 0, 0)}); pose(arm, d, {'neck01': (-30, 0, 5)})
    camera([(0, (-12.5, -LW / 2 - 9.5, WZ + 1.4), (-21, -4, 0.0)), (d, (-13.0, -LW / 2 - 8.5, WZ + 1.4), (-21, -4, 0.4))], lens=18, fstop=8)

def pit_light(c):
    k = light('AREA', (c[0] + 6, c[1] - 14, c[2] + 6), 7000, (1, 0.93, 0.82), 6.0); aim(k, c)
    f = light('AREA', (c[0] - 4, c[1] - 10, c[2] - 2), 2500, (0.85, 0.9, 1.0), 5.0); aim(f, c)
    for o in (k, f):
        try: o.visible_camera = False; o.visible_glossy = False
        except Exception: pass

def S04(a, b):  # cut-away of the bank: the heavy concrete counterweight on the short back end, in a pit under the street
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(rot=40, elev=34, azim=200)
    river(M, cut=True, riverwalk=False, both=False)
    L1 = leaf(M, 1, rack=True)
    lift(L1, 1, [(0, 0), (0.8, 0), (d, 28)])
    city(M, -1, 20, 260, seed=8)
    pit_light((-PX - 3, 0, -6))
    arm = person('Worker', loc=(-PX - 6.5, -3.0, -12.0), rot_z=math.radians(-30), outfit='worker')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 1.2, {'neck01': (-22, 0, 0)}); pose(arm, d, STANCES['point_r'])
    camera([(0, (-28, -30, -7.5), (-32, 0, -3.0)), (d, (-28.3, -28, -7.5), (-32, 0, -3.0))], lens=18, fstop=11)

def S05(a, b):  # inside the pit: a small electric motor turns a pinion on the curved rack and the balanced leaf swings up
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(rot=40, elev=34, azim=200)
    river(M, cut=True, riverwalk=False, both=False)
    L1 = leaf(M, 1, rack=True)
    lift(L1, 1, [(0, 26), (d, 52)])
    # machinery on a steel platform beside the counterweight: pinion meshing with the curved rack, gearbox + motor below
    R = 4.2; yr = -(LW / 2 - 1.8)
    px, pz = -PX, PZ - R + 0.62
    pin = flat_caps(cyl('Pinion', 0.5, 0.42, (px, yr, pz), M['steel'], rot=(math.radians(90), 0, 0), verts=24))
    for k in range(12):
        th = box('PTooth', (0.2, 0.16, 0.42), (0, 0, 0), M['steel']); th.parent = pin
        ang = k * 2 * math.pi / 12; th.location = (0.58 * math.cos(ang), 0.58 * math.sin(ang), 0); th.rotation_euler = (0, 0, ang)
    key(pin, 'rotation_euler', [(0, 0), (d, math.radians(26 * R / 0.6))], idx=1)
    cyl('PShaft', 0.13, 0.9, (px, yr, pz - 0.55), M['shaft'], verts=16)
    box('Gearbox', (1.1, 0.9, 1.0), (px, yr, pz - 1.3), M['yellow'], bevel=0.05)
    flat_caps(cyl('Motor', 0.55, 1.5, (px - 1.35, yr, pz - 1.45), M['motor'], rot=(0, math.radians(90), 0), verts=32, bevel=0.04))
    box('Platform', (8.0, 3.0, 0.25), (px - 1.3, yr - 0.3, pz - 2.1), M['plate'])
    for dx in (-5.0, 1.4):
        box('PlatLeg', (0.25, 0.25, 12.3 + pz - 2.1), (px + dx, yr - 1.5, (pz - 2.1 - 12.0) / 2), M['rail'])
    pit_light((px - 1, yr, pz))
    arm = person('Worker', loc=(px + 1.2, yr - 1.0, pz - 1.97), rot_z=math.radians(-80), outfit='worker')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 0.6, STANCES['relax']); pose(arm, 1.6, STANCES['point_r']); pose(arm, d, STANCES['point_r'])
    camera([(0, (px + 2.5, yr - 8.5, pz + 0.4), (px - 1.2, yr, pz - 0.6)), (d, (px + 2.2, yr - 7.8, pz + 0.4), (px - 1.2, yr, pz - 0.5))], lens=28, fstop=5.6)

def S06(a, b):  # dusk: both leaves stand up and a sailboat slides through the gap; question to the viewer
    sc = new_scene(a, b); d = dur(a, b); M = mats(); dusk(rot=20)
    river(M)
    L1 = leaf(M, 1); L2 = leaf(M, -1)
    for rg, s in ((L1, 1), (L2, -1)): lift(rg, s, [(0, 72), (d, 72)])
    city(M, -1, -260, 260, seed=9); city(M, 1, -260, 260, seed=10)
    tender_house(M, (-PX - 3, -LW / 2 - 5, 0)); tender_house(M, (PX + 3, LW / 2 + 5, 0))
    boat = sailboat(M, (1, -14, WZ + 0.1), 0.0, mast=17)
    key(boat, 'location', [(0, (1, -20, WZ + 0.1)), (d, (1, -8, WZ + 0.1))], interp='LINEAR')
    arm = person('Watcher', loc=(-HW + 3.0, -LW / 2 - 30, WZ + 1.8), rot_z=math.radians(150), outfit='casual')
    pose(arm, 0.0, STANCES['relax']); pose(arm, d, {'neck01': (-12, 0, -8)})
    camera([(0, (-6, -66, WZ + 2.2), (0, 0, 12)), (d, (-5.5, -62, WZ + 2.2), (0, 0, 13))], lens=18, fstop=11)

def S07(a, b):  # machinery close-up: the trunnion, a giant steel axle in its bearing; the girder turns around it
    sc = new_scene(a, b); d = dur(a, b); M = mats(); world_hdri('studio_small_09', 0.7, 0, 'studio')
    M['shaft'] = mat_simple('ShaftLit', (0.8, 0.8, 0.8), 0.42, 1.0)[0]
    L1 = leaf(M, 1, cw=True, lamps=False)
    lift(L1, 1, [(0, 10), (d, 24)])
    stub = flat_caps(cyl('ShaftStub', 0.55, 1.9, (0, -(LW / 2 + 1.2), 0), M['shaft'], rot=(math.radians(90), 0, 0), verts=48)); stub.parent = L1
    for k in range(8):   # bolts on the hub so the rotation reads
        an = k * math.pi / 4
        bo = cyl('HubBolt', 0.08, 0.12, (0.75 * math.cos(an), -(LW / 2 + 0.25), 0.75 * math.sin(an)), M['steel'], rot=(math.radians(90), 0, 0), verts=12); bo.parent = L1
    y = -(LW / 2 + 1.35)
    box('Pier', (3.0, 1.6, 9.0), (-PX, y, PZ - 5.6), M['conc'])
    box('Bearing', (2.2, 1.2, 1.1), (-PX, y, PZ - 0.62), M['rail'], bevel=0.06)
    box('BearingCap', (1.9, 1.25, 0.55), (-PX, y, PZ + 0.62), M['rail'], bevel=0.06)
    for dx in (-0.8, 0.8):
        for dy in (-0.4, 0.4):
            cyl('Bolt', 0.07, 0.4, (-PX + dx, y + dy, PZ + 0.95), M['steel'], verts=12)
    box('Floor', (40, 40, 0.4), (-PX, y, PZ - 10.2), M['conc'])
    box('Catwalk', (6, 2.4, 0.2), (-PX - 3.2, y - 1.2, PZ - 1.1), M['plate'])
    k = light('AREA', (-PX - 3.0, y - 5.0, PZ + 3.0), 900, (1, 0.9, 0.75), 2.5); aim(k, (-PX, y, PZ))
    r = light('AREA', (-PX + 4.5, y - 1.0, PZ + 4.0), 600, (0.8, 0.88, 1.0), 2.5); aim(r, (-PX, y + 1, PZ))
    for o in (k, r):
        try: o.visible_camera = False; o.visible_glossy = False
        except Exception: pass
    arm = person('Worker', loc=(-PX - 2.0, y - 1.3, PZ - 1.0), rot_z=math.radians(60), outfit='worker')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 1.4, STANCES['point_r']); pose(arm, d, STANCES['point_r'])
    camera([(0, (-PX + 2.6, y - 7.0, PZ + 0.5), (-PX - 0.8, y + 0.4, PZ - 0.1)), (d, (-PX + 2.3, y - 6.4, PZ + 0.4), (-PX - 0.8, y + 0.4, PZ - 0.1))], lens=24, fstop=4)

def S08(a, b):  # the two tips come down and meet; a steel lock bar slides across into the other leaf
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(rot=120, elev=30)
    river(M)
    L1 = leaf(M, 1, lockbar=True); L2 = leaf(M, -1, socket=True)
    for rg, s in ((L1, 1), (L2, -1)): lift(rg, s, [(0, 6), (1.5, 0.0), (d, 0.0)])
    bar = bpy.data.objects[L1['bar']]
    key(bar, 'location', [(0, tuple(bar.location)), (1.7, tuple(bar.location)), (2.2, (bar.location.x + 0.75, bar.location.y, bar.location.z)), (d, (bar.location.x + 0.75, bar.location.y, bar.location.z))])
    city(M, -1, -260, 260, seed=11); city(M, 1, -260, 260, seed=12)
    camera([(0, (-2.4, -LW / 2 - 5.2, -0.6), (0, -LW / 2, -1.1)), (d, (-2.0, -LW / 2 - 4.6, -0.7), (0, -LW / 2, -1.1))], lens=28, fstop=4)

def S09(a, b):  # golden hour, Chicago River canyon: bridge after bridge stands open between the towers for the boat run
    sc = new_scene(a, b); d = dur(a, b); M = mats(); dusk(rot=-30, azim=180, elev=10)
    river(M, y0=-120, y1=520, riverwalk=True)
    for yb, ang in ((0, 70), (130, 66), (260, 72), (390, 60)):
        for s in (1, -1):
            lf = leaf(M, s, lamps=(yb == 0)); lf.location.y = yb; lift(lf, s, [(0, ang), (d, ang)])
    city(M, -1, -120, 520, seed=13, hmin=60, hmax=170, gaps=(0, 130, 260, 390)); city(M, 1, -120, 520, seed=14, hmin=60, hmax=170, gaps=(0, 130, 260, 390))
    boat = sailboat(M, (3, 60, WZ + 0.1), math.radians(180), mast=14)
    key(boat, 'location', [(0, (3, 66, WZ + 0.1)), (d, (3, 54, WZ + 0.1))], interp='LINEAR')
    arm = person('Watcher', loc=(-HW + 3.0, -LW / 2 - 24, WZ + 1.8), rot_z=math.radians(60), outfit='casual')
    pose(arm, 0.0, STANCES['relax']); pose(arm, d, {'neck01': (-10, 0, 6)})
    camera([(0, (-7, -LW / 2 - 46, WZ + 2.2), (0, 140, 14)), (d, (-7, -LW / 2 - 42, WZ + 2.2), (0, 140, 15))], lens=24, fstop=11)

def S10(a, b):  # hero: the leaves settle shut and a pedestrian walks across the finished bascule bridge
    sc = new_scene(a, b); d = dur(a, b); M = mats(); dusk(rot=10, elev=12)
    river(M)
    L1 = leaf(M, 1); L2 = leaf(M, -1)
    for rg, s in ((L1, 1), (L2, -1)): lift(rg, s, [(0, 10), (1.8, 0), (d, 0)])
    city(M, -1, -260, 260, seed=15); city(M, 1, -260, 260, seed=16)
    tender_house(M, (-PX - 3, -LW / 2 - 5, 0)); tender_house(M, (PX + 3, LW / 2 + 5, 0))
    arm = person('Walker', loc=(-PX - 6, -LW / 2 + 1.1, 0.1), rot_z=math.radians(90), outfit='casual')
    if arm:
        key(arm, 'location', [(0, (-PX - 6, -LW / 2 + 1.1, 0.1)), (1.8, (-PX - 6, -LW / 2 + 1.1, 0.1)), (d, (-PX - 6 + (d - 1.8) * 1.3, -LW / 2 + 1.1, 0.1))], interp='LINEAR')
        pose(arm, 0.0, STANCES['relax']); walk(arm, 1.8, d)
    camera([(0, (-44.5, -8.4, 1.75), (0, -5.5, 1.6)), (d, (-42.0, -8.4, 1.75), (0, -5.5, 1.4))], lens=22, fstop=8)

SHOTS = [S00, S01, S02, S03, S04, S05, S06, S07, S08, S09, S10]
