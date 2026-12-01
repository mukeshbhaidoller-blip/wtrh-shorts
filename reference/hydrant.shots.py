# Shots for "The Fire Hydrant on Your Street Is Empty" (dry-barrel fire hydrant).
# Z up, metres. Hydrant at the origin, ground z = 0. Street (road) at x < -0.75 running along Y.
# Cut-away shots cut everything at the plane y = 0 and keep the back half (y >= 0); the camera looks from -Y.
import bmesh

def dur(a, b): return (b - a) / FPS

DUSK = 'qwantani_dusk_2_puresky'
OVC = 'kloofendal_overcast_puresky'
DAY = 'kloofendal_48d_partly_cloudy_puresky'
SNOW = 'snowy_field'

RB = 0.115          # barrel outer radius
RI = 0.095          # barrel inner radius
ZTOP = 0.62         # top of barrel (bonnet flange)
ZV = -1.72          # main valve seat (below the frost line)
ZB = -1.98          # bottom of the shoe
ZL = -1.86          # lateral pipe centre height
FROST = -1.25       # frost line depth (about 4 ft)

# ---------------------------------------------------------------- materials
def mats(cold=False):
    tint = (0.86, 0.9, 0.98) if cold else (1.0, 0.98, 0.95)
    M = dict(
        red=mat_simple('HydrantRed', (0.36, 0.014, 0.009), 0.4, 0.15, coat=0.35)[0],
        cap=mat_simple('HydrantCap', (0.62, 0.6, 0.56), 0.35, 0.8)[0],
        iron=mat_simple('Iron', (0.17, 0.17, 0.18), 0.5, 0.7)[0],
        cut=mat_simple('CutIron', (0.30, 0.30, 0.31), 0.35, 0.9)[0],
        rub=mat_simple('Rubber', (0.02, 0.02, 0.022), 0.7)[0],
        rod=mat_simple('Rod', (0.55, 0.55, 0.57), 0.3, 1.0, emit=(1.0, 0.8, 0.15), estr=0.0)[0],
        water=mat_simple('Water', (0.05, 0.32, 0.85), 0.05, emit=(0.1, 0.45, 1.0), estr=0.5, trans=0.35, ior=1.33)[0],
        ice=mat_simple('Ice', (0.78, 0.9, 1.0), 0.25, sss=0.3, emit=(0.6, 0.85, 1.0), estr=0.15)[0],
        asph=mat_textured('Asphalt', ['asphalt_02'], 0.3, (0.16, 0.16, 0.165), tint=tint)[0],
        walk=mat_textured('Sidewalk', ['concrete_pavement'], 0.45, (0.55, 0.55, 0.53), rough=(0.6, 0.9), tint=tint)[0],
        curb=mat_textured('Curb', ['concrete_floor_02', 'concrete_pavement'], 0.6, (0.6, 0.6, 0.58), tint=tint)[0],
        grass=mat_textured('Grass', ['sparse_grass'], 0.25, (0.18, 0.26, 0.09), rough=(0.85, 1.0), tint=(0.8, 0.9, 0.7))[0],
        snow=mat_textured('Snow', ['snow_02'], 0.5, (0.88, 0.9, 0.94), rough=(0.5, 0.8))[0],
        brick=mat_textured('Brick', ['brick_wall_001'], 0.9, (0.45, 0.2, 0.15))[0],
        mud=mat_textured('Soil', ['brown_mud_02'], 0.5, (0.22, 0.15, 0.09), rough=(0.85, 1.0))[0],
        frozen=mat_textured('FrozenSoil', ['brown_mud_02'], 0.5, (0.55, 0.6, 0.68), rough=(0.5, 0.8), tint=(0.42, 0.5, 0.62))[0],
        gravel=mat_textured('Gravel', ['gravel_floor_02'], 0.35, (0.4, 0.38, 0.36), rough=(0.7, 0.95))[0],
    )
    for n in M['frozen'].node_tree.nodes:
        if n.bl_idname == 'ShaderNodeMix': n.blend_type = 'SCREEN'
    return M

def tube(name, ro, ri, z0, z1, mat, a0=0.0, a1=360.0, segs=64, loc=(0, 0, 0)):
    """Solid annular sector around Z from z0 to z1 (ri = 0 gives a solid sector). Origin at (0,0,z0) so scale.z grows it up."""
    bm = bmesh.new(); full = abs(a1 - a0) >= 359.9
    n = segs if full else max(4, int(segs * (a1 - a0) / 360.0))
    angs = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n if full else n + 1)]
    h = z1 - z0; rings = []
    for z in (0.0, h):
        o = [bm.verts.new((ro * math.cos(a), ro * math.sin(a), z)) for a in angs]
        i = [bm.verts.new((ri * math.cos(a), ri * math.sin(a), z)) for a in angs] if ri > 0 else [bm.verts.new((0, 0, z))]
        rings.append((o, i))
    (ob, ib), (ot, it) = rings; m = len(angs); cnt = m if full else m - 1
    for k in range(cnt):
        k2 = (k + 1) % m
        bm.faces.new((ob[k], ob[k2], ot[k2], ot[k]))
        if ri > 0:
            bm.faces.new((ib[k2], ib[k], it[k], it[k2]))
            bm.faces.new((ob[k2], ob[k], ib[k], ib[k2])); bm.faces.new((ot[k], ot[k2], it[k2], it[k]))
        else:
            bm.faces.new((ob[k2], ob[k], ib[0])); bm.faces.new((ot[k], ot[k2], it[0]))
    if not full:
        for k in (0, m - 1):
            iv_b = ib[k] if ri > 0 else ib[0]; iv_t = it[k] if ri > 0 else it[0]
            f = (ob[k], iv_b, iv_t, ot[k]) if k == 0 else (ot[k], iv_t, iv_b, ob[k])
            bm.faces.new(f)
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o); o.location = (loc[0], loc[1], loc[2] + z0)
    for p in me.polygons: p.use_smooth = True
    try: me.set_sharp_from_angle(angle=math.radians(40))
    except Exception: pass
    o.data.materials.append(mat); return o

