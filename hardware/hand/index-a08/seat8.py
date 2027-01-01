from path8 import *
def seats(a):
 rows=[];rho={'adh':1.25,'rubber':1.1,'skin':1.10}
 weights=[]
 for k,(m,c,g,d,st) in a.parts.items():
  weights.append([k,g,m.volume(),rho[c]*m.volume()])
  if c!='adh':continue
  for u in a.ints+a.added:
   if u==k or near(a.bb[k],a.bb[u])<-.001:continue
   x=a.shape[u]
   if x.is_empty():continue
   A=(m.surface_area()+x.surface_area()-(m+x).surface_area())*.5
   areas=[]
   for h in (-.001,.001):areas.append((m.translate(np.array(d)*h)^x).volume()/.001)
   if max([A]+areas)>.00001:rows.append([k,u,*[round(z,6)for z in [A]+areas]])
 for n in rows:print(*n,flush=True)
 write8('glue','film peer common_surface_mm2 inward_projection_mm2 outward_projection_mm2',rows)
 write8('weight','part group volume_mm3 mass_mg',weights)
 w=0;old=0
 for r in csv.DictReader(open(R7/'mass7.csv')):
  if int(r['group'])==0:continue
  old+=float(r['g'])
  if r['name']in a.ints:w+=float(r['g'])
 delta=sum(float(v['vol08'])-float(v['vol07'])for v in csv.DictReader(open('rail/traces.csv')))
 print('old',old,'carry',w,'case',sum(p[3] for p in weights)/1000,'sum',w+sum(p[3]for p in weights)/1000,'copper delta mg',delta*8.96)
if __name__=='__main__':seats(Rig8(True))
