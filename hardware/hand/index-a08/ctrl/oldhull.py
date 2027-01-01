"""Replay A07 control unchanged. Only swap sphere collision for external body mesh hulls."""
from control import *
from multiprocessing import Pool
def old_hull(job):
 import strike as s
 m0=s.model;f0=s.mj.mj_contactForce
 tag,(h,b,t,e,g,l,v,m,dt,cy)=job
 mdl=model(m,g,dt,v,1)
 def monitor(m,d,id_,buf):
  # A07 logs first normal. Return summed normal only for the peak monitor.
  f0(m,d,id_,buf)
  if d.ncon>1:
   tmp=np.zeros(6)
   for k in range(1,d.ncon):
    f0(m,d,k,tmp);buf[0]+=tmp[0]
 try:
  os.chdir(A)
  s.model=lambda *a:(mdl,'')
  s.mj.mj_contactForce=monitor
  return replay(job)
 finally:
  s.model=m0;s.mj.mj_contactForce=f0
  os.chdir(D)
if __name__=='__main__':
 with open(D/'oldhull.csv','w',newline='') as f,Pool(4,initializer=init8) as p:
  w=csv.writer(f);w.writerow(['case',*next(csv.reader(open(A/'chord_mux.csv')))])
  for row in p.imap(old_hull,sorted(groups(),key=lambda j:-j[1][0])):
   w.writerow(row);f.flush()