def text(body, loc, size, mat, rot=(math.radians(90), 0, 0)):
    bpy.ops.object.text_add(location=loc, rotation=rot); t = bpy.context.active_object
    t.data.body = body; t.data.size = size; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'; t.data.extrude = 0.004
    t.data.materials.append(mat)
    try: t.visible_glossy = False
    except Exception: pass
    return t

def pop_in(o, t, s=1.0):
    key(o, 'scale', [(0, Vector((0.001, 0.001, 0.001))), (t, Vector((0.001, 0.001, 0.001))), (t + 0.25, Vector((s, s, s)))])

def person_at(name, loc, face_to, outfit='worker', stance='relax'):
    v = Vector(face_to) - Vector(loc); th = math.atan2(v.x, -v.y)
    return person(name, loc=loc, rot_z=th, outfit=outfit, stance=stance)

def look(arm, t, deg): pose(arm, t, {'neck01': (deg, 0, 0)})

def group(objs, name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); link(e); e.location = loc
    for o in objs:
        if o.parent is None:
            o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted()
    return e

def carve(target, cutters):
    for c in cutters:
        md = target.modifiers.new('cut', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = c
        try: md.solver = 'EXACT'
        except Exception: pass

def cutter_cyl(r, z0, z1, rot=(0, 0, 0), loc=None):
    c = cyl('Cutter', r, z1 - z0, loc or (0, 0, (z0 + z1) / 2), None, rot=rot, verts=48)
    c.hide_render = True; c.display_type = 'WIRE'; return c

# ---------------------------------------------------------------- hydrant
def hydrant(M, cut=False, under=False, snowcap=False):
    """Returns dict of parts. cut=True keeps only the back half (y >= 0) of the barrel so the inside shows.
    under=True also builds the buried barrel, valve, stem and lateral pipe down to ZB."""
    a0, a1 = (0.0, 180.0) if cut else (0.0, 360.0)
    P = {}; top = []
    top.append(tube('Barrel', RB, RI, 0.09, ZTOP - 0.03, M['red'], a0, a1))
    top.append(tube('UpperFlange', 0.165, RI, 0.045, 0.095, M['red'], a0, a1))
    top.append(tube('NozzleRing', RB + 0.02, RI, 0.40, 0.52, M['red'], a0, a1))
    top.append(tube('BonnetFlange', 0.145, 0.0, ZTOP - 0.03, ZTOP + 0.005, M['red'], a0, a1))
    dome = sphere('Bonnet', 0.118, (0, 0, ZTOP), M['red'], sub=4); dome.scale = (1, 1, 0.62)
    if cut:
        pass
    top.append(dome)
    nut = cyl('OpNut', 0.032, 0.045, (0, 0, ZTOP + 0.09), M['cap'], verts=5); top.append(nut); P['nut'] = nut
    # big pumper nozzle toward the street (-X) and two hose nozzles (+/-Y)
    top.append(cyl('Pumper', 0.065, 0.11, (-0.15, 0, 0.46), M['red'], rot=(0, math.radians(90), 0), verts=48))
    pc = cyl('PumperCap', 0.075, 0.05, (-0.225, 0, 0.46), M['cap'], rot=(0, math.radians(90), 0), verts=5, bevel=0.004); top.append(pc); P['pumper_cap'] = pc
    top.append(cyl('PumperNut', 0.025, 0.03, (-0.262, 0, 0.46), M['cap'], rot=(0, math.radians(90), 0), verts=5))
    for s in ((1,) if cut else (1, -1)):
        top.append(cyl('Hose', 0.042, 0.09, (0, s * 0.15, 0.47), M['red'], rot=(math.radians(90), 0, 0), verts=40))
        top.append(cyl('HoseCap', 0.05, 0.04, (0, s * 0.205, 0.47), M['cap'], rot=(math.radians(90), 0, 0), verts=5, bevel=0.003))
    for k in range(6):   # flange bolts
        a = math.radians(30 + 60 * k)
        if cut and math.sin(a) < 0: continue
        top.append(cyl('Bolt', 0.012, 0.03, (0.145 * math.cos(a), 0.145 * math.sin(a), 0.11), M['cap'], verts=6))
    if snowcap:
        sc_ = sphere('SnowCap', 0.13, (0, 0, ZTOP + 0.06), M['snow'], sub=3); sc_.scale = (1.05, 1.05, 0.35); top.append(sc_)
    if not under:
        top.append(tube('LowerFlange', 0.165, RI, 0.0, 0.045, M['red'], a0, a1))
    P['top'] = top
    if under:
        low = []
        low.append(tube('LowerFlange', 0.165, RI, 0.0, 0.045, M['red'], a0, a1))
        low.append(tube('BuriedBarrel', RB, RI, ZV + 0.04, 0.0, M['iron'], a0, a1))
        low.append(tube('Shoe', RB + 0.01, RI, ZB, ZV + 0.04, M['iron'], a0, a1))
        low.append(tube('ShoeBottom', RB + 0.01, 0.0, ZB - 0.03, ZB, M['iron'], a0, a1))
        low.append(tube('Seat', RI, 0.062, ZV - 0.015, ZV + 0.015, M['cap'], a0, a1))
        # lateral pipe from the street main (-X) into the shoe
        lat = tube('Lateral', 0.1, 0.082, 0.0, 3.42, M['iron'], a0, a1); lat.rotation_euler = (0, math.radians(-90), 0)
        lat.location = (-0.08, 0, ZL)
        low.append(lat)
        P['low'] = low
        # main valve: rubber disc on the stem; closed = pressed up under the seat
        disc = tube('ValveDisc', 0.085, 0.0, 0.0, 0.035, M['rub'], a0, a1)
        disc.location = (0, 0, ZV - 0.05); P['disc'] = disc
        rod = tube('Stem', 0.013, 0.0, ZV - 0.015, ZTOP + 0.06, M['rod'], a0 if cut else 0, a1 if cut else 360, segs=16)
        P['rod'] = rod
        # water that is always there: lateral pipe + shoe below the valve
        lw = tube('LatWater', 0.081, 0.0, 0.0, 3.44, M['water'], a0, a1); lw.rotation_euler = (0, math.radians(-90), 0); lw.location = (-0.06, 0, ZL)
        sw = tube('ShoeWater', RI - 0.002, 0.0, ZB + 0.002, ZV - 0.055, M['water'], a0, a1)
        P['low'] += [lw, sw]
        # drain port (small hole through the shoe wall toward +X, just above the valve)
        P['drain'] = (RB + 0.01, ZV + 0.03)
    return P

def lateral_fix(o):
    """tube() along Z from z0..z1 rotated 90 deg about Y maps local z -> -x; place so it spans x in [-3.5, -0.08]."""
    return o

def water_column(M, z0, z1, cut=True, name='BarrelWater'):
    w = tube(name, RI - 0.003, 0.0, z0, z1, M['water'], 0.0, 180.0 if cut else 360.0); return w

def fill(o, t0, t1, empty_first=True):
    pts = []
    if empty_first: pts += [(0, Vector((1, 1, 0.001))), (t0, Vector((1, 1, 0.001)))]
    pts += [(t1, Vector((1, 1, 1)))]
    key(o, 'scale', pts)

# ---------------------------------------------------------------- places
def street(M, snow=False, houses=True):
    g = M['snow'] if snow else M['grass']
    plane('Road', 12, 200, (-6.9, 20, -0.15), M['asph'])
    box('Curb', (0.18, 200, 0.2), (-0.84, 20, -0.08), M['curb'], bevel=0.02)
    box('Sidewalk', (1.6, 200, 0.1), (0.05, 20, -0.05), M['snow'] if snow else M['walk'])
    if not snow:
        for y in range(-40, 80, 2): box('Joint', (1.6, 0.012, 0.003), (0.05, y + 0.5, 0.0005), M['iron'])
    plane('Lawn', 30, 200, (15.85, 20, -0.01), g)
    plane('FarSide', 30, 200, (-27.8, 20, -0.01), g)
    if snow:
        random.seed(11)
        for i in range(40):
            y = random.uniform(-20, 60)
            sphere('Bank', random.uniform(0.3, 0.6), (-1.15, y, -0.12), M['snow'], sub=3).scale = (1.3, 3.0, 0.45)
    if houses:
        rm, _ = mat_simple('Roof', (0.08, 0.08, 0.09), 0.8)
        wm, _ = mat_emit('Window', (1, 0.75, 0.45), 3.5 if snow else 0.0)
        for i, y in enumerate((-14, 2, 18, 34)):
            for s in (1, -1):
                x = s * 16 + (0 if s > 0 else -3)
                box('House', (8, 9, 5.5), (x, y, 2.75), M['brick'])
                r = box('Roof', (8.6, 9.6, 0.25), (x, y, 5.9), rm)
                box('Win', (0.06 if s > 0 else 0.06, 1.2, 1.3), (x - s * 4.02, y - 2, 2.6), wm)
                box('Win', (0.06, 1.2, 1.3), (x - s * 4.02, y + 2, 2.6), wm)
    return g

def lamp(M, x, y, on=True):
    st, _ = mat_simple('Pole', (0.2, 0.21, 0.22), 0.4, 0.7)
    cyl('Pole', 0.07, 6.5, (x, y, 3.25), st, verts=12)
    box('Arm', (1.6, 0.1, 0.1), (x - 0.75, y, 6.45), st)
    lm, _ = mat_emit('Lamp', (1, 0.78, 0.48), 30 if on else 0)
    box('LampHead', (0.5, 0.22, 0.08), (x - 1.45, y, 6.38), lm)
    if on:
        l = light('POINT', (x - 1.45, y, 6.2), 900, (1, 0.75, 0.45), 0.3)
        try: l.visible_glossy = False
        except Exception: pass

def section(M, snowy=False):
    """Cut-away ground: soil kept only behind y = 0, with a frozen top layer, gravel bed around the shoe."""
    cut = [cutter_cyl(RB + 0.012, ZB - 0.1, 0.2),
           cutter_cyl(0.11, -4.0, 0.0, rot=(0, math.radians(90), 0), loc=(-2.0, 0, ZL))]
    X0, X1, YB = -2.6, 2.6, 3.0
    fz = box('FrozenLayer', (X1 - X0, YB, -FROST), ((X0 + X1) / 2, YB / 2, FROST / 2), M['frozen'])
    deep = box('DeepSoil', (X1 - X0, YB, 3.2 + FROST), ((X0 + X1) / 2, YB / 2, (FROST - 3.2) / 2), M['mud'])
    gv = box('GravelBed', (1.3, 0.9, 0.62), (0.05, 0.45 - 0.003, ZB + 0.18), M['gravel'])
    gv.location.y = 0.45 - 0.004
    for o in (fz, deep, gv): carve(o, cut)
    top = box('Topsoil', (X1 - X0, YB, 0.05), ((X0 + X1) / 2, YB / 2, 0.025), M['snow'] if snowy else M['grass'])
    carve(top, cut[:1])
    # a dark backdrop far behind so the cut reads as a diorama
    bd, _ = mat_simple('Backdrop', (0.03, 0.035, 0.04), 0.7)
    return fz, deep, gv

def frost_line(M, t_pop):
    ym, _ = mat_emit('FrostLine', (1, 0.82, 0.15), 6)
    for k in range(16):
        x = -2.4 + k * 0.32
        if abs(x) < 0.2: continue
        d = box('FrostDash', (0.18, 0.01, 0.025), (x, -0.006, FROST), ym)
        if t_pop >= 0: pop_in(d, t_pop + 0.02 * k)
    lb = text('FROST LINE', (1.15, -0.02, FROST + 0.14), 0.16, ym)
    if t_pop >= 0: pop_in(lb, t_pop)
    return lb

def studio_fill(e=180):
    light('AREA', (-2.5, -3.5, 1.5), e, (1, 0.97, 0.92), 3.0, rot=(math.radians(70), 0, math.radians(-35)))
    light('AREA', (2.5, -3.0, -1.2), e * 0.5, (0.75, 0.85, 1.0), 2.5, rot=(math.radians(95), 0, math.radians(40)))

# ================================================================ shots
def S00(a, b):  # hook: snowy dusk street, a red hydrant by the curb; its front quarter slides away: hollow, EMPTY
    sc = new_scene(a, b); d = dur(a, b); M = mats(cold=True)
    world_hdri(SNOW, 0.7, 1.2, 'overcast'); sun(1.0, 8, 235, (1, 0.7, 0.5), 2)
    street(M, snow=True)
    lamp(M, -0.6, 7.0)
    P = hydrant(M, cut=True, snowcap=False)
    # the front half as separate pieces that slide off toward the camera at t ~ 1.6
    fr = [tube('FrontBarrel', RB, RI, 0.09, ZTOP - 0.03, M['red'], 180, 360), tube('FrontRing', RB + 0.02, RI, 0.40, 0.52, M['red'], 180, 360),
          tube('FrontFlange', 0.165, RI, 0.045, 0.095, M['red'], 180, 360),
          cyl('HoseF', 0.042, 0.09, (0, -0.15, 0.47), M['red'], rot=(math.radians(90), 0, 0), verts=40),
          cyl('HoseCapF', 0.05, 0.04, (0, -0.205, 0.47), M['cap'], rot=(math.radians(90), 0, 0), verts=5)]
    gf = group(fr, 'Front')
    key(gf, 'location', [(0, Vector((0, 0, 0))), (1.5, Vector((0, 0, 0))), (2.3, Vector((0.05, -0.55, 0.0)))])
    key(gf, 'rotation_euler', [(0, Vector((0, 0, 0))), (1.5, Vector((0, 0, 0))), (2.3, Vector((0, 0, math.radians(-25))))])
    inl = light('POINT', (0, 0.02, 0.3), 1.2, (1, 0.9, 0.8), 0.05)
    key_light(inl.data, 'energy', [(0, 0.0), (1.6, 0.0), (2.2, 1.5)])
    arm = person_at('Man', (0.55, 1.5, 0), (0.0, 0.0, 0.3), outfit='casual')
    pose(arm, 0.0, STANCES['relax']); look(arm, 0.0, 20)
    camera([(0, (-0.55, -1.45, 0.62), (0.05, 0.0, 0.42)), (d, (-0.45, -1.2, 0.58), (0.05, 0.0, 0.40))], lens=30, fstop=2.8)

def S01(a, b):  # sunny street, cut-away above ground: the post fills with blue water to the top; a worker points
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DAY, 0.7, 2.2, 'day'); sun(1.8, 40, 210, (1, 0.94, 0.84), 1.2)
    street(M)
    P = hydrant(M, cut=True)
    w = water_column(M, 0.0, ZTOP - 0.02); w.location.z = 0.095
    fill(w, 0.9, 2.6)
    arm = person_at('Worker', (0.75, 0.7, 0), (0.0, 0.0, 0.0))
    pose(arm, 0.0, STANCES['relax']); look(arm, 0.0, 15); pose(arm, 1.2, STANCES['relax']); pose(arm, 2.0, STANCES['point_r']); pose(arm, d, STANCES['point_r'])
    camera([(0, (-0.75, -1.75, 0.9), (0.25, 0.3, 0.62)), (d, (-0.68, -1.55, 0.86), (0.25, 0.3, 0.62))], lens=30, fstop=3.2)

