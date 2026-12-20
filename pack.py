from model import *
from math import sin, cos, sqrt
import moderngl as gl
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import cv2
from pathlib import Path

cv2.setNumThreads(3)
F = lambda a: np.array(a, dtype="f")


def RX(t):
    return F([[1, 0, 0], [0, cos(t), -sin(t)], [0, sin(t), cos(t)]])


def RY(t):
    return F([[cos(t), 0, sin(t)], [0, 1, 0], [-sin(t), 0, cos(t)]])


def RZ(t):
    return F([[cos(t), -sin(t), 0], [sin(t), cos(t), 0], [0, 0, 1]])


def normal(a):
    return a / np.maximum(1e-6, np.linalg.norm(a, axis=-1, keepdims=True))


def smooth(c, n=3):
    c = F(c)
    pts = []
    for i in range(len(c) - 1):
        a, b, p, d = c[max(i - 1, 0)], c[i], c[i + 1], c[min(i + 2, len(c) - 1)]
        for t in np.arange(n) / n:
            pts.append(
                b
                + 0.5 * t * (p - a + t * (2 * a - 5 * b + 4 * p - d + t * (-a + 3 * b - 3 * p + d)))
            )
    return F(pts + [c[-1]])


@lru_cache(None)
def font(size, i=0):
    originals = [
        "Swis721 BT Bold.ttf",
        "consola.ttf",
        "Swis721 BT Roman.ttf",
        "Swis721 Hv BT Heavy.ttf",
        "Swis721 BlkCn BT Black.ttf",
        "georgiab.ttf",
        "consolab.ttf",
    ]
    fallback = [
        "DejaVuSans-Bold.ttf",
        "DejaVuSansMono.ttf",
        "DejaVuSans.ttf",
        "DejaVuSans-Bold.ttf",
        "DejaVuSansCondensed-Bold.ttf",
        "DejaVuSerif-Bold.ttf",
        "DejaVuSansMono-Bold.ttf",
    ]
    windows = [
        "arialbd.ttf",
        "consola.ttf",
        "arial.ttf",
        "arialbd.ttf",
        "arialbd.ttf",
        "georgiab.ttf",
        "consolab.ttf",
    ]
    for name in (originals[i], windows[i], fallback[i]):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    raise OSError("Install DejaVu fonts or update font() in pack.py.")


def printlabel(revised=False):
    im = Image.new("RGBA", (1200, 1560))
    g = ImageDraw.Draw(im)

    def typ(y, s, sz, color, i, spacing=0):
        f = font(sz, i)
        start = 600 - (sum(f.getlength(a) for a in s) + spacing * (len(s) - 1)) / 2
        for a in s:
            g.text((start, y), a, font=f, anchor="lm", fill=color)
            start += spacing + f.getlength(a)

    dark = "#124632"
    gold = "#bb904a"
    red = "#a41608"
    iv = "#fff9de"
    for gap, col in [(0, iv), (13, dark), (37, iv), (52, gold), (59, iv)]:
        points = [
            (600, 34),
            (746, 43),
            (925, 97),
            (1083, 140),
            (1104, 157),
            (1100, 265),
            (1141, 432),
            (1143, 868),
            (1104, 1179),
            (1060, 1298),
            (910, 1392),
            (600, 1527),
        ]
        points += [(1200 - x, y) for x, y in points[-2:0:-1]]
        g.polygon(
            [(x + (600 - x) * gap / 560, y + (780 - y) * gap / 730) for x, y in points], fill=col
        )
    typ(215, "F  O  L  D" if revised else "V I N E   R I P E", 70 if revised else 53, dark, 0, 2)
    g.line((275, 280, 925, 280), gold, 5)
    typ(407, "TOMATO", 136, dark, 5, 2)
    typ(615, "KETCHUP", 226, "#a21c0e", 4, 0)
    g.line((218, 745, 980, 745), gold, 6)
    for x, y, r in [(747, 977, 169), (486, 999, 207)]:
        Y, X = np.mgrid[-r:r, -r:r] / r
        Z = np.sqrt(np.clip(1 - X**2 - Y**2, 0, 1))
        a = np.arctan2(Y, X)
        l = np.clip(0.64 * Z - 0.46 * X - 0.70 * Y, 0, 1)
        color = (
            np.stack([149 + 101 * l + 19 * Z, 9 + 45 * l**2, 4 + 9 * l], axis=-1)
            + 100 * np.exp(-((X + 0.49) ** 2 + (Y + 0.48) ** 2) * 24)[:, :, None]
        )
        color += np.cos(a * 7)[:, :, None] * 4
        rgba = np.dstack((color, 255 * (X**2 + Y**2 < 0.92 + 0.04 * np.sin(a * 6))))
        im.alpha_composite(Image.fromarray(np.clip(rgba, 0, 255).astype("uint8")), (x - r, y - r))
        for i in range(7):
            t = i * 6.28 / 7 + 0.4
            g.polygon(
                [
                    (x - 30, y - r * 0.62),
                    (x + r * 0.84 * cos(t), y - r * 0.62 + 0.48 * r * sin(t)),
                    (x + 45, y - r * 0.62 + 23),
                    (x + 20, y - r * 0.75),
                ],
                fill=dark if i % 2 else "#49812f",
            )
        g.line([(x, y - r * 0.56), (x - 19, y - r * 0.85), (x + 22, y - r * 1.08)], dark, 21)
    typ(1270, "AIRLESS" if revised else "ORIGINAL", 52, dark, 3, 5)
    typ(1360, "300 mL", 44, red, 0, 1)
    return im


