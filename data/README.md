# Trial tables

All volumes are in mL, lengths in mm, speeds in m/s and times in seconds unless labeled otherwise. The column names are preserved from the film project.

| File | Rows | How to read it |
| --- | ---: | --- |
| [runs.csv](runs.csv) | 2,544 | Preliminary open-nozzle screen and validation. Group by stage and case. Each screening case has 48 caps. Each test case has two. |
| [designs.csv](designs.csv) | 120 | One paired whole-bottle input per row. Compare `original_dose_ml` with `new_dose_ml`. A no-shake success requires at least 1 mL. |
| [landings.csv](landings.csv) | 240 | Two rows per paired input. Join `case` to `designs.csv` column `id`. A value of 0 for `new` denotes the original. A value of 1 denotes FOLD. |
| [still.csv](still.csv), [shaken.csv](shaken.csv) | 5,600 each | Time series of a 2 mL film on a vertical wall. Multiply `fraction_collected` by 2 to get mL. |
| [pilot_designs.csv](pilot_designs.csv), [pilot_landings.csv](pilot_landings.csv) | 120, 240 | Earlier, coarser pilot. Different seeds and particle spacing. Excluded from the final counts. |

In the landing data, `beyond25` is the **number of particles** finishing more than 25 mm from the center. Count **rows with a positive value** for each bottle to get the reported number of outside-target pours. The 20 and 30 mm columns support sensitivity checks. `max_radius_mm` and `p99_mm` report the largest and approximate 99th percentile particle radii. `above15mm` counts particles still more than 15 mm above the plane at the end.

The different tests use different initial conditions. The no-shake trial starts the reference with a wall coating. The footprint test starts the reference with the entire mobile amount at the outlet. The particle count for that bottle therefore comes from `remaining_ml`, even for cases that dispensed nothing in the no-shake test.

The pressure and flow calculations use yield stress in Pa, consistency `K` in Pa·sⁿ, unitless flow index `n`, and imposed volume reduction in mL/s. The NPZ files hold numeric arrays for verification and animation. Binary particle frames and temporary JSON files are regenerated locally.
