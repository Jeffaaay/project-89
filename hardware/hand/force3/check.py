"""Use A11 exact sweep at measured pose/phase. A11 historical seam policy remains."""
from pathlib import Path
import os,sys,csv,numpy as np
P=Path(__file__).resolve().parent;W=P.parent
sys.path[:0]=[str(W/n)for n in ['A11','A10','A09','A08','A07/modules']]
import sweep11 as sw
src=(W/'A11/sweep11.py').read_text(encoding='utf8')
src=src[src.index('def sweep'):src.index("if __name__")]
src=src[:src.index("track=sample()")]+"track=actual;gears=trace_gears"+src[src.index('\n',src.index('track=sample()')):]
z=np.load(P/'sense.npy')
j=np.unique(np.r_[np.arange(0,len(z),10),np.arange(370,414),np.arange(732,755,2),np.arange(1180,1250,3),len(z)-1])
def log(n,cols,rows):
 with (P/(n+'.csv')).open('w',newline='',encoding='utf8') as f:
  w=csv.writer(f);w.writerow(cols.split());w.writerows(rows)
sw.actual=z[j];sw.trace_gears=np.column_stack([z[j,21:25],z[j,25:29]*[3.875,2.6,2.6,2.6]])[:,[0,4,1,5,2,6,3,7]]
sw.log=log
exec(src,sw.__dict__);sw.sweep('exact')
