import math
def install(h):
 for j,x in enumerate([-31.,-14.5]):
  a=x+2.65*math.sin(math.radians(-15));z=-1.2+2.65*math.cos(math.radians(-15))
  pin=h.fuse(h.cyly(a,z,2.19,4.18,.522),h.cyly(a,z,2.06,2.2,.714),h.cyly(a,z,3.,3.15,.71),h.cyly(a,z,4.18,4.31,.72))
  h.omit.add(f'PIN_{j}')
  h.put('Rivet_'+str(j),'fix',j,pin,'crank' if j==0 else 'joint')
 for i,ct in enumerate([-5.20,6.10,6.10],2):
  for out in (0,1):
   positive=(i!=4)^bool(out)
   a,b=(ct+.835,ct+.945)if positive else(ct-.945,ct-.835)
   ring=h.cyly(0,0,a,b,5.965,2.49)
   x1,x2=(5.53,6.2)if out else (-6.2,-2.54)if i==4 else (-2.77,-2.3)
   s=ring.cut(h.box(x1,x2,a-.01,b+.01,-.12,2.40 if i==2 and out else 1.32))
   if i==3:s=s.rotate((0,0,0),h.X,90).mirror('XZ')
   s=s.translate(tuple(h.piv[i-2]))
   h.put('Cover'+str(i)+'_'+str(out),'cap',i-2+out,s)
