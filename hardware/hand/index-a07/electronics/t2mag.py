from pathlib import Path
import numpy as np,itertools,csv
from scipy.interpolate import RectBivariateSpline
D=Path(__file__).resolve().parent;A=D.parents[1]/'A05/mag'
def solver():
 src=(A/'pair.py').read_text(encoding='utf-8')
 src=src.replace('ring=None,single=False','ring=None,single=False,frame=1')
 src=src.replace('1.035,2.13,2.6]', '1.035,2.13,2.6,.958,1.35,1.93,1.36,2.42,1.85]')
 src=src.replace('3.78,5.32,*','3.78,5.32,2.15,1.71,2.2,2.44,4.09,2.47,4.35,4.12,.36,.12,.99,6.47,7.64,7.8,*')
 i=src.index('        pm1=(re>.96)');j=src.index('    ar=np.ptp',i)
 src=src[:i]+'''        pm1=(re>.96)&(re<1.83)&(ze> -2.15)&(ze< -1.71);pm2=pm1&False
        mu[:]=1;mu[pm1]=pm_mu
        mu[(re<.94)&(ze>-7.8)&(ze<2.2)]=shaft
        mu[(re>=.94)&(re<1.85)&(ze>-7.64)&(ze< -6.47)]=shaft
        mu[(re>=.94)&(re<1.35)&(((ze> -2.44)&(ze< -2.20))|((ze> -4.35)&(ze< -4.12)))]=ring
        mu[(re>.958)&(re<1.93)&(ze> -4.09)&(ze< -2.47)]=bearing
        mu[(re>1.36)&(re<2.42)&(ze> -.36)&(ze< .12)]=frame
'''+src[j:]
 lib={'__file__':str(D/'t2.py')}
 exec(compile(src,str(A/'pair.py'),'exec'),lib)
 return lib['solve'],lib['field']
def interp(m,off,t,axis):
 p=np.linalg.norm(off)
 e=off/p;v=np.array([-e[1],e[0]])
 a,b,c=1000*np.array([m.ev(p,t,dx=1),m.ev(p,t)/p,m.ev(p,t,dy=1)])
 return e[axis]*e*a+v[axis]*v*b if axis<2 else c*e
def matrix(m,a,b,c,d,x,y,z):
 q=np.array([a*.338+x,1.735+b*.007+y])
 return np.array([interp(m,q+[c*.100,0.],-.99+z,0),interp(m,q+[0.,d*.099],-.99+z,1),interp(m,q,-.99+z,2)])
def axes(q):return np.array([np.cos(np.radians(q)),np.sin(np.radians(q))])
def err(B,q):
 dif=np.angle((B[0]+1j*B[1])*np.exp(-1j*np.radians(q)))
 return np.max(abs(np.degrees(dif)))
def report():
 solve,field=solver()
 a=[]
 for h in [.045,.025,.0175]:
  r,z,w=solve(h=h,ring=1,pm_mu=1,shaft=1,bearing=1)
  v=1000*RectBivariateSpline(r,z,w).ev(0,-.99,dx=1)
  ref=field(.72,1.83,.44)-field(.72,.96,.44)
  r,z,w=solve(h=h,ring=1000,shaft=1000,bearing=1000)
  m=RectBivariateSpline(r,z,w)
  p=matrix(m,1,1,1,1,0,0,0)
  a.append([h,ref,v,np.max(np.abs(p)),np.linalg.svd(p,compute_uv=False)[1]])
  print('mesh',a[-1],flush=True)
 assert abs(v-ref)<.10
 with open(D/'t2mesh.csv','w',newline='')as f:csv.writer(f).writerows([['h','free_exact_mT','free_fem_mT','steel_max_matrix_entry','steel_sigma_min']]+a)
 train=np.arange(-60,91,25)
 test=np.array([x for x in np.arange(-60,91)if x not in train])
 tr=np.vstack([axes(train),np.ones(len(train))])
 testr=axes(test)
 rows=[]
 for sh,ring,br,back in itertools.product([1,1000],repeat=4):
  r,z,w=solve(h=.025,ring=ring,shaft=sh,bearing=br,frame=back)
  m=RectBivariateSpline(r,z,w)
  for sign in itertools.product([-1,1],repeat=4):
   base=matrix(m,*sign,0,0,0)
   inv=np.linalg.pinv(base)
   for tol in [(0.,0.,0.),*itertools.product([-.05,.05],repeat=3)]:
    M=matrix(m,*sign,*tol)
    B=M@testr
    sv=np.linalg.svd(M,compute_uv=False)
    field_hi=np.linalg.norm(M,axis=1).max()
    nom=err(inv@B,test)
    q=240/4096
    quant=lambda x:q*np.rint(x/q)
    cal=quant(M@tr[:2])@np.linalg.pinv(tr)
    est=np.linalg.pinv(cal[:,:2])@(quant(B)-cal[:,2,None])
    qc=err(est,test)
    rows.append(dict(shaft=sh,stops=ring,bush=br,back=back,s1=sign[0],s2=sign[1],s3=sign[2],s4=sign[3],tan=tol[0],rad=tol[1],axial=tol[2],max_channel_mT=field_hi,sigma_min_mT=sv[-1],cond=sv[0]/sv[-1],nominal_error_deg=nom,adc_refit_deg=qc))
 with open(D/'t2mag.csv','w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 for mu in [1,1000]:
  for mode in ['nominal','corners']:
   g=[r for r in rows if r['back']==mu and (r['rad']==0)==(mode=='nominal')]
   v=lambda key,fn:fn(p[key]for p in g)
   print(mu,mode,len(g),'min sv',v('sigma_min_mT',min),'max mT',v('max_channel_mT',max),'max cond',v('cond',max),'nominal deg',v('nominal_error_deg',max),'adc deg',v('adc_refit_deg',max),'pass120',sum(p['max_channel_mT']<120 for p in g),flush=True)
if __name__=='__main__':report()
