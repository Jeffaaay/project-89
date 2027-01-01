from tolerance11 import *
# Extra high resolution check at the limiting F4. No claim of interval guarantees.
rows=[]
for q,beta,da,db,a,b in itertools.product([-60,30,120],[.785,.795],[-.5,.5],[-.5,.5],[-.001,.001],[-.001,.001]):
 r=perturbed(4,q,1080,beta,np.deg2rad(da),np.deg2rad(db),a,b,h.stiffness(4)[1])
 rows.append(r)
save('control',rows)
print('F4',len(rows),sum(r['ok']for r in rows),min(r['turn'] for r in rows),min(r['outer'] for r in rows))