def S02(a, b):  # Minnesota winter: snow, the water inside turns to ice, it swells and a crack rips up the iron
    sc = new_scene(a, b); d = dur(a, b); M = mats(cold=True)
    world_hdri(SNOW, 0.85, 0.5, 'overcast'); sun(0.8, 18, 200, (0.85, 0.9, 1.0), 4)
    street(M, snow=True, houses=True)
    P = hydrant(M, cut=True, snowcap=True)
    w = water_column(M, 0.0, ZTOP - 0.02); w.location.z = 0.095
    ice = water_column(M, 0.0, ZTOP - 0.02, name='IceCol'); ice.data.materials[0] = M['ice']; ice.location.z = 0.095
    key(ice, 'scale', [(0, Vector((1, 1, 0.001))), (1.6, Vector((1, 1, 0.001))), (2.6, Vector((1, 1, 1.0))), (3.3, Vector((1.0, 1.0, 1.04)))])
    key(w, 'scale', [(0, Vector((0.99, 0.99, 1))), (2.6, Vector((0.99, 0.99, 1))), (2.65, Vector((0.001, 0.001, 0.001)))])
    km, _ = mat_simple('Crack', (0.012, 0.011, 0.01), 0.9)
    random.seed(7); z = 0.12; an = 18.0; k = 0
    while z < ZTOP - 0.06:   # a jagged crack running up the outside of the iron
        nz = z + random.uniform(0.025, 0.045); na = max(8.0, min(30.0, an + random.uniform(-5, 5)))
        am = math.radians((an + na) / 2); seg = math.hypot(nz - z, RB * math.radians(na - an))
        c = box('Crack', (0.004, 0.007, seg + 0.006), ((RB + 0.0015) * math.cos(am), (RB + 0.0015) * math.sin(am), (z + nz) / 2), km,
                rot=(math.atan2(RB * math.radians(na - an), nz - z), 0, am))
        tb = 3.0 + k * 0.03
        key(c, 'scale', [(0, Vector((1, 1, 0.001))), (tb, Vector((1, 1, 0.001))), (tb + 0.08, Vector((1, 1, 1)))])
        z, an, k = nz, na, k + 1
    for i in range(10):
        aa = math.radians(random.uniform(12, 26))
        sh = box('IceBurst', (0.014, 0.01, 0.022), ((RB + 0.004) * math.cos(aa), (RB + 0.004) * math.sin(aa), random.uniform(0.15, 0.5)), M['ice'], rot=(0, 0, aa))
        pop_in(sh, 3.15 + i * 0.03)
    snm = M['snow']
    camera([(0, (0.75, -0.95, 0.55), (0.0, 0.02, 0.36)), (d, (0.62, -0.82, 0.52), (0.0, 0.02, 0.36))], lens=34, fstop=3.0)

