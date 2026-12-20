"""Squeezed air and a two-section, shear-thinning liquid column. SI except mL and mm as indicated."""

import sys, csv
from pathlib import Path
import numpy as np

pi = np.pi
rho = 1080.0
atm = 101325.0
# bore and length in mm
caps = [(d, l) for l in (4, 8, 12, 16) for d in np.arange(4, 10, 0.5)]
control = caps.index((4, 12))
six = [caps.index((d, 12)) for d in range(4, 10)]


def sample(n, seed):
    # air mL, withdrawal rate mL/s, initial ketchup mL, tau0, consistency, index
    return np.random.default_rng(seed).uniform(
        [195, 6, 1.6, 7, 6, 0.32], [375, 22, 2.8, 19, 13, 0.43], (n, 6)
    )


def solve(ids, conditions, dt=0.0005, save=False):
    air, Q, initial, tau, K, b = conditions.T
    diam, length = np.array([caps[k] for k in ids]).T[:, :, None]
    r = diam * 0.0005
    R = 0.009
    area = pi * r * r
    neckarea = pi * R * R
    full = area * length * 1000
    assert np.all(initial >= full)
    out = r * 0 + initial * 0
    time = out.copy()
    p_end = out.copy()
    last = out.copy()
    hist = []
    v = np.zeros_like(out)
    peak = out.copy()
    # Approximate Herschel-Bulkley wall stress at power-law corrected wall shear rate.
    coeff = K * ((3 * b + 1) / b / r) ** b
    neckcoeff = K * ((3 * b + 1) / b / R * area / neckarea) ** b
    d = 0.5 * rho / 0.78**2
    for step in range(round(1.6 / dt)):
        t = step * dt
        h = initial - out
        active = h > 0
        if not active.any():
            break
        pg = atm * (air / (air - Q * t + out) - 1)
        ln = np.maximum(h - full, 0) * 1.0e-6 / neckarea
        lb = np.minimum(h, full) * 1.0e-6 / area
        head = pg + rho * 9.81 * (lb + ln) - 2 * 0.05 / r - 2 * tau * (lb / r + ln / R)
        drag = 2 * (lb / r * coeff + ln / R * neckcoeff)
        # Monotonic root for drag * u^b + d*u^2 = available pressure
        drive = np.maximum(head, 0)
        lo = np.zeros_like(v)
        hi = np.sqrt(drive / d)
        for _ in range(13):
            mid = 0.5 * (lo + hi)
            under = drag * mid**b + d * mid**2 < drive
            lo = np.where(under, mid, lo)
            hi = np.where(under, hi, mid)
        v = np.where(active, (lo + hi) / 2, 0)
        if save:
            hist.append(np.stack([out.copy(), v, np.where(active, pg, 0)], axis=-1))
        peak = np.maximum(v, peak)
        delta = v * area * 1.0e6 * dt
        finish = active & (delta >= h)
        te = t + dt * h / np.maximum(delta, 1.0e-10)
        time = np.where(finish, te, time)
        p_end = np.where(finish, atm * (air / (air - Q * te + initial) - 1), p_end)
        last = np.where(finish, v, last)
        out = np.minimum(initial, out + delta)
    assert np.all(time > 0)
    return peak, time, p_end, last, np.asarray(hist)


if __name__ == "__main__":
    Path("data").mkdir(exist_ok=True)
    params = sample(48, 1675)
    audit = sample(120, 913)
    search = solve(list(range(48)), params)
    med = np.median(search[0], axis=1)
    best = int(med.argmin())
    print("leader", best, caps[best], med[best], "six", med[six], flush=True)
    test = solve([control, best], audit)
    typical = np.array([[300, 14, 2.0, 12, 9, 0.38]])
    ids = six + [best] + [caps.index((4, 4))]
    ex = solve(ids, typical, dt=0.000125, save=True)
    print("example", np.array([a[:, 0] for a in ex[:4]]), flush=True)
    print(
        "validation medians",
        np.median(test[0], axis=1),
        np.median(test[2], axis=1),
        "wins",
        sum(test[0][1] < test[0][0]),
        flush=True,
    )
    with open("data/runs.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            "stage case cap diameter_mm length_mm air_ml squeeze_ml_s ketchup_ml yield_pa K n peak_m_s time_s gauge_pa_at_exit last_speed_m_s".split()
        )
        for name, idx, arr, z in [
            ("search", range(48), params, search),
            ("test", [control, best], audit, test),
        ]:
            for j, i in enumerate(idx):
                for n, inp in enumerate(arr):
                    w.writerow([name, n + 1, i, *caps[i], *inp, *(data[j, n] for data in z[:4])])
    arr = ex[4][:, :, 0, :]
    np.savez(
        "data/result.npz",
        score=med,
        leader=best,
        validation=test[0],
        params=audit,
        ids=ids,
        hist=arr,
        times=ex[1][:, 0],
        example=typical[0],
        demoPeaks=ex[0][:, 0],
        pressures=ex[2][:, 0],
    )
