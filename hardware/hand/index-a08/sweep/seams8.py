"""Measure inherited palm reference and physical fingertip contacts in each of the 705 poses."""
from sweep8 import *
def compare():
 ck,g,b,core=start()
 old=old8(ck,g)
 stock=solid(S[0])
 left=[stock]+[combine8([u for n,(u,j) in old.items() if j==i])for i in [1,2,3,4]]
 right=[stock]+[combine8([u for n,(u,k,j,*_) in b.items() if j==i])for i in [1,2,3,4]]
 seam={0:rect(-27,-6,-5.201,-5.199,-14,14)+rect(-27,-6,6.799,6.801,-14,14),3:rect(56,78,5.999,6.001,-10,10)}
 results=[]
 for iq,q in enumerate(samples()):
  row=[iq,q[0],q[3]]
  for j in [0,3]:
   xyz=np.zeros(4);xyz[j]=q[j]
   T0=frames(xyz)[j+1][:3]
   for shapes in [left,right]:
    x=shapes[j]^shapes[j+1].transform(T0)
    row += [x.volume(),(x-seam[j]).volume()]
  results.append(row)
  if iq%200==0:print(iq,row,flush=True)
 save('seams705','iq pitch_deg dip_deg palm_ref_a07_mm3 palm_ref_a07_away_mm3 palm_ref_a08_mm3 palm_ref_a08_away_mm3 tip_a07_mm3 tip_a07_away_mm3 tip_a08_mm3 tip_a08_away_mm3',results)
 a=np.array(results)
 print('counts',(a[:,3:]>tol).sum(0),'max',a[:,3:].max(0),'diff',np.max(np.abs(a[:,[3,4,7,8]]-a[:,[5,6,9,10]]),0))
if __name__=='__main__':compare()
