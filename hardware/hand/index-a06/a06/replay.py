"""Rebuild baseline and A06 contacts for all or selected audit row IDs."""
import argparse
from hashlib import sha256
from collision import *


def check_inputs():
    spec = json.loads((ROOT / 'inputs.json').read_text())
    roots = {'P89_A05': D, 'P89_A04': A04, 'WUJI_BODY': W}
    for name, expected in spec['sha256'].items():
        key, path = name.split('/', 1)
        file = roots[key] / path
        if not file.is_file():
            raise FileNotFoundError(f'Missing {name}. See README.md.')
        if sha256(file.read_bytes()).hexdigest() != expected:
            print('Input differs from original snapshot:', name)


def baseline(qs):
    parts = tree()
    groups = [0 if 'index_finger' not in n else min(4, i + 1)
              for j, n in enumerate(parts)
              for i in [sum('index_finger' in t for t in list(parts)[:j])]]
    models = [fm(m) for m in parts.values()]
    limits = np.array([m.bounds for m in parts.values()])
    centers = limits.mean(axis=1)
    extents = limits[:, 1] - centers
    for q in qs:
        frames = framesA(q)[groups]
        r, d = frames[:, :3, :3], frames[:, :3, 3]
        pos = (r @ centers[:, :, None])[:, :, 0] + d
        size = (abs(r) @ extents[:, :, None])[:, :, 0]
        near = np.min(size[:, None, :] + size[None, :, :] -
                      abs(pos[:, None, :] - pos[None, :, :]), axis=-1) > 0
        objects = [obj(bv, offset, rot) for bv, offset, rot in zip(models, d, r)]
        yield any(gap(objects[i], objects[j]) < 1e-7
                  for i, j in zip(*np.where(near))
                  if groups[i] and not groups[j] and not (j == 0 and groups[i] == 1))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('indices', nargs='*', type=int)
    args = p.parse_args()
    check_inputs()
    with (ROOT / 'audit.csv').open() as f:
        archived = list(csv.DictReader(f))
    selected = args.indices or range(len(archived))
    if any(i < 0 or i >= len(archived) for i in selected):
        p.error('Expected indices 0..625')
    qs = poses()[list(selected)]
    old = list(baseline(qs))
    now = run('replay', qs, True, True)
    failures = []
    for j, was, (hits, _, _) in zip(selected, old, now):
        row = archived[j]
        pairs = {'/'.join(hit) for hit in hits}
        if int(row['baseline_contact']) != was or pairs != set(row['pairs'].split()):
            failures.append(j)
            print(j, 'baseline', was, 'pairs', sorted(pairs))
    print(len(selected), 'poses compared, differences', len(failures))
    if failures:
        raise SystemExit(1)
