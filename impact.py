import subprocess, sys, csv
from model import *

if __name__ == "__main__":
    workers = 5
    if "merge" not in sys.argv:
        jobs = [
            subprocess.Popen(["node", "impact.cjs", str(i), str(workers)]) for i in range(workers)
        ]
        subprocess.run(["node", "impact.cjs", "demo"], check=True)
        for p in jobs:
            assert p.wait() == 0
    a = np.concatenate([np.loadtxt(f"data/landing_{i}.csv", delimiter=",") for i in range(workers)])
    a = a[np.lexsort((a[:, 1], a[:, 0]))]
    np.savetxt(
        "data/landings.csv",
        a,
        delimiter=",",
        fmt="%.8g",
        header="case,new,particles,beyond25,above15mm,max_radius_mm,p99_mm,beyond20,beyond30",
        comments="",
    )
    for j in range(2):
        b = a[j::2]
        print(
            "new",
            j,
            "outside counts 20/25/30",
            np.sum(b[:, [7, 3, 8]] > 0, axis=0),
            "median and max radius",
            np.median(b[:, 5]),
            np.max(b[:, 5]),
            "particles above 15 mm",
            np.sum(b[:, 4]),
        )
    print("example", Path("data/landing_demo.csv").read_text())
