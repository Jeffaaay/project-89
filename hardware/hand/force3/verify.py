"""Check public evidence with Python stdlib only. Does not launch the simulator."""
import csv,math
from pathlib import Path
P=Path(__file__).resolve().parent
def read(file):
 with file.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def table(tag):return read(P/(tag+'.csv'))
def accepted(rows):
 return sum(int(r['pass'])for r in rows),len(rows)
def backlash(q,play):
 # Output limits of the planar crank at fixed input with two endpoint fits.
 a=math.radians(105-q);L=2.65;B=16.5
 h=math.hypot(B-L*math.cos(a),L*math.sin(a))
 def bound(s):return math.acos(((B+s)**2-L**2-h**2)/(2*L*h))
 return math.degrees(bound(-play/2)-bound(play/2))
def report():
 for name in ['grid','match','sensor','settle','low','link','mixed']:
  x=table(name)
  print(name,accepted(x))
 x=table('link')
 assert accepted(x)==(9,24)
 assert all(int(r['pass'])==(float(r['total_clearance_mm'])<=.02) for r in x)
 assert all(float(r['fault'])==512. for r in x if r['pass']=='0')
 assert accepted(table('grid')[18:36])==(18,18)
 assert accepted(table('match'))==(4,18)
 assert accepted(table('sensor'))==(6,18)
 assert accepted(table('settle')[:18])==(15,18)
 assert accepted(table('low')[:24])==(24,24)
 x=table('mixed')
 for g in [.01,.02]:
  rows=[r for r in x if float(r['total_clearance_mm'])==g and r['code']!='-2']
  print('play',g,accepted(rows),'max_N',max(float(r['peak_N'])for r in rows))
  assert len(rows)==36
 assert accepted(x[-6:])==(3,6)
 x=table('exact')
 assert len(x)==239 and sum(int(r['hits'])+int(r['unknown'])+int(r['neighbour_surface']) for r in x)==0
 for q in [15,-35,72]: print(q,[round(backlash(q,d),3)for d in [.112,.184]])
 d=P.parent/('A11'if (P.parent/'A11').is_dir()else 'index-a11')
 layers={r['net']:r['layer']for r in read(d/'flex/length.csv')}
 pairs=[r for r in read(d/'flex/local_net.csv')if r['same']=='False']
 similar=[r for r in pairs if layers[r['a'].split('_')[-1]]==layers[r['b'].split('_')[-1]]]
 assert (len(pairs),sum(float(r['d_mm'])<.05 for r in pairs))==(934,787)
 assert (len(similar),sum(float(r['d_mm'])<.05 for r in similar))==(391,272)
 print('minimum similar-layer-family gap in um',min(float(r['d_mm'])*1000 for r in similar))
 print('A11 bottom N', [round(float(r['bottom_mean_N']),4)for r in read(d/'control/notes.csv')])
if __name__=='__main__':report()
