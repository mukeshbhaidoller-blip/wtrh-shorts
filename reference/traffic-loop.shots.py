# Shots for "The Hidden Wire Under Every Red Light" (inductive loop vehicle detector).
# Z up, metres. Main road runs along Y (traffic drives +Y toward the intersection). Our lane: x 0..3.7 (centre 1.85).
# Stop line at y = -0.3; cross street y 1.0..9.6. Detector loop: 6 ft (1.83 m) square centred at (1.85, LY).
import bmesh

def dur(a, b): return (b - a) / FPS

NIGHT = 'dikhololo_night'
DUSK = 'qwantani_dusk_2_puresky'
OVC = 'kloofendal_overcast_puresky'
DAY = 'kloofendal_48d_partly_cloudy_puresky'
LX, LY, LS = 1.85, -2.6, 1.83      # loop centre x, y and side
CW = 0.014                          # saw-cut width

def mats(night=False):
    M = dict(
        asph=mat_textured('Asphalt', ['asphalt_02', 'asphalt_04'], 0.3, (0.16, 0.16, 0.165), wet=0.35 if night else None)[0],
        walk=mat_textured('Sidewalk', ['concrete_pavement'], 0.45, (0.55, 0.55, 0.53), rough=(0.6, 0.9))[0],
        curb=mat_textured('Curb', ['concrete_floor_02', 'concrete_pavement'], 0.6, (0.6, 0.6, 0.58))[0],
        grass=mat_textured('Grass', ['sparse_grass'], 0.25, (0.18, 0.26, 0.09), rough=(0.85, 1.0), tint=(0.8, 0.9, 0.7))[0],
        brick=mat_textured('Brick', ['brick_wall_001', 'red_brick_03'], 0.9, (0.45, 0.2, 0.15))[0],
        white=mat_paint('White', worn=0.08)[0],
        yellow=mat_paint('Yellow', col=(0.85, 0.6, 0.05), worn=0.08)[0],
        seal=mat_simple('Sealant', (0.012, 0.012, 0.013), 0.25, coat=0.4)[0],
        groove=mat_simple('Groove', (0.004, 0.004, 0.004), 0.9)[0],
        steel=mat_simple('Steel', (0.42, 0.43, 0.44), 0.35, 0.9)[0],
        galv=mat_simple('Galv', (0.55, 0.56, 0.57), 0.45, 0.85)[0],
        cab=mat_simple('Cabinet', (0.34, 0.35, 0.33), 0.45, 0.5)[0],
        sig=mat_simple('SignalBody', (0.75, 0.6, 0.05), 0.5, 0.0)[0],
        black=mat_simple('Black', (0.015, 0.015, 0.016), 0.6)[0],
        copper=mat_simple('Copper', (0.8, 0.36, 0.17), 0.3, 1.0)[0],
        rub=mat_simple('Rubber', (0.02, 0.02, 0.022), 0.75)[0],
    )
    return M

def pop_in(o, t, s=1.0):
    key(o, 'scale', [(0, Vector((0.001, 0.001, 0.001))), (t, Vector((0.001, 0.001, 0.001))), (t + 0.25, Vector((s, s, s)))])

def person_at(name, loc, face_to, outfit='worker', stance='relax'):
    v = Vector(face_to) - Vector(loc); th = math.atan2(v.x, -v.y)
    return person(name, loc=loc, rot_z=th, outfit=outfit, stance=stance)

def look(arm, t, deg): pose(arm, t, {'neck01': (deg, 0, 0)})

def rod(name, p1, p2, r, mat, verts=16):
    p1, p2 = Vector(p1), Vector(p2); d = p2 - p1
    o = cyl(name, r, d.length, (p1 + p2) / 2, mat, verts=verts)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o

def emit_mat(name, col, s0=0.0):
    m, p = mat_simple(name, tuple(c * 0.08 for c in col), 0.2, emit=col, estr=s0)
    return m, inp(p, 'Emission Strength')

