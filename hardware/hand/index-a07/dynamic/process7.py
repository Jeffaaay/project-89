from net7 import *
from hold7 import stiffness,run
from shapely.affinity import translate
def profile():
 rows=[]
 for k in [2,3,4]:
  par=parameter(k)
  p=prep(k,720,.79);a,ds,w=p
  for i in range(0,720):
   rows.append([k,(i+.5)*ds,w[i]/ds,ds/w[i]])
 table('preformed.csv','joint s_mm natural_curvature_per_mm radius_mm',rows)
 rows=[]
 for k,(lo,hi)in angles.items():
  for co in [.0,.70,.72,.74,.75,.76,.77,.78,.79,.80,.81,.82,.83,.84,.85,.87,.90,.95,1.]:
   vals=[];c=[]
   for t in (lo,(lo+hi)/2,hi):
    row,K=run(k,t,parameter(k)[2],co,720,True)
    vals.append(row); c.append(K)
   b=np.array(vals)
   rows.append([k,co,np.min(b[:,6]),np.min(b[:,7]),np.min(b[:,8]),np.min(b[:,9]),np.min(b[:,10]),np.max(abs(b[:,12])),np.max(b[:,13]),sum(r[-1]for r in vals)])
 table('form7.csv','joint preform R_min turns_mm grip_mm inner_mm outer_mm peak_mNm max_pct passed_of_3',rows)
 print('co',[(k,[r[1]for r in rows if r[0]==k and r[-1]==3])for k in centers])
def registration():
 cu={**load('busCu'),**load('copper')}
 rows=[]
 for k in centers:
  for o in [0,1]:
   tags=[[f'F{k}_in_',f'F{k}_out_'],[{2:'B0_palm_',3:'B1_roof_',4:'B2_out_'}[k],{2:'B1_elbow_',3:'B2_in_',4:'B3_out_'}[k]]]
   nets=[n for n,l,*_ in leads(k)]
   x=piv[k-2,0]+(5.79 if o else -2.77)
   a,b=[{n:patch(cu[t[o]+n],0,x)for n in nets}for t in tags]
   for delta in (0.,.005,.010,.012,.015,.018,.020,.025,.030,.045,.05,.06):
    for axis in [1,2]:
     conflicts=0;match=0;small=10.
     if delta==0 and axis==2:continue
     for n in nets:
      pad=translate(b[n],delta if axis==1 else 0.,delta if axis==2 else 0.)
      area=pad.intersection(a[n]).area;match+=area>1.e-8;small=min(area,small)
      for m in nets:
       if m==n:continue
       if a[m].intersects(pad) and a[m].intersection(pad).area>1.e-8:conflicts+=1
     rows.append([k,o,delta,'layer'if axis==(2 if k==3 else 1)else'width',len(nets),match,conflicts,small])
 table('registration7.csv','joint out displacement_mm mode ntotal still_touching wrong_contact min_overlap_mm2',rows)
 for delta in (0,.01,.012,.015,.018,.020,.045,.050):
  for axis in ['layer','width']:
   r0=[r for r in rows if r[2]==delta and r[3]==axis]
   print('offset',delta,axis,[sum(r[j]for r in r0)for j in (4,5,6)])
def termination():
 C=load('copper');P=load('dynamic')
 rows=[]
 for k in centers:
  for o in (0,1):
   cap=solid(P[f'F{k}_'+('exit'if o else'entry')])
   x,t,face,z=notes(k,o);ct=centers[k]
   u=solid(b(k,x-.0375,x+.0375,0,.64,ct-.75,ct+.75))
   base=cap+u
   for n,l,*_in in leads(k):
    name=f'F{k}_'+('out'if o else 'in')+'_'+n
    a=solid(C[name])
    d=(a-base).volume()
    rows.append([name,a.volume(),d])
    if d>1.e-7:print(name,d)
 table('endfit.csv','wire mm3 outside_mm3',rows)
def mass():
 arr=[]
 for name in ['busCu','tailCu','copper']:
  z=load(name)
  for tag,m in z.items():
   arr.append([name,tag,m.volume,m.volume*.00896])
 table('wiremass.csv','article part volume_mm3 Cu_g',arr)
 for label in ('busCu','tailCu','copper'):
  print(label,sum(r[-1]for r in arr if r[0]==label))
if __name__=='__main__':profile();registration();termination();mass()
