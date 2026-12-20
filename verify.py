from model import *

with open("data/runs.csv", newline="") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 2544
a = np.load("data/result.npz")
test = [r for r in rows if r["stage"] == "test"]


def params(r):
    return tuple(r[x] for x in ["air_ml", "squeeze_ml_s", "ketchup_ml", "yield_pa", "K", "n"])


first = rows[:48]
M = {}
for j in range(48):
    rr = rows[48 * j : 48 * (j + 1)]
    assert all(int(r["cap"]) == j and params(r) == params(z) for r, z in zip(rr, first))
    M[j] = np.median([float(r["peak_m_s"]) for r in rr])
assert min(M, key=M.get) == int(a["leader"]) == 11
assert all(params(r) == params(z) for r, z in zip(test[:120], test[120:]))
assert not set(map(params, test)) & set(map(params, first))
peak = np.array([float(r["peak_m_s"]) for r in test]).reshape(2, 120)
speed = np.median(peak, axis=1)
print("Archived medians and reduction", speed, 1 - speed[1] / speed[0], flush=True)
assert (peak[0] > peak[1]).all()
import shake

for name, in_motion in [("still", False), ("shaken", True)]:
    tr = np.loadtxt("data/" + name + ".csv", delimiter=",", skiprows=1)
    assert np.allclose(tr, shake.film(in_motion), atol=1.0e-6)
    assert np.all(np.diff(tr[:, 5]) >= 0) and tr[-1, 5] == int(in_motion)
    assert np.all((tr[:, 5] >= 0) & (tr[:, 5] <= 1))
    print(name, "mL at cap after each stroke:", tr[[920, 2600, 4280], 5] * 2)
if "fine" in sys.argv:
    q = solve([control, 11], a["params"], dt=0.000125)
    f = np.median(q[0], axis=1)
    print("Four times finer", f, 1 - f[1] / f[0])
