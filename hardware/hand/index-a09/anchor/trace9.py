"""Replay recorded A09 normal forces against the same geometry, without changing the solved trace."""
from anchor9 import *
from capacity9 import contact
import hashlib
key9=out9.parent/'key'
def trial(fn,level,both):
 a=np.loadtxt(key9/fn,delimiter=',',skiprows=1);aux=np.loadtxt(key9/('aux_'+fn),delimiter=',',skiprows=1)
 assert len(a)==len(aux) and np.max(abs(a[:,0]-aux[:,0]))<1.e-8 and np.max(a[:,16])==0
 # mj_step contact forces are evaluated on the configuration at the start of the integration step.
 # Logged qpos is already integrated. Check the reconstructed penetration against the log.
 idx=np.flatnonzero(a[:,2]>0.);old=a[idx-1];live=a[idx]
 Tq=np.array([frames(q)[4] for q in np.degrees(old[:,3:7])]);R=Tq[:,:3,:3];o=Tq[:,:3,3]
 V=np.asarray(S[5].vertices);normal=R[:,2,:]
 h=-8.93980968-old[:,1]
 support=np.empty((len(idx),3));shellz=np.empty(len(idx))
 # Actual support point and seated hard shell minimum Z. Clip at the global key top (A08 model).
 whole=load9();hard=np.vstack([asmesh(whole[n][0]).vertices for n in ['piece4_neg','piece4_pos']])
 for k in range(0,len(idx),100):
  u=slice(k,k+100);w=normal[u]
  support[u]=V[(w@V.T).argmin(1)]
  shellz[u]=(w@hard.T).min(1)+o[u,2]
 world=(R@support[:,:,None])[:,:,0]+o
 dl=h-world[:,2]
 recorded=aux[idx,1]!=1000
 x=np.where(recorded,aux[idx,1],world[:,0]);y=world[:,1]
 def local(x):
  world_p=np.column_stack((x,y,h-live[:,17]*.5))
  return (R.transpose(0,2,1)@(world_p-o)[:,:,None])[:,:,0]
 p=local(x);F=live[:,2,None]*normal
 assert (x>44.4619).all() and (x<110.4619).all() and (abs(y)<10.99).all()
 formula=np.cross(p-piv[3],F)
 summaries=[];allrows=[];peak=[]
 for ver,(v,w)in both.items():
  prox,dist=w[0],v[1]
  xp=prox[1][0];xd=dist[1][0];span=xd-xp
  az=F[:,2]
  def evaluate(pc):
   rd=((pc[:,0]-xp)*az-pc[:,2]*F[:,0])/span;rp=az-rd
   return rp,rd,np.maximum(abs(rp)/prox[0],abs(rd)/dist[0])
  rp,rd,pp=evaluate(p)
  _,_,pp0=evaluate(support)
  # Assume the two hard contacts carry the normal load and moment about y. Other
  # force components shared equally between two film planes for this diagnostic only.
  unit=np.array([0,0,1])
  rest=formula-np.cross(prox[1]-piv[3],rp[:,None]*unit)-np.cross(dist[1]-piv[3],rd[:,None]*unit)
  rest2=rest-np.cross((v[2][1]+w[2][1])*.5-piv[3],F-az[:,None]*unit)
  side=abs(rest2[:,0])/2.48
  ty=np.sqrt((F[:,0]*.5)**2+(abs(F[:,1])*.5+side)**2)/v[2][0]
  for row,ii in enumerate(idx):
   allrows.append([ver,ii,live[row,0],live[row,2],x[row],int(recorded[row]),world[row,0],*p[row],*F[row],rp[row],rd[row],pp[row],pp0[row],*rest2[row],ty[row],dl[row],live[row,17],shellz[row]-h[row]])
  for tag,mask in [('all',idx>=0),('pre',live[:,0]<=0),('five',live[:,0]>0)]+[('key%d'%(j+1),(live[:,0]>.125*j)&(live[:,0]<=.125*(j+1)))for j in range(5)]:
   if not mask.any():continue
   jp=np.argmax(pp*mask);jf=np.argmax(live[:,2]*mask)
   row=[ver,tag,sum(mask),live[jf,2],live[jf,0],x[jf],pp[jf],pp[jp],live[jp,0],pp0[mask].max(),np.max(abs(rest2[mask,0])),np.max(abs(rest2[mask,2])),ty[mask].max(),np.min(shellz[mask]-h[mask])]
   summaries.append(row)
   if tag=='all':
    print('overall',level,ver,np.round(np.array(row[2:],float),6),flush=True)
    peak.append([level,ver,int(idx[jp]),live[jp,0],live[jp,2],x[jp],world[jp,0],*p[jp],*F[jp],rp[jp],rd[jp],abs(rp[jp])/prox[0],abs(rd[jp])/dist[0],*rest2[jp],ty[jp]])
 name='trace_'+str(level)
 save9(name+'_detail','model row t_s force_N X_mm observed_X lowest_X local_x local_y local_z Fx_N Fy_N Fz_N Rprox_N Rdist_N max_avg_MPa lowest_MPa residual_x_Nmm residual_y_Nmm residual_z_Nmm shear_scenario_MPa depth_mm logged_depth_mm hard_gap_Z_mm',allrows)
 save9(name+'_summary','model episode loaded_samples peak_force_N peak_force_t_s X_at_peak peak_force_avg_MPa max_avg_MPa max_avg_t_s alt_lowest_max_MPa max_residual_x_Nmm max_residual_z_Nmm max_shear_scenario_MPa min_hard_gap_Z_mm',summaries)
 sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
 return [level,len(a),len(idx),sum(recorded),sum(live[:,0]<=0.),np.max(np.abs(dl-live[:,17])),np.min(x),np.max(x),np.min(shellz-h),sha(key9/fn),sha(key9/('aux_'+fn))],peak
if __name__=='__main__':
 ck,g,b=start()
 groups={'A08':contact(ck,b,'A08')[1],'A09':contact(ck,{**b,**load9()},'A09')[1]}
 logs=[];peaks=[]
 for level,name in [(0.8,'trace.csv'),(0.6,'trace_0.6.csv')]:
  a,p=trial(name,level,groups);logs.append(a);peaks+=p;print('sampling',a[:9],flush=True)
 save9('trace_index','setting_N samples loaded_samples recorded_X pre_loaded max_depth_error_mm min_X max_X min_hard_gap_Z_mm trace_sha256 aux_sha256',logs)
 save9('trace_peak','setting_N model row t_s force_N X_mm lowest_X_mm local_x local_y local_z Fx_N Fy_N Fz_N Rprox_N Rdist_N prox_MPa dist_MPa residual_x_Nmm residual_y_Nmm residual_z_Nmm shear_scenario_MPa',peaks)
