"""Read-only checks of archived A06 results. Python standard library."""
import csv
from math import cos, isclose, pi, sin
from pathlib import Path


def read(name):
    with Path(__file__).with_name(name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def check(criterion, msg):
    if not criterion:
        raise ValueError(msg)


rows = read('audit.csv')
check(len(rows) == 626, 'incomplete poses')
for i, row in enumerate(rows):
    check(i == int(row['idx']), 'out of order')
    pairs = [p.split('/') for p in row['pairs'].split()]
    flex = any(x in ('F2', 'F3', 'F4', 'F5') for p in pairs for x in p)
    non_middle = any(not any(x.startswith('l_middle_finger_') for x in p) for p in pairs)
    flags = [int(row[x]) for x in ('new_parts_contact', 'moving_ribbon_contact', 'with_own_parts')]
    check(flags == [bool(pairs), flex, non_middle], f'contact flags at pose {i}')
    check(row['baseline_contact'] in ('0','1'), f'baseline at pose {i}')
    if i >= 577:
        u = (1 - cos((i - 577) * pi / 48)) / 2
        for col, angle in zip(('root','spread','pip','dip'), (39*u, -16*sin(pi*u), 95*u, 60*u)):
            check(isclose(float(row[col]), angle, abs_tol=1e-9), f'angle at pose {i}')

for subset, expected in [(rows[:577], (44, 9, 5, 0, 0)), (rows[577:], (0, 0, 0, 0, 0))]:
    sums = [sum(int(d[k]) for d in subset)
            for k in ('baseline_contact','new_parts_contact','moving_ribbon_contact','with_own_parts')]
    sums.append(sum(d['baseline_contact'] == '0' and d['new_parts_contact'] == '1' for d in subset))
    check(tuple(sums) == expected, f'changed counts {sums}')
    print(len(subset), 'poses, base/parts/ribbon/not-middle/additional', sums)

for name in ('aguard.csv','astandard.csv','guard.csv','standard.csv'):
    motion = read(name)
    check(len(motion) == 54, name)
    for i, row in enumerate(motion):
        deg = float(rows[i + 577]['pip']) if i < 49 else 100 + (i - 49)*5
        check(int(row['i']) == i and isclose(float(row['deg']), deg, abs_tol=1e-9), name)
        check(isclose(float(row['above'])+4.78, float(row['top']), abs_tol=1e-8), name)
    rmin = min(float(d['Rmin']) for d in motion)
    print(name, 'Rmin (mm)', round(rmin, 5))
    if name == 'aguard.csv':
        check(isclose(rmin, 2.39078889, abs_tol=1e-7), name)
check(len(read('angles.csv')) == 10, 'independent angle list')
print('PASS, archived tables only')
