from base import *
def coords(m):return np.array(m.bounding_box()).reshape(2,3)
def box(lo,hi):return f.md.Manifold.cube(hi-lo).translate(lo)
def vol(m):
 assert m.status()==f.md.Error.NoError
 return abs(m.volume())
def gap(a,n,k):
 return max(0,f.fcl.distance(a.obj(n),a.obj(k),f.fcl.DistanceRequest(),f.fcl.DistanceResult()))
def area(a,b,h=.00001):
 return [(vol(a.translate(t)^b)/h)for t in np.r_[np.eye(3),-np.eye(3)]*h]
targets={'M1':('L1_palmPCB',0),'M3':('C_card0',0),'M4':('C_card1',0),'M5':('L5_board',0),'T2':('T2_pcb',1),'T3':('L3_jointPCB',2),'T4':('L4_jointPCB',1),'T5':('L5_jointPCB',1)}
seq={s['id']:s for s in json.loads((ROOT/'A09/stages.json').read_text())}
def supports(t):
 p='X'+t[-1]+'_';l='L'+t[-1]+'_'
 if t[0]=='M':return [(p+'Mseat'+str(i),l+'barrel'+str(i))for i in [0,1]]
 if t=='T2':return [('T2_seat','T2_frame'),('T2_foot','MCP_rail')]
 return [(p+n,l+'cheek0')for n in ('Tseat','Tcap0','Tcap1')]
def contacts(a):
 rows=[]
 for t,(n,i) in targets.items():
  for u in [n]+[k for k,m in supports(t)]+(['T2_frame']if t=='T2'else[]):
   for m in a.shape:
    if u==m or f.near(a.bb[m],a.bb[u])<-.28:continue
    d=gap(a,u,m)
    if d>.28:continue
    v=vol(a.shape[u]^a.shape[m])if d<1e-6 else 0
    z=area(a.shape[u],a.shape[m])if d<1.e-6 else [0]*6
    rows.append([t,u,m,d,v,max(z[i],z[i+3]),*z])
    if (u==n or m in [l for k,l in supports(t)] or (u=='T2_frame'and m=='T2_foot')):print(t,u,m,round(d,4),np.around(z,4))
 save('contacts','board part peer distance_mm overlap_mm3 axial_contact_mm2 plus_x plus_y plus_z minus_x minus_y minus_z',rows)
if __name__=='__main__':contacts(init())
