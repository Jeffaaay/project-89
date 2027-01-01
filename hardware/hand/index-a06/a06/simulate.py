"""J4 only. Recompute the selected continuation branch, without external files."""
from pathlib import Path
import argparse
import numpy as np
from elastic import solve
from ribbon import motion

ROOT = Path(__file__).resolve().parent


def series(extended=True, active=True):
    name = ('a' if active else '') + ('guard' if extended else 'standard')
    target = np.loadtxt(ROOT / (name + '.csv'), delimiter=',', skiprows=1)
    angles = [*motion()[:, 2], 100., 105., 110., 115., 120.]
    np.testing.assert_allclose(target[:, 1], angles, atol=1e-8)
    prev = None
    states, radii = [], []
    for i, q in enumerate(angles):
        try:
            prev = solve(q, 240, seed=prev, extended=extended, active=active)
        except RuntimeError:
            print('Retry from nominal curve at', q)
            prev = solve(q, 240, extended=extended, active=active)
        x, y, t = prev
        path = np.column_stack((x, y))
        ds = np.linalg.norm(np.diff(path, axis=0), axis=1).mean()
        radii.append(ds / np.abs(np.diff(t)).max())
        states.append(path)
    states = np.asarray(states)
    top = states[:, :, 1].max(axis=1) + .03
    shift = states[48, :, 0].min() - states[0, :, 0].min()
    print(name, 'samples', len(states), 'Rmin', min(radii), 'U displacement 0-95 deg', shift)
    for label, values, index in [('top', top, 2), ('Rmin', radii, 4)]:
        delta = np.abs(target[:, index] - values)
        print(label, 'max absolute difference (mm)', delta.max())
        if delta.max() > .001:
            print('Different local solution or solver version possible at', np.flatnonzero(delta > .001))
    return states


def independent_angles():
    target = np.loadtxt(ROOT / 'angles.csv', delimiter=',', skiprows=1)
    for row in target:
        for extended in (False, True):
            seed = solve(row[0], 160, extended=extended, active=False)
            x, y, t = solve(row[0], 320, seed=seed, extended=extended, active=False)
            ds = np.hypot(np.diff(x), np.diff(y)).mean()
            vals = [y.max() + .03, ds / np.abs(np.diff(t)).max()]
            print(row[0], 'extension', extended, 'top/Rmin', *vals,
                  'difference (mm)', np.subtract(vals, row[[1 + extended, 3 + extended]]))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--baseline', action='store_true', help='Remove the guide extension')
    p.add_argument('--full', action='store_true', help='Full separating variables')
    p.add_argument('--angles', action='store_true', help='Ten independent angles, both variants')
    opts = p.parse_args()
    if opts.angles:
        independent_angles()
    else:
        series(not opts.baseline, not opts.full)
