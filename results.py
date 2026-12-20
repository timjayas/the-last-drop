"""Recount the public results from CSV using only the Python standard library."""

import csv
from collections import Counter
from pathlib import Path
from statistics import median

DATA = Path(__file__).resolve().parent / "data"


def read_table(filename):
    with (DATA / filename).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def summarize():
    runs = read_table("runs.csv")
    search = [r for r in runs if r["stage"] == "search"]
    validation = [r for r in runs if r["stage"] == "test"]
    geometries = {(float(r["diameter_mm"]), float(r["length_mm"])) for r in search}
    check(len(geometries) == 48, "Expected 48 cap geometries")
    check(len(search) == 2304 and len(validation) == 240 and len(runs) == 2544, "Wrong run totals")
    for group, size in [(search, 48), (validation, 2)]:
        counts = Counter(r["case"] for r in group)
        check(set(counts.values()) == {size}, "Incomplete group")
        check(len({(r["case"], r["cap"]) for r in group}) == len(group), "Duplicate cap")
    print(
        f"Cap study: {len(geometries)} designs, {len(search)} screening runs + "
        f"{len(validation)} validation runs = {len(runs):,}"
    )

    doses = read_table("designs.csv")
    footprints = read_table("landings.csv")
    ids = set(range(1, 121))
    check(len(doses) == 120 and {int(r["id"]) for r in doses} == ids, "Expected 120 dose pairs")
    wanted = {(case, variant) for case in ids for variant in (0, 1)}
    keys = {(int(r["case"]), int(r["new"])) for r in footprints}
    check(len(footprints) == 240 and keys == wanted, "Expected 120 footprint pairs")
    print("Whole-bottle comparison: 120 paired inputs per test")
    for variant, field, label in [(0, "original_dose_ml", "Original"), (1, "new_dose_ml", "FOLD")]:
        ml = [float(r[field]) for r in doses]
        check(
            all(0 <= v <= float(row["remaining_ml"]) for v, row in zip(ml, doses)), "Invalid dose"
        )
        out = [r for r in footprints if int(r["new"]) == variant]
        for r in out:
            for radius in [20, 25, 30]:
                count = int(r[f"beyond{radius}"])
                check(0 <= count <= int(r["particles"]), "Invalid particle count")
                check((count > 0) == (float(r["max_radius_mm"]) > radius), "Radius mismatch")
        success = sum(v >= 1 for v in ml)
        outside = sum(int(r["beyond25"]) > 0 for r in out)
        print(
            f"{label:8} | >=1 mL unshaken: {success:3}/120 | median: {median(ml):.2f} mL | "
            f"outside 25 mm: {outside:2}/120"
        )
        check((success, outside) == [(9, 47), (120, 0)][variant], "Counts differ from the film")


if __name__ == "__main__":
    summarize()
