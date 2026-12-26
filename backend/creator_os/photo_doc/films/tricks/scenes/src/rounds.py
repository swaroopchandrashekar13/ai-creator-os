"""The panels of the other tests, in the same dark room as the first one: the same paint, lamps and dials, so that the whole film is one place.
python rounds.py -- VIEW PASS OUT.exr W H SAMPLES
VIEW is the number of the test with w (wide) or t (upright): 2w, 2t ...; PASS is base, or the name of a lamp that is rendered alone."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "kit3d.py")).read())
G = 1.0 if PASS == "base" else 0.0
lit = mat("lit2", (0.6, 0.6, 0.58), 0.6, emit=(1.0, 0.93, 0.80), power=1.5 * G)
NO, WIDE, DOWN, CLOSE = VIEW[0], "w" in VIEW, "d" in VIEW, "c" in VIEW  # d: the button is pressed; c: a close look
green_grey = mat("board", (0.150, 0.175, 0.160), 0.50, bump=0.18, scale=700, wear=0.05); engraved = mat("engraved", (0.70, 0.69, 0.64), 0.55); dark_plate = mat("dark_plate", (0.012, 0.012, 0.013), 0.42, bump=0.1, scale=900)
COL = {"green": ((0.10, 0.62, 0.22), (0.10, 1.0, 0.26)), "red": ((0.62, 0.05, 0.03), (1.0, 0.055, 0.03)), "amber": ((0.70, 0.34, 0.04), (1.0, 0.42, 0.05)), "white": ((0.70, 0.68, 0.60), (1.0, 0.88, 0.66))}


def lamp2(name, x, z, r, col, always=0.0, y=0.0):
    """A jewel lamp in any colour. It shines in the pass that has its name, and in the base picture as strongly as `always` says."""
    g, e = COL[col]; k = 30.0 if PASS in (name, "all") else 30.0 * always * G
    lathe([(r * 1.02, -0.002), (r * 1.02, 0.0070), (r * 1.10, 0.0098), (r * 1.26, 0.0098), (r * 1.36, 0.0062), (r * 1.40, 0.0)], steel, (x, y, z), 96)
    lathe([(0.0, -0.0006), (r, -0.0004), (r * 1.02, 0.005)], mat("cup" + name, tuple(q * 0.25 for q in g), 0.35), (x, y, z), 64)
    lens = mat("lens" + name, g, 0.10, trans=0.90, ior=1.30); pr = [(r * math.sin(a), 0.0046 + r * 0.46 * math.cos(a)) for a in [math.pi / 2 * i / 14 for i in range(15)]]
    lathe(pr + [(r, 0.0010), (0.0, 0.0010)], lens, (x, y, z), 96)
    if k: lathe([(0.0, 0.0034), (r * 0.50, 0.0026), (r * 0.62, 0.0008)], mat("on" + name, (0, 0, 0), 1, emit=e, power=k), (x, y, z), 48); light("POINT", (x, y - 0.024, z), (x, 0, z), 0.055 * k / 30, e, 0.008)
    MARKS[name] = [(x, y - 0.012, z)]


def window(name, x, z, w, h, y=0.0):
    """An opening with digits behind it; the digits are drawn in the edit."""
    box((x, y - 0.0016, z), (w + 0.010, 0.0034, h + 0.010), rim, 0.0014); box((x, y - 0.0034, z), (w, 0.0006, h), mat("hole" + name, (0.004, 0.004, 0.004), 0.25), 0.0002)
    q = y - 0.0040; MARKS[name] = [(x - w / 2, q, z + h / 2), (x + w / 2, q, z + h / 2), (x + w / 2, q, z - h / 2), (x - w / 2, q, z - h / 2)]


def button(name, x, z, s, m, down=False, y=0.0):
    box((x, y - 0.0020, z), (s * 1.42, 0.0040, s * 1.16), rim, 0.0014); box((x, y - (0.0052 if down else 0.0095), z), (s * 1.26, 0.0070, s), m, 0.0022); MARKS[name] = [(x, y - 0.013, z)]


def knob(x, z, r, y=0.0, turn=0.3):
    lathe([(r * 1.24, 0.0), (r * 1.24, 0.0026), (r, 0.0040), (r * 0.97, r * 1.30), (r * 0.84, r * 1.42), (0.0, r * 1.44)], black, (x, y, z), 72)
    for i in range(22): a = i / 22 * 2 * math.pi; box((x + r * 1.0 * math.cos(a), y - r * 0.70, z + r * 1.0 * math.sin(a)), (r * 0.09, r * 1.16, r * 0.09), black, 0.0004, (0, -a, 0))
    box((x + r * 0.55 * math.sin(turn), y - r * 1.445, z + r * 0.55 * math.cos(turn)), (r * 0.08, 0.0006, r * 0.62), lit, 0, (0, turn, 0))


def module(x, z, w, h, title=None, m=None, size=0.0078):
    panel(x, z, w, h, m or plate, 0.0072, 0.0, 0.0028)
    for sx in (-1, 1):
        for sz in (-1, 1): screw(x + sx * (w / 2 - 0.0095), z + sz * (h / 2 - 0.0095), 0.0035, sx * 1.3 + sz * 0.7 + x * 11 + z * 7, -0.0004)
    if title: words(title, (x, -0.0012, z + h / 2 - 0.0135), size, lit)


def room(x0, x1, z0, z1, paint_, shield=True, flood=1.0):
    panel((x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, paint_, 0.014, 0.006, 0.002)
    if shield:
        box(((x0 + x1) / 2, -0.050, z1 + 0.020), (x1 - x0 + 0.2, 0.170, 0.034), leather, 0.013, (math.radians(-5), 0, 0), 6)
        if G: light("AREA", ((x0 + x1) / 2, -0.080, z1 - 0.004), ((x0 + x1) / 2, -0.030, -0.4), 0.10 * flood, (1.0, 0.74, 0.48), 0.5)
    if G: light("AREA", (0.35, -0.75, 0.75), (0, 0, -0.05), 0.62 * flood, (0.62, 0.74, 1.0), 0.6); light("AREA", (-0.55, -0.50, -0.55), (-0.05, 0, -0.2), 0.20 * flood, (1.0, 0.66, 0.40), 0.35)


def shoot(at, to, lens, stop=9.0):
    cam = bpy.data.cameras.new("c"); C = put(bpy.data.objects.new("c", cam)); S.camera = C
    if WIDE: cam.sensor_fit = "HORIZONTAL"; cam.sensor_width = 36
    else: cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36
    cam.lens = lens; C.location = at; C.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    cam.dof.use_dof = True; cam.dof.aperture_fstop = stop; cam.dof.focus_distance = (Vector(to) - Vector(at)).length; cam.clip_start = 0.01
    bpy.context.view_layer.update()
    if PASS == "base": json.dump({k: [[(p := world_to_camera_view(S, C, Vector(v)))[0] * W, (1 - p[1]) * H] for v in vs] for k, vs in MARKS.items()} | {"size": [W, H]}, open(os.path.join(HERE, "out", f"marks_{VIEW}.json"), "w"))
    S.render.filepath = os.path.abspath(OUT); bpy.ops.render.render(write_still=True)
    import numpy as np
    im = bpy.data.images.load(os.path.abspath(OUT)); im.colorspace_settings.name = "Non-Color"; px = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(px); np.save(OUT.replace(".exr", ".npy"), px.reshape(H, W, 4)[::-1, :, 2::-1].astype(np.float16))


# ---------------------------------------------------------------- test 2: the call from the tower
if NO == "2":
    room(-0.62, 0.62, -0.42, 0.150 if WIDE else 0.215, paint)
    sx, sz = (0.075, 0.020) if WIDE else (0.0, 0.055)
    module(sx, sz, 0.300 if WIDE else 0.290, 0.150, "ALTITUDE"); window("sel", sx, sz + 0.004, 0.205, 0.062); words("FEET", (sx, -0.0012, sz - 0.052), 0.0092, lit)
    rx, rz = (0.075, -0.150) if WIDE else (0.0, -0.105)
    module(rx, rz, 0.300 if WIDE else 0.290, 0.120, "RADIO 1"); window("freq", rx - 0.058, rz - 0.002, 0.112, 0.036); knob(rx + 0.078, rz - 0.006, 0.0150, 0, 0.8); lamp2("call", rx + 0.030, rz - 0.002, 0.0085, "amber")
    dx, dz = (-0.215, -0.040) if WIDE else (-0.075, -0.275); panel(dx, dz, 0.192, 0.192, plate, 0.0070, 0.0004, 0.003); dial("att", dx, dz, 0.075, "att.png", 0.42)
    hx, hz = (0.365, -0.050) if WIDE else (0.105, -0.262); panel(hx, hz, 0.150, 0.150, plate, 0.0070, 0.0004, 0.003); dial("hdg", hx, hz, 0.058, "hdg.png", 0.42)
    if WIDE: panel(-0.420, 0.010, 0.150, 0.150, plate, 0.0070, 0.0004, 0.003); dial("air", -0.420, 0.010, 0.058, "air.png", 0.80)
    shoot((0.060, -0.80, 0.105) if WIDE else (0.055, -0.86, 0.105), (0.0, 0, 0.004) if WIDE else (0.004, 0, -0.050), 38 if WIDE else 45)

# ---------------------------------------------------------------- test 3: the light of the valve, on the board of a power station
if NO == "3":
    room(-0.70, 0.70, -0.46, 0.34, green_grey, False, 1.35)
    if G: light("AREA", (0.0, -0.55, 0.62), (0, 0, 0.02), 0.85, (1.0, 0.95, 0.84), 0.9)
    m_red, m_grn = mat("key_r", (0.40, 0.035, 0.025), 0.35, coat=0.3), mat("key_g", (0.045, 0.20, 0.075), 0.35, coat=0.3)
    module(0.0, 0.010, 0.250, 0.290, None, dark_plate); words("RELIEF VALVE", (0, -0.0012, 0.123), 0.0150, engraved)
    lamp2("valve", 0.0, 0.062, 0.0230, "red"); button("open", -0.056, -0.066, 0.044, m_red); button("close", 0.056, -0.066, 0.044, m_grn, down=DOWN)
    words("OPEN", (-0.056, -0.0012, -0.101), 0.0110, engraved); words("CLOSE", (0.056, -0.0012, -0.101), 0.0110, engraved)
    n_ = 0
    for ix in (range(-3, 4) if WIDE else (-1, 0, 1)):  # its neighbours: a wall of the same thing, which is what the operators had
        for iz in (0,) if WIDE else (-1, 0, 1):
            if ix == 0 and iz == 0: continue
            x, z = ix * 0.205 + (0.032 if ix > 0 else -0.032), iz * 0.262 - 0.004 + (0.040 * iz); n_ += 1
            module(x, z, 0.172, 0.236, None, dark_plate); lamp2(f"n{n_}", x, z + 0.050, 0.0150, "red" if n_ % 3 else "green", 0.45 if n_ in (1, 4, 6) else 0.0); button(f"a{n_}", x - 0.036, z - 0.050, 0.027, m_red); button(f"b{n_}", x + 0.036, z - 0.050, 0.027, m_grn); words(f"MS-V{n_}{'AB'[n_ % 2]}", (x, -0.0012, z + 0.098), 0.0100, engraved)
    shoot((0.075, -0.78, 0.060) if WIDE else (0.060, -0.80, 0.060), (0, 0, 0.006), 42 if WIDE else 48)

# ---------------------------------------------------------------- test 4: two engines, and two very small gauges
if NO == "4":
    room(-0.62, 0.62, -0.44, 0.165 if WIDE else 0.255, paint)
    rows = [("N1", 0.058, 0.034), ("EGT", -0.034, 0.034), ("N2", -0.126, 0.034)] if WIDE else [("N1", 0.112, 0.043), ("EGT", -0.004, 0.043), ("N2", -0.120, 0.043)]
    gap = 0.062 if WIDE else 0.072
    module(0.0, -0.050 if WIDE else -0.055, 0.330 if WIDE else 0.300, 0.350 if WIDE else 0.500, None)
    words("LEFT ENGINE", (-gap, -0.0012, rows[0][1] + (0.050 if WIDE else 0.062)), 0.0076, lit); words("RIGHT ENGINE", (gap, -0.0012, rows[0][1] + (0.050 if WIDE else 0.062)), 0.0076, lit)
    for n_, z, r in rows:
        for s_, side in ((-1, "l"), (1, "r")): dial(f"{n_.lower()}{side}", s_ * gap, z, r, f"{n_.lower()}.png", 0.80)
    vz = -0.200 if WIDE else -0.232; vr = 0.0125 if WIDE else 0.0150
    for s_, side in ((-1, "l"), (1, "r")): dial(f"vib{side}", s_ * 0.022, vz, vr, "vib.png", 0.80)
    words("VIB", (0, -0.0012, vz - vr * 1.72), 0.0056, lit)
    for s_ in (-1, 1): x = s_ * (0.092 if WIDE else 0.088); lathe([(0.0145, 0.0), (0.0145, 0.004), (0.0, 0.0042)], rim, (x, 0, vz), 48); lathe([(0.0062, 0.0), (0.0068, 0.030), (0.0112, 0.032), (0.0112, 0.040), (0.0, 0.0415)], mat("fuel", (0.42, 0.40, 0.36), 0.4), (x, 0, vz), 40)
    if WIDE:
        for x, f_, nm, r in ((-0.335, "att.png", "att", 0.075), (0.335, "alt.png", "alt", 0.066)): panel(x, -0.020, r * 2.56, r * 2.56, plate, 0.0070, 0.0004, 0.003); dial(nm, x, -0.020, r, f_, 0.42 if nm == "att" else 0.8)
    if CLOSE: shoot((0.034, -0.215, vz + 0.040), (0.0, 0, vz + 0.002), 50, 5.6)
    else: shoot((0.060, -0.80, 0.105) if WIDE else (0.050, -0.86, 0.095), (0.0, 0, -0.036) if WIDE else (0.002, 0, -0.030), 42 if WIDE else 45)

# ---------------------------------------------------------------- test 5: the alarm that stops
if NO == "5":
    room(-0.62, 0.62, -0.42, 0.150 if WIDE else 0.215, paint)
    ax, az, ar = (0.0, -0.062, 0.098) if WIDE else (0.0, -0.070, 0.112)
    panel(ax, az, ar * 2.5, ar * 2.5, plate, 0.0070, 0.0004, 0.003); dial("ball", ax, az, ar, "ball.png", 0.0)
    lx, lz = (0.0, 0.098) if WIDE else (0.0, 0.140); module(lx, lz, 0.150, 0.070, None); window("stall", lx, lz, 0.118, 0.042); lamp2("stallglow", lx, lz + (0.9 if G else 0.0), 0.004, "red")
    hx, hz, hr = (0.300, -0.050, 0.070) if WIDE else (0.082, -0.312, 0.066); panel(hx, hz, hr * 2.56, hr * 2.56, plate, 0.0070, 0.0004, 0.003); dial("alt", hx, hz, hr, "alt40.png", 0.9)
    vx, vz, vr = (-0.300, -0.050, 0.070) if WIDE else (-0.082, -0.312, 0.066); panel(vx, vz, vr * 2.56, vr * 2.56, plate, 0.0070, 0.0004, 0.003); dial("air", vx, vz, vr, "air0.png", 0.8)
    shoot((0.060, -0.80, 0.105) if WIDE else (0.055, -0.86, 0.105), (0.0, 0, 0.004) if WIDE else (0.004, 0, -0.050), 38 if WIDE else 45)

# ---------------------------------------------------------------- the score: six lamps, one for each trick. The sixth has no name
if NO == "6":
    room(-0.70, 0.70, -0.40, 0.150 if WIDE else 0.230, paint)
    names = ["WATCH", "LISTEN", "TRUST", "FIX IT", "ALARM", ""]
    if WIDE:
        module(0.0, -0.040, 0.800, 0.235, None)
        for i, n_ in enumerate(names):
            x = -0.3125 + 0.125 * i; lamp2(f"s{i + 1}", x, -0.036, 0.0300, "white"); words(str(i + 1), (x, -0.0012, 0.038), 0.0250, lit); words(n_, (x, -0.0012, -0.118), 0.0135, lit) if n_ else None
    else:
        module(0.0, 0.010, 0.345, 0.350, None)
        for i, n_ in enumerate(names):
            x, z = 0.108 * (i % 3 - 1), 0.085 - 0.160 * (i // 3); lamp2(f"s{i + 1}", x, z, 0.0270, "white"); words(str(i + 1), (x, -0.0012, z + 0.044), 0.0200, lit); words(n_, (x, -0.0012, z - 0.058), 0.0105, lit) if n_ else None
    shoot((0.060, -0.80, 0.075) if WIDE else (0.050, -0.86, 0.060), (0.0, 0, -0.034) if WIDE else (0.002, 0, -0.055), 34 if WIDE else 45)