def S03(a, b):  # cut-away through the ground: camera tilts down the buried barrel to the valve, FROST LINE appears
    sc = new_scene(a, b); d = dur(a, b); M = mats(cold=True)
    world_hdri(SNOW, 0.7, 0.5, 'overcast'); sun(1.2, 30, 200, (0.95, 0.95, 1.0), 4)
    section(M, snowy=True); studio_fill(160)
    P = hydrant(M, cut=True, under=True, snowcap=True)
    gl, glp = mat_simple('ValveGlow', (1, 0.82, 0.15), 0.3, emit=(1, 0.82, 0.15), estr=0.0)
    ring = tube('ValveHalo', 0.1, 0.088, ZV - 0.06, ZV + 0.0, gl, 0, 180)
    key_socket(inp(glp, 'Emission Strength'), [(0, 0.0), (1.0, 0.0), (1.4, 8.0), (d, 6.0)])
    frost_line(M, 2.5)
    camera([(0, (0.2, -3.0, 0.9), (0.15, 0.0, 0.2)), (1.6, (0.25, -3.4, -0.2), (0.15, 0.0, -0.9)), (d, (0.25, -3.7, -0.55), (0.2, 0.0, -1.1))], lens=35, fstop=None)

def S04(a, b):  # cut-away: the long rod glows from nut to valve, a worker points, the nut turns, the valve opens, water rises
    sc = new_scene(a, b); d = dur(a, b); M = mats(cold=True)
    world_hdri(SNOW, 0.7, 0.5, 'overcast'); sun(1.2, 30, 200, (0.95, 0.95, 1.0), 4)
    section(M, snowy=True); studio_fill(160)
    P = hydrant(M, cut=True, under=True, snowcap=False)
    rp = P['rod'].data.materials[0].node_tree.nodes['Principled BSDF']
    key_socket(inp(rp, 'Emission Strength'), [(0, 0.0), (0.2, 0.0), (0.6, 5.0), (1.8, 5.0), (2.3, 0.0)])
    wr = box('Wrench', (0.36, 0.035, 0.02), (0.15, 0, ZTOP + 0.11), M['iron']); wr.parent = P['nut']; wr.location = (0.15, 0, 0.02)
    key(P['nut'], 'rotation_euler', [(0, Vector((0, 0, 0))), (1.9, Vector((0, 0, 0))), (2.9, Vector((0, 0, math.radians(-200))))])
    key(P['disc'], 'location', [(0, Vector((0, 0, ZV - 0.05))), (2.2, Vector((0, 0, ZV - 0.05))), (2.7, Vector((0, 0, ZV - 0.15)))])
    w = water_column(M, 0.0, 0.0 - (ZV) + ZTOP - 0.02); w.location.z = ZV - 0.01
    fill(w, 2.5, 4.0)
    arm = person_at('Worker', (0.7, 0.55, 0), (0.0, 0.0, 0.0))
    pose(arm, 0.0, STANCES['relax']); look(arm, 0.0, 25); pose(arm, 0.4, STANCES['relax']); pose(arm, 1.1, STANCES['point_r']); pose(arm, d, STANCES['point_r'])
    camera([(0, (0.25, -4.4, -0.05), (0.2, 0.0, -0.12)), (d, (0.25, -4.1, -0.05), (0.2, 0.0, -0.12))], lens=35, fstop=None)

