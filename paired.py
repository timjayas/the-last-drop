"""Two distinct bottle tests. Original gravity collection and an ideal guided-collapse liner."""

from model import *
import json

RING = 25.0  # mm from centre
MIN_DOSE = 1.0  # mL
N = 120
G = 9.81
D = 9.5
L = 4.0
REF = 4.0
PATH = 0.018 * 0.004


def collect(a, thickness):
    # Stationary coating as in shake.py. No motion impulse.
    air, q, V, y, K, n = a.T
    wall = rho * G * thickness
    ratio = np.maximum(0, 1 - y / wall)
    speed = (
        thickness
        * (np.maximum(wall - y, 0) / K) ** (1 / n)
        * ratio
        * (ratio / (2 + 1 / n) + (1 - ratio) / (1 + 1 / n))
    )
    return V * np.clip((1.4 * speed - 0.004) / ((V * 1e-6) / (0.150 * thickness)), 0.0, 1.0)


def liner(a, film, opening, dt=0.0005):
    # Squeeze compresses the air *outside* the liner. Product does not vent that air.
    air, q, V, y, K, b = a.T
    r = D * 0.0005
    area = pi * r * r
    dead = area * (L * 0.001) * 1.0e6 + film
    available = np.maximum(V - dead, 0.0)
    disp = np.zeros(len(a))
    vel = np.zeros_like(disp)
    end = np.zeros_like(disp)
    peak = disp.copy()
    hist = []
    rh = 0.018 * 0.004 / (0.018 + 0.004)
    for step in range(int(1.5 / dt)):
        t = step * dt
        h = available - disp
        active = h > 0.0
        if not active.any():
            break
        pg = atm * (air / (air - q * t + disp) - 1)
        # The last sauce is swept through an 18 x 4 mm molded flow path.
        length = h * 1.0e-6 / PATH
        head = (
            pg
            + rho * G * (length + 0.004)
            - opening
            - 2 * 0.05 / r
            - 2 * y * (length / rh + 0.004 / r)
        )
        drag = (
            2
            * K
            * ((3 * b + 1) / b) ** b
            * (length / rh * (area / (PATH * rh)) ** b + 0.004 / r ** (b + 1))
        )
        d = 0.5 * rho / 0.78**2
        drive = np.maximum(head, 0.0)
        lo = np.zeros_like(head)
        hi = np.sqrt(drive / d)
        for _ in range(14):
            mid = (lo + hi) * 0.5
            low = drag * mid**b + d * mid**2 < drive
            lo = np.where(low, mid, lo)
            hi = np.where(low, hi, mid)
        vel = np.where(active, 0.5 * (lo + hi), 0.0)
        hist.append(np.column_stack([disp, vel, np.where(active, pg, 0)]))
        peak = np.maximum(peak, vel)
        delta = vel * area * 1.0e6 * dt
        end = np.where(active & (delta >= h), t + dt * h / np.maximum(delta, 1.0e-10), end)
        disp = np.minimum(disp + delta, available)
    assert np.all(end > 0)
    return peak, end, np.zeros_like(end), disp, np.asarray(hist)


def outdata(i, a, info, dt, save=True):
    old = solve([control], a, dt=dt, save=True)
    new = liner(a, *info, dt)
    if save:
        destination = "demo" if i == 1 else "paired"
        jets = []
        for j in range(len(a)):
            for k in range(2):
                stop = [old[1][0, j], new[1][j]][k]
                total = [a[j, 2], new[3][j]][k]
                series = [old[4][:, 0, j, :2], new[4][:, j, :2]][k][: int(np.ceil(stop / dt))]
                jets.append(
                    dict(
                        d=[4, 9.5][k],
                        end=stop,
                        pressure=[old[2][0, j], 0.0][k],
                        series=np.round(series, 7).tolist(),
                        dt=dt,
                        ml=total,
                    )
                )
        Path("data/" + destination + ".json").write_text(json.dumps(jets, separators=(",", ":")))
        if i == 1:
            np.savez(
                "data/liner.npz", hist=new[4][:, 0, :], end=new[1][0], ml=new[3][0], peak=new[0][0]
            )
    return old, new


def run():
    a = sample(N, 77981)
    rng = np.random.default_rng(6312)
    thickness = rng.uniform(0.0009, 0.0031, N)
    film = rng.uniform(0.055, 0.175, N)
    opening = rng.uniform(215, 545, N)
    # Chamber test after the same 1.4 second wait. Full mobile volume at the outlet for splash test.
    received = collect(a, thickness)
    old, new = outdata(N, a, (film, opening), 0.0005)
    # A conventional bottle can only give what arrived at its mouth. A blocked outlet gives no dose.
    y = received >= pi * (REF / 2) ** 2 * 12 / 1000
    dose = np.zeros(N)
    if y.any():
        mobile = a[y].copy()
        mobile[:, 2] = received[y]
        # Vent air when a coating has failed to prime the outlet. Otherwise solve the collected slug.
        solved = solve([control], mobile, dt=0.0005)
        assert np.all(solved[1] <= 1.5)
        dose[y] = mobile[:, 2]
    print(
        "No shake >=1mL",
        sum(dose >= MIN_DOSE),
        sum(new[3] >= MIN_DOSE),
        np.median(dose),
        np.median(new[3]),
        np.min(new[3]),
    )
    print("Peak m/s", np.median(old[0]), np.median(new[0]), "Durations", old[1].max(), new[1].max())
    with open("data/designs.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            "id air_ml input_ml_s remaining_ml yield_pa K n coating_mm liner_film_ml valve_pa original_dose_ml new_dose_ml original_peak_m_s new_peak_m_s original_breakout_pa original_end_s new_end_s".split()
        )
        for j in range(N):
            w.writerow(
                [
                    j + 1,
                    *a[j],
                    1000 * thickness[j],
                    film[j],
                    opening[j],
                    dose[j],
                    new[3][j],
                    old[0][0, j],
                    new[0][j],
                    old[2][0, j],
                    old[1][0, j],
                    new[1][j],
                ]
            )
    a1 = np.array([[300.0, 14.0, 2.0, 12.0, 9.0, 0.38]])
    o, n = outdata(1, a1, (np.array([0.1]), np.array([340.0])), 0.000125)
    print("demo end, ml, peak", n[1], n[3], n[0])


if __name__ == "__main__":
    run()
