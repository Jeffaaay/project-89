"""Keep stiffness, phase lookup, joint limits, gain, initial conditions and feedback schedule fixed."""
from phase9 import *
law=tuple(float(s) for s in (P/'alt.csv').read_text().strip().split(','))
def task(a):
 hz,f,b,t,e,l,h=a
 row=k.run(('fine',hz,f,b,t,e,2.85,l,5,law,h,None,1.,0.))
 row[6]='CAD96'
 return [round(h*1e6,4)]+row
if __name__=='__main__':
 jobs=list(product([8],[.50,.60,.65,.70,.75,.80,3.],[-.13,.13],[20,60],[.66,.77],[0,1],[.0000025]))
 with open(P/'refine.csv','w',newline='')as f,Pool(4,initializer=init)as pool:
  w=csv.writer(f);w.writerow(['step_us']+k.head[:6]+['lash_map']+k.head[7:])
  for row in pool.imap(task,jobs):w.writerow(row);f.flush()
