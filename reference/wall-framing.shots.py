# Shots for "A 2x4 Isn't Two Inches by Four Inches" (how a house wall is framed). One function per line.
# Z up, metres. A wall runs along X, its depth along Y (outside face at -Y), bottom of the bottom plate at z=0 (the deck).
# Person faces -Y at rot_z=0. t = seconds from the shot start.
import bmesh

def dur(a, b): return (b - a) / FPS
IN = 0.0254
T = 1.5 * IN; DP = 3.5 * IN          # dressed 2x4: 1.5 x 3.5 in
S16 = 16 * IN                         # stud spacing, on center
H = 2.46                              # wall height (bottom plate + studs + 2 top plates)
HS = H - 3 * T                        # stud length
ST = 0.012                            # plywood sheathing thickness
GZ = -0.55                            # ground level (deck sits on a short concrete foundation)
HW, HD = 8.0, 6.0                     # house footprint

def upd(): bpy.context.view_layer.update()
def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); link(e); e.location = loc; upd(); return e
def adopt(o, p):
    upd(); o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted(); return o
def hide(o, t0=None, t1=None):
    """visible only between t0 and t1 (shot time)"""
    pts = [(0, True)] if t0 is not None and t0 > 0 else [(0, False)]
    if t0 is not None and t0 > 0: pts.append((t0, False))
    if t1 is not None: pts.append((t1, True))
    for t, v in pts:
        o.hide_render = v; o.keyframe_insert('hide_render', frame=F(t))
        o.hide_viewport = v; o.keyframe_insert('hide_viewport', frame=F(t))
    ad = o.animation_data
    if ad and ad.action:
        for fc in fcurves_of(ad.action):
            if fc.data_path.startswith('hide'):
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def mesh_obj(name, verts, faces, mats):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o)
    for m in mats: o.data.materials.append(m)
    return o

def rod(name, p0, p1, r, mat, verts=12):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    o = cyl(name, r, d.length, (p0 + p1) / 2, mat, verts=verts)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o

def arrow(name, p, dirv, length, mat, r=0.035):
    p = Vector(p); dv = Vector(dirv).normalized(); tip = p + dv * length
    a = rod(name, p, tip - dv * 0.14, r, mat)
    bpy.ops.mesh.primitive_cone_add(radius1=r * 2.6, radius2=0, depth=0.16, location=tip - dv * 0.08, vertices=16)
    c = bpy.context.active_object; c.data.materials.append(mat); c.rotation_euler = dv.to_track_quat('Z', 'Y').to_euler()
    return [a, c]

def grow(objs, t0, dt=0.35):
    for o in objs:
        key(o, 'scale', [(0, Vector((0.001, 0.001, 0.001))), (max(0.0, t0), Vector((0.001, 0.001, 0.001))), (t0 + dt, Vector((1, 1, 1)))])

def frame_rect(name, cx, cz, w, h, y, r, mat):
    """glowing rectangle outline in the XZ plane at depth y"""
    out = []
    for (x0, z0, x1, z1) in ((cx - w / 2, cz - h / 2, cx + w / 2, cz - h / 2), (cx + w / 2, cz - h / 2, cx + w / 2, cz + h / 2),
                             (cx + w / 2, cz + h / 2, cx - w / 2, cz + h / 2), (cx - w / 2, cz + h / 2, cx - w / 2, cz - h / 2)):
        out.append(rod(name, (x0, y, z0), (x1, y, z1), r, mat, verts=8))
    for (x, z) in ((cx - w / 2, cz - h / 2), (cx + w / 2, cz - h / 2), (cx + w / 2, cz + h / 2), (cx - w / 2, cz + h / 2)):
        out.append(sphere(name + 'C', r, (x, y, z), mat, sub=1))
    return out

def bar_mesh(name, sx, sy, h, mat, nz=24, z0=0.0):
    """vertical bar with nz segments (for bending with a shape key)"""
    V = []
    for k in range(nz + 1):
        z = z0 + h * k / nz
        V += [(-sx / 2, -sy / 2, z), (sx / 2, -sy / 2, z), (sx / 2, sy / 2, z), (-sx / 2, sy / 2, z)]
    Fc = [(0, 3, 2, 1), (4 * nz, 4 * nz + 1, 4 * nz + 2, 4 * nz + 3)]
    for k in range(nz):
        b = 4 * k
        for j in range(4):
            Fc.append((b + j, b + (j + 1) % 4, b + 4 + (j + 1) % 4, b + 4 + j))
    return mesh_obj(name, V, Fc, [mat])