def S05(a, b):  # the valve closes, but the barrel stays full right through the frozen ground; frost creeps in
    sc = new_scene(a, b); d = dur(a, b); M = mats(cold=True)
    world_hdri(SNOW, 0.6, 0.5, 'overcast'); sun(0.9, 25, 200, (0.85, 0.9, 1.0), 4)
    section(M, snowy=True); studio_fill(150)
    P = hydrant(M, cut=True, under=True, snowcap=True)
    key(P['disc'], 'location', [(0, Vector((0, 0, ZV - 0.15))), (0.4, Vector((0, 0, ZV - 0.15))), (0.9, Vector((0, 0, ZV - 0.05)))])
    w = water_column(M, 0.0, 0.0 - (ZV) + ZTOP - 0.02); w.location.z = ZV - 0.01
    wp = M['water'].node_tree.nodes['Principled BSDF']
    key_socket(inp(wp, 'Emission Strength'), [(0, 0.5), (1.5, 0.5), (d, 0.15)])
    random.seed(3)
    for i in range(40):   # ice crystals forming in the water above the frost line
        z = random.uniform(FROST + 0.1, ZTOP - 0.05); r = random.uniform(0.0, RI - 0.02); an = random.uniform(0.1, math.pi - 0.1)
        c = sphere('Crystal', random.uniform(0.006, 0.014), (r * math.cos(an), r * math.sin(an) * 0.5 + 0.01, z), M['ice'], sub=1)
        pop_in(c, 1.4 + random.uniform(0, d - 1.8), 1.0)
    frost_line(M, -1.0)
    camera([(0, (0.55, -2.2, -0.15), (0.0, 0.0, -0.55)), (d, (0.45, -1.9, -0.05), (0.0, 0.0, -0.45))], lens=30, fstop=None)