class Model:
    def __init__(self):
        self.data = []
        self.indices = []
        self.base = 0

    def lathe(self, c, mat=0, rz=1, offset=(0, 0, 0), R=None, seg=112, steps=3, flute=0):
        # profile pairs y, radius
        profile = smooth(c, steps)
        y, r = profile.T[:, :, None]
        a = np.linspace(-np.pi, np.pi, seg + 1, dtype="f")[None, :]
        rr = r * (1 + flute * np.cos(a * 10))
        xyz = np.stack([rr * np.sin(a), np.broadcast_to(y, rr.shape), rr * np.cos(a) * rz], axis=-1)
        N = normal(np.cross(np.gradient(xyz, axis=1), np.gradient(xyz, axis=0)))
        uv = np.stack(
            [np.broadcast_to(0.5 + a / 2.33, rr.shape), np.broadcast_to((155 - y) / 103, rr.shape)],
            -1,
        )
        self.add(xyz, N, uv, mat, R, offset)

    def add(self, xyz, N, uv, m, R, offset):
        l, k, _ = xyz.shape
        if R is not None:
            xyz = xyz @ R.T
            N = N @ R.T
        ids = np.arange(l * k).reshape(l, k)[:-1, :-1].ravel()[:, None]
        self.indices.append(ids + np.array([0, 1, k, k, 1, k + 1]) + self.base)
        self.base += l * k
        self.data.append(
            np.concatenate([xyz + F(offset), N, uv, np.full((l, k, 1), m, dtype="f")], -1).reshape(
                -1, 9
            )
        )

    def done(self):
        v = ctx.buffer(F(np.vstack(self.data)).tobytes())
        i = ctx.buffer(np.vstack(self.indices).astype("i").tobytes())
        return ctx.vertex_array(program, [(v, "3f 3f 2f 1f", "p", "normal", "uv", "id")], i)


def body():
    m = Model()
    m.lathe(
        [
            (14, 0.1),
            (14, 13),
            (18, 14),
            (23, 14),
            (24, 16),
            (25.5, 16.4),
            (26.5, 15),
            (29, 15),
            (32, 17),
            (36, 24),
            (41, 32),
            (46, 35),
            (49, 35.5),
            (51, 35),
            (53, 35.4),
            (61, 35.5),
            (84, 33.2),
            (102, 32.6),
            (124, 33.6),
            (145, 35.8),
            (154, 36),
            (156, 35.6),
            (158, 36),
            (162, 36),
            (165, 35.5),
            (168, 33.8),
            (169.6, 30),
            (169.9, 24),
            (168, 19),
            (167, 15),
            (166.9, 0.2),
        ],
        0,
        0.745,
        flute=0.004,
    )
    for yy in [18, 20.8, 23.6, 26.4]:
        m.lathe([(yy - 1, 13.2), (yy - 0.52, 15), (yy + 0.38, 15), (yy + 1, 13.2)], 0, seg=64)
    return m.done()