# ---------------------------------------------------------------- the place
def intersection(M, lamps=False, houses=True):
    plane('Road', 7.4, 140, (0, -60, 0), M['asph'])
    plane('Cross', 160, 8.6, (0, 5.3, 0.001), M['asph'])
    plane('RoadN', 7.4, 60, (0, 39.6, 0.0), M['asph'])
    # paint: double yellow centre line, white edge lines, wide white stop line
    for dx in (-0.09, 0.09):
        box('Yel', (0.1, 129.0, 0.004), (dx, -65.2, 0.003), M['yellow'])
    for x in (3.55, -3.55):
        box('EdgeW', (0.12, 129.0, 0.004), (x, -65.2, 0.003), M['white'])
    box('StopLine', (3.4, 0.6, 0.004), (1.85, -0.6, 0.003), M['white'])
    for k in range(8):   # crosswalk bars across our road at the far side of the stop line
        box('Xwalk', (0.5, 2.2, 0.004), (-3.2 + k * 0.92, 0.0 + 1.0 - 1.2, 0.0035), M['white']) if False else None
    # curbs, sidewalks, lawns at the 4 corners
    for s in (1, -1):
        for (y0, y1) in ((-130, 0.6), (10.0, 70)):
            cy, ly = (y0 + y1) / 2, (y1 - y0)
            box('Curb', (0.16, ly, 0.15), (s * 3.78, cy, 0.075), M['curb'], bevel=0.02)
            box('Walk', (1.8, ly, 0.12), (s * 4.76, cy, 0.06), M['walk'])
            plane('Lawn', 30, ly, (s * 20.66, cy, 0.05), M['grass'])
        for (y0, y1) in ((0.6, 1.0), (9.6, 10.0)):
            pass
    for s in (1, -1):   # curbs along the cross street
        box('CurbX', (160, 0.16, 0.15), (s * 83.8, 0.92, 0.075), M['curb'])
        box('CurbX2', (160, 0.16, 0.15), (s * 83.8, 9.68, 0.075), M['curb'])
    if houses:
        rm, _ = mat_simple('Roof', (0.08, 0.08, 0.09), 0.8)
        wm, _ = mat_emit('Window', (1, 0.75, 0.45), 3.0 if lamps else 0.0)
        for (x, y) in ((14, -16), (14, -32), (-14, -12), (-14, -30), (15, 20), (-15, 22)):
            box('Store', (9, 11, 4.5), (x, y, 2.25), M['brick'])
            box('Roof', (9.4, 11.4, 0.3), (x, y, 4.6), rm)
            for dy in (-3, 0, 3):
                box('Win', (0.06, 1.8, 1.4), (x - math.copysign(4.52, x), y + dy, 1.8), wm)
    if lamps:
        lm, _ = mat_emit('Lamp', (1, 0.78, 0.48), 30)
        for (x, y) in ((4.5, -12.0), (-4.5, -26.0), (4.5, -38.0), (-4.5, 12.0)):
            cyl('LampPole', 0.08, 8, (x, y, 4), M['galv'], verts=12)
            box('LampArm', (1.8, 0.1, 0.1), (x - math.copysign(0.85, x), y, 7.95), M['galv'])
            box('LampHead', (0.55, 0.25, 0.1), (x - math.copysign(1.65, x), y, 7.88), lm)
            l = light('POINT', (x - math.copysign(1.65, x), y, 7.6), 1500, (1, 0.75, 0.45), 0.3)
            try: l.visible_glossy = False
            except Exception: pass

def signal_head(M, loc, state='red', name='Sig'):
    """US 3-lens vertical signal, yellow body, facing -Y. Returns dict of emission sockets r/y/g."""
    x, y, z = loc; out = {}
    box(name, (0.36, 0.26, 1.02), (x, y, z), M['sig'], bevel=0.03)
    box(name + 'Back', (0.56, 0.02, 1.2), (x, y + 0.14, z), M['black'])
    cols = dict(r=(1.0, 0.06, 0.02), y=(1.0, 0.55, 0.02), g=(0.1, 1.0, 0.45))
    for k, (c, dz) in enumerate((('r', 0.32), ('y', 0.0), ('g', -0.32))):
        m, s = emit_mat(name + c, cols[c], 0.0)
        cyl(name + 'Lens' + c, 0.12, 0.03, (x, y - 0.14, z + dz), m, rot=(math.radians(90), 0, 0), verts=40)
        vis = box(name + 'Visor' + c, (0.3, 0.22, 0.02), (x, y - 0.25, z + dz + 0.15), M['black'])
        out[c] = s; s.default_value = 22.0 if c == state[0] else 0.0
    return out

def signals(M, state='red'):
    cyl('MastPole', 0.16, 6.2, (4.7, 0.9, 3.1), M['galv'], verts=24)
    rod('MastArm', (4.7, 0.9, 5.9), (-0.4, 0.9, 6.15), 0.09, M['galv'])
    S1 = signal_head(M, (1.85, 0.9, 5.35), state, 'SigA')
    S2 = signal_head(M, (0.0, 0.9, 5.4), state, 'SigB')
    cyl('PedPole', 0.07, 3.0, (4.25, 0.3, 1.5), M['galv'], verts=16)
    S3 = signal_head(M, (4.25, 0.3, 3.4), state, 'SigC')
    return [S1, S2, S3]

def set_state(S, t_change, to='g', frm='r'):
    for h in S:
        key_socket(h[frm], [(0, 22.0), (t_change, 22.0), (t_change + 0.08, 0.0)])
        key_socket(h[to], [(0, 0.0), (t_change, 0.0), (t_change + 0.08, 22.0)])

def red_glow(loc=(1.85, 0.6, 5.1), e=60, col=(1, 0.08, 0.03)):
    l = light('POINT', loc, e, col, 0.2)
    try: l.visible_glossy = True
    except Exception: pass
    return l

