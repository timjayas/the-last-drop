from pack import *
import shake
import time, os, subprocess, random

ff = os.getenv("FFMPEG", "ffmpeg")
ink = "#05121f"
white = "#edf6ff"
dim = "#91abbe"
teal = "#66efda"
blue = "#56d8fe"
red = "#ff7559"
gold = "#ffc264"
edge = "#173245"
panelbg = "#0a1c2c"
W, H = 1920, 1080


def E(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def ease(t, a, b):
    return E((t - a) / (b - a))


def mix(a, b, t):
    return a + (b - a) * t


def tx(x, y, s, sz=30, c=white, face=0, anc="lm"):
    g.text((round(x), round(y)), str(s), font=font(sz, face), fill=c, anchor=anc)


def line(path, c=edge, w=2):
    g.line([(int(x), int(y)) for x, y in path], fill=c, width=w, joint="curve")


def dot(x, y, r=5, c=teal, fill=True, w=2):
    g.ellipse((x - r, y - r, x + r, y + r), fill=c if fill else None, outline=c, width=w)


def tag(x, y, s, c=teal, sz=23):
    w = font(sz, 6).getlength(s)
    g.rounded_rectangle(
        (x, y - 9 - sz * 0.54, x + w + 30, y + 9 + sz * 0.54), 6, fill=ink, outline=c, width=1
    )
    tx(x + 15, y, s, sz, c, 6)


def header(num, sub, stage):
    global board, back, g, ui
    begin()
    board = Image.new("RGB", (W, H), ink)
    back = ImageDraw.Draw(board)
    ui = Image.new("RGBA", (W, H))
    g = ImageDraw.Draw(ui)
    tx(32, 43, "The Last Drop", 43, white, 3)
    line([(359, 19), (359, 66)], "#254154")
    tx(387, 44, sub, 30, white, 0)
    tx(1561, 44, f"0{num}   /   {stage.upper()}", 23, teal, 6, "rm")
    line([(1596, 19), (1596, 66)], "#254154")
    tx(1888, 44, "KETCHUP LAB", 31, white, 3, "rm")


@lru_cache(32)
def surface(w, h):
    y, x = np.mgrid[:h, :w].astype("f")
    fall = np.exp(-(((x / w - 0.5) * 2.26) ** 2 + ((y / h - 0.43) * 1.86) ** 2))
    gr = (x % 41 == 0) | (y % 41 == 0)
    f = F([5, 18, 31]) + fall[:, :, None] * F([10, 22, 29]) + gr[:, :, None] * F([3, 6, 8])
    return Image.fromarray(f.astype("uint8"))


def panel(x, y, w, h, n, title, note="", hollow=0, active=False):
    back.rounded_rectangle(
        [x, y, x + w, y + h], 12, panelbg, teal if active else edge, 3 if active else 2
    )
    tx(x + 20, y + 27, f"{n:02}", 22, teal, 6)
    tx(x + 73, y + 27, title, 26)
    tx(x + w - 22, y + 27, note, 20, dim, 1, "rm")
    if hollow:
        board.paste(surface(w - 20, hollow), (x + 10, y + 55))
    return (x + 10, y + 55, w - 20, hollow)


def footer(main, sub="", c=white):
    tx(960, 955 if sub else 1000, main, 43, c, 0, "mm")
    if sub:
        tx(960, 1021, sub, 26, dim, 2, "mm")


def metric(x, y, label, amount, c=white):
    tx(x, y, label, 21, dim, 6)
    tx(x, y + 40, amount, 34, c)


def sampleat(i, t):
    if t >= ends[i]:
        return (2.0, 0.0, pres[i])
    return history[min(len(history) - 1, round(max(0, t) * 8000)), i]


def timecode(i, t):
    return f"{int(1000 * min(t, ends[i])):03} ms"


def plot(x, y, w, h, i, t, pressure=False, axis=True):
    peak = traces["demoPeaks"][i]
    vlim = 2.5 if pressure else 1.8
    k = 2 if pressure else 1
    v = history[: int(ends[i] * 8000) + 1, i, k] / (1000.0 if pressure else 1.0)
    q = min(1, max(0, t / ends[i]))
    vals = v[: max(1, round(q * len(v)))]
    c = red if i == 0 else teal
    for a in range(4):
        yy = y + h * (1 - a / 3)
        line([(x, yy), (x + w, yy)], edge)
        if axis:
            tx(x - 14, yy, f"{vlim * a / 3:.1f}", 18, dim, 1, "rm")
    curve = [
        (x + (w * j) / (len(v) - 1), y + h - h * vals[j] / vlim)
        for j in list(range(0, len(vals), max(1, len(v) // 220))) + [len(vals) - 1]
    ]
    line(curve, c, 4)
    dot(*curve[-1], 7, c)
    return vals.max()


def align(i, u):
    # Sync at the start and the instant the air reaches the outlet, then run a common slow-motion clock.
    return ends[i] * min(max(u, 0), 1) + max(0, u - 1) * 0.49


def drain(i, t, region, scale, cx, cy, annotate=True, diag=False, custom=None):
    # y=0 at nozzle exit. Magnified longitudinal section through neck and nozzle.
    x0, y0, w, h = region
    d, L = caps[traces["ids"][i]] if custom is None else custom
    r = d / 2
    out, v, pg = sampleat(i, t)
    mn = 2.0 - out
    air = mn * 1000 / (pi * r * r)
    col = min(L, air) + max(0, (mn * 1000 - pi * r * r * L) / (81 * pi))
    s = scale

    def P(x, y):
        return (cx + x * s, cy - y * s)

    def seg(a, b, c, width=2):
        line([P(*a), P(*b)], c, width)

    def body(rr):
        return [(rr, 0), (rr, L), (9, L), (9, 23)]

    def outer():
        return [
            (12.2, 23),
            (12.2, L + 5.6),
            (15.4, L + 5.6),
            (15.4, L + 1.4),
            (r + 2.7, L + 1.4),
            (r + 1.6, 0.44),
            (r + 1.3, 0),
        ]

    def convert(path, sg):
        return [P(x * sg, y) for x, y in path]

    for side in [-1, 1]:
        a = convert(body(r), side)
        b = convert(outer(), side)
        g.polygon(a + b, fill="#678ca6")
        line(a, "#c2e4f7", 5)
        line(b, "#a4c4da", 3)
        for k in range(9):
            X = (12.49 + k * 0.32) * side
            seg((X, L + 1.55), (X, L + 5.52), "#96b5ce", 2)
        for k in [0, 1, 2]:
            if L + 6 + k * 1.52 > 22:
                continue
            seg((side * 10, L + 6 + k * 1.52), (side * 12, L + 6.62 + k * 1.52), "#c0d8e7", 4)
        seg((side * 11.4, L + 1.44), (side * 11.4, L + 5.4), "#48657d", 3)
    if diag:
        for side in (1, -1):
            line(convert([(2, 0), (2, 12), (9, 12), (9, 23)], side), gold, 3)
            line(convert(body(r), side), teal, 4)
        for sign in (-1, 1):
            dot(*P(sign * r, 0), 8, teal)
            dot(*P(sign * r, L), 8, teal)
            dot(*P(sign * 9, L), 8, teal)
        for yy in [1, 3, 5, 7, 9, 11, 13, 15, 17, 19]:
            seg((0, yy), (0, yy + 1), "#3e657a", 2)
        return
    # Fluid meniscus and shaded ketchup tracer field
    if mn > 0:
        for low, high, radius in [(0, min(col, L), r), (L, col, 9)]:
            if high <= low:
                continue
            X, Y = P(-radius, high)
            X2, Y2 = P(radius, low)
            g.rectangle([X + 2, Y, X2 - 2, Y2 + 1], fill="#c4260b")
            for j in range(65):
                u = (j + 0.5) / 65 * 2 - 1
                color = tuple(
                    int(a)
                    for a in F([145, 13, 5])
                    + F([91, 33, 13]) * (1 - 0.71 * u * u - 0.23 * u)
                    + F([28, 22, 9]) * np.exp(-(((u + 0.7) / 0.1) ** 2))
                )
                xx, yy = P(u * (radius - 0.12), high)
                line([(xx, yy), (xx, Y2)], color, max(1, round((X2 - X) / 65 + 1)))
            rng = random.Random(43 + int(low))
            for j in range(155):
                z = rng.uniform(-0.92, 0.92)
                q = (rng.uniform(0, 24) - out * 1000 / (pi * radius**2) * (1.07 - 0.44 * z**4)) % 24
                if low + 0.19 < q < high - 0.16:
                    dot(*P(z * radius, q), 1.6, "#ffa070")
        rr = 9 if col > L else r
        curve = [P(a * rr, col + 0.85 * a * a) for a in np.linspace(-1, 1, 60)]
        g.polygon(curve + [P(rr, col - 0.02), P(-rr, col - 0.02)], fill="#db3015")
        line(curve, "#ff9974", 4)
    rng = random.Random(124)
    for j in range(88):
        z = rng.uniform(-0.91, 0.91)
        a = (rng.random() * 22 - t * 9 - out * 3) % 22
        if a > col + 1 and a < 22.8 and (a > L + 0.32 or abs(z) * 9 < r - 0.18):
            dot(*P(z * 9, a), 1.1 + 1.3 * rng.random(), "#448ca9")
    if annotate:
        for z in [-5, 0, 5]:
            for j in [0, 1]:
                a = 22 - ((t * 16 + j * 3) % 6)
                if a > col + 2 and a > L + 0.8:
                    X, Y = P(z, a)
                    line([(X - 8, Y - 6), (X, Y + 1), (X + 8, Y - 6)], blue, 3)
    if t < ends[i] and v > 0.001:
        reach = min((y0 + h - cy) / s - 0.1, v * 60)
        for j in range(42):
            u = (j + 0.5) / 21 - 1
            C = tuple(
                int(k) for k in F([148, 12, 4]) + F([104, 38, 16]) * (1.0 - u * u * 0.82 - 0.15 * u)
            )
            line([P(u * r, 0), P(u * r * 0.83, -reach)], C, round(s * r / 21) + 1)


def mainshot(t, last=False):
    i = 6 if last else 0
    header(
        5 if last else 1,
        "One last squeeze" if last else "Why does the last squeeze splatter?",
        "replay" if last else "baseline",
    )
    u = mix(0.0, 1.3, ease(t, 0, 3.62)) if not last else mix(0.0, 1.51, ease(t, 0, 3.49))
    if not last:
        u = np.interp(
            t, [0, 0.45, 1.72, 2.25, 2.72, 3.35, 4], [0.29, 0.48, 0.93, 1.002, 1.067, 1.19, 1.38]
        )
    s = align(i, u)
    a = panel(24, 89, 715, 964, 1, "Wider cap" if last else "Squeeze bottle", "3D MODEL", 766)
    for r in [154, 223, 278]:
        back.ellipse([368 - r, 849 - r * 0.151, 368 + r, 849 + r * 0.151], outline=edge, width=1)
    view(a, i, s, 355, 669, 2.945, 0.57 * cos(0.91 * t + 0.36), 0.137, -0.065 * cos(1.21 * t))
    line([(46, 877), (716, 877)])
    metric(52, 930, "AIR VOLUME", "300 mL")
    metric(280, 930, "KETCHUP", "2.0 mL")
    metric(505, 930, "NOZZLE", "9.5 mm" if last else "4 mm")
    b = panel(
        757, 89, 1139, 605, 2, "Nozzle cross-section", timecode(i, s) + "   /   SLOW MOTION", 534
    )
    drain(i, s, b, 18.5, 1314, 592)
    tag(793, 190, "AIR EXITS" if u >= 1 else "SQUEEZING", teal if last or u < 1 else red)
    tx(802, 337, "AIR PRESSURE", 22, dim, 6)
    tx(801, 386, f"{sampleat(i, s)[2] / 1000:.2f} kPa", 35, teal if last else white)
    tx(801, 452, "at exit" if u >= 1 else "above ambient", 23, dim, 2)
    tx(1846, 332, "KETCHUP LEFT", 22, dim, 6, "rm")
    tx(1846, 381, f"{2 - sampleat(i, s)[0]:.2f} mL", 35, white, 0, "rm")
    if s >= ends[i]:
        tx(1845, 462, "Low pressure" if last else "Air burst", 28, teal if last else red, 0, "rm")
    c = panel(757, 712, 516, 341, 3, "Plate impact", "MACRO", 274)
    view(c, i, s, 1016, 655, 6.08, 0, 0.42, show=False)
    panel(1291, 712, 605, 341, 4, "Exit speed", "m/s")
    val = plot(1363, 865, 491, 147, i, s)
    tx(1316, 808, "PEAK SPEED", 22, dim, 6)
    tx(1857, 807, f"{val:.2f} m/s", 34, teal if last else red, 0, "rm")


def grid(t):
    header(1, "Does a wider nozzle help?", "six openings")
    u = np.interp(t, [0, 0.5, 2.34, 2.9, 3.25, 4.5], [0, 0.25, 0.86, 1, 1.083, 1.41])
    for i in range(6):
        x = 24 + (i % 3) * 628
        y = 89 + (i // 3) * 424
        s = align(i, u)
        a = panel(
            x, y, 615, 407, i + 1, f"{4 + i} mm nozzle", timecode(i, s), 341, i == 5 and u >= 1.0
        )
        view(
            (x + 11, y + 55, 166, 335),
            i,
            s,
            x + 90,
            y + 293,
            1.27,
            0.49 * cos(t * 1.2 + i * 0.16),
            0.11,
            -0.085,
        )
        view((x + 183, y + 55, 420, 286), i, s, x + 386, y + 104, 3.43, 0.45, 0.154)
        tx(x + 193, y + 364, "PEAK SPEED", 20, dim, 6)
        c = teal if i >= 3 else (red if i <= 1 else gold)
        val = history[: min(len(history), int(8000 * s) + 1), i, 1].max()
        tx(x + 584, y + 364, f"{val:.2f} m/s", 35, c, 0, "rm")
    footer(
        "Same squeeze. Six openings. Watch the last drop."
        if u < 1
        else "The 9 mm opening had the slowest jet.",
        c=teal if u >= 1 else white,
    )


def output(t):
    showshake = 12.5 <= t < 20.5
    if t < 4:
        mainshot(t)
    elif t < 8.5:
        grid(t - 4)
    elif showshake:
        shake_test(t - 12.5)
    elif t < 12.5:
        mechanism(t - 8.5)
    elif t < 25.5:
        reveal(t - 20.5)
    elif t < 29.5:
        redesign(t - 25.5)
    elif t < 34.5:
        bodytest(t - 29.5)
    elif t < 39.5:
        splatter(t - 34.5)
    elif t < 45.5:
        scoreboard(t - 39.5)
    else:
        payoff(t - 45.5)
    obj = end()
    board.paste(obj, mask=obj.getchannel("A"))
    board.paste(ui, mask=ui.getchannel("A"))
    return board


def proof(ts, name):
    a = Image.new("RGB", (1600, 450 * ((len(ts) + 1) // 2)))
    for j, t in enumerate(ts):
        im = output(t)
        a.paste(im.resize((800, 450), Image.Resampling.LANCZOS), (j % 2 * 800, j // 2 * 450))
    a.save(name, quality=95)


def mechanism(t):
    header(2, "Why does the flow suddenly speed up?", "physics")
    a = panel(24, 89, 927, 801, 1, "Air pressure", "4 mm NOZZLE", 568)
    b = panel(969, 89, 927, 801, 2, "Ketchup jet", "SLOW MOTION", 568)
    tau = np.interp(t, [0, 1.22, 2.2, 2.69, 3.18, 4], [0.032, 0.436, 0.566, 0.602, 0.641, 0.724])
    drain(0, tau, a, 19.0, 488, 624)
    pg = sampleat(0, tau)[2] / 1000.0
    tag(
        58,
        201,
        "COMPRESSED AIR" if tau < 0.604 else "AIR BREAKS THROUGH",
        blue if tau < 0.604 else red,
        20,
    )
    tag(1000, 201, timecode(0, tau), white, 21)
    pan = ease(t, 2.64, 3.98)
    view(
        b, 0, tau, 1420, 247 - 90 * pan, 6.96 + 0.51 * pan, 0.46 + 0.15 * sin(t), 0.13 + 0.43 * pan
    )
    for j, (x, label) in enumerate([(24, "Gauge pressure"), (969, "Exit speed")]):
        plot(x + 435, 746, 444, 116, 0, tau, j == 0)
        tx(
            x + 29,
            763,
            ("Peak exit speed" if j else "Pressure at exit") if tau >= ends[0] else label,
            28,
            white,
        )
        val = history[: min(len(history), int(tau * 8000) + 1), 0, 1].max()
        tx(x + 29, 826, f"{pg:.2f} kPa" if not j else f"{val:.2f} m/s", 43, blue if not j else red)
    if t < 1.46:
        caption = "Squeezing the bottle compresses the air inside."
    elif t < 2.64:
        caption = "As the ketchup drains, there’s less drag."
    else:
        caption = "Air pressure is still high. The last bit shoots out."
    footer(
        caption,
        "Based on Cuttle & MacMinn, Physical Review Letters 130, 114001 (2023)   /   Adapted for ketchup",
        red if t > 2.64 else white,
    )


def redesign(t):
    header(3, "Which cap should go on the new bottle?", "nozzle search")
    a = panel(24, 89, 927, 793, 1, "Flip cap", "3D MODEL", 578)
    b = panel(969, 89, 927, 793, 2, "Nozzle profile", "CROSS-SECTION", 578)
    q = ease(t, 0.55, 2.91)
    # discrete diameters are the actual candidates
    d = 4 + round(11 * q) * 0.5
    L = 12 - 8 * q
    yaw = -0.18 + 1.0 * ease(t, 0.0, 3.97)
    view(
        a,
        0,
        -1,
        373 + 65 * q,
        430 - 77 * q,
        9.02 - 0.81 * q,
        yaw,
        -0.49 - 0.52 * ease(t, 0.0, 3.94),
        -0.17 + 0.21 * q,
        True,
        False,
        True,
        diam=d,
    )
    drain(0, 0, b, 20.5, 1427, 633, diag=True, custom=(d, L))

    def measure(x, x2, y, col):
        line([(x, y - 12), (x, y + 12)], col, 3)
        line([(x2, y - 12), (x2, y + 12)], col, 3)
        line([(x, y), (x2, y)], col, 2)
        for z, k in [(x, 1), (x2, -1)]:
            g.polygon([(z, y), (z + 10 * k, y - 6), (z + 10 * k, y + 6)], col)

    measure(1427 - 10.25 * d, 1427 + 10.25 * d, 667, teal)
    tx(1427, 700, f"{d:g} mm", 26, teal, 6, "mm")
    for y in [633, 633 - 20.5 * L]:
        line([(1779, y), (1807, y)], white, 2)
    line([(1793, 633), (1793, 633 - 20.5 * L)], white, 2)
    tx(1840, 601 - 20.5 * L, f"{L:.1f} mm", 24, white, 6, "rm")
    metric(57, 758, "OPENING", f"4 to {d:g} mm", teal)
    metric(502, 758, "CHANNEL LENGTH", f"12 to {L:.1f} mm", teal)
    line([(1007, 791), (1063, 791)], gold, 4)
    tx(1085, 791, "Original", 27, gold)
    line([(1305, 791), (1361, 791)], teal, 4)
    tx(1382, 791, "New", 27, teal)
    count = int(2304 * ease(t, 0.05, 3.14))
    for j in range(48):
        x = 1569 + j % 12 * 22
        y = 746 + j // 12 * 27
        if count > j * 48:
            co = teal if j == 11 and count == 2304 else "#4c91ab"
        else:
            co = edge
        g.rounded_rectangle((x, y, x + 17, y + 20), 3, co)
    footer(
        "48 cap designs. 48 squeezes each."
        if count < 2304
        else "Lowest median peak speed in the cap test.",
        f"{count:,}  /  2,304 simulated runs     •     12 opening widths     ×     4 channel lengths",
        teal if count == 2304 else white,
    )


def head2head(t):
    header(4, "Which cap slows the final jet?", "head to head")
    u = np.interp(
        t, [0, 0.62, 2.04, 2.6, 2.97, 3.74, 5], [0.05, 0.38, 0.93, 0.998, 1.04, 1.174, 1.4]
    )
    for j, i in enumerate([0, 6]):
        x = 24 + 945 * j
        c = red if not j else teal
        tau = align(i, u)
        a = panel(
            x,
            89,
            927,
            800,
            j + 1,
            "Original cap" if not j else "Redesigned cap",
            "4 × 12 mm" if not j else "9.5 × 4 mm",
            560,
        )
        p = ease(t, 2.7, 4.15)
        view(a, i, tau, x + 438, 236 - p * 61, 7.05, 0.61 - 0.21 * sin(t), 0.13 + 0.47 * p)
        tag(x + 29, 184, timecode(i, tau), dim, 22)
        tag(x + 710, 184, "AIR EXITS" if u >= 1 else "FLOWING", c, 21)
        val = plot(x + 88, 789, 779, 77, i, tau)
        tx(x + 39, 739, "Peak exit speed", 28)
        tx(x + 884, 739, f"{val:.2f} m/s", 37, c, 0, "rm")
    footer(
        "Same air. Same ketchup. Same squeeze rate."
        if u < 1
        else "The wider, shorter cap slows the jet.",
        "Slow motion aligned at air exit   /   300 mL of air   /   2 mL of ketchup   /   14 mL/s squeeze",
        white if u < 1 else teal,
    )


def results(t):
    v = traces["validation"]
    n = round(1 + 119 * ease(t, 0.04, 2.70))
    header(
        4,
        "Will it work across 120 new squeezes?" if n < 120 else "78% lower median peak speed",
        "paired tests",
    )
    for j, i in enumerate([0, 6]):
        x = 24 + 945 * j
        c = red if not j else teal
        panel(
            x,
            89,
            927,
            792,
            j + 1,
            "Original cap" if not j else "Redesigned cap",
            f"{n:03} / 120   PAIRED RUNS",
        )
        for k in range(3):
            X = x + 25 + 295 * k
            y = 208
            title = ["First flow", "Air exit", "Plate impact"][k]
            tx(X + 138, 176, title, 22, dim, 0, "mm")
            back.rounded_rectangle((X - 2, y - 2, X + 280, y + 204), 6, edge)
            board.paste(surface(278, 202), (X, y))
            phase = [0.24, 0.79, 1.012][k] + [0.55, 0.24, 0.23][k] * ease(t, 0.06, 3.1)
            view(
                (X, y, 278, 202),
                i,
                align(i, phase),
                X + 136,
                y + 39,
                2.48,
                0.54,
                0.22 if k < 2 else 0.39,
            )
        tx(x + 26, 474, "Median peak speed", 31, white)
        value = np.median(v[j, :n])
        tx(x + 885, 472, f"{value:.2f} m/s", 47, c, 3, "rm")
        for k in range(5):
            yy = 768 - 57 * k
            line([(x + 99, yy), (x + 881, yy)], edge, 2)
            tx(x + 80, yy, f"{0.6 * k:.1f}", 20, dim, 1, "rm")
        for k in range(n):
            xx = x + 99 + 782 * k / 119
            yy = 768 - 95 * v[j, k]
            dot(xx, yy, 4.4, c)
        yy = 768 - 95 * value
        for k in range(38):
            line([(x + 100 + k * 20, yy), (x + 110 + k * 20, yy)], white, 2)
        tx(x + 102, 805, "1", 19, dim, 1)
        tx(x + 481, 804, "Matched squeeze", 22, dim, 2, "mm")
        tx(x + 884, 805, "120", 19, dim, 1, "rm")
        line([(x + 31, 850), (x + 895, 850)], edge, 10)
        line([(x + 31, 850), (x + 31 + 864 * n / 120, 850)], c, 10)
    footer(
        "Different amounts of air, squeeze rates and sauce thicknesses."
        if n < 120
        else "78% lower median peak speed across 120 pairs.",
        f"{2304 + 2 * n:,} simulations   /   Droplet spray is illustrative   /   No physical tests",
        teal if n == 120 else white,
    )


def middle(t):
    if t < 12.5:
        mechanism(t - 8.5)
    elif t < 16.5:
        redesign(t - 12.5)
    elif t < 21.5:
        head2head(t - 16.5)
    else:
        results(t - 21.5)


def encode():
    start = time.time()
    p = subprocess.Popen(
        [
            ff,
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "1920x1080",
            "-r",
            "30",
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "14",
            "-threads",
            "5",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            "animation.mp4",
        ],
        stdin=subprocess.PIPE,
    )
    for j in range(1500):
        im = output(j / 30)
        if j in (679, 991, 1157, 1330, 1475):
            im.save(f"frame{j}.png")
        p.stdin.write(im.tobytes())
        if j % 100 == 0:
            print(j, round(time.time() - start, 1), flush=True)
    p.stdin.close()
    assert p.wait() == 0


shake_data = [shake.film(False), shake.film(True)]


def coating(cx, top, z, v, t, opened, flow):
    # Enlarged wall section. The vertical scale of the thin film is exaggerated.
    cy = top + 397

    def wall(y):
        return 157.0 - 97 * ease(y, 212, 302)

    for side in [-1, 1]:

        def edgepts(offset):
            return [(cx + side * (wall(y) + offset), top + y) for y in range(0, 341, 2)]

        g.polygon(edgepts(0) + edgepts(14)[::-1], fill="#53758e")
        line(edgepts(0), "#c5eaff", 4)
        line(edgepts(12), "#95b4c8", 3)

        def loop(points):
            return [(cx + side * x, top + y) for x, y in points]

        for j in range(2):
            line(loop([(62, 309 + 12 * j), (81, 312 + 12 * j)]), "#92b5cd", 5)
        g.polygon(
            loop(
                [
                    (93, 327),
                    (93, 368),
                    (37, 368),
                    (28, 397),
                    (16, 397),
                    (16, 339),
                    (60, 339),
                    (60, 327),
                ]
            ),
            fill="#7896ab",
        )
        line(loop([(16, 397), (16, 339), (60, 339), (60, 327)]), "#c6e1f2", 4)
        line(loop([(93, 327), (93, 368), (37, 368), (28, 397)]), "#abc6d8", 3)
        for k in range(7):
            line(loop([(69 + 3 * k, 332), (69 + 3 * k, 362)]), "#b4cedf", 1)
        # Film follows the measured mean wall displacement into the neck.
        a = 42 + v * 13.5 + 5 * side
        b = a + (1 - z) * 157
        if b > a + 0.3:
            for layer, col in [(0, "#ab1c09"), (4, "#e3340f"), (9, "#f94914")]:
                pts = []
                for k in range(45):
                    q = k / 44
                    yy = a + (b - a) * q
                    bulge = (
                        1
                        + 0.13 * sin(11 * q + side * 1.3)
                        + 0.06 * sin(25 * q)
                        + 0.49 * np.exp(-(((q - 0.84) / 0.12) ** 2))
                    )
                    thickness = (
                        (25 - layer)
                        * bulge
                        * (1 - z) ** 0.26
                        * (max(0.0, 1 - (2 * q - 1) ** 6)) ** 0.48
                    )
                    pts.append((wall(yy) - thickness - 2 - layer * 0.6, yy))
                tail = [(wall(yy) - 2 - layer * 0.6, yy) for xx, yy in reversed(pts)]
                g.polygon(loop(pts + tail), fill=col)
            if z < 0.88:
                line(loop(pts[29:39]), "#ff9c6d", 3)
        if z > 0.002 and z < 0.993:
            for k in range(2):
                q = (t * 3.7 + side * 0.24 + k * 0.55) % 1
                yy = 241 + q * 94
                if yy > b - 6:
                    g.ellipse(
                        (
                            cx + side * (wall(yy) - 10) - 7,
                            top + yy - 13,
                            cx + side * (wall(yy) - 10) + 7,
                            top + yy + 11,
                        ),
                        fill="#e43c11",
                    )
    # Accumulated sauce in the neck and nozzle
    amount = max(0.0, z - flow)
    if amount > 0.001:
        upper = 340 - 76 * max(0, amount - 0.115) / 0.885
        for y in range(int(upper), 398):
            if y < 340 and amount <= 0.115:
                continue
            if y < 397 - 57 * amount / 0.115:
                continue
            r = wall(y) - 2 if y < 340 else 14
            c = "#cb250b" if y < 340 else "#da2c0c"
            line([(cx - r, top + y), (cx + r, top + y)], c, 2)
            line([(cx - 0.78 * r, top + y), (cx + 0.51 * r, top + y)], "#e9380d", 2)
        if amount > 0.115:
            line(
                [
                    (cx + u * (wall(upper) - 2), top + upper + 4 - 6 * u * u)
                    for u in np.linspace(-1, 1, 60)
                ],
                "#ff9d7a",
                4,
            )
    if not opened:
        g.rounded_rectangle(
            (cx - 94, cy - 23, cx + 94, cy + 11), 5, fill="#9cbaca", outline=white, width=2
        )
        line([(cx - 90, cy - 18), (cx + 90, cy - 18)], "#527189", 3)
    elif amount > 0 and flow > 0.01:
        line([(cx, cy), (cx, cy + 24)], "#d82e0b", 24)


def shake_test(t):
    header(2, "Why do we have to shake the bottle first?", "shake test")
    # Keep the deceleration phase visible at 30 fps.
    tm = np.interp(
        t,
        [0, 0.79, 1.09, 1.38, 2.11, 2.41, 2.7, 3.43, 3.73, 4.02, 4.72, 8],
        [0, 0.1, 0.171, 0.19, 0.52, 0.591, 0.61, 0.94, 1.011, 1.03, 1.39, 1.39],
    )
    phase = round(tm / 0.00025)
    opened = ease(t, 4.88, 5.22)
    pour = np.interp(t, [0, 5.24, 6.48, 7.29, 8], [0, 0, 0.606, 0.704, 0.769])
    for j in range(2):
        x = 24 + 945 * j
        cx = x + 664
        tt, y, shear, speed, travel, z = shake_data[j][phase]
        region = panel(
            x, 89, 927, 800, j + 1, "Three shakes" if j else "Held still", "SAME 2 mL COATING", 730
        )
        lift = 2.16 * j * 82 * ease(t, 0.05, 0.69) * (1 - ease(t, 4.01, 4.70))
        if t >= 4.01 and j:
            lift = 2160 * y
        by = 724 - lift + 2160 * y
        bx = x + 220 + j * 11 * sin(15 * tm) * ease(t, 0.05, 0.7) * (1 - ease(t, 4.34, 4.91))
        wobble = (
            (sin(tm * 15 + 0.01) * 0.075 + 0.018)
            * j
            * ease(t, 0.04, 0.62)
            * (1 - ease(t, 4.31, 4.89))
        )
        view(region, 0, 0, x + 220, 724, 2.16, show=False, pitch=0.19)
        view(
            region,
            0,
            pour * j,
            bx,
            by,
            2.16,
            0.21 * cos(2.8 * t),
            0.19,
            wobble,
            table=False,
            opening=opened,
            press=ease(t, 5.23, 6.16),
        )
        line([(x + 426, 176), (x + 426, 842)], edge)
        tx(cx, 188, "INSIDE THE BOTTLE", 23, dim, 6, "mm")
        fraction = sampleat(0, pour)[0] / 2 if j else 0
        coating(cx, 220, z, travel * 1000, t, opened > 0.4, fraction)
        if not j or tm < 0.18:
            tx(cx, 323, "STUCK", 24, gold, 6, "mm")
        elif t < 4.39:
            tx(cx, 325, "SLIDING", 23, teal, 6, "mm")
        else:
            tx(cx, 328, "DRAINED" if fraction > 0.999 else "AT THE CAP", 23, teal, 6, "mm")
        if j and 0.69 < t < 4.72:
            count = sum(tm > m for m in [0.19, 0.61, 1.03])
            for k in range(3):
                dot(x + 57, 420 + 44 * k, 10, teal if k < count else dim, k < count, 3)
            for strike in (1.09, 2.41, 3.73):
                q = (t - strike + 0.2) / 0.51
                if 0 < q < 1:
                    for k in range(3):
                        yy = 330 + q * 173 + k * 28
                        line(
                            [(x + 343, yy), (x + 356, yy + 12), (x + 369, yy)],
                            teal if k == 2 else "#458c98",
                            4,
                        )
        if t < 5.22:
            tx(cx, 686, "COLLECTED AT CAP", 23, dim, 6, "mm")
            tx(cx, 742, f"{z * 2:.1f} mL", 47, teal if j else gold, 3, "mm")
            # Area strip fills from the dynamically computed transported fraction.
            line([(cx - 166, 804), (cx + 166, 804)], "#294859", 10)
            if z > 0.003:
                line([(cx - 166, 804), (cx - 166 + z * 332, 804)], teal, 10)
        else:
            tx(cx, 686, "DISPENSED", 23, dim, 6, "mm")
            tx(cx, 742, f"{2 * fraction:.1f} mL", 47, teal if j else gold, 3, "mm")
            tx(cx, 808, "Ketchup" if j and fraction > 0.001 else "Only air", 28, white, 0, "mm")
    if t < 1.26:
        title = "Gravity alone can’t move this thin layer."
    elif t < 4.64:
        title = "The bottle stops. The ketchup keeps moving."
    elif t < 6.44:
        title = "Now give both bottles the same squeeze."
    else:
        title = "Only the shaken bottle delivers ketchup."
    footer(
        title,
        "Wall film model   /   1.1 mm coating   /   12 Pa yield stress   /   Slow motion",
        teal if t >= 6.03 else white,
    )


bench = np.loadtxt("data/designs.csv", delimiter=",", skiprows=1)
hits = np.loadtxt("data/landings.csv", delimiter=",", skiprows=1).reshape(120, 2, 9)
doses = bench[:, 10:12]
miss = hits[:, :, 3] > 0


def callout(x, y, X, Y, s, c=teal, side=1):
    dot(x, y, 11, c, False, 3)
    dot(x, y, 4, c)
    line([(x + side * 11, y), (X - side * 32, Y), (X - side * 9, Y)], c, 2)
    tx(X, Y, s, 26, c, 0, "lm" if side == 1 else "rm")


def reveal(t):
    header(3, "Can one bottle solve both problems?", "redesign")
    a = panel(24, 89, 752, 801, 1, "New squeeze bottle", "FOLD   /   CONCEPT", 734)
    b = panel(793, 89, 1103, 801, 2, "Inside the new bottle", "CUTAWAY", 734)
    q = ease(t, 0.78, 2.42)
    f = ease(t, 2.13, 4.51)
    view(
        a,
        9,
        0,
        382,
        770,
        3.41,
        0.78 * cos(t * 0.92),
        0.115,
        0.095 * cos(t * 0.8),
        table=False,
        opening=ease(t, 0.4, 1.03),
        press=0.48 * f,
    )
    view(
        b,
        9,
        0,
        1341,
        788,
        3.56,
        0.15 * (1 - q),
        0.04,
        table=False,
        cut=-51 + 102 * q,
        folding=f * 0.98,
        press=0.86 * f,
    )
    if t < 1.59:
        tag(839, 202, "DESIGN GOALS", teal, 23)
        tx(839, 297, "No shaking", 36, white, 3)
        tx(839, 359, "No splatter", 36, white, 3)
    else:
        callout(1343, 193, 1579, 225, "Air inlet", blue)
        callout(1318 - 57 * (1 - f), 419, 1090, 358, "Soft pouch", teal, -1)
        callout(1364 + 42 * (1 - f), 660, 1576, 635, "Ketchup", gold)
        callout(1339, 773, 1108, 792, "One-way outlet", teal, -1)
        if t > 2.23:
            for sign in [-1, 1]:
                for i in range(3):
                    x = 1340 + sign * (165 + (i * 28 - t * 71) % 84)
                    y = 517
                    line([(x + 14 * sign, y - 14), (x, y), (x + 14 * sign, y + 14)], blue, 5)
    if t < 1.66:
        footer("Let’s redesign the whole bottle.", "Two goals   /   No shaking   /   No splatter")
    elif t < 3.36:
        footer("Air pushes on a sealed pouch.", "The sauce stays separate from the air around it.")
    else:
        footer(
            "The pouch folds toward the cap.",
            "A one-way outlet keeps air from getting back in.",
            teal,
        )


def current(i, t):
    if i == 8:
        return sampleat(0, t)[0]
    arr = liner_curve["hist"]
    if t >= ends[9]:
        return float(liner_curve["ml"])
    return arr[min(len(arr) - 1, round(t * 8000)), 0]


def pocket(x, y, amount):
    # Longitudinal diagram of the final pocket. A pair of flexible sidewalls
    # meet as the outer shell pushes the sauce into a broad outlet.
    r = amount / 2.0
    for side in [-1, 1]:
        pts = [
            (x + side * ix, y + iy)
            for ix, iy in [
                (130, 0),
                (123, 55),
                (115, 120),
                (102, 174),
                (87, 200),
                (67, 220),
                (67, 285),
            ]
        ]
        line(pts, "#759ab0", 13)
        line(pts, "#bdd7eb", 4)
        g.polygon(
            [
                (x + side * 80, y + 275),
                (x + side * 80, y + 317),
                (x + side * 36, y + 317),
                (x + side * 34, y + 332),
                (x + side * 29, y + 332),
                (x + side * 29, y + 275),
            ],
            fill="#7896ab",
        )
        for k in range(6):
            xx = x + side * (48 + 5 * k)
            line([(xx, y + 281), (xx, y + 311)], "#abc6d8", 2)
    w = 26
    high = y + 269 - r * 172
    for yy in np.arange(round(high), y + 323):
        h = (yy - high) / (323 + y - high)
        rad = w if yy > y + 275 else w + 50 * r**0.72 * max(0.0, sin(pi * h)) ** 0.68
        line([(x - rad, yy), (x + rad, yy)], "#b11a04", 2)
        line([(x - rad * 0.8, yy), (x + rad * 0.67, yy)], "#eb330c", 2)
        line([(x - rad * 0.62, yy), (x - rad * 0.50, yy)], "#ff7656", 2)
    for side in [-1, 1]:
        contour = []
        for yy in range(y + 2, y + 277):
            if yy < high:
                rr = 7.0 + 4 * cos(0.05 * yy) + 23 * ease(yy, high - 24, high)
            else:
                rr = 30 + 50 * r**0.72 * sin(pi * (yy - high) / (323 + y - high)) ** 0.68
            contour.append((x + side * rr, yy))
        line(contour, teal, 7)
        line([(x + side * 30, y + 275), (x + side * 30, y + 317)], teal, 5)
        xx = x + side * 91
        for k in range(2):
            line(
                [
                    (xx + side * (12 + k * 15), y + 72),
                    (xx + side * k * 15, y + 83),
                    (xx + side * (12 + k * 15), y + 94),
                ],
                blue,
                4,
            )
    line([(x - 26, y + 325), (x + 26, y + 325)], teal, 5)


def bodytest(t):
    header(4, "Test 1    /    Will it dispense without shaking?", "paired test")
    s = ease(t, 0.55, 3.18) * 0.495
    press = ease(t, 0.55, 2.41)
    for j in range(2):
        x = 24 + 945 * j
        cx = x + 682
        region = panel(
            x,
            89,
            927,
            799,
            j + 1,
            "Original bottle" if not j else "New bottle",
            "NO SHAKING",
            728,
            active=j == 1 and t > 3.0,
        )
        view(
            region, j + 8, s * j, x + 234, 684, 2.89, 0.29 * cos(1.31 * t), 0.16, -0.03, press=press
        )
        line([(x + 473, 172), (x + 473, 844)], edge)
        tx(cx, 204, "WALL COATING" if not j else "SEALED POUCH", 23, dim, 6, "mm")
        vol = j * current(9, s)
        if j == 0:
            coating(cx, 249, 0, 0, t, True, 0)
            tx(cx, 350, "STUCK", 24, gold, 6, "mm")
        else:
            pocket(cx, 269, 2.0 - vol)
            if s < ends[9] and vol > 0.015:
                line([(cx, 595), (cx, 649)], "#df310e", 40)
        tx(cx, 699, "DISPENSED", 23, dim, 6, "mm")
        tx(cx, 751, f"{vol:.2f} mL", 49, teal if j else gold, 3, "mm")
        tx(
            cx,
            825,
            "Same squeeze" if t < 2.39 else ("Sauce delivered" if j else "Only air"),
            29,
            white,
            0,
            "mm",
        )
    footer(
        "2 mL left in each bottle. No shakes."
        if t < 2.5
        else "The pouch delivered 1.62 mL on the first squeeze.",
        "One simulated squeeze   /   Same sauce and bottle squeeze rate   /   4 mm vs 9.5 mm outlet",
        white if t < 2.5 else teal,
    )


def ring(cx, cy, sc, ph):
    for a in np.arange(0, pi * 2, pi / 22):
        pts = []
        for z in np.linspace(a, a + 0.089, 6):
            f = 1 + 25 * sin(z) * cos(ph) * 0.00054
            pts.append(
                (cx + 25 * cos(z) * sc * f, cy + sc * (55 * cos(ph) + 25 * sin(z) * sin(ph)) * f)
            )
        line(pts, "#118689", 3)


def radius(i, t):
    a = points(i, t)
    floor = a[a[:, 1] > 40]
    return 0 if not len(floor) else np.linalg.norm(floor[:, [0, 2]], axis=1).max()


def splatter(t):
    header(4, "Test 2    /    Where does the ketchup land?", "paired test")
    phase = np.interp(
        t, [0, 1.2, 2.19, 2.75, 3.59, 4.4, 5], [0.16, 0.69, 0.989, 1.064, 1.21, 1.43, 1.49]
    )
    for j in range(2):
        x = 24 + 945 * j
        i = 8 + j
        a = panel(
            x,
            89,
            927,
            799,
            j + 1,
            "Original bottle" if not j else "New bottle",
            "SAUCE AT OUTLET",
            572,
        )
        tau = align(i, phase)
        pan = ease(t, 2.38, 3.95)
        ph = 0.168 + 0.82 * pan
        s = 7.19 + 1.67 * pan
        cy = 236 - 55 * pan
        view(a, i, tau, x + 462, cy, s, 0.48, ph, show=False)
        if pan < 0.99:
            view(a, i, 0, x + 462, cy - 268 * pan, s, 0.48, ph, table=False)
        if t > 2.9:
            ring(x + 462, cy, s, ph)
        rr = radius(i, tau)
        c = red if rr > 25 else teal
        if t > 3.36:
            tag(x + 33, 198, "OUTSIDE TARGET" if rr > 25 else "INSIDE TARGET", c, 21)
            tag(x + 717, 198, "1.62 mL out" if j else "2.00 mL out", white, 21)
        else:
            tag(x + 33, 198, f"{round(1000 * min(tau, ends[i]))} ms", dim, 20)
        tx(x + 33, 769, "Farthest deposit" if t > 3.46 else "Spread so far", 27, white)
        tx(x + 33, 825, f"{rr:.1f} mm", 38, c, 3)
        tx(x + 873, 769, "Target radius", 25, dim, 0, "rm")
        tx(x + 873, 825, "25 mm", 38, white, 3, "rm")
        line([(x + 400, 799), (x + 642, 799)], edge, 10)
        line([(x + 400, 799), (x + 400 + min(241, rr * 6.9), 799)], c, 10)
        line([(x + 572, 774), (x + 572, 824)], gold, 3)
    if t < 2.98:
        footer(
            "This time, both outlets start full.",
            "Same 2 mL   /   Slow motion aligned at the end of each pour",
        )
    else:
        footer(
            "Only the original crossed the ring.",
            "Splatter in this model means sauce landed over 25 mm from the center.",
            teal,
        )


def scoreboard(t):
    header(5, "Do both fixes hold up across 120 pairs?", "results")
    n = round(1 + 119 * ease(t, 0, 3.17))
    for j in range(2):
        x = 24 + 945 * j
        cx = x + 556
        a = panel(
            x,
            89,
            927,
            797,
            1 + j,
            "Original bottle" if not j else "New bottle",
            f"{n:03} / 120 PAIRS",
            720,
            j and n == 120,
        )
        view(
            (x + 12, 188, 347, 575),
            8 + j,
            0,
            x + 173,
            655,
            2.51,
            0.38 * cos(t),
            0.16,
            -0.115,
            table=False,
            opening=0,
        )
        line([(x + 354, 187), (x + 354, 818)], edge)
        for k in range(2):
            y = 211 + k * 324
            tx(
                x + 395,
                y,
                "At least 1 mL without shaking" if not k else "Splatter beyond 25 mm",
                29,
                white,
            )
            passed = (doses[:, j] >= 1.0) if not k else ~miss[:, j]
            value = sum(passed[:n]) if not k else sum(~passed[:n])
            c = teal if j else (gold if not k else red)
            tx(x + 390, y + 77, str(value), 68, c, 3)
            tx(x + 536, y + 83, f"/ {n} trials", 30, dim, 2)
            for z in range(120):
                col = teal if passed[z] else ("#a87948" if k == 0 else red)
                xx = x + 401 + z % 20 * 24
                yy = y + 135 + z // 20 * 23
                dot(xx, yy, 7, col if z < n else "#233d4d")
        line([(x + 392, 489), (x + 882, 489)], edge)
    if n < 120:
        footer(
            "Different squeeze rates, fill levels and sauce thicknesses.",
            "One dot per trial   /   Green means the bottle passed that test.",
        )
    else:
        footer(
            "120 no-shake pours. Zero splatters past the ring.",
            "Simulation only   /   25 mm radius   /   No physical bottle tests",
            teal,
        )


def payoff(t):
    header(6, "One last squeeze", "replay")
    a = panel(24, 89, 721, 957, 1, "New bottle", "NO SHAKING", 737)
    b = panel(762, 89, 1134, 599, 2, "Plate impact", "SLOW MOTION", 533)
    tau = np.interp(t, [0, 0.5, 2.14, 2.81, 3.7, 4.5], [0.01, 0.146, 0.298, 0.345, 0.49, 0.56])
    view(a, 9, tau, 353, 691, 2.965, 0.61 * cos(t * 0.95), 0.125, -0.035)
    pan = ease(t, 2.2, 4.09)
    ph = 0.13 + 0.9 * pan
    sc = 7.16 + 2.35 * pan
    y = 218 - 59 * pan
    view(b, 9, tau, 1329, y, sc, 0.45, ph, show=False)
    if pan < 0.99:
        view(b, 9, 0, 1329, y - 272 * pan, sc, 0.45, ph, table=False)
    if t > 2.7:
        ring(1329, y, sc, ph)
    line([(52, 898), (715, 898)])
    metric(59, 948, "SHAKES", "0", teal)
    metric(245, 948, "DISPENSED", f"{current(9, tau):.2f} mL", white)
    metric(536, 948, "OUTLET", "9.5 mm")
    panel(762, 706, 1134, 340, 3, "Final result", "MODEL ONLY")
    tx(1325, 838, "No shaking. No splatter past the ring.", 45, teal, 3, "mm")
    tx(1325, 930, "A collapsible pouch and a short, wide outlet.", 35, white, 0, "mm")
    tx(
        1325,
        997,
        "120 matched trials   /   25 mm radius   /   Prototype simulation",
        24,
        dim,
        1,
        "mm",
    )


if __name__ == "__main__":
    setup()
    if "render" in sys.argv:
        encode()
    else:
        proof([1.65, 7.33, 9.63, 11.48, 13.02, 15.9, 18.66, 19.7, 22.8, 25.4], "two.jpg")