# ---------------------------------------------------------------- materials
def mats():
    M = {}
    M['dirt'] = mat_textured('Dirt', ['brown_mud_02'], 0.5, (0.25, 0.18, 0.12), rough=(0.7, 0.95), tint=(0.85, 0.75, 0.62))[0]
    M['gravel'] = mat_textured('Gravel', ['gravel_floor_02'], 0.7, (0.4, 0.38, 0.35), rough=(0.7, 0.95))[0]
    M['conc'] = mat_textured('Concrete', ['concrete_floor_worn_001'], 0.9, (0.55, 0.55, 0.53), rough=(0.7, 0.95))[0]
    M['lumber'] = mat_textured('Lumber', ['plywood'], 1.6, (0.78, 0.62, 0.42), rough=(0.6, 0.85), tint=(1.1, 0.95, 0.72))[0]
    M['lumber2'] = mat_textured('Lumber2', ['plywood'], 1.3, (0.74, 0.58, 0.4), rough=(0.6, 0.85), tint=(1.0, 0.84, 0.62))[0]
    M['rough'] = mat_textured('RoughSawn', ['rough_wood'], 2.2, (0.55, 0.42, 0.3), rough=(0.8, 1.0), tint=(1.0, 0.82, 0.6), bump=1.0)[0]
    M['ply'] = mat_textured('Plywood', ['plywood'], 0.9, (0.72, 0.56, 0.38), rough=(0.6, 0.85), tint=(1.0, 0.9, 0.75))[0]
    M['deck'] = mat_textured('Deck', ['plywood'], 0.9, (0.66, 0.52, 0.36), rough=(0.6, 0.85), tint=(0.9, 0.82, 0.7))[0]
    M['seam'] = mat_simple('Seam', (0.12, 0.08, 0.05), 0.8)[0]
    M['grass'] = mat_textured('Lawn', ['sparse_grass'], 0.4, (0.15, 0.25, 0.08), rough=(0.85, 1.0), bump=0.8)[0]
    M['studio'] = mat_simple('StudioFloor', (0.045, 0.045, 0.05), 0.55)[0]
    M['bench'] = mat_textured('Bench', ['rough_wood'], 0.6, (0.3, 0.22, 0.15), rough=(0.6, 0.9), tint=(0.55, 0.45, 0.36))[0]
    M['steel'] = mat_simple('Steel', (0.62, 0.63, 0.64), 0.32, 1.0)[0]
    M['block'] = mat_textured('Block', ['concrete_floor_worn_001'], 2.0, (0.5, 0.5, 0.48), rough=(0.8, 1.0), tint=(0.8, 0.8, 0.78))[0]
    M['shave'] = mat_simple('Shaving', (0.85, 0.7, 0.48), 0.6, sss=0.2)[0]
    M['dust'] = mat_simple('Sawdust', (0.7, 0.56, 0.38), 0.9)[0]
    M['red'] = mat_emit('Push', (1.0, 0.12, 0.05), 6.0)[0]
    M['glow'] = mat_emit('Glow', (1.0, 0.78, 0.2), 9.0)[0]
    M['air'] = mat_emit('Air', (0.55, 0.85, 1.0), 10.0)[0]
    return M

# ---------------------------------------------------------------- lighting / site
def day(rot=30, e=2.2, elev=38, azim=150):
    world_hdri('kloofendal_48d_partly_cloudy_puresky', 0.8, math.radians(rot)); return sun(e, elev, azim)
def golden(rot=200, e=1.8, elev=12, azim=210):
    world_hdri('qwantani_dusk_2_puresky', 0.8, math.radians(rot)); return sun(e, elev, azim, color=(1, 0.78, 0.55))
def studio_lights(key_e=500, rim_e=300, c=(0, 0, 0)):
    k = light('AREA', (c[0] - 1.2, c[1] - 1.6, c[2] + 1.4), key_e, (1, 0.95, 0.88), 1.6); aim(k, c)
    r = light('AREA', (c[0] + 1.4, c[1] + 1.0, c[2] + 1.1), rim_e, (0.85, 0.9, 1.0), 1.2); aim(r, c)

def site(M, w=HW + 6, d=HD + 6):
    plane('Lawn', 200, 200, (0, 0, GZ - 0.04), M['grass'])
    plane('Ground', w + 10, d + 10, (0, 0, GZ), M['dirt'])
    box('Gravel', (HW + 1.6, HD + 1.6, 0.04), (0, 0, GZ + 0.01), M['gravel'])
    box('Foundation', (HW, HD, -GZ - 0.02), (0, 0, (GZ - 0.02) / 2), M['conc'])
    box('Deck', (HW, HD, 0.02), (0, 0, -0.01), M['deck'])
    x = -HW / 2 + 2.44
    while x < HW / 2 - 0.1: box('Seam', (0.004, HD, 0.001), (x, 0, 0.0002), M['seam']); x += 2.44
    y = -HD / 2 + 1.22
    while y < HD / 2 - 0.1: box('Seam', (HW, 0.004, 0.001), (0, y, 0.0002), M['seam']); y += 1.22