def cabinet(M, loc=(5.0, -1.6), door_open=False):
    x, y = loc
    box('CabPad', (1.2, 0.9, 0.12), (x, y, 0.12), M['curb'])
    c = box('Cabinet', (0.95, 0.6, 1.45), (x, y, 0.9), M['cab'], bevel=0.02)
    dr = box('CabDoor', (0.9, 0.03, 1.38), (x, y - 0.31, 0.9), M['cab'], bevel=0.01)
    if door_open:
        dr.data.transform(__import__('mathutils').Matrix.Translation((0.45, 0, 0))); dr.location = (x - 0.45, y - 0.32, 0.9); dr.rotation_euler = (0, 0, math.radians(-115))
        # inside: racks with detector cards and a few small green LEDs
        box('Rack', (0.8, 0.05, 1.2), (x, y + 0.24, 0.9), M['black'])
        lm, ls = emit_mat('LED', (0.1, 1.0, 0.3), 6.0)
        for k in range(6):
            box('Card', (0.08, 0.3, 0.22), (x - 0.3 + k * 0.12, y + 0.05, 1.15), M['steel'])
            box('LED', (0.02, 0.01, 0.02), (x - 0.3 + k * 0.12, y - 0.11, 1.22), lm)
        box('Shelf', (0.86, 0.5, 0.03), (x, y, 0.62), M['steel'])
        box('Controller', (0.6, 0.36, 0.22), (x, y + 0.02, 0.76), M['black'])
        light('POINT', (x, y - 0.1, 1.5), 8, (0.9, 0.95, 1.0), 0.1)
    return c, dr

def loop_cuts(M, cx=LX, cy=LY, side=LS, lead=True, mat=None, grow=None, name='Cut', cw=CW):
    """Saw cuts of the loop square plus a lead-in cut to the curb. grow=(t0, t1): cuts grow one side after another."""
    mat = mat or M['seal']; h = side / 2; out = []
    # 4 sides as (start point, direction, length); corners overrun a little like a real saw cut
    segs = [((cx - h - 0.05, cy - h), (1, 0), side + 0.1), ((cx + h, cy - h - 0.05), (0, 1), side + 0.1),
            ((cx + h + 0.05, cy + h), (-1, 0), side + 0.1), ((cx - h, cy + h + 0.05), (0, -1), side + 0.1)]
    if lead: segs.append(((cx + h, cy), (1, 0), 3.7 - (cx + h) + 0.02))
    n = len(segs)
    for k, ((x0, y0), (dx, dy), L) in enumerate(segs):
        o = box(name, (1.0, cw, 0.004), (0, 0, 0), mat)
        o.data.transform(__import__('mathutils').Matrix.Translation((0.5, 0, 0)))
        o.location = (x0, y0, 0.0022); o.rotation_euler = (0, 0, math.atan2(dy, dx)); o.scale = (L, 1, 1)
        if grow:
            t0, t1 = grow; ts = t0 + (t1 - t0) * k / n; te = t0 + (t1 - t0) * (k + 1) / n
            key(o, 'scale', [(0, Vector((0.001, 1, 1))), (ts, Vector((0.001, 1, 1))), (te, Vector((L, 1, 1)))], interp='LINEAR')
        out.append(o)
    return out

def loop_glow(cx=LX, cy=LY, side=LS, col=(1.0, 0.55, 0.1), pts=((0, 0.0),), z=0.004, w=0.03, name='LoopGlow'):
    m, s = emit_mat(name, col, 0.0); h = side / 2
    for (x, y, sx, sy) in ((cx, cy - h, side, w), (cx, cy + h, side, w), (cx - h, cy, w, side), (cx + h, cy, w, side)):
        box(name, (sx, sy, 0.003), (x, y, z), m)
    key_socket(s, list(pts)); return s

def field(cx=LX, cy=LY, side=LS, col=(0.2, 0.75, 1.0), pts=((0, 0.0),), n=5, name='Field'):
    """Nested glowing rectangles above the loop: a stand-in for the magnetic field."""
    m, s = emit_mat(name, col, 0.0)
    try: m.blend_method = 'BLEND'
    except Exception: pass
    p = m.node_tree.nodes['Principled BSDF']; inp(p, 'Alpha').default_value = 0.7
    rigs = []
    for k in range(n):
        f = 1.0 - 0.15 * k; z = 0.08 + 0.17 * k; h = side * f / 2; ww = 0.018
        parts = [box(name, (side * f, ww, ww), (cx, cy - h, z), m), box(name, (side * f, ww, ww), (cx, cy + h, z), m),
                 box(name, (ww, side * f, ww), (cx - h, cy, z), m), box(name, (ww, side * f, ww), (cx + h, cy, z), m)]
        rigs += parts
    key_socket(s, list(pts)); return s, rigs

def car(loc, yaw=0.0, on=True, col=(0.05, 0.07, 0.12), strength=700):
    g = car_lights((0, 0, 0), on=on, strength=strength, color=col)
    rig = parent_all(g, 'Car'); rig.location = loc; rig.rotation_euler = (0, 0, yaw); return rig

