"""Verify counts from the archived trial tables and re-evaluate the pouch model."""

from paired import *

d = np.loadtxt("data/designs.csv", delimiter=",", skiprows=1)
s = np.loadtxt("data/landings.csv", delimiter=",", skiprows=1).reshape(N, 2, -1)
assert np.array_equal(d[:, 0], np.arange(1, N + 1))
assert (s[:, :, 0] == d[:, 0, None]).all()
assert (s[:, :, 1] == [0, 1]).all() and (s[:, :, 4] == 0).all()
assert ((s[:, :, 3] > 0) == (s[:, :, 5] > RING)).all()
assert np.isfinite(s).all() and np.isfinite(d).all()
assert np.all(d[:, 10:12] <= d[:, 3, None]) and np.all(d[:, 10:12] >= 0)
assert np.array_equal(np.sum(d[:, 10:12] >= MIN_DOSE, axis=0), [9, 120])
assert np.array_equal(np.sum(s[:, :, 3] > 0, axis=0), [47, 0])
assert np.allclose(d[:, 1:7], sample(N, 77981))
assert np.allclose(d[:, 11], liner(d[:, 1:7], d[:, 8], d[:, 9])[3])
original = collect(d[:, 1:7], d[:, 7] * 0.001)
assert np.allclose(np.where(original >= pi * 2**2 * 12 / 1000, original, 0), d[:, 10])
assert np.allclose(s[:, :, 2], np.rint(np.column_stack((d[:, 3], d[:, 11])) * 1000 / 1.32**3))
for j in range(2):
    print(("Reference", "FOLD")[j])
    print("At least 1 mL:", sum(d[:, 10 + j] >= MIN_DOSE), "of", N)
    print("Median no-shake dose:", np.median(d[:, 10 + j]))
    print("Over 20,25,30 mm:", np.sum(s[:, j, [7, 3, 8]] > 0, axis=0))
    print("Median, max radius:", np.median(s[:, j, 5]), max(s[:, j, 5]))
print("OK")