def S06(a, b):  # question: dusk street, the pumper cap is off and water blasts out in a long arc onto the road
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DUSK, 0.6, 2.0, 'dusk'); sun(1.8, 6, 235, (1, 0.66, 0.42), 2)
    street(M)
    lamp(M, -0.6, 6.0)
    P = hydrant(M)
    P['pumper_cap'].location = (0.3, -0.35, 0.04); P['pumper_cap'].rotation_euler = (math.radians(90), 0, 0.4)
    wm, _ = mat_simple('Spray', (0.85, 0.92, 1.0), 0.08, emit=(0.7, 0.85, 1.0), estr=0.6, trans=0.6, ior=1.33)
    vx, vz = -5.2, 1.25; pts = []; tt = 0.0
    while True:
        p = Vector((-0.27 + vx * tt, 0.0, 0.46 + vz * tt - 4.9 * tt * tt)); pts.append(p)
        if p.z < -0.14: break
        tt += 0.02
    cu = bpy.data.curves.new('Jet', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.03; cu.bevel_resolution = 4
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (p.x, p.y, p.z, 1)
    jet = bpy.data.objects.new('Jet', cu); link(jet); cu.materials.append(wm)
    key(jet, 'scale', [(t, Vector((1.0 + 0.03 * math.sin(t * 9), 1.0 + 0.25 * math.sin(t * 13), 1.0 + 0.03 * math.cos(t * 7)))) for t in [i * d / 16 for i in range(17)]])
    land = pts[-1]; T = tt
    random.seed(5)
    for i in range(420):   # the jet itself: blobs flying along the arc (motion blur turns them into streaks)
        t0 = random.uniform(-T, d); jy = random.uniform(-0.03, 0.03); jz = random.uniform(-0.03, 0.03); sv = random.uniform(0.95, 1.05)
        q = []
        for k in range(6):
            u = T * k / 5; p = Vector((-0.27 + vx * sv * u, jy * (1 + 3 * u), 0.46 + jz + vz * u - 4.9 * u * u))
            q.append((t0 + u, p))
        dr = sphere('Blob', random.uniform(0.018, 0.04), q[0][1], wm, sub=1)
        key(dr, 'location', q, interp='LINEAR')
        key(dr, 'scale', [(t0 - 0.02, Vector((0.001, 0.001, 0.001))), (t0, Vector((1, 1, 1))), (t0 + T, Vector((1, 1, 1))), (t0 + T + 0.03, Vector((0.001, 0.001, 0.001)))])
    random.seed(21)
    for i in range(140):
        t0 = random.uniform(-0.5, d); ts = random.uniform(0.25, 0.9)
        u = random.uniform(0.0, 1.0); base = pts[int(u * (len(pts) - 1))]
        if random.random() < 0.55:   # splash at the landing spot
            p0 = land + Vector((random.uniform(-0.1, 0.1), random.uniform(-0.1, 0.1), 0.02))
            v = Vector((random.uniform(-1.2, 0.6), random.uniform(-1.0, 1.0), random.uniform(0.8, 1.8)))
        else:                         # mist peeling off the jet
            p0 = base.copy(); v = Vector((vx * 0.8, random.uniform(-0.5, 0.5), random.uniform(-0.2, 0.6)))
        q = [(t0 + k * ts / 4, p0 + v * (k * ts / 4) + Vector((0, 0, -4.9 * (k * ts / 4) ** 2))) for k in range(5)]
        for j, (tq, pq) in enumerate(q):
            if pq.z < -0.14: q[j] = (tq, Vector((pq.x, pq.y, -0.14)))
        dr = sphere('Drop', random.uniform(0.012, 0.028), q[0][1], wm, sub=1)
        key(dr, 'location', q, interp='LINEAR')
        key(dr, 'scale', [(t0 - 0.02, Vector((0.001, 0.001, 0.001))), (t0, Vector((1, 1, 1))), (t0 + ts - 0.05, Vector((1, 1, 1))), (t0 + ts, Vector((0.001, 0.001, 0.001)))])
    pud = plane('Puddle', 3.5, 2.4, (-2.4, 0.1, -0.145), mat_simple('Puddle', (0.02, 0.03, 0.04), 0.02, coat=1.0)[0])
    arm = person_at('Worker', (-0.1, 1.2, 0), (-2.0, 0.2, 0.0))
    pose(arm, 0.0, STANCES['relax']); look(arm, 0.0, 10)
    camera([(0, (1.0, -2.3, 0.55), (-0.6, 0.5, 0.4)), (d, (0.9, -2.1, 0.55), (-0.6, 0.5, 0.4))], lens=26, fstop=4)

def S07(a, b):  # close-up at the bottom: the valve shuts, a little drain port opens, the barrel water runs out into gravel
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(OVC, 0.5, 0.5, 'overcast')
    section(M); studio_fill(220)
    P = hydrant(M, cut=True, under=True)
    key(P['disc'], 'location', [(0, Vector((0, 0, ZV - 0.15))), (0.3, Vector((0, 0, ZV - 0.15))), (0.8, Vector((0, 0, ZV - 0.05)))])
    w = water_column(M, 0.0, 0.0 - (ZV) + ZTOP - 0.02); w.location.z = ZV - 0.01
    key(w, 'scale', [(0, Vector((1, 1, 1))), (1.6, Vector((1, 1, 1))), (d, Vector((1, 1, 0.001)))])
    dx, dz = P['drain']
    gm, _ = mat_emit('DrainGlow', (1, 0.82, 0.15), 4)
    port = tube('DrainPort', 0.018, 0.011, 0.0, 0.05, M['cap'], 0, 180); port.rotation_euler = (0, math.radians(90), 0); port.location = (RB - 0.02, 0, dz)
    halo = tube('DrainHalo', 0.03, 0.022, 0.0, 0.01, gm, 0, 180); halo.rotation_euler = (0, math.radians(90), 0); halo.location = (RB + 0.03, 0, dz); pop_in(halo, 1.2)
    random.seed(13)
    for i in range(80):
        t0 = 1.5 + random.uniform(0, d - 1.9)
        p0 = Vector((RB + 0.03, 0.01, dz)); p1 = Vector((RB + random.uniform(0.25, 0.55), random.uniform(0.02, 0.05), ZB + random.uniform(0.0, 0.15)))
        dr = sphere('Drip', random.uniform(0.012, 0.022), p0, M['water'], sub=2)
        key(dr, 'location', [(t0, p0), (t0 + 0.6, p1)], interp='LINEAR')
        key(dr, 'scale', [(t0 - 0.02, Vector((0.001, 0.001, 0.001))), (t0, Vector((1, 1, 1))), (t0 + 0.55, Vector((1, 1, 1))), (t0 + 0.7, Vector((0.001, 0.001, 0.001)))])
    camera([(0, (0.55, -1.25, ZV + 0.15), (0.12, 0.0, ZV - 0.05)), (d, (0.48, -1.1, ZV + 0.12), (0.12, 0.0, ZV - 0.05))], lens=32, fstop=None)

def S08(a, b):  # dusk: a car rolls off the road toward the hydrant, headlights on, and bumps it
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DUSK, 0.3, 2.0, 'dusk'); sun(0.8, 4, 235, (1, 0.6, 0.36), 2)
    street(M)
    lamp(M, -0.6, 8.0)
    P = hydrant(M)
    g = car_lights((0, 0, 0), on=True, strength=900, color=(0.03, 0.035, 0.04))
    rig = parent_all(g, 'Car'); rig.rotation_euler = (0, 0, math.radians(-75))
    tb = 1.1
    # car front (local +Y 2.26 m) ends at the hydrant: centre = -(2.26+0.12) along its heading
    hd = Vector((math.sin(math.radians(75)), math.cos(math.radians(75)), 0))
    end = Vector((0, 0, 0)) - hd * 2.42 + Vector((0, 0, -0.15))
    start = end - hd * 3.0
    key(rig, 'location', [(0, start), (tb, end), (tb + 0.15, end - hd * 0.06), (d, end - hd * 0.06)])
    key(rig, 'rotation_euler', [(0, Vector((0, 0, math.radians(-75)))), (tb, Vector((0, 0, math.radians(-75)))), (tb + 0.1, Vector((math.radians(-1.2), 0, math.radians(-75)))), (tb + 0.35, Vector((0, 0, math.radians(-75))))])
    hg = group(P['top'], 'HydrantTop')
    key(hg, 'rotation_euler', [(0, Vector((0, 0, 0))), (tb, Vector((0, 0, 0))), (tb + 0.12, Vector((0, math.radians(6), 0))), (tb + 0.5, Vector((0, math.radians(3), 0)))])
    camera([(0, (1.7, 1.8, 0.6), (-0.8, -0.6, 0.4)), (d, (1.6, 1.7, 0.58), (-0.8, -0.6, 0.4))], lens=26, fstop=3.5)