def bicycle(M, loc=(0, 0, 0), yaw=0.0, col=(0.6, 0.05, 0.04)):
    """A simple road bike (wheels along local Y). Returns the root empty."""
    fm, _ = mat_simple('BikeFrame', col, 0.3, 0.4, coat=0.6)
    parts = []
    for y in (-0.52, 0.52):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.33, minor_radius=0.018, location=(0, y, 0.35), rotation=(0, math.radians(90), 0), major_segments=48, minor_segments=10)
        w = bpy.context.active_object; w.data.materials.append(M['rub']); bpy.ops.object.shade_smooth(); parts.append(w)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.008, location=(0, y, 0.35), rotation=(0, math.radians(90), 0), major_segments=48, minor_segments=6)
        r = bpy.context.active_object; r.data.materials.append(M['steel']); parts.append(r)
        parts.append(cyl('Hub', 0.03, 0.08, (0, y, 0.35), M['steel'], rot=(0, math.radians(90), 0), verts=16))
        for k in range(8):
            a = k * math.pi / 8
            parts.append(rod('Spoke', (0, y - 0.3 * math.cos(a), 0.35 - 0.3 * math.sin(a)), (0, y + 0.3 * math.cos(a), 0.35 + 0.3 * math.sin(a)), 0.003, M['steel'], 6))
    B = Vector((0, -0.05, 0.38)); S = Vector((0, -0.18, 0.9)); Hd = Vector((0, 0.42, 0.88)); RW = Vector((0, -0.52, 0.35)); FW = Vector((0, 0.52, 0.35))
    for p, q in ((B, S), (S, Hd), (B, Hd - Vector((0, 0.04, 0.12))), (B, RW), (S, RW), (Hd, FW)):
        parts.append(rod('Tube', p, q, 0.017, fm))
    parts.append(box('Saddle', (0.08, 0.24, 0.04), (0, -0.2, 0.95), M['black'], bevel=0.015))
    parts.append(rod('Bar', (-0.21, 0.43, 0.95), (0.21, 0.43, 0.95), 0.013, M['black']))
    parts.append(rod('Stem', Hd, (0, 0.43, 0.95), 0.014, M['black']))
    parts.append(cyl('Crank', 0.1, 0.02, B + Vector((0.06, 0, 0)), M['steel'], rot=(0, math.radians(90), 0), verts=24))
    root = parent_all(parts, 'Bike'); root.location = loc; root.rotation_euler = (0, 0, yaw); return root

def bike_symbol(M, loc=(LX, LY), t_pop=None, scale=1.0):
    """Painted bike detector marking: a bicycle pictogram with a bar, flat on the asphalt (wheels along Y)."""
    x0, y0 = loc; s = scale; parts = []
    for y in (-0.42, 0.42):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.28 * s, minor_radius=0.035 * s, location=(x0, y0 + y * s, 0.004), major_segments=48, minor_segments=6)
        w = bpy.context.active_object; w.scale = (1, 1, 0.08); w.data.materials.append(M['white']); parts.append(w)
    pts = [((0, -0.42), (0, -0.02)), ((0, -0.02), (0, 0.28)), ((0, -0.42), (0, -0.12)), ((0, 0.28), (0, 0.42)), ((-0.15, 0.32), (0.15, 0.32)),
           ((-0.08, -0.12), (0.08, -0.12))]
    pts = [((0, -0.42), (-0.0, -0.05)), ((0, -0.05), (0.0, 0.3)), ((0, 0.3), (0, 0.42))]
    for (a, b) in pts:
        a3 = (x0 + a[0] * s, y0 + a[1] * s, 0.004); b3 = (x0 + b[0] * s, y0 + b[1] * s, 0.004)
        r = rod('SymTube', a3, b3, 0.035 * s, M['white']); r.scale = (1, 0.08, 1) if False else r.scale; parts.append(r)
    box('SymSeat', (0.22 * s, 0.07 * s, 0.004), (x0, y0 - 0.1 * s, 0.004), M['white'])
    box('SymBar', (0.3 * s, 0.07 * s, 0.004), (x0, y0 + 0.33 * s, 0.004), M['white'])
    bar = box('SymLine', (0.09 * s, 1.5 * s, 0.004), (x0 + 0.48 * s, y0, 0.004), M['white'])
    bar2 = box('SymLine', (0.09 * s, 1.5 * s, 0.004), (x0 - 0.48 * s, y0, 0.004), M['white'])
    allp = parts + [bar, bar2] + [o for o in bpy.data.objects if o.name.startswith(('SymSeat', 'SymBar'))]
    for o in parts:
        if o.name.startswith('SymTube'): o.scale = (1, 1, 1); o.location.z = 0.0
    root = bpy.data.objects.new('Symbol', None); link(root); root.location = (x0, y0, 0); bpy.context.view_layer.update()
    for o in allp:
        o.parent = root; o.matrix_parent_inverse = root.matrix_world.inverted()
    if t_pop is not None:
        key(root, 'scale', [(0, Vector((0.001, 0.001, 1))), (t_pop, Vector((0.001, 0.001, 1))), (t_pop + 0.35, Vector((1, 1, 1)))])
    return root

