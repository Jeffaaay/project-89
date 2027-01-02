from turns import *
def margin(t):
 return min(t[6]-2.5,t[7]-.15,t[8]-.10,t[9],t[10])
c=[]
for co in np.round(np.arange(.55,1.051,.025),4):
 a=scan(360,[(3,x/10) for x in range(344,373)],co=co,qset=[-60,0,60,120])
 c.extend([[co,margin(t),*t] for t in a])
with open('coarse.csv','w',newline='') as f:
 z=csv.writer(f);z.writerow('co margin segments turns length_mm angles pass failed_solver Rmin_mm gap_mm clip_mm inner_mm outer_mm bad_R bad_gap bad_clip bad_inner bad_outer strain_range_pct'.split());z.writerows(c)
best=sorted([r for r in c if r[6]==4],key=lambda x:-x[1])
print('best',len(best),np.round(best[0][:13],4) if best else None)
records=[]
for k in [3,7]:
 for x in ([36.] + ([best[0][4]] if best else []) if k==3 else [90.5]):
  co=best[0][0] if best and x==best[0][4] else .79
  for n in [720,1080]:records.append([co,*scan(n,[(k,x)],co=co,save='alt'+str(k) if n==720 else None)[0]])


with (D/'tuned.csv').open('w',newline='') as f:
 z=csv.writer(f);z.writerow(['co']+(D/'turns.csv').read_text().splitlines()[0].split(','));z.writerows(records)
