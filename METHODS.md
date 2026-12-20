# The Last Drop • FOLD bottle redesign

[50-second film](media/The-Last-Drop-Bottle-Redesign.mp4) · [Redesign and results only](media/Redesign-Only.mp4) · [Cover](media/Cover.jpg) · [Results](media/Results.jpg)

## New design and results

At 20.5 seconds the film introduces FOLD. Its flexible outer shell compresses the air surrounding a sealed liner. The liner folds toward a short, wide dispensing channel. When released, the outer shell admits make-up air through a one-way inlet while the outlet closes. These features are intended to stop a jet of compressed air from following the sauce. The form, dimensions and packaging are conceptual. The [dual-wall bottle described by Japan’s agriculture ministry](https://www.maff.go.jp/e/policies/env/attach/pdf/food_packaging-2.pdf#page=6) is a precedent for keeping product and replacement air apart.

| Fresh paired simulations | Reference | FOLD |
|---|---:|---:|
| Dispensed at least 1 mL without shaking | 9/120 | 120/120 |
| Median no-shake dose | 0.00 mL | 1.80 mL |
| Final deposit past 25 mm radius, primed test | 47/120 | 0/120 |
| Median distance to the farthest particle, primed test | 21.33 mm | 14.32 mm |
| At 20 mm / at 30 mm | 68 / 37 | 0 / 0 |

The tests answer separate questions. A dry plate from a bottle that cannot dispense is never used as evidence of a clean pour. Both tests share the same 120 inputs for air volume, squeeze rate, starting amount and sauce properties across both designs. These are post-design model evaluations. The thresholds were set before the paired comparison. The new case set uses independent seeds 77981 and 6312. The earlier 48-cap search, pilot and illustrative shots do not contribute to the 120.

**Test 1, no shaking (29.5 seconds).** A conventional near-empty bottle starts with ketchup coating its wall, as in the shake example. Under gravity, the model predicts how much of a 0.9–3.1 mm coating reaches the outlet in 1.4 seconds. The bottle vents air if the available sauce cannot fill the 4 × 12 mm channel. Otherwise we solve the mobile plug through to air breakthrough. The new design assumes its air-free pouch has folded around the remaining product, maintaining a path to the open tip. The two starting distributions are design assumptions, not outcomes of a simulated full bottle lifetime.

**Test 2, splatter (34.5 seconds).** Both bottles start with sauce at the outlet. Splatter means at least one simulated particle center finishes more than 25 mm laterally from the plate center. It is a final footprint metric. It does not count flying droplets that land inside the target. The 55 mm drop height and 25 mm target radius are modeling choices. The numerical target represents a flat receiving plane. The curved edge of the plate in the render is decorative. Dose is allowed to differ. In the featured example the original empties a 2 mL plug, while the pouch dispenses 1.62 mL and retains 0.38 mL. This is a tradeoff in the design.

**Pouch calculation.** The model uses the same pressure balance as the reference, but the compressible gas stays outside the liner. The last part of the liner is idealized as a shortening 18 × 4 mm flow path with a 9.5 mm circular outlet 4 mm long. The pressure threshold of the ideal check valve is 215–545 Pa. A residual 0.055–0.175 mL wall film plus the filled tip stays in the package. Squeeze rate is prescribed. The model assumes perfect sealing, full priming and orderly pouch collapse without pinching, and does not calculate reopening or hand force. The dose is strongly governed by these assumptions and the input amounts. A real pouch that traps air or product could perform worse.

**Particle calculation.** The second comparison uses impact.cjs with the two modeled outlet histories. It applies the same particle interaction law on each side, including a pressure-dependent air pulse for gas that follows the sauce. An intact liner prevents that pulse by construction. Gravity and collisions still apply to both jets. The calculation uses nominal 1.32 mm particle spacing, 0.2475 ms steps and a final readout 230 ms after flow ends. The visual replay uses a more detailed 1 mm example. Fine decorative flecks used in the opening are excluded from the measured comparison and from its replay. The breakup rules are heuristic and strongly affect the result. The farthest original outlier exceeded 500 mm and should not be read as an accurate physical distance. The separate coarse pilot with different inputs reported 39 vs 0 outside-target cases at 1.78 mm spacing. It is not a convergence study.

**Limits.** No physical tests were run. These outcomes are conditional on the assumptions above. The 0/120 result does not establish that a real bottle can never splatter. A fair next experiment would compare prototypes from full to empty, weigh remaining sauce, record hand force and splashes with a marked target, and repeat with partial air leaks and matched delivered amounts.

[Paired inputs and doses](data/designs.csv) · [Particle results](data/landings.csv) · [Original cap search](data/runs.csv)

This is an independent computational experiment about the final couple of millilitres in a conventional inverted squeeze bottle. There is no moving piston. Squeezing the flexible walls reduces the air volume. That raises the pressure behind the sauce. As the liquid path shortens, the resistance falls. If there is appreciable pressure left when air reaches the opening, the last liquid can leave at high speed.

## Where the physics comes from

- [Callum Cuttle and Christopher W. MacMinn, Physical Review Letters 130, 114001 (2023)](https://doi.org/10.1103/PhysRevLett.130.114001). The published study measured silicone oil in a glass capillary driven by compressed air. Its [open manuscript, equations 1–3](https://arxiv.org/pdf/2112.12898) gives the coupling of gas volume, isothermal pressure and resistance. Our code uses that coupling and changes the liquid model, geometry and outlet boundary condition.
- [University of Oxford, November 2022](https://www.ox.ac.uk/news/2022-11-16-new-mathematical-model-could-help-avoid-spattering-squeezy-sauce-bottles) and [APS Division of Fluid Dynamics abstract](https://meetings-archive.aps.org/dfd/2022/j35/1/). Oxford discusses slower squeezing and wider nozzles as ways to reduce the tendency to spatter. It also discusses valves. The preliminary cap screen uses an open cap without a slit valve. The later liner model includes an ideal opening pressure.
- [Rheological Properties of Tomato Products, Royal Society of Chemistry](https://books.rsc.org/books/edited-volume/794/chapter/532959/Rheological-Properties-of-Tomato-Products). Ketchup can exhibit yield stress and shear thinning. These motivate our approximate Herschel–Bulkley closure.
- The downstream visual simulation borrows weighted neighborhood density and near-density terms from [Clavet, Beaudoin and Poulin, Particle-based Viscoelastic Fluid Simulation (2005)](https://diglib.eg.org/server/api/core/bitstreams/fbe12062-dca1-427c-ba8a-ec78222cec40/content).
- The panel sequence takes inspiration from the supplied clip and [Poseidon's Kiss](https://github.com/noclipepe/poseidons-kiss). The meshes, label, simulation code, rendering and audio are original. No claim of affiliation with Oxford, Heinz or an AI product launch is intended.

## The shake test at 12.5–20.5 seconds

The [University of Melbourne’s explanation](https://pursuit.unimelb.edu.au/articles/getting-tomato-sauce-out-of-the-bottle-minus-the-mess) describes ketchup’s yield stress and why motion can help sauce flow. The following example is an independent calculation for a thin coating inside a bottle.

Both inverted bottles start with 2 mL of ketchup spread 1.1 mm thick on a 150 mm wide strip, with its lower edge 4 mm from the collection pocket. The closed bottle on the right makes three 82 mm downward strokes. Each stroke lasts 90 ms, with most of the force concentrated in the final stop. A slower return resets the bottle. Playback stretches the timing for clarity. The comparison bottle is held still.

In shake.py, apparent gravity along the bottle wall equals gravity minus bottle acceleration. Multiplying it by density and film thickness gives the signed shear stress at the wall. At rest this is 11.65 Pa, just below the assumed 12 Pa yield stress. Where the magnitude of shear stress exceeds the threshold, the code integrates the Herschel–Bulkley velocity profile across the film and advances its mean position. An idealized collection pocket retains any sauce reaching the neck. See [stationary trace](data/still.csv) and [three-shake trace](data/shaken.csv).

| Moment | Held still | Shaken |
|---|---:|---:|
| After stroke 1 | 0 mL | 0.31 mL |
| After stroke 2 | 0 mL | 1.28 mL |
| After stroke 3 | 0 mL | 2.00 mL |

The coating and motion were chosen to show a stuck case and a flowing case. The model assumes quasi-steady flow in a film of constant thickness and immediate collection at the neck. It omits transient inertia within the film, particle separation, remixing, wetting and interactions with the squeezing walls. Once the lids open, the collected 2 mL feeds the 4 mm nozzle example below. An empty neck is assumed to vent air. The strokes, collection and empty-neck behavior are illustrative. Three shakes are not a universal prescription. The two film traces are separate from the 2,544 cap simulations.

## Preliminary cap search

The question was which of 48 open channels minimizes median peak exit speed in this model. Diameters span 4 to 9.5 mm in steps of 0.5 mm. Lengths are 4, 8, 12 and 16 mm. The initial six-panel comparison is a subset of the search with a 12 mm channel. Every cap receives the same 48 combinations of inputs. We then compare the best design with a chosen 4 × 12 mm reference under 120 new matched sets of inputs.

| Model output | 4 × 12 mm reference | 9.5 × 4 mm redesign |
|---|---:|---:|
| Median of 120 peak speeds | 1.553 m/s | 0.338 m/s |
| Example peak speed | 1.57 m/s | 0.35 m/s |
| Example pressure at air exit | 2.23 kPa | 0.13 kPa |
| Example time to air exit | 604 ms | 170 ms |

The number of modeled trial records is 48 × 48 + 2 × 120 = 2,544. The relative reduction in median peak speed is 1 − 0.33847 / 1.55310 = 78.2%. All 120 paired runs favored the wider and shorter channel on this metric. The winner is at the edge of the grid. There is no general optimum implied. The result applies to this baseline and model. It does not estimate a reduction in splatter counts, stain radius, ketchup waste or total bottle residue.

Eight additional example traces drive the illustrative replays and are excluded from the reported run count, as is the numerical refinement check. Each uses 300 mL of air, 2 mL of ketchup, 14 mL/s wall displacement, yield stress 12 Pa, consistency 9 Pa·sⁿ and flow index 0.38. The cap-screen comparisons use slow motion aligned to air exit. The time readouts refer to each simulated clock. The graphs beside individual jets show speed versus fraction of time to air exit. The final dot plots show the fresh whole-bottle tests described above.

## Equations and assumptions

In model.py the gas volume is initial air volume minus imposed squeeze rate times elapsed time plus the volume of liquid already expelled. Absolute air pressure times gas volume stays constant at its initial value. Liquid occupies an 18 mm neck and a smaller straight outlet. Filled lengths are recalculated after every step, so less ketchup in the channel causes less drag. Flow is continuous across the two sections.

For each section with radius r, length L and mean velocity U, wall shear rate is approximated by (3n + 1)U/(nr). Pressure loss is 2L/r times the sum of the yield stress and consistency times shear rate to the power n. This is an approximation near yield. A bisection solve balances these two losses and a dynamic head term against gauge pressure plus gravity minus an assumed opposing capillary term. The kinetic term limits the speed as the final segment empties. Assumed density is 1,080 kg/m³, surface tension 0.05 N/m and discharge coefficient 0.78. The simulation stops at air breakthrough. The input rate is prescribed, so identical squeeze rate does not mean identical hand force.

Inputs are sampled independently and uniformly. These are illustrative ranges, without calibration to a particular retail sauce or bottle.

| Parameter | Range |
|---|---:|
| Air volume | 195–375 mL |
| Squeeze rate | 6–22 mL/s |
| Mobile ketchup at neck | 1.6–2.8 mL |
| Yield stress | 7–19 Pa |
| Consistency | 6–13 Pa·sⁿ |
| Flow index | 0.32–0.43 |

Seeds are 1675 for search and 913 for paired cases. The production time step is 0.5 ms. A repeat at 0.125 ms for the paired cases gave 78.4%. The code does not resolve wall mechanics, shear history, three-dimensional gas invasion, valves, wall films or container leakage. The liquid is assumed to occupy a contiguous column in the neck. No physical ketchup or production bottle was tested. The ketchup model and its percentages come from this independent project.

## Opening animation

The cap, hinged lid, flexible bottle and plate use 3D meshes. The red exterior indicates a coated or tinted bottle. The changing cross-section illustrates the last mobile sauce. The external stream emits 2,000 equal-volume particles per example according to the solved outflow. A 3D particle solver advances gravity, viscosity, density relaxation and plate contact. Small-scale breakup and the final gust use a pressure-dependent artistic rule. A screen-space thickness field gives the fluid its continuous surface. The spray pattern is illustrative and does not enter the measured peak-speed calculation. The solver does not independently establish a splatter threshold for ketchup.

The updated spray uses correlated breakup at the nozzle, a delayed outward air pulse at the plate, stretched ligaments and a second layer of fine ballistic fragments. The smaller droplets follow gravity and drag, then flatten along their projected travel direction. Their number, size and deposition patterns are artistic choices and should not be read as predicted droplet counts.

## Reproduction

From this directory use Python 3.12 with NumPy. Run `python verify.py` to check the archived CSV. Run `python verify.py fine` to repeat the paired numerical check. To rebuild all outputs, use Node.js, Pillow, OpenCV, ModernGL, OpenGL 3.3 and FFmpeg with H.264 and AAC support. Set the FFMPEG variable to your executable if needed. The render used Windows with Swiss 721, Consolas and Georgia installed. Update pack.py for alternate fonts. The renderer attempts system font fallbacks, which can change text layout. Third-party software, fonts and regenerable particle caches are excluded. Run the following commands in a clean checkout with an OpenGL 3.3 desktop context available.

```
python -m pip install -r requirements-render.txt
python model.py
python shake.py
python verify.py fine
python prepare.py
python paired.py
python impact.py
python check_bottle.py
python movie.py render
python sound.py
python export.py
```

The release MP4 contains 1,500 frames at 1920 × 1080 and 30 fps plus a 48 kHz stereo soundtrack. The standalone closing section contains 885 frames. The full render runs locally.