def saw(M, loc=(0, 0, 0), yaw=0.0):
    """Walk-behind pavement saw: red engine box on a cart, a big blade disc at the front, handlebars at the back."""
    rm, _ = mat_simple('SawRed', (0.55, 0.05, 0.03), 0.35, 0.2, coat=0.5)
    parts = [box('SawBody', (0.5, 0.75, 0.38), (0, 0, 0.5), rm, bevel=0.03), box('SawDeck', (0.55, 1.0, 0.06), (0, 0.05, 0.28), M['steel']),
             box('Engine', (0.36, 0.4, 0.3), (0, -0.1, 0.84), M['black'], bevel=0.03)]
    for (x, y) in ((-0.28, -0.35), (0.28, -0.35), (-0.28, 0.35), (0.28, 0.35)):
        parts.append(cyl('SawWheel', 0.1, 0.06, (x, y, 0.1), M['rub'], rot=(0, math.radians(90), 0), verts=24))
    parts.append(cyl('Blade', 0.3, 0.012, (0.31, 0.45, 0.25), M['galv'], rot=(0, math.radians(90), 0), verts=64))
    parts.append(box('BladeGuard', (0.06, 0.62, 0.32), (0.31, 0.45, 0.42), rm, bevel=0.02))
    parts.append(rod('Handle', (-0.22, -0.4, 0.4), (-0.22, -1.05, 0.95), 0.02, M['steel']))
    parts.append(rod('Handle', (0.22, -0.4, 0.4), (0.22, -1.05, 0.95), 0.02, M['steel']))
    parts.append(rod('Grip', (-0.26, -1.05, 0.95), (0.26, -1.05, 0.95), 0.022, M['black']))
    root = parent_all(parts, 'Saw'); root.location = loc; root.rotation_euler = (0, 0, yaw); return root

def wet_puddles():
    pm, _ = mat_simple('Puddle', (0.02, 0.025, 0.03), 0.03, coat=1.0)
    for (x, y, sx, sy) in ((1.2, -6.0, 1.6, 2.4), (2.6, -9.5, 1.2, 1.4), (-1.5, -4.0, 2.0, 1.2)):
        plane('Puddle', sx, sy, (x, y, 0.0015), pm)

# ================================================================ shots
def S00(a, b):  # hook: night, wet asphalt; a car stops at the red; the square saw-cut under it glows orange
    sc = new_scene(a, b); d = dur(a, b); M = mats(night=True)
    world_hdri(NIGHT, 0.35, 1.0, 'night')
    intersection(M, lamps=True); wet_puddles(); S = signals(M, 'red'); red_glow()
    loop_cuts(M)
    loop_glow(pts=((0, 0.0), (1.3, 0.0), (1.9, 9.0), (d, 9.0)))
    rig = car((LX, LY - 9.0, 0), on=True)
    key(rig, 'location', [(0, Vector((LX, LY - 9.0, 0))), (1.4, Vector((LX, LY + 0.35, 0))), (d, Vector((LX, LY + 0.4, 0)))])
    camera([(0, (3.1, LY - 4.6, 0.35), (LX, LY + 0.4, 0.25)), (d, (3.3, LY - 3.4, 0.3), (LX, LY + 0.4, 0.15))], lens=24, fstop=4)

def S01(a, b):  # timer: night, empty cross street, a driver waits by his car at the red, nobody coming
    sc = new_scene(a, b); d = dur(a, b); M = mats(night=True)
    world_hdri(NIGHT, 0.35, 1.0, 'night')
    intersection(M, lamps=True); wet_puddles(); S = signals(M, 'red'); red_glow()
    loop_cuts(M)
    rig = car((LX, LY + 0.4, 0), on=True)
    arm = person_at('Driver', (3.15, LY + 1.3, 0.0), (1.85, 0.9, 5.3), outfit='casual')
    pose(arm, 0.0, STANCES['relax']); look(arm, 0.0, -18); look(arm, d, -22)
    camera([(0, (2.2, LY - 3.2, 1.55), (2.2, 1.0, 2.0)), (d, (2.5, LY - 2.6, 1.5), (2.2, 1.0, 2.1))], lens=26, fstop=3.5)

def S02(a, b):  # close-up: the red signal head against a dusk sky, slow push. It has no eyes.
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DUSK, 0.6, 2.2, 'dusk'); sun(1.0, 4, 235, (1, 0.6, 0.4), 2)
    intersection(M, lamps=False); S = signals(M, 'red'); red_glow((1.85, 0.5, 5.6), 25)
    camera([(0, (1.0, -3.2, 4.3), (1.85, 0.9, 5.35)), (d, (1.25, -2.2, 4.6), (1.85, 0.9, 5.35))], lens=40, fstop=2.8)