@lru_cache(None)
def cap(d=4, opening=1.0):
    m = Model()
    r = d * 0.5
    m.lathe(
        [
            (6, 0.1),
            (6, 10),
            (5, 15),
            (4.7, 19.7),
            (5, 20.4),
            (6, 20.9),
            (7, 20.95),
            (7.3, 20.7),
            (7.55, 20.97),
            (17.7, 20.97),
            (18.3, 20.8),
            (19.2, 20),
            (19.35, 17),
            (19.25, 14),
            (19, 1),
        ],
        1,
    )
    m.lathe(
        [
            (6, 19),
            (6.4, 16),
            (6.4, 13),
            (6, 10),
            (5.2, r + 4),
            (4.3, r + 2.6),
            (1, r + 1.68),
            (0.15, r + 1.5),
            (0, r + 1.1),
            (0.12, r),
            (0.85, r),
            (5.8, r),
        ],
        2,
    )
    m.lathe([(2, 0.01), (2, r + 0.02)], 4)
    # hinge, open flip lid, seal and retaining bead
    for i in [-1, 1]:
        m.lathe([(-3, 2), (-2.7, 2.4), (2.7, 2.4), (3, 2)], 2, 1, (21, 7, i * 5), RX(pi / 2), 36)
    ang = RZ(2.53 * opening)
    origin = F([21, 6.1, 0]) - ang @ F([21, 6.1, 0])
    m.lathe(
        [
            (-1, 0.1),
            (-1, 16),
            (-1.1, 19.6),
            (-0.9, 20.1),
            (-0.3, 20.9),
            (5, 20.85),
            (5.55, 20.25),
            (5.55, 19.5),
            (5.15, 19.2),
            (0.85, 19.25),
            (0.65, 18.6),
            (0.72, 15),
            (0.8, 0.1),
        ],
        2,
        1,
        origin,
        ang,
    )
    m.lathe(
        [
            (0.7, r + 2.8),
            (1, r + 2.26),
            (4.7, r + 1.85),
            (5.12, r + 1.23),
            (4.72, r + 0.78),
            (1, r + 1.29),
        ],
        2,
        1,
        origin,
        ang,
    )
    return m.done()


def plate():
    m = Model()
    m.lathe(
        [
            (-59, 0.1),
            (-59, 44),
            (-58, 46),
            (-57.3, 57),
            (-55.8, 65),
            (-52, 73),
            (-50, 75.3),
            (-49.6, 75.2),
            (-49, 74),
            (-49, 71),
            (-51, 67),
            (-54, 59),
            (-55, 47),
            (-55, 0.1),
        ],
        3,
        seg=176,
    )
    return m.done()


def fold():
    m = Model()
    # Contoured flexible shell. A narrow oval waist and flared rounded shoulders.
    m.lathe(
        [
            (13, 13),
            (17, 16),
            (22, 17),
            (24, 19),
            (25, 24),
            (28, 28),
            (33, 31),
            (39, 32),
            (43, 32),
            (51, 30),
            (64, 28.4),
            (78, 29.8),
            (101, 36),
            (125, 40.2),
            (139, 40.7),
            (150, 39.7),
            (158, 37),
            (163, 33),
            (166, 25),
            (167, 15),
            (167, 0.3),
        ],
        5,
        0.76,
        flute=0.003,
    )
    for y, r in [(26, 25.7), (29.4, 29.0), (32.2, 30.9), (159.2, 36.4)]:
        m.lathe(
            [(y - 1.45, r - 0.38), (y - 0.61, r + 0.48), (y + 0.56, r + 0.49), (y + 1.2, r - 0.25)],
            6,
            0.76,
        )
    # Outer air return and a contrasting one-way outlet collar
    m.lathe(
        [(166, 0.1), (166, 10), (167.7, 9.8), (169, 8.5), (169, 3.2), (168, 2.8), (168, 0.1)],
        6,
        0.76,
    )
    m.lathe([(168.6, 0.01), (168.8, 3.3)], 4, 0.76)
    m.lathe([(17.3, 18), (18.4, 21.6), (21.8, 21.6), (23.2, 20.0), (23.2, 15)], 6)
    m.lathe([(19.3, 21.54), (19.7, 21.85), (20.4, 21.85), (20.6, 21.5)], 2)
    return m.done()


def pouch():
    m = Model()
    m.lathe(
        [
            (17, 0.01),
            (17, 8),
            (20, 11),
            (26, 11),
            (32, 14),
            (39, 19),
            (63, 24),
            (75, 25),
            (99, 30),
            (120, 34),
            (139, 34),
            (149, 31),
            (155, 23),
            (156, 5),
            (156, 0.1),
        ],
        7,
        0.67,
        flute=0.009,
        steps=8,
    )
    return m.done()