def S09(a, b):  # cut-away: the top snaps off at the glowing breakaway ring and topples; the valve below stays shut, dry
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(OVC, 0.6, 0.5, 'overcast'); sun(1.2, 30, 200, (0.95, 0.95, 1.0), 4)
    section(M); studio_fill(170)
    P = hydrant(M, cut=True, under=True)
    gm, gp = mat_simple('BreakRing', (1, 0.82, 0.15), 0.3, emit=(1, 0.82, 0.15), estr=0.0)
    br = tube('BreakGlow', 0.172, 0.16, 0.035, 0.105, gm, 0, 180)
    key_socket(inp(gp, 'Emission Strength'), [(0, 0.0), (1.1, 0.0), (1.4, 8.0), (2.2, 8.0), (2.8, 2.0)])
    top = P['top'] + [P['rod']]
    tg = group(P['top'], 'Top', loc=(0.165, 0, 0.07))
    T0 = 0.9
    key(tg, 'rotation_euler', [(0, Vector((0, 0, 0))), (T0, Vector((0, 0, 0))), (T0 + 0.45, Vector((0, math.radians(35), 0))), (T0 + 0.8, Vector((0, math.radians(88), 0))), (d, Vector((0, math.radians(90), 0)))])
    key(tg, 'location', [(0, Vector((0.165, 0, 0.07))), (T0, Vector((0.165, 0, 0.07))), (T0 + 0.8, Vector((0.3, 0, 0.07)))])
    # stem breaks at the coupling: hide the part of the rod above ground after the snap
    key(P['rod'], 'scale', [(0, Vector((1, 1, 1))), (T0 + 0.05, Vector((1, 1, 1))), (T0 + 0.1, Vector((1, 1, (0.03 - (ZV - 0.015)) / (ZTOP + 0.06 - (ZV - 0.015)))))])
    gl, glp = mat_simple('ShutGlow', (0.1, 1.0, 0.35), 0.3, emit=(0.1, 1.0, 0.35), estr=0.0)
    halo = tube('ShutHalo', 0.1, 0.088, ZV - 0.06, ZV + 0.0, gl, 0, 180)
    key_socket(inp(glp, 'Emission Strength'), [(0, 0.0), (3.1, 0.0), (3.5, 6.0), (d, 6.0)])
    camera([(0, (0.35, -1.8, 0.3), (0.25, 0.0, 0.18)), (2.4, (0.35, -1.9, 0.25), (0.25, 0.0, 0.1)), (d, (0.3, -3.2, -0.6), (0.15, 0.0, -0.85))], lens=30, fstop=None)

def S10(a, b):  # snowy dusk: a man walks past the hydrant on the sidewalk, lamps on, camera glides low
    sc = new_scene(a, b); d = dur(a, b); M = mats(cold=True)
    world_hdri(SNOW, 0.45, 1.2, 'overcast'); sun(0.9, 6, 235, (1, 0.66, 0.42), 2)
    street(M, snow=True)
    for y in (-8.0, 8.0, 24.0): lamp(M, -0.6, y)
    P = hydrant(M, snowcap=True)
    arm = person_at('Man', (0.6, -5.0, 0), (0.6, 6.0, 0), outfit='casual')
    if arm:
        key(arm, 'location', [(0, Vector((0.6, -5.0, 0))), (d, Vector((0.6, -5.0 + 1.0 * d, 0)))], interp='LINEAR')
        walk(arm, 0.0, d, step=0.55)
    camera([(0, (-0.7, 1.6, 0.45), (0.0, -1.0, 0.55)), (d, (-0.9, 2.3, 0.6), (0.1, -1.0, 0.55))], lens=26, fstop=3.2)

SHOTS = [S00, S01, S02, S03, S04, S05, S06, S07, S08, S09, S10]