def S03(a, b):  # day: a road worker pushes a pavement saw; the square groove appears behind the blade
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DAY, 0.8, 2.2, 'day'); sun(2.2, 38, 210, (1, 0.94, 0.84), 1.2)
    intersection(M); S = signals(M, 'red')
    h = LS / 2
    loop_cuts(M, mat=M['groove'], lead=False, cw=0.03)   # the square is (almost) done
    # the last (4th) side is being cut now: the saw moves along -Y on the left side x = LX - h
    o = box('CutNow', (0.032, 1.0, 0.0045), (0, 0, 0), M['groove'])
    o.data.transform(__import__('mathutils').Matrix.Translation((0, -0.5, 0)))
    y0 = LY + h + 0.05; L = LS + 0.1; o.location = (LX - h, y0, 0.0024)
    key(o, 'scale', [(0, Vector((1, 0.001, 1))), (d, Vector((1, L * 0.8, 1)))], interp='LINEAR')
    s = saw(M, (LX - h - 0.31, y0 - 0.45, 0), yaw=math.radians(180))
    key(s, 'location', [(0, Vector((LX - h - 0.31, y0 + 0.45, 0))), (d, Vector((LX - h - 0.31, y0 + 0.45 - L * 0.8, 0)))], interp='LINEAR')
    arm = person_at('Worker', (LX - h - 0.31, y0 + 0.45 + 1.4, 0), (LX - h - 0.31, y0 - 3, 0), outfit='worker')
    if arm:
        key(arm, 'location', [(0, Vector((LX - h - 0.31, y0 + 0.45 + 1.25, 0))), (d, Vector((LX - h - 0.31, y0 + 0.45 + 1.25 - L * 0.8, 0)))], interp='LINEAR')
        PUSH = {'spine02': (14, 0, 0), 'upperarm01.L': (30, 0, -38), 'upperarm01.R': (30, 0, 38), 'lowerarm01.L': (20, 0, 0), 'lowerarm01.R': (20, 0, 0)}
        pose(arm, 0.0, PUSH); look(arm, 0.0, 20); pose(arm, d, PUSH)
    cm, _ = mat_simple('Cone', (0.9, 0.25, 0.02), 0.5)
    for (x, y) in ((3.3, LY - 3), (3.3, LY + 2.5), (0.4, LY - 3)):
        c = cyl('Cone', 0.13, 0.7, (x, y, 0.35), cm, verts=24); c.scale = (1, 1, 1)
    dm, _ = mat_simple('Slurry', (0.55, 0.55, 0.53), 0.9)
    random.seed(4)
    for i in range(40):   # wet grey slurry spray off the blade
        t0 = random.uniform(0, d - 0.4); yy = y0 - L * 0.8 * t0 / d
        p0 = Vector((LX - h, yy, 0.05)); v = Vector((random.uniform(-0.4, 0.4), random.uniform(-1.2, -0.4), random.uniform(0.3, 0.9)))
        dr = sphere('Slurry', random.uniform(0.008, 0.016), p0, dm, sub=1)
        key(dr, 'location', [(t0, p0), (t0 + 0.35, p0 + v * 0.35 + Vector((0, 0, -0.3)))], interp='LINEAR')
        key(dr, 'scale', [(t0 - 0.02, Vector((0.001,) * 3)), (t0, Vector((1, 1, 1))), (t0 + 0.33, Vector((1, 1, 1))), (t0 + 0.36, Vector((0.001,) * 3))])
    camera([(0, (LX + 2.0, LY - 2.4, 2.0), (LX - 0.3, LY + 0.3, 0.2)), (d, (LX + 1.8, LY - 2.6, 1.85), (LX - 0.4, LY + 0.0, 0.2))], lens=24, fstop=5)

def S04(a, b):  # macro: three turns of copper wire drop into the groove, then black sealant fills the cut flush
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(OVC, 0.8, 0.5, 'overcast'); sun(1.8, 40, 200, (1, 0.96, 0.9), 2)
    G = 0.06; Lg = 4.0
    for sx in (-1, 1):   # asphalt on both sides of the saw cut
        box('Slab', (2.0, Lg, 0.09), (sx * (1.0 + G / 2), 0, -0.045), M['asph'])
    gm, _ = mat_simple('GrooveIn', (0.06, 0.06, 0.06), 0.95)
    box('GrooveFloor', (G, Lg, 0.01), (0, 0, -0.085), gm)
    for k in range(3):   # three turns of wire, one on top of the other
        z = -0.073 + k * 0.012; t0 = 0.3 + 0.35 * k
        w = rod('Wire', (0, -Lg / 2, z), (0, Lg / 2, z), 0.0058, M['copper'], 16)
        key(w, 'location', [(0, Vector((0, 0, z + 0.3))), (t0, Vector((0, 0, z + 0.3))), (t0 + 0.45, Vector((0, 0, z)))])
    sl = box('Seal', (G - 0.002, Lg, 0.085), (0, 0, 0), M['seal'])
    sl.data.transform(__import__('mathutils').Matrix.Translation((0, 0, 0.0425)))
    key(sl, 'location', [(0, Vector((0, 0, -0.175))), (2.2, Vector((0, 0, -0.175))), (3.0, Vector((0, 0, -0.084)))])
    light('AREA', (-0.4, -0.3, 0.9), 40, (1, 0.97, 0.92), 1.0, rot=(math.radians(25), math.radians(-20), 0))
    light('AREA', (0.0, 0.1, 0.6), 30, (1, 0.97, 0.92), 0.6, rot=(0, 0, 0))
    camera([(0, (0.1, -0.3, 0.34), (0.0, 0.12, -0.06)), (d, (0.08, -0.24, 0.3), (0.0, 0.14, -0.06))], lens=38, fstop=4.5)

