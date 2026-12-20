# The Last Drop

**Can a ketchup bottle give you the last squeeze without a shake or a splatter?**

We used AI to help design and simulate **FOLD**, a squeeze bottle with a collapsible pouch and a short, wide outlet. Air presses on the outside of the pouch. The ketchup stays inside, so compressed air has no direct path out through the sauce.

[![FOLD bottle and animated cutaway](media/Cover.jpg)](https://raw.githubusercontent.com/timjayas/the-last-drop/main/media/The-Last-Drop-Bottle-Redesign.mp4)

**[Watch the 50-second film](https://raw.githubusercontent.com/timjayas/the-last-drop/main/media/The-Last-Drop-Bottle-Redesign.mp4)** · [Skip to the redesign](https://raw.githubusercontent.com/timjayas/the-last-drop/main/media/Redesign-Only.mp4) · [Read the methods](METHODS.md)

## What happened in 120 paired simulations?

| Test | Conventional bottle | FOLD |
| --- | ---: | ---: |
| Dispensed at least 1 mL without shaking | 9 / 120 | **120 / 120** |
| Median amount dispensed without shaking | 0.00 mL | **1.80 mL** |
| Sauce landed beyond a 25 mm radius | 47 / 120 | **0 / 120** |

We ran **two separate tests** on the same 120 sets of inputs. In the first, the original bottle started with sauce on its walls. We assumed FOLD’s pouch kept sauce at the outlet. In the second, **both** outlets started with sauce so an empty plate couldn’t earn a clean pour.

![Side-by-side results for the two tests](media/Results.jpg)

**These are model results.** We haven’t tested a physical prototype. The model assumes the pouch collapses without pinching or leaking. The spray calculation is approximate, and the two bottles can deliver different amounts. In the featured 2 mL splatter example, FOLD dispenses 1.62 mL and retains 0.38 mL. A zero count here cannot guarantee a splatter-free pour in a kitchen.

## Check the numbers

With Python 3.10 or newer, run this from the repository root. No packages or GPU required.

```sh
python results.py
```

The script recounts the archived trials, checks the pairing, and compares the results with the film. You can also inspect the [dose data](data/designs.csv), [landing data](data/landings.csv), and [column definitions](data/README.md).

## How we picked the nozzle

Before testing the full bottles we screened **48 nozzles** across 48 conditions each, then ran two finalists under 120 new conditions each. That makes **2,544 cap simulations**. The 9.5 mm opening with a 4 mm channel had the lowest median peak jet speed in the screen. The whole-bottle results above use a fresh set of paired inputs.

[Cap trials](data/runs.csv) · [Simulation code](model.py) · [Bottle comparison](paired.py) · [Particle solver](impact.cjs)

## Run the study

Use a fresh checkout. Rebuilding replaces local copies of the generated data. Python 3.12 and Node.js 22 were used for the published runs.

```sh
python -m pip install -r requirements.txt
python model.py
python shake.py
python verify.py
python paired.py
python impact.py
python check_bottle.py
```

See [Methods and reproduction](METHODS.md#reproduction) for the optional movie renderer. The results check above works independently of the renderer.

## Credits

The experiment takes inspiration from [Poseidon’s Kiss](https://github.com/noclipepe/poseidons-kiss) and [Cuttle and MacMinn’s work on air-driven flow](https://doi.org/10.1103/PhysRevLett.130.114001). The Oxford study used silicone oil in a capillary. We adapted the idea to a simplified ketchup model. The design, runs and film here are independent. [More sources and limitations](METHODS.md#where-the-physics-comes-from).
