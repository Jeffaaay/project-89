"""Full-resolution A11 nominal 0.8N 8Hz. Compare actual contact force to nominal and eccentric adhesive support matrices."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'A10/pad'))
from stiffness10 import *
def save10(n,cols,rows):
 with open(ROOT/(n+'.csv'),'w',newline='') as fp:
  w=csv.writer(fp);w.writerow(cols.split());w.writerows(rows)
from fit10 import placement,combinations
from scipy.spatial.transform import Rotation
import hashlib
def trajectory():
 file=ROOT/'control'/'all.npy';a=np.load(file,mmap_mode='r')
 assert a.shape==(370000,29)and np.allclose(np.diff(a[:,0]),2.5e-6)
 mon=np.load(file.with_name('active.npz'))['monitor']
 assert np.max(np.abs(a[399::400]-mon))<1.e-7
 active=np.flatnonzero(a[:,2]>0);assert active[0]>0 and max(a[:,16])==0
 u=a[active-1];cur=a[active]
 # Each mj_step returns force from the prior pose. Local transform for the fourth link.
 L=len(u);R=np.tile(np.eye(3),(L,1,1));p=np.zeros((L,3))
 for j,axis in enumerate(['y','z','y','y']):
  old=R;R=old@Rotation.from_euler(axis,u[:,3+j,None]).as_matrix()
  p+=(old-R)@piv[j]
 for i in np.linspace(0,L-1,48,dtype=int):
  T0=frames(np.degrees(u[i,3:7]))[4]
  assert np.max(abs(np.column_stack([R[i],p[i]])-T0[:3]))<1e-9
 N=R[:,2,:];V=np.asarray(S[5].vertices)
 p0=np.empty((L,3))
 for k in range(0,L,512):
  j=slice(k,k+512);p0[j]=V[(N[j]@V.T).argmin(1)]
 pt=(R@p0[:,:,None])[:,:,0]+p
 top=-8.93980968-u[:,1];d=top-pt[:,2]
 activeX=cur[:,18]!=1000
 x=np.where(activeX,cur[:,18],pt[:,0])
 loc=np.column_stack([x,pt[:,1],top-.5*cur[:,17]])
 pos=(R.transpose(0,2,1)@(loc-p)[:,:,None])[:,:,0]
 F=N*cur[:,2,None];rel=pos-ORG;W=np.column_stack((F,np.cross(rel,F)))
 rec=np.column_stack([active,cur[:,:1],cur[:,2],pos,F])
 peak=int(np.argmax(cur[:,2]))
 summary=[len(a),len(cur),sum(activeX),sum(cur[:,0]<=0),cur[peak,0],active[peak],cur[peak,2],*pos[peak],*F[peak],x[peak],pt[peak,0],np.max(abs(cur[:,17]-d)),hashlib.sha256(file.read_bytes()).hexdigest()]
 print('input',summary,flush=True)
 save10('active_trace','all_samples positive_load measured_X positive_pre t_peak row_peak peak_N px py pz Fx Fy Fz X_logged_mm X_lowest_mm max_depth_error_mm all_sha256',[summary])
 return [('scene',rec,rel,F,W)]
def fixture(L):
 name,rec,P,F,W=L[0];rows=[];N=F/rec[:,2,None]
 for scale in [1.,.5,.2]:
  for xyz in combinations():
   u=tuple(np.array(xyz)*scale)
   x=placement(*u);R=x[:3,:3];p=x[:3,3]
   delta=(P+ORG-p)@R-(P+ORG)
   err=np.sum(delta*N,axis=1);i=abs(err).argmax()
   rows.append([scale,*u,float(abs(err[i])),int(rec[i,0]),float(err[rec[:,2].argmax()]),float(np.max(np.linalg.norm(delta,axis=1)))])
 save10('fixture_error','scale dx dy dz pitch_y roll_x max_key_mm row key_at_peak_mm max_shift_mm',rows)
 print('fixture',[(s,max(v[6]for v in rows if v[0]==s))for s in [1.,.5,.2]],flush=True)
def run():
 L=trajectory()
 q=assess(L,T10,W10)
 print('nominal',q,flush=True);save10('scene',fields,q)
 fixture(L)
 cases=[(.13,.14,'all'),(.20,.14,'all'),(.16,.10,'all'),(.16,.14,'no_cheek'),(.16,.14,'one_half'),(.16,.14,'no_nose')]
 v=[]
 for t,w,kind in cases:v+=assess(L,t,w,kind)
 for e in [20.,100.,500.,1000.,2000.]:v+=assess(L,T10,W10,e=e)
 save10('scene_options',fields,v)
 q=[]
 for z,y,roll,pitch in itertools.product([-.05,.05],[-.05,.05],[-.1,.1],[-.25,.25]):
  q+=assess(L,T10,W10,'all',z,y,pitch,roll)
 save10('scene_corners',fields,q);print('corners',np.max([v[15:25]for v in q],axis=0),flush=True)
if __name__=='__main__':run()
