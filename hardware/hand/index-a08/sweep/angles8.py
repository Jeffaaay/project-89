"""Control against A07 degree scan. S[0] is a solid reference in this diagnostic only."""
from sweep8 import *
def radial():
 ck,g,b,core=start()
 new=[solid(S[0])]+[combine8([u for n,(u,k,j,*_) in b.items()if j==i])for i in [1,2,3,4]]
 rows=[];tip=combine8([v[0] for n,v in b.items()if n.startswith('pulp')])
 print('tip original+split',solid(S[5]).volume(),tip.volume(),(solid(S[5])-tip).volume(),(tip-solid(S[5])).volume(),flush=True)
 save('tip','reference_mm3 parts_mm3 missing_mm3 extra_mm3',[[solid(S[5]).volume(),tip.volume(),(solid(S[5])-tip).volume(),(tip-solid(S[5])).volume()]])
 s4=max(solid(S[4]).decompose(),key=lambda v:v.volume())+solid(S[5])
 for n,m in [('g4',new[4]-s4),('g4_delta',new[4]-combine8([v[0] for n,v in old8(ck,g).items() if v[1]==4]))]:
  print(n,'res',[(x.volume(),x.bounding_box())for x in sorted(m.decompose(),key=lambda v:abs(v.volume()),reverse=True)[:4]],flush=True)
 with open(out/'angles.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow('joint deg raw_mm3 a07_mm3 a08_mm3 diff_mm3 raw_away_mm3 a07_away_mm3 a08_away_mm3 diff_away_mm3'.split())
  for v in csv.DictReader(open(R7/'arcs.csv')):
   j=int(v['joint'])-2;deg=int(v['deg'])
   xy=np.zeros(4);xy[j]=deg
   trans=frames(xy)[j+1][:3]
   x=new[j]^new[j+1].transform(trans)
   if j==3:cut=x-rect(56,78,5.999,6.001,-10,10)
   elif j==0:cut=x-(rect(-27,-6,-5.201,-5.199,-14,14)+rect(-27,-6,6.799,6.801,-14,14))
   else:cut=x
   a=x.volume();u=cut.volume()
   values=[j+2,deg,float(v['stock']),float(v['sample']),a,a-float(v['sample']),float(v['stock_away_from_seat']),float(v['sample_away_from_seat']),u,u-float(v['sample_away_from_seat'])]
   rows.append(values);w.writerow(values)
   if len(rows)%50==0 or len(rows)==564:f.flush();print('N',len(rows),'max',np.max(np.abs(np.array(rows)[:,[5,9]]),0),flush=True)
if __name__=='__main__':radial()
