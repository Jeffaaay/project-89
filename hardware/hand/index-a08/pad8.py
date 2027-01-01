from path8 import *
def pad():
 a=Rig8(True)
 pre=a.ints+[k for k in a.parts if not k.startswith('pulp')]
 m=solid(S[5]);a.attach('WholePad',m)
 for k in pre:
  if near(a.bb['WholePad'],a.bb[k])<-1e-7:continue
  x=a.shape[k];dx=(m^x).volume();area=(m.surface_area()+x.surface_area()-(m+x).surface_area())*.5
  print(k,round(dx,9),round(area,5),flush=True)
 for angle in range(0,101,5):
  v=rot('y',angle)[:,0]
  for r,ds,d in [('settle',.001,.10),('track',.025,25)]:
   bad=a.plate('WholePad',v,pre,ds,d,r+str(angle),stop=True)
   print(angle,r,bad,flush=True)
   if bad:break
 a.export('pad')
if __name__=='__main__':pad()