def setup():
    global \
        ctx, \
        program, \
        product, \
        dish, \
        lab, \
        scene, \
        resolved, \
        liquid, \
        part, \
        cloud, \
        finalpass, \
        combine, \
        buff, \
        mask, \
        rendered, \
        newlab, \
        inner, \
        outer
    ctx = gl.create_standalone_context(require=330)
    print(ctx.info["GL_RENDERER"], flush=True)
    ctx.enable(gl.PROGRAM_POINT_SIZE)
    program = ctx.program(
        vertex_shader=Path("pack.vert").read_text(), fragment_shader=Path("pack.frag").read_text()
    )
    im = printlabel()
    lab = ctx.texture(im.size, 4, im.tobytes())
    lab.build_mipmaps()
    lab.repeat_x = lab.repeat_y = False
    lab.use(0)
    im = printlabel(True)
    newlab = ctx.texture(im.size, 4, im.tobytes())
    newlab.build_mipmaps()
    newlab.repeat_x = newlab.repeat_y = False
    inner = pouch()
    outer = fold()
    product = body()
    dish = plate()
    dims = (1920, 1080)
    scene = ctx.simple_framebuffer(dims, components=4, samples=4)
    rendered = ctx.texture(dims, 4)
    resolved = ctx.framebuffer([rendered])
    mask = ctx.texture(dims, 2, dtype="f2")
    liquid = ctx.framebuffer([mask])
    part = ctx.program(
        vertex_shader=Path("jet.vert").read_text(), fragment_shader=Path("jet.frag").read_text()
    )
    buff = ctx.buffer(reserve=4000 * 8 * 4, dynamic=True)
    cloud = ctx.vertex_array(part, [(buff, "3f 3f 2f", "p", "axis", "profile")])
    combine = ctx.program(
        vertex_shader="""#version 330
    void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0.,1.);}""",
        fragment_shader=Path("finish.frag").read_text(),
    )
    finalpass = ctx.vertex_array(combine, [])
    combine["frame"] = 1
    combine["flow"] = 2
    rendered.use(1)
    mask.use(2)


def begin():
    ctx.scissor = None
    for target in (scene, liquid):
        target.use()
        ctx.scissor = None
        target.clear(0, 0, 0, 0)


def uniform(prog, **kw):
    for k, v in kw.items():
        if isinstance(v, np.ndarray):
            prog[k].write(F(v.T).tobytes())
        else:
            prog[k] = v


traces = np.load("data/result.npz")
ends = traces["times"]
pres = traces["pressures"]
history = traces["hist"]
liner_curve = np.load("data/liner.npz")
ends = np.r_[ends, ends[0], float(liner_curve["end"])]
pres = np.r_[pres, pres[0], 0.0]
particles = [
    np.memmap("data/flow%d.bin" % i, dtype="f", mode="r", shape=(301, 2000, 3)) for i in range(10)
]


def points(i, t):
    z = max(0, min(299.999, t / 0.003))
    j = int(z)
    a = particles[i][j]
    b = a[:, 0] > -4090
    return a[b] + (particles[i][j + 1][b] - a[b]) * (z - j)


@lru_cache(None)
def satellites(i):
    # Sub-grid fragments carried by the brief air jet. Correlated azimuths
    # and launch times group the smaller droplets into directional fans.
    rng = np.random.default_rng(376 + i)
    pulse = (pres[i] / 2230.0) ** 1.46
    n = round(149 * pulse)
    if pulse < 0.08 or n < 2:
        return None
    arms = rng.integers(0, 10, n)
    angle = np.arange(10) * 2.39996 + 0.32 + rng.normal(0, 0.11, 10)
    az = angle[arms] + rng.normal(0, 0.066, n)
    direction = np.stack([np.cos(az), np.zeros(n), np.sin(az)], axis=1)
    speed = rng.uniform(410, 1060, 10)[arms] * rng.uniform(0.58, 1.13, n) * pulse**0.43
    radius = 0.11 + 0.54 * rng.random(n) ** 2
    height = rng.uniform(0.35, 1.65, n)
    vz = rng.uniform(86, 420, 10)[arms] * rng.uniform(0.44, 1.14, n) * pulse**0.47
    life = (vz + np.sqrt(vz**2 + 2 * 9810 * height)) / 9810
    onset = ends[i] + 0.029 + rng.uniform(-0.002, 0.007, 10)[arms] + rng.normal(0, 0.0018, n)
    return direction, speed, radius, height, vz, life, onset