def lumber_pile(M, loc, n=12, rot=0.2, L=3.0):
    rig = empty('Pile', loc)
    for i in range(n):
        o = box('Stud', (L, DP, T), (0, (i % 4) * (DP + 0.003) - 0.14, 0.09 + T / 2 + (i // 4) * (T + 0.001)), M['lumber'])
        o.parent = rig
    for x in (-L / 2 + 0.3, 0, L / 2 - 0.3): box('Sticker', (0.08, 0.45, 0.09), (x, 0, 0.045), M['lumber2']).parent = rig
    rig.rotation_euler = (0, 0, rot)
    return rig

def layout(L):
    xs = [-L / 2 + T / 2]; k = 1
    while -L / 2 + k * S16 < L / 2 - 1.5 * T:
        xs.append(-L / 2 + k * S16); k += 1
    xs.append(L / 2 - T / 2); return xs

def rect_minus(r, h):
    """rectangle r (x0, z0, x1, z1) minus hole h -> list of rectangles"""
    x0, z0, x1, z1 = r; a0, b0, a1, b1 = h
    if a1 <= x0 or a0 >= x1 or b1 <= z0 or b0 >= z1: return [r]
    out = []
    if b0 > z0: out.append((x0, z0, x1, b0))
    if b1 < z1: out.append((x0, b1, x1, z1))
    za, zb = max(z0, b0), min(z1, b1)
    if a0 > x0: out.append((x0, za, a0, zb))
    if a1 < x1: out.append((a1, za, x1, zb))
    return out

def wall(M, L, opening=None, sheath=False, top=2, studs=True, mat=None):
    """Stud wall in local coords (along X, centred, outside face at -Y, z from 0). Parts are parented to the returned rig
    (at the origin, unrotated: move/rotate the rig afterwards). opening = (x0, x1, sill_z, head_z) rough opening."""
    m = mat or M['lumber']
    rig = empty('WallRig'); P = dict(rig=rig, studs=[], cut=[], kings=[], jacks=[], cripples=[], sheets=[], top=[])
    def add(o): o.parent = rig; return o
    P['bottom'] = add(box('BottomPlate', (L, DP, T), (0, 0, T / 2), m))
    for k in range(top):
        P['top'].append(add(box('TopPlate', (L, DP, T), (0, 0, H - T / 2 - k * T), M['lumber2'] if k else m)))
    hh = 9.25 * IN
    if studs:
        for x in layout(L):
            if opening and opening[0] - 2.6 * T < x < opening[1] + 2.6 * T:
                P['cut'].append(x); continue
            P['studs'].append(add(box('Stud', (T, DP, HS), (x, 0, T + HS / 2), m)))
    if opening:
        x0, x1, sz, hz = opening
        for x in (x0 - 1.5 * T, x1 + 1.5 * T):
            P['kings'].append(add(box('King', (T, DP, HS), (x, 0, T + HS / 2), m)))
        for x in (x0 - T / 2, x1 + T / 2):
            P['jacks'].append(add(box('Jack', (T, DP, hz - T), (x, 0, T + (hz - T) / 2), M['lumber2'])))
        P['header'] = add(box('Header', (x1 - x0 + 2 * T, DP, hh), (0.5 * (x0 + x1), 0, hz + hh / 2), M['lumber2']))
        P['sill'] = add(box('Sill', (x1 - x0, DP, T), (0.5 * (x0 + x1), 0, sz - T / 2), m))
        for x in P['cut']:
            if x0 < x < x1:
                P['cripples'].append(add(box('CrippleLow', (T, DP, sz - 2 * T), (x, 0, T + (sz - 2 * T) / 2), m)))
                top_c = H - 2 * T - (hz + hh)
                if top_c > 0.02: P['cripples'].append(add(box('CrippleHigh', (T, DP, top_c), (x, 0, hz + hh + top_c / 2), m)))
    if sheath:
        hole = (opening[0], opening[2], opening[1], opening[3]) if opening else None
        xa = -L / 2
        while xa < L / 2 - 0.01:
            xb = min(L / 2, xa + 1.22)
            rs = [(xa, 0.0, xb, H)]
            if hole: rs = rect_minus(rs[0], hole)
            for (a0, b0, a1, b1) in rs:
                P['sheets'].append(add(box('Sheet', (a1 - a0 - 0.003, ST, b1 - b0 - 0.003), ((a0 + a1) / 2, -DP / 2 - ST / 2, (b0 + b1) / 2), M['ply'])))
            xa = xb
    return P

def place(P, loc, rz=0.0):
    P['rig'].location = loc; P['rig'].rotation_euler = (0, 0, rz); upd(); return P

def house(M, sheath=(), openings=True):
    """4 walls on the deck. sheath = which walls get plywood ('f','b','l','r')."""
    o = openings
    W = {}
    W['f'] = place(wall(M, HW, (-1.9, -0.7, 0.95, 2.05) if o else None, 'f' in sheath), (0, -HD / 2 + DP / 2, 0), 0)
    W['b'] = place(wall(M, HW, (0.9, 2.1, 0.95, 2.05) if o else None, 'b' in sheath), (0, HD / 2 - DP / 2, 0), math.pi)
    W['l'] = place(wall(M, HD - 2 * DP, (-0.6, 0.6, 0.95, 2.05) if o else None, 'l' in sheath), (-HW / 2 + DP / 2, 0, 0), -math.pi / 2)
    W['r'] = place(wall(M, HD - 2 * DP, None, 'r' in sheath), (HW / 2 - DP / 2, 0, 0), math.pi / 2)
    return W

def person_at(name, loc, face_to, outfit='worker', stance='relax'):
    v = Vector(face_to) - Vector(loc); th = math.atan2(v.x, -v.y)
    return person(name, loc=loc, rot_z=th, outfit=outfit, stance=stance)

def end_stack(M, y_end, hero_mat=None, cols=3, rows=5, seed=1):
    """stack of flat 2x4s, ends facing -Y at y_end; returns the hero board (centre of the stack) centre (x, z)"""
    random.seed(seed); gap = 0.004
    for r in range(rows):
        for c in range(cols):
            x = (c - (cols - 1) / 2) * (DP + gap); z = 0.75 + T / 2 + r * (T + 0.002)
            dy = random.uniform(0.05, 0.14) if not (r == rows // 2 and c == cols // 2) else 0.0
            box('Stud', (DP, 3.0, T), (x, y_end + 1.5 + dy, z), M['lumber'] if (r + c) % 3 else M['lumber2'])
    box('Sticker', (0.6, 0.09, 0.75), (0, y_end + 0.5, 0.375), M['lumber2'])
    return 0.0, 0.75 + T / 2 + (rows // 2) * (T + 0.002)

# ================================================================ shots
def S00(a, b):  # hook: the end of a 2x4 in a lumber stack; a glowing 2 x 4 inch outline appears around it, bigger than the board
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(rot=40, e=2.0, elev=30, azim=200)
    site(M); house(M)
    rig = empty('StackRig', (1.2, -HD / 2 - 2.2, GZ))
    hx, hz = end_stack(M, 0.0)
    for o in [o for o in bpy.data.objects if o.parent is None and o.name.startswith(('Stud', 'Sticker'))]: o.parent = rig
    upd(); p = rig.matrix_world @ Vector((hx, 0, hz))
    out = frame_rect('Outline', p.x, p.z, 4 * IN, 2 * IN, p.y - 0.004, 0.0014, M['glow'])
    for o in out:
        key(o, 'scale', [(0, Vector((0.001, 0.001, 0.001))), (0.55, Vector((0.001, 0.001, 0.001))), (0.9, Vector((1, 1, 1)))])
    arm = person_at('Worker', (2.6, -HD / 2 + 0.9, 0), (1.2, -HD / 2 - 2.6, 0.8))
    pose(arm, 0.0, STANCES['relax'])
    cp = Vector((p.x - 0.08, p.y - 0.42, p.z + 0.035)); tg = Vector((p.x, p.y, p.z - 0.03))
    camera([(0, cp, tg), (d, cp + Vector((0.03, 0.09, -0.005)), tg)], lens=50, fstop=2.8)

def S01(a, b):  # the whole house frame, low wide, a worker walks along the deck past the studs
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(rot=40, e=2.2, elev=34, azim=210)
    site(M); house(M, sheath=('r',))
    lumber_pile(M, (-5.4, -4.6, GZ), rot=0.35)
    arm = person_at('Worker', (-2.6, -HD / 2 + 0.7, 0), (2.0, -HD / 2 + 0.7, 0))
    if arm:
        key(arm, 'location', [(0, Vector((-2.6, -HD / 2 + 0.7, 0))), (d, Vector((-1.2, -HD / 2 + 0.7, 0)))], interp='LINEAR')
        walk(arm, 0.0, d)
    camera([(0, (-6.2, -8.4, 0.5), (0.2, 0, 1.4)), (d, (-5.4, -8.6, 0.55), (0.4, 0, 1.4))], lens=22, fstop=10)

def S02(a, b):  # one bare stud standing alone; a stack of concrete blocks comes down on it and it bows sideways
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(rot=40, e=2.2, elev=34, azim=210)
    site(M)
    lumber_pile(M, (2.6, 1.6, 0), rot=1.2)
    box('Shoe', (0.1, 0.14, 0.05), (0, 0, 0.025), M['steel'])
    st = bar_mesh('Stud', T, DP, HS, M['lumber'], nz=30, z0=0.05)
    st.shape_key_add(name='Basis'); kb = st.shape_key_add(name='Bow', from_mix=False)
    for i, v in enumerate(st.data.vertices):
        z = v.co.z - 0.05; kb.data[i].co.x = v.co.x + 0.2 * math.sin(math.pi * z / HS); kb.data[i].co.z = v.co.z - 0.05 * z / HS
    t0, t1 = 1.1, 2.3
    for t, v in ((0, 0.0), (t1 - 0.25, 0.0), (t1 + 0.4, 1.0), (d, 1.0)):
        kb.value = v; kb.keyframe_insert('value', frame=F(t))
    ztop = 0.05 + HS
    wt = empty('Weight', (0, 0, ztop + 1.2))
    for k in range(3):
        o = box('Block', (0.4, 0.2, 0.2), (0, 0, 0.1 + k * 0.205), M['block'], bevel=0.004); adopt(o, wt)
    key(wt, 'location', [(0, Vector((0, 0, ztop + 1.2))), (t0, Vector((0, 0, ztop + 1.2))), (t1 - 0.25, Vector((0, 0, ztop + 0.01))),
                         (t1 + 0.4, Vector((0, 0, ztop - 0.04))), (d, Vector((0, 0, ztop - 0.04)))])
    arm = person_at('Worker', (0.95, 0.55, 0), (0, 0, 1.3))
    pose(arm, 0.0, STANCES['relax']); pose(arm, t1, STANCES['relax']); pose(arm, t1 + 0.7, STANCES['point_r'])
    camera([(0, (0.75, -3.3, 1.25), (0.2, 0, 1.3)), (d, (0.7, -3.05, 1.25), (0.2, 0, 1.3))], lens=30, fstop=5)

def S03(a, b):  # studs drop onto the bottom plate one by one, 16 in apart; a glowing bar marks the spacing
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(rot=40, e=2.2, elev=34, azim=210)
    site(M); lumber_pile(M, (-3.0, 1.4, 0), rot=0.1)
    P = place(wall(M, 4.88, top=0), (0, -1.0, 0))
    n = len(P['studs'])
    for i, o in enumerate(P['studs']):
        ti = 0.25 + i * (2.5 / n); p = o.location.copy()
        key(o, 'location', [(0, p + Vector((0, 0, 1.4))), (ti, p + Vector((0, 0, 1.4))), (ti + 0.22, p)], interp='LINEAR'); hide(o, ti - 0.02)
    x1, x2 = P['studs'][5].location.x, P['studs'][6].location.x
    g = [rod('Space', (x1 + T / 2, -1.0 - DP / 2 - 0.01, 1.3), (x2 - T / 2, -1.0 - DP / 2 - 0.01, 1.3), 0.008, M['glow'])]
    for x in (x1 + T / 2, x2 - T / 2): g.append(rod('Tick', (x, -1.0 - DP / 2 - 0.01, 1.22), (x, -1.0 - DP / 2 - 0.01, 1.38), 0.006, M['glow']))
    grow(g, 2.9, 0.3)
    arm = person_at('Worker', (2.9, -1.7, 0), (1.0, -1.0, 1.2))
    pose(arm, 0.0, STANCES['relax']); pose(arm, 2.6, STANCES['relax']); pose(arm, 3.2, STANCES['point_r'])
    camera([(0, (2.4, -4.9, 1.45), (-0.2, -1.0, 1.15)), (d, (2.0, -4.7, 1.45), (-0.2, -1.0, 1.15))], lens=26, fstop=8)

def S04(a, b):  # the bottom plate glows, then two top plates slam down onto the studs, making one wall
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(rot=40, e=2.2, elev=34, azim=210)
    site(M); lumber_pile(M, (-3.0, 1.4, 0), rot=0.1)
    P = place(wall(M, 4.88, top=2), (0, -1.0, 0))
    yf = -1.0 - DP / 2 - 0.006
    gb = [rod('GlowB', (-2.44, yf, T / 2), (2.44, yf, T / 2), 0.007, M['glow'])]
    key(gb[0], 'scale', [(0, Vector((0.001, 0.001, 0.001))), (0.2, Vector((0.001, 0.001, 0.001))), (0.5, Vector((1, 1, 1))), (1.2, Vector((1, 1, 1))), (1.4, Vector((0.001, 0.001, 0.001)))])
    for k, (o, td) in enumerate(zip(P['top'], (1.6, 2.3))):
        p = o.location.copy()
        key(o, 'location', [(0, p + Vector((0, 0, 1.0))), (td - 0.25, p + Vector((0, 0, 1.0))), (td, p)], interp='LINEAR'); hide(o, td - 0.27)
    gt = [rod('GlowT', (-2.44, yf, H - T), (2.44, yf, H - T), 0.007, M['glow'])]
    grow(gt, 2.7, 0.3)
    arm = person_at('Worker', (-2.9, -1.9, 0), (-1.0, -1.0, 1.6))
    pose(arm, 0.0, STANCES['relax']); pose(arm, 2.3, STANCES['relax']); pose(arm, 2.9, STANCES['point_r'])
    camera([(0, (-2.2, -5.4, 1.55), (0.2, -1.0, 1.25)), (d, (-1.8, -5.2, 1.6), (0.2, -1.0, 1.25))], lens=26, fstop=8)

def S05(a, b):  # a red arrow pushes the top of the bare frame sideways and it racks over into a parallelogram
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(rot=40, e=2.2, elev=34, azim=210)
    site(M); lumber_pile(M, (-3.0, 1.4, 0), rot=0.1)
    L = 4.88; yw = -1.0
    box('BottomPlate', (L, DP, T), (0, yw, T / 2), M['lumber'])
    top = empty('TopRig', (0, yw, 0))
    for k in range(2): adopt(box('TopPlate', (L, DP, T), (0, yw, H - T / 2 - k * T), M['lumber2'] if k else M['lumber']), top)
    t0, t1 = 1.0, 2.6; th = math.radians(24)
    for x in layout(L):
        pv = empty('StudPivot', (x, yw, T))
        adopt(box('Stud', (T, DP, HS), (x, yw, T + HS / 2), M['lumber']), pv)
        key(pv, 'rotation_euler', [(0, Vector((0, 0, 0))), (t0, Vector((0, 0, 0))), (t1, Vector((0, th, 0)))])
    key(top, 'location', [(0, Vector((0, yw, 0))), (t0, Vector((0, yw, 0))), (t1, Vector((HS * math.sin(th), yw, -HS * (1 - math.cos(th)))))])
    ar = arrow('Push', (-L / 2 - 1.2, yw - 0.1, H - 0.1), (1, 0, 0), 0.9, M['red'], r=0.04)
    ar_rig = empty('ArrowRig', (0, 0, 0))
    for o in ar: adopt(o, ar_rig)
    key(ar_rig, 'location', [(0, Vector((0, 0, 0))), (t0, Vector((0, 0, 0))), (t1, Vector((HS * math.sin(th), 0, -HS * (1 - math.cos(th)))))])
    grow(ar, 0.4, 0.3)
    arm = person_at('Worker', (3.6, -2.2, 0), (1.5, -1.0, 1.6))
    pose(arm, 0.0, STANCES['relax']); pose(arm, t1, STANCES['relax']); pose(arm, t1 + 0.7, STANCES['point_r'])
    camera([(0, (0.9, -6.6, 1.5), (0.3, -1.0, 1.2)), (d, (0.7, -6.3, 1.5), (0.3, -1.0, 1.2))], lens=24, fstop=9)

def S06(a, b):  # 4x8 plywood sheets slam onto the outside of the frame one after another; one sheet's outline glows
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(rot=40, e=2.2, elev=34, azim=210)
    site(M); lumber_pile(M, (-3.0, 1.4, 0), rot=0.1)
    P = place(wall(M, 4.88, sheath=True), (0, -1.0, 0))
    for i, o in enumerate(P['sheets']):
        ti = 0.4 + i * 0.5; p = o.location.copy()
        key(o, 'location', [(0, p + Vector((0, -0.9, 0))), (ti - 0.2, p + Vector((0, -0.9, 0))), (ti, p)], interp='LINEAR'); hide(o, ti - 0.22)
    sh = P['sheets'][1]; upd(); c = sh.matrix_world.translation
    g = frame_rect('SheetGlow', c.x, c.z, 1.22 - 0.02, H - 0.02, c.y - ST / 2 - 0.004, 0.008, M['glow'])
    grow(g, 2.7, 0.3)
    arm = person_at('Worker', (3.4, -2.3, 0), (1.0, -1.1, 1.4))
    pose(arm, 0.0, STANCES['relax']); pose(arm, 2.4, STANCES['relax']); pose(arm, 3.0, STANCES['point_r'])
    camera([(0, (2.6, -6.0, 1.5), (-0.3, -1.0, 1.2)), (d, (2.2, -5.8, 1.5), (-0.3, -1.0, 1.2))], lens=24, fstop=9)

def S07(a, b):  # the sheathed wall holds still while a red arrow pushes and blue wind streaks blow across it
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(rot=40, e=2.2, elev=34, azim=210)
    site(M); lumber_pile(M, (-3.0, 1.4, 0), rot=0.1)
    P = place(wall(M, 4.88, sheath=True), (0, -1.0, 0))
    ar = arrow('Push', (-2.44 - 1.1, -1.1, H - 0.1), (1, 0, 0), 0.9, M['red'], r=0.04)
    for o in ar:
        p = o.location.copy()
        key(o, 'location', [(0, p), (0.5, p + Vector((0.08, 0, 0))), (0.8, p), (1.3, p + Vector((0.08, 0, 0))), (1.6, p)])
    random.seed(4)
    for i in range(90):
        y = random.uniform(-2.6, -1.15); z = random.uniform(0.3, 2.6); tb = random.uniform(-1.0, d); Tt = 0.9
        o = sphere('Wind', 0.006, (-4.5, y, z), M['air'], sub=1); o.scale = (45, 1, 1)
        key(o, 'location', [(tb, Vector((-4.5, y, z))), (tb + Tt, Vector((4.5, y, z + random.uniform(-0.2, 0.3))))], interp='LINEAR')
        hide(o, max(0.0, tb) if tb > 0 else None, tb + Tt)
    arm = person_at('Worker', (3.3, -2.4, 0), (0.5, -1.1, 1.4))
    pose(arm, 0.0, STANCES['relax']); pose(arm, 1.2, {'neck01': (-6, 0, 0)})
    camera([(0, (-4.6, -4.4, 1.45), (0.4, -1.0, 1.25)), (d, (-4.3, -4.2, 1.45), (0.4, -1.0, 1.25))], lens=24, fstop=9)

def S08(a, b):  # inside view: a window hole is cut through three studs; the short pieces left above it sag, red arrows
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(rot=40, e=2.2, elev=34, azim=210)
    site(M); lumber_pile(M, (-3.0, 1.4, 0), rot=0.1)
    yw = -1.0; L = 4.88
    P = place(wall(M, L, top=2), (0, yw, 0))
    x0, x1, sz, hz = -0.62, 0.62, 0.95, 2.0
    tc = 0.7
    for x in layout(L):
        if not (x0 - 0.05 < x < x1 + 0.05): continue
        P['studs'] = [s for s in P['studs'] if abs(s.location.x - x) > 0.01]
        low = box('StudLow', (T, DP, sz - T), (x, yw, T + (sz - T) / 2), M['lumber'])
        mid = box('StudMid', (T, DP, hz - sz), (x, yw, sz + (hz - sz) / 2), M['lumber'])
        up = box('StudUp', (T, DP, H - 2 * T - hz), (x, yw, hz + (H - 2 * T - hz) / 2), M['lumber'])
        p = mid.location.copy()
        key(mid, 'location', [(0, p), (tc, p), (tc + 0.45, p + Vector((0, 0.6, -0.4)))])
        hide(mid, None, tc + 0.45)
        pu = up.location.copy()
        key(up, 'location', [(0, pu), (tc + 0.8, pu), (tc + 1.6, pu + Vector((0, 0, -0.06)))])
    for o in [o for o in bpy.data.objects if o.name.startswith('Stud') and o.parent and abs(o.location.x) < x1 + 0.05]:
        o.hide_render = True; o.hide_viewport = True
    for x in (-0.4, 0.0, 0.4):
        ar = arrow('Down', (x, yw + 0.12, H + 0.55), (0, 0, -1), 0.45, M['red'], r=0.025)
        grow(ar, tc + 1.0, 0.3)
    arm = person_at('Worker', (2.0, 0.6, 0), (0, yw, 2.0), outfit='worker')
    pose(arm, 0.0, STANCES['relax']); pose(arm, tc + 1.2, STANCES['relax']); pose(arm, tc + 1.9, STANCES['point_r'])
    camera([(0, (1.5, 2.6, 1.6), (0.0, yw, 1.55)), (d, (1.3, 2.4, 1.6), (0.0, yw, 1.55))], lens=26, fstop=8)

def S09(a, b):  # the header drops in over the hole, jack studs slide up under its ends, then the load path glows
    sc = new_scene(a, b); d = dur(a, b); M = mats(); day(rot=40, e=2.2, elev=34, azim=210)
    site(M); lumber_pile(M, (-3.0, 1.4, 0), rot=0.1)
    yw = -1.0; op = (-0.62, 0.62, 0.95, 2.0)
    P = place(wall(M, 4.88, op, top=2), (0, yw, 0))
    th, tj, tc, tg = 1.0, 1.7, 2.4, 3.2
    hdr = P['header']; p = hdr.location.copy()
    key(hdr, 'location', [(0, p + Vector((0, 0.8, 0))), (th - 0.35, p + Vector((0, 0.8, 0))), (th, p)]); hide(hdr, th - 0.37)
    for j in P['jacks']:
        p = j.location.copy()
        key(j, 'location', [(0, p + Vector((0, 0.8, 0))), (tj - 0.3, p + Vector((0, 0.8, 0))), (tj, p)]); hide(j, tj - 0.32)
    for o in [c for c in P['cripples'] if c.location.z < 1.5] + [P['sill']]:
        grow([o], tc, 0.25)
    yg = yw + DP / 2 + 0.012; hh = 9.25 * IN
    g = []
    for x in (-0.4, 0.0, 0.4): g.append(rod('Load', (x, yg, H - 2 * T), (x, yg, op[3] + hh), 0.012, M['glow']))
    g.append(rod('Load', (op[0], yg, op[3] + hh / 2), (op[1], yg, op[3] + hh / 2), 0.012, M['glow']))
    for x in (op[0] - T / 2, op[1] + T / 2): g.append(rod('Load', (x, yg, op[3]), (x, yg, T), 0.012, M['glow']))
    grow(g, tg, 0.4)
    arm = person_at('Worker', (1.15, -0.3, 0), (0.3, yw, 2.1))
    pose(arm, 0.0, STANCES['relax']); pose(arm, tg - 0.3, STANCES['relax']); pose(arm, tg + 0.4, STANCES['point_r'])
    camera([(0, (1.4, 2.7, 1.65), (0.0, yw, 1.5)), (d, (1.2, 2.5, 1.65), (0.0, yw, 1.5))], lens=26, fstop=8)

def studio_board_scene(M):
    world_hdri('studio_small_09', 0.35, 0, 'studio')
    plane('Floor', 20, 20, (0, 0, -0.9), M['studio'])
    box('Bench', (1.4, 0.9, 0.06), (0, 0.3, -0.03), M['bench'])
    studio_lights(380, 260, (0, 0, 0.05))

def S10(a, b):  # studio macro: a rough-sawn green board slides out toward us; its end fills a glowing 2 x 4 outline exactly
    sc = new_scene(a, b); d = dur(a, b); M = mats(); studio_board_scene(M)
    W0, T0 = 4 * IN, 2 * IN
    bd = box('RoughBoard', (W0, 0.8, T0), (0, 0.4, T0 / 2), M['rough'])
    key(bd, 'location', [(0, Vector((0, 0.75, T0 / 2))), (1.6, Vector((0, 0.4, T0 / 2)))])
    random.seed(2)
    for i in range(40):
        x = random.uniform(-0.09, 0.09); y = random.uniform(0.0, 0.3); z0 = random.uniform(0.15, 0.3); tb = random.uniform(-0.5, d)
        o = sphere('Dust', random.uniform(0.0012, 0.0025), (x, y, z0), M['dust'], sub=1)
        key(o, 'location', [(tb, Vector((x, y, z0))), (tb + 1.2, Vector((x + 0.02, y, -0.0)))], interp='LINEAR'); hide(o, max(0.0, tb) if tb > 0 else None, tb + 1.2)
    g = frame_rect('Outline', 0, T0 / 2, W0, T0, -0.006, 0.0012, M['glow'])
    grow(g, 1.8, 0.3)
    camera([(0, (0.05, -0.36, 0.09), (0, 0.0, 0.01)), (d, (0.035, -0.31, 0.085), (0, 0.0, 0.01))], lens=50, fstop=3.5)

def S11(a, b):  # it shrinks as it dries, then planer shavings fly off and a smooth 1.5 x 3.5 board is left inside the outline
    sc = new_scene(a, b); d = dur(a, b); M = mats(); studio_board_scene(M)
    W0, T0 = 4 * IN, 2 * IN
    w1, t1_ = 3.7 * IN, 1.75 * IN
    bd = box('RoughBoard', (W0, 0.8, T0), (0, 0.4, T0 / 2), M['rough'])
    sx, sz = w1 / W0, t1_ / T0
    key(bd, 'scale', [(0, Vector((1, 1, 1))), (0.3, Vector((1, 1, 1))), (1.3, Vector((sx, 1, sz)))])
    key(bd, 'location', [(0, Vector((0, 0.4, T0 / 2))), (0.3, Vector((0, 0.4, T0 / 2))), (1.3, Vector((0, 0.4, t1_ / 2)))])
    tp = 1.6
    hide(bd, None, tp + 0.5)
    sm = box('Board', (DP, 0.8, T), (0, 0.4, T / 2), M['lumber'], bevel=0.0015)
    hide(sm, tp + 0.5)
    random.seed(7)
    for i in range(26):
        x = random.uniform(-0.04, 0.04); tb = tp + random.uniform(0, 0.6)
        o = box('Shaving', (0.012, 0.03, 0.0008), (x, 0.03, T0), M['shave']); o.rotation_euler = (random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0, 3))
        p0 = Vector((x, 0.03, t1_)); p1 = Vector((x * 3 + random.uniform(-0.06, 0.06), random.uniform(-0.05, 0.1), t1_ + random.uniform(0.05, 0.12)))
        p2 = Vector((p1.x * 1.4, p1.y, -0.0))
        key(o, 'location', [(tb, p0), (tb + 0.35, p1), (tb + 0.9, p2)])
        hide(o, tb)
    g = frame_rect('Outline', 0, T0 / 2, W0, T0, -0.006, 0.0012, M['glow'])
    camera([(0, (0.035, -0.31, 0.085), (0, 0.0, 0.012)), (d, (0.025, -0.27, 0.075), (0, 0.0, 0.012))], lens=50, fstop=3.5)

def S12(a, b):  # golden hour, the finished frame from a corner; glowing lines run along plates, headers and corners
    sc = new_scene(a, b); d = dur(a, b); M = mats(); golden(rot=200, e=1.8, elev=14, azim=230)
    site(M); W = house(M, sheath=('l', 'b'))
    yf = -HD / 2 - 0.01; xl = -HW / 2 - 0.01
    lines = [((-HW / 2, yf, H - T), (HW / 2, yf, H - T)), ((-HW / 2, yf, T / 2), (HW / 2, yf, T / 2)),
             ((HW / 2 + 0.01, -HD / 2, H - T), (HW / 2 + 0.01, HD / 2, H - T)), ((HW / 2 + 0.01, -HD / 2, T / 2), (HW / 2 + 0.01, HD / 2, T / 2)),
             ((HW / 2 + 0.01, yf, 0.0), (HW / 2 + 0.01, yf, H)), ((-HW / 2, yf, 0.0), (-HW / 2, yf, H)),
             ((-1.9 - T, yf, 2.05 + 0.117), (-0.7 + T, yf, 2.05 + 0.117))]
    for k, (p0, p1) in enumerate(lines):
        r = rod('Lock', p0, p1, 0.012, M['glow']); grow([r], 0.4 + 0.35 * k, 0.45)
    arm = person_at('Worker', (5.6, -4.6, GZ), (2.5, -1.5, 1.2), outfit='casual')
    pose(arm, 0.0, STANCES['relax']); pose(arm, 1.4, {'neck01': (-6, 0, 0)})
    camera([(0, (6.9, -7.6, 1.1), (0.8, -0.6, 1.0)), (d, (6.5, -7.9, 1.15), (0.8, -0.6, 1.05))], lens=26, fstop=10)

def S13(a, b):  # a sheathed wall lies flat on the deck and two workers tip it up into place
    sc = new_scene(a, b); d = dur(a, b); M = mats(); golden(rot=200, e=1.9, elev=16, azim=230)
    site(M)
    W = house(M, sheath=('r', 'b'))
    for o in [c for c in W['f']['rig'].children]: o.hide_render = True; o.hide_viewport = True
    P = wall(M, HW, (-1.9, -0.7, 0.95, 2.05), sheath=True)
    P['rig'].location = (0, -HD / 2 + DP, 0)          # hinge = inner bottom edge of the bottom plate
    for o in P['rig'].children: o.location.y -= DP / 2
    t0, t1 = 0.4, 3.4
    key(P['rig'], 'rotation_euler', [(0, Vector((-math.pi / 2, 0, 0))), (t0, Vector((-math.pi / 2, 0, 0))), (t1, Vector((0, 0, 0)))])
    P['rig'].rotation_euler = (-math.pi / 2, 0, 0)
    arms = []
    for x in (-1.7, 1.7):
        arm = person_at('Worker', (x, -HD / 2 + 3.4, 0), (x, -HD / 2, 1.0))
        if arm:
            key(arm, 'location', [(0, Vector((x, -HD / 2 + 3.2, 0))), (t0, Vector((x, -HD / 2 + 3.2, 0))), (t1, Vector((x, -HD / 2 + 0.9, 0)))])
            pose(arm, 0.0, STANCES['work_low']); pose(arm, t0, STANCES['work_low'])
            pose(arm, t1, {'spine02': (0, 0, 0), 'upperarm01.L': (80, 0, -20), 'upperarm01.R': (80, 0, 20), 'lowerarm01.L': (25, 0, 0), 'lowerarm01.R': (25, 0, 0)})
    camera([(0, (0.6, 2.6, 1.7), (0.0, -2.6, 0.9)), (d, (0.5, 2.3, 1.7), (0.0, -2.6, 1.1))], lens=16, fstop=10)

SHOTS = [S00, S01, S02, S03, S04, S05, S06, S07, S08, S09, S10, S11, S12, S13]