def S05(a, b):  # dusk: worker at the open roadside cabinet points; cyan field rings rise and pulse over the loop
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DUSK, 0.55, 2.2, 'dusk'); sun(1.2, 5, 235, (1, 0.62, 0.42), 2)
    intersection(M, lamps=True); S = signals(M, 'red')
    loop_cuts(M)
    cabinet(M, (5.0, LY), door_open=True)
    pts = [(0, 0.0), (0.8, 0.0), (1.2, 4.0)] + [(1.2 + 0.25 * k, 6.0 if k % 2 else 3.0) for k in range(1, int((d - 1.2) / 0.25))]
    field(pts=pts)
    loop_glow(col=(0.2, 0.75, 1.0), pts=((0, 0.0), (0.8, 0.0), (1.1, 6.0), (d, 6.0)))
    # glowing lead-in from the cabinet under the sidewalk to the loop
    m, s = emit_mat('Lead', (0.2, 0.75, 1.0), 0.0)
    box('LeadIn', (5.0 - (LX + LS / 2), 0.025, 0.004), ((5.0 + LX + LS / 2) / 2, LY, 0.128 if False else 0.005), m)
    key_socket(s, [(0, 0.0), (0.3, 0.0), (0.8, 5.0), (d, 5.0)])
    arm = person_at('Tech', (5.65, LY - 0.9, 0.12), (LX, LY, 0.0), outfit='worker')
    pose(arm, 0.0, STANCES['relax']); look(arm, 0.0, 15); pose(arm, 0.5, STANCES['relax']); pose(arm, 1.3, STANCES['point_r']); pose(arm, d, STANCES['point_r'])
    camera([(0, (1.2, LY - 5.6, 1.8), (3.7, LY + 0.1, 0.55)), (d, (1.5, LY - 5.1, 1.7), (3.8, LY + 0.1, 0.55))], lens=22, fstop=5)

def S06(a, b):  # dusk: the car rolls onto the loop; the cyan field squashes and flashes yellow
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DUSK, 0.5, 2.2, 'dusk'); sun(1.0, 4, 235, (1, 0.6, 0.4), 2)
    intersection(M, lamps=True); S = signals(M, 'red'); red_glow()
    loop_cuts(M)
    T = 1.7
    s1, rigs = field(pts=[(0, 4.0), (T - 0.3, 4.0), (T, 0.0), (d, 0.0)])
    s2, rigs2 = field(col=(1.0, 0.75, 0.1), pts=[(0, 0.0), (T - 0.2, 0.0), (T + 0.2, 7.0), (d, 5.0)], n=3, name='FieldHit')
    for o in rigs2: o.scale = (1, 1, 1); o.location.z *= 0.45
    loop_glow(col=(1.0, 0.75, 0.1), pts=((0, 0.0), (T, 0.0), (T + 0.2, 8.0), (d, 8.0)))
    rig = car((LX, LY - 8.0, 0), on=True, col=(0.25, 0.27, 0.3))
    key(rig, 'location', [(0, Vector((LX, LY - 8.0, 0))), (T + 0.2, Vector((LX, LY + 0.2, 0))), (d, Vector((LX, LY + 0.3, 0)))])
    camera([(0, (-1.3, LY - 3.8, 1.0), (LX, LY - 0.4, 0.3)), (d, (-1.1, LY - 3.2, 0.95), (LX, LY + 0.1, 0.35))], lens=24, fstop=4.5)

def S07(a, b):  # question: night, empty intersection, the driver leans by his car under the red, camera orbits slowly
    sc = new_scene(a, b); d = dur(a, b); M = mats(night=True)
    world_hdri(NIGHT, 0.35, 1.0, 'night')
    intersection(M, lamps=True); wet_puddles(); S = signals(M, 'red'); red_glow()
    loop_cuts(M)
    rig = car((LX, LY + 0.4, 0), on=True, col=(0.25, 0.06, 0.05))
    arm = person_at('Driver', (3.05, LY + 0.9, 0.0), (LX, 12.0, 1.6), outfit='casual')
    pose(arm, 0.0, STANCES['relax']); look(arm, 0.0, -5); look(arm, d * 0.5, -12); look(arm, d, -5)
    camera([(0, (5.6, LY - 2.4, 1.3), (2.6, LY + 1.2, 1.0)), (d, (5.4, LY - 0.6, 1.3), (2.6, LY + 1.4, 1.0))], lens=26, fstop=3.2)

def S08(a, b):  # the signal flips red -> green, then the car pulls away across the loop
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DUSK, 0.5, 2.2, 'dusk'); sun(1.0, 4, 235, (1, 0.6, 0.4), 2)
    intersection(M, lamps=True); S = signals(M, 'red')
    loop_cuts(M)
    tg = min(2.7, d - 1.0)
    set_state(S, tg)
    rl = red_glow(); key_light(rl.data, 'energy', [(0, 60), (tg, 60), (tg + 0.08, 0)])
    gl = light('POINT', (1.85, 0.6, 4.75), 0, (0.1, 1.0, 0.45), 0.2); key_light(gl.data, 'energy', [(0, 0), (tg, 0), (tg + 0.08, 60)])
    loop_glow(col=(1.0, 0.75, 0.1), pts=((0, 8.0), (d, 8.0)))
    rig = car((LX, LY + 0.3, 0), on=True, col=(0.25, 0.27, 0.3))
    key(rig, 'location', [(0, Vector((LX, LY + 0.3, 0))), (tg + 0.3, Vector((LX, LY + 0.3, 0))), (d, Vector((LX, LY + 0.3 + 1.6 * (d - tg - 0.3), 0)))])
    camera([(0, (3.0, LY - 6.5, 1.2), (2.0, 0.9, 4.6)), (tg, (2.9, LY - 6.2, 1.2), (2.0, 0.9, 4.5)), (d, (2.6, LY - 6.0, 1.1), (1.9, 0.0, 1.5))], lens=26, fstop=None)

