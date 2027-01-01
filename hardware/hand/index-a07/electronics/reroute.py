from driver import tile
from gang import signal,gang
from board import *
from export import tags
import csv

def run():
 records=[['name','seed','trial','attempted','failed','count','added_vias']]
 for tag in [*tags[:-1],'CELL','SIG']:
  b=sensor(tag)if tag in tags else (tile()if tag=='CELL' else signal())
  seed=1;first=None
  if tag in ['M3','M4','M5']:
   seed=19
   b.width={k:.0875 for k in b.width}
   b.via=.185
  if tag=='CELL':seed=88;first=['GND','VM','CP','CPL','CPH','AVDD','SW','FB']
  if tag=='SIG':seed=16
  plan=Search(b);fail=plan.run(180,seed=seed,first=first)
  records+=plan.log
  c=b.check()
  assert not fail and not c['opens'] and not c['bad'] and c['edge_min'][0]>=b.edge
  b.save()
 b=gang()
 assert not b.check()['opens'] and not b.check()['bad']
 b.save()
 with open(D/'router_trials.csv','w',newline='')as f:csv.writer(f).writerows(records)
if __name__=='__main__':run()