def spray(i, t):
    a = points(i, t)
    n = len(a)
    k = max(0, min(298, int(t / 0.003)))
    # Use the particle's trajectory to elongate flying threads and flatten
    # deposits. The center and height of the main jet still come from the solver.
    delta = (particles[i][k + 1, :n] - particles[i][k, :n]) / 3.0
    r = np.linalg.norm(a[:, [0, 2]], axis=1)
    unit = a.copy()
    unit[:, 1] = 0
    unit /= np.maximum(0.1, r[:, None])
    external = np.clip((r - 11.0) / 6.0, 0, 1)
    rnd = np.mod(np.arange(n) * 0.61803398875, 1.0)
    size = 1.51 - external * (0.26 + 0.77 * rnd)
    landed = np.clip((a[:, 1] - 53.75) * 1.24, 0, 1)
    stretch = (
        delta * 0.39 + unit * external[:, None] * (0.37 + 0.64 * rnd[:, None]) * landed[:, None]
    )
    size += 0.34 * landed * (1 - external)
    # The dish has a shallow raised edge. Conform settled particles to it.
    a[:, 1] -= np.clip((r - 47) / 26, 0, 1) ** 1.55 * 6.0 * landed
    # Blend the first half-millimetre into the nozzle opening.
    a[:, 1] -= 0.62 * np.clip(1 - a[:, 1] / 6.0, 0, 1)
    arr = np.column_stack([a, stretch, size, landed * (0.30 + 0.7 * external)])[r < 73]
    sat = satellites(i) if i < 8 else None
    if sat is None or t < ends[i]:
        return arr
    unit, speed, radius, height, vz, life, onset = sat
    age = t - onset
    air = np.clip(age, 0, life)
    land = np.clip((age - life) / 0.002, 0, 1)
    drag = 12.0
    run = 4.2 + speed * ((1 - np.exp(-drag * air)) / drag + 0.0024 * land)
    pos = unit * run[:, None] + F([2.0, 0, -0.6])
    pos[:, 1] = (
        54.94
        - height
        - vz * air
        + 4905 * air**2
        - np.clip((run - 47) / 26, 0, 1) ** 1.55 * 6.0 * land
    )
    axis = unit * (speed * 0.00062)[:, None]
    axis[:, 1] = (9810 * air - vz) * 0.00052 * (1 - land)
    small = np.column_stack([pos, axis, radius * (1.0 + land * 0.26), land])
    return np.vstack((arr, small[(age >= 0) & (run < 70)]))


def view(
    region,
    i,
    t,
    x,
    y,
    s,
    theta=0.0,
    pitch=0.16,
    roll=0,
    show=True,
    table=True,
    onlylid=False,
    mode=0,
    diam=None,
    full=False,
    opening=1.0,
    press=None,
    cut=-60.0,
    folding=0.0,
    partview="all",
):
    xx, yy, w, h = map(int, region)
    sc = (xx, 1080 - yy - h, w, h)
    ctx.enable(gl.DEPTH_TEST)
    ctx.disable(gl.BLEND)
    scene.use()
    ctx.scissor = sc
    d = (caps[traces["ids"][i]][0] if i < 8 else (4 if i == 8 else 9.5)) if diam is None else diam
    B = RX(pitch)
    A = B @ RZ(roll) @ RY(theta)
    force = min(1.0, max(0, t / ends[i])) if press is None else press
    uniform(
        program,
        origin=(x, y),
        scale=s,
        press=force,
        model=A,
        full=int(full),
        focus=0.0,
        cut=cut,
        folding=folding,
    )
    if show:
        if i == 9:
            newlab.use(0)
            if not onlylid:
                if partview in ("all", "shell"):
                    outer.render()
                if partview in ("all", "bag"):
                    inner.render()
        else:
            lab.use(0)
            if not onlylid:
                product.render()
        if partview == "all" or onlylid:
            cap(float(d), round(opening, 3)).render()
    if table:
        uniform(program, model=B)
        dish.render()
    if t <= 0:
        return
    a = spray(i, t)
    if len(a) == 0:
        return
    buff.write(F(a).tobytes())
    ctx.disable(gl.DEPTH_TEST)
    ctx.enable(gl.BLEND)
    liquid.use()
    ctx.scissor = sc
    ctx.blend_func = gl.ONE, gl.ONE
    uniform(part, origin=(x, y), scale=s, model=B, kind=mode)
    cloud.render(gl.POINTS, vertices=len(a))


def end():
    ctx.scissor = None
    ctx.disable(gl.BLEND | gl.DEPTH_TEST)
    scene.use()
    ctx.scissor = None
    ctx.copy_framebuffer(resolved, scene)
    scene.use()
    ctx.scissor = None
    finalpass.render(vertices=3)
    ctx.copy_framebuffer(resolved, scene)
    return Image.frombytes("RGBA", (1920, 1080), resolved.read(components=4), "raw", "RGBA", 0, -1)