def S09(a, b):  # day: a cyclist stands with her bike on the loop; the loop stays dark; the light stays red
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DAY, 0.8, 2.2, 'day'); sun(2.2, 38, 210, (1, 0.94, 0.84), 1.2)
    intersection(M); S = signals(M, 'red')
    loop_cuts(M)
    field(col=(0.2, 0.75, 1.0), pts=((0, 2.5), (d, 2.5)), n=3)
    bk = bicycle(M, (LX + 0.25, LY + 0.2, 0))
    arm = person_at('Cyclist', (LX + 0.75, LY + 0.1, 0.0), (LX, 3.0, 2.5), outfit='casual')
    pose(arm, 0.0, STANCES['relax']); look(arm, 0.0, -10); look(arm, d, -16)
    camera([(0, (LX + 2.8, LY - 3.2, 1.3), (LX + 0.3, LY + 0.3, 0.7)), (d, (LX + 2.5, LY - 2.8, 1.25), (LX + 0.3, LY + 0.3, 0.7))], lens=28, fstop=3.5)

def S10(a, b):  # the white bike symbol is painted over the cut; a cyclist walks her bike onto it; the loop lights up
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DAY, 0.8, 2.2, 'day'); sun(2.2, 38, 210, (1, 0.94, 0.84), 1.2)
    intersection(M); S = signals(M, 'red')
    loop_cuts(M)
    XS = LX - LS / 2 + 0.02
    sym = bike_symbol(M, (XS, LY), t_pop=0.6, scale=0.8)
    loop_glow(col=(1.0, 0.75, 0.1), pts=((0, 0.0), (3.4, 0.0), (3.7, 8.0), (d, 8.0)))
    y_s = LY - 3.2; t1, t2 = 1.3, 3.4
    bk = bicycle(M, (XS, y_s, 0))
    key(bk, 'location', [(0, Vector((XS, y_s, 0))), (t1, Vector((XS, y_s, 0))), (t2, Vector((XS, LY + 0.05, 0))), (d, Vector((XS, LY + 0.05, 0)))])
    arm = person_at('Cyclist', (XS + 0.5, y_s - 0.15, 0.0), (XS + 0.5, 10.0, 0.0), outfit='casual')
    if arm:
        key(arm, 'location', [(0, Vector((XS + 0.5, y_s - 0.15, 0))), (t1, Vector((XS + 0.5, y_s - 0.15, 0))), (t2, Vector((XS + 0.5, LY - 0.1, 0))), (d, Vector((XS + 0.5, LY - 0.1, 0)))])
        pose(arm, 0.0, STANCES['relax']); walk(arm, t1, t2 - 0.3, step=0.5); pose(arm, t2, STANCES['relax']); look(arm, t2 + 0.3, -15)
    camera([(0, (XS + 1.9, LY + 3.6, 2.3), (XS - 0.1, LY - 0.6, 0.2)), (d, (XS + 1.7, LY + 3.3, 2.1), (XS - 0.1, LY - 0.5, 0.25))], lens=26, fstop=None)

def S11(a, b):  # finale: low dolly over the square cuts at the stop line, in every lane; dusk, loops glow one by one
    sc = new_scene(a, b); d = dur(a, b); M = mats()
    world_hdri(DUSK, 0.6, 2.2, 'dusk'); sun(1.2, 5, 235, (1, 0.62, 0.42), 2)
    intersection(M, lamps=True); S = signals(M, 'red')
    for k, x in enumerate((LX, -LX)):
        loop_cuts(M, cx=x, cy=LY if x > 0 else 3.0 - LY + 8.0, lead=(x > 0), name='Cut%d' % k)
    loop_cuts(M, cx=LX, cy=LY - 6.0, lead=True, name='Cut2')
    loop_glow(col=(1.0, 0.75, 0.1), pts=((0, 0.0), (1.0, 0.0), (1.3, 7.0), (d, 7.0)))
    loop_glow(cy=LY - 6.0, col=(1.0, 0.75, 0.1), pts=((0, 0.0), (1.8, 0.0), (2.1, 7.0), (d, 7.0)), name='LoopGlow2')
    rig = car((-LX, 16.0, 0), yaw=math.radians(180), on=True, col=(0.3, 0.3, 0.32))
    key(rig, 'location', [(0, Vector((-LX, 22.0, 0))), (d, Vector((-LX, 22.0 - 5.0 * d, 0)))], interp='LINEAR')
    camera([(0, (LX + 0.6, LY - 8.5, 0.45), (LX, LY - 3.0, 0.0)), (d, (LX + 0.3, LY - 3.6, 1.3), (LX - 0.2, LY + 2.5, 1.6))], lens=24, fstop=None)

SHOTS = [S00, S01, S02, S03, S04, S05, S06, S07, S08, S09, S10, S11]
