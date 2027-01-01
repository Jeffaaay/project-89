"""A07 base grid, disjoint interpolation grid, and separate sensitivity checks."""
from itertools import product
from pathlib import Path
import csv,sys,os
D=Path(__file__).resolve().parent
A=D.parents[1]/"A07"
sys.path.insert(0,str(A))
def groups():
 for h in [1,4,8]:
  for b,t,e,g,l in product([-.16,.16],[20,60],[.65,.78],[2.55,2.85],[0,1]):
   yield 'legacy',(h,b,t,e,g,l,.6,1.,.0001,5)
  for b,t,e,g,l in product([-.08,.08],[20,60],[.68,.75],[2.63,2.77],[0,1]):
   yield 'new',(h,b,t,e,g,l,.6,1.,.0001,5)
  for b,l,(v,m,dt) in product([-.16,.16],[0,1],[(.6,.8,.0001),(.6,1.2,.0001),(.6,1.,.00005),(3.,1.,.0001)]):
   yield {(.6,.8):'mass80',(.6,1.2):'mass120',(.6,1.):'dt50',(3.,1.):'hard'}[(v,m)],(h,b,60,.65,2.85,l,v,m,dt,5)
def init():
 import inertia7 as i
 i.init7()
def replay(c):
 import inertia7 as i
 tag,(h,b,t,e,g,l,v,m,dt,cy)=c
 r=i.worker((h,b,t,e,g,l,v,m,.028,0.,.02,.017,dt,cy,1))
 return [tag,*r,.028,0.]
if __name__=='__main__':
 from multiprocessing import Pool
 with open(D/'replay.csv','w',newline='') as f,Pool(3,initializer=init) as p:
  w=csv.writer(f);w.writerow(['case',*next(csv.reader(open(A/'chord_mux.csv')))])
  for row in p.imap(replay,groups()):
   w.writerow(row);f.flush()
