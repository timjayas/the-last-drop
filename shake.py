"""Bottle-frame 1D gravity film model, positive towards the neck. SI units."""

from model import *

# 2 mL in an approximately 1.1 mm coating around a 150 mm strip of wall
layer = 0.0011
strip = 0.150
length = 2e-6 / (strip * layer)
lip = 0.004
tau0 = 12.0
K = 9.0
b = 0.38


def film(shaken, stroke=0.082, drive=0.090, brake=0.19):
    dt = 0.00025
    T = np.arange(0, 1.40, dt)
    x = np.zeros_like(T)
    for start in [0.10, 0.52, 0.94]:
        for t0, d, sign in [(start, drive, 1), (start + drive + 0.025, 0.237, -1)]:
            q = np.clip((T - t0) / d, 0, 1)
            if sign < 0:
                x -= stroke * q**3 * (10 - 15 * q + 6 * q * q)
            else:
                # Half-cosine velocity ramp, with a shorter braking phase
                a = 1 - brake
                x += stroke * np.where(
                    q < a,
                    q - a / pi * np.sin(pi * q / a),
                    q + brake / pi * np.sin(pi * (q - a) / brake),
                )
    if not shaken:
        x[:] = 0
    acc = np.gradient(np.gradient(x, dt), dt)
    g = 9.81 - acc
    shear = rho * layer * g
    # depth-integrated mean HB film speed for an imposed body force
    wall = abs(shear)
    Y = np.maximum(0, 1 - tau0 / np.maximum(wall, 1.0e-9))
    rate = (np.maximum(wall - tau0, 0) / K) ** (1 / b)
    v = np.sign(shear) * layer * rate * Y * (Y / (2 + 1 / b) + (1 - Y) / (1 + 1 / b))
    travel = np.cumsum(v) * dt
    # Treat the neck as an absorbing collection pocket.
    captured = np.maximum.accumulate(np.clip((travel - lip) / length, 0, 1))
    return np.stack([T, x, shear, v, travel, captured], axis=1)


if __name__ == "__main__":
    for motion in (False, True):
        z = film(motion)
        np.savetxt(
            "data/" + ("shaken" if motion else "still") + ".csv",
            z,
            fmt="%.8g",
            delimiter=",",
            header="seconds,down_m,stress_pa,speed_m_s,travel_m,fraction_collected",
            comments="",
        )
        print(motion, z[:, 2].max(), z[[920, 2600, 4280], 5] * 2)
        assert z[-1, 5] == int(motion)
