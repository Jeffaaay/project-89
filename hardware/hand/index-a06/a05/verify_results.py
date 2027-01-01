"""Check the published numerical evidence using the standard library."""
from pathlib import Path
import csv
import hashlib
import os
import sys

root = Path(__file__).resolve().parent

def rows(filename, expected=None):
    with (root / (filename + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        data = list(csv.DictReader(f))
    if expected is not None:
        assert len(data) == expected, (filename, len(data))
    return data

def check_inputs(env, name):
    folder = Path(os.environ[env])
    for line in (root / 'base' / (name + '.sha256')).read_text().splitlines():
        expected, file = line.split(maxsplit=1)
        assert hashlib.sha256((folder / file).read_bytes()).hexdigest() == expected, file
    print(env, 'OK')

def main():
    if '--inputs' in sys.argv:
        check_inputs('WUJI_BODY', 'inputs')
        check_inputs('LIN_STEP', 'motors')
    static = rows('force/force', 180)
    for name, expected in [('rated', [1.17, 1.45]), ('instant', [3.63, 4.62])]:
        flat = [r for r in static if r['pose']=='flat' and r['g_sign']=='1' and r['scenario']==name]
        assert all(r['binding']=='PIP' for r in flat)
        assert sorted(round(float(r['F_N']), 2) for r in flat) == expected
        print('Flat finger', name, expected, 'N')
    key = [r for r in rows('force/key', 24)
           if (r['Hz'], r['g_sign'], r['nominal_N']) == ('8','1','3')]
    assert len(key) == 2 and all(float(r['PIP_rms_mNm'])>1.2 for r in key)
    print('8 Hz, 3 N exceeds PIP RMS limit, repeated N', [round(float(r['max_repeated_N']),3) for r in key])
    assert all(int(r['contact_0p1um']) for r in rows('contact',123))
    entries = [r for r in rows('paths') if r['mode']=='entry']
    assert len(entries)==19 and sum(int(r['offsets']) for r in entries)==1232
    assert not any(int(r['failures']) for r in entries)
    poses = rows('swing',577)
    assert sum(int(r['pairs']) for r in poses)==215353
    assert not any(r['contacts'] for r in poses)
    passed = [r for r in rows('loop',175) if int(r['nominal_screen'])]
    assert len(passed)==41
    positive = [r for r in passed if float(r['endplay_mm'])>0]
    assert len(positive)==23
    for r in positive:
        group = {(t['offset_mm']) for t in positive if t['half_tooth_pitch']==r['half_tooth_pitch']
                 and t['endplay_mm']==r['endplay_mm']}
        assert len(group)<5
    assert all(int(r['under1deg']) and int(r['above30']) for r in rows('mag/screen2k',192))
    ring = max(float(r['error_from_nominal_cal_deg']) for r in rows('mag/ringcal',1152))
    print('Ring nominal calibration worst', round(ring,3), 'deg')
    print('A05 archived results checked. No hardware tested.')

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O')
    main()
