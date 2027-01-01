"""A05 checks. Run in this directory. Lengths mm, induction mT unless named T."""
from pair import *
from scipy.interpolate import RectBivariateSpline
def values(r,z,u,rho,ap):
    g=RectBivariateSpline(r,z,u)
    if rho<1.e-7:
        b=g.ev(0,ap,dx=1)*1e3
        return np.array([b,b,0])
    return 1e3*np.array([g.ev(rho,ap,dx=1),g.ev(rho,ap)/rho,g.ev(rho,ap,dy=1)])
def dump(fn,L):
    with (D/fn).open('w',newline='') as f:
        w=csv.DictWriter(f,list(L[0]));w.writeheader();w.writerows(L)
def sample(name, kw, dets=(.51,),offsets=(0,)):
    r,z,u,v,p,m=solve(detail=True,detector=np.array(dets),**kw)
    rows=[]
    for ap,rho in itertools.product(dets,offsets):
        a,b,_=values(r,z,u,rho,ap);c,d,_=values(r,z,v,rho,ap)
        lo=min(abs(a),abs(b));hi=max(abs(a),abs(b));foreign=max(abs(c),abs(d))
        angle=lambda a:np.degrees(np.arcsin(np.clip(a,-1,1)))
        coupling=angle(foreign/lo)
        elliptic=angle((hi-lo)/(hi+lo))
        rows.append(dict(trial=name,offset=rho,detector=ap,near_min_mT=lo,far_max_mT=foreign,
                         min_mT=lo-foreign,max_mT=hi+foreign,crosstalk_deg=coupling,
                         elliptic_deg=elliptic,total_bound_deg=coupling+elliptic,
                         screen_T=p,cogging_mNm=abs(m),above30=int(lo-foreign>=30),
                         in45to100=int(lo-foreign>=45 and hi+foreign<=100),under1deg=int(coupling+elliptic<=1)))
    return rows
def compare():
    rows=[]
    for name,opt in [('A04_air',dict(t=.48,shaft=1,bearing=1,pm_mu=1,screen=1)),
                     ('A04_steel',dict(t=.48,screen=1)),('same_radius',dict()),('A05',dict(R=1,shaft=1)),
                     ('steel',dict(R=1)),('no_screen',dict(R=1,shaft=1,screen=1)),
                     ('thin_screen',dict(R=1,shaft=1,th=.05)),('lower_mu',dict(R=1,shaft=1,screen=100)),
                     ('mid_mu',dict(R=1,shaft=1,screen=300)),('high_mu',dict(R=1,shaft=1,screen=5000)),
                     ('D1.7',dict(R=.85,shaft=1)),('low_Br',dict(R=1,shaft=1,Br=1.10)),
                     ('unbacked',dict(R=1,shaft=1,bearing=1)),('Br_high',dict(R=1,shaft=1,Br=1.40)),
                     ('nonmagnetic_bearing',dict(R=1,bearing=1)),('smaller_screen',dict(R=1,shaft=1,rscr=2.7))]:
        v=sample(name,dict(opt,h=.025),dets=(.48,) if name.startswith('A04')else(.51,),offsets=(0,.1,.15))
        if name=='A04_air':
            assert abs(v[0]['near_min_mT']-field(.62,1.34,.48))<.25 and abs(v[0]['far_max_mT']-field(1.58,1.34,.48))<.25
        print(name,'near / far / min / err / T / torque',*[round(v[0][k],5)for k in ('near_min_mT','far_max_mT','min_mT','total_bound_deg','screen_T','cogging_mNm')],flush=True)
        rows+=v
    dump('comparison.csv',rows)
def tolerance():
    rows=[]
    for i,(f1,f2,R,t,B,mu,shaft) in enumerate(itertools.product([1.05,1.15],[1.05,1.15],[.98,1.02],[.56,.60],[1.1875,1.3125],[300,1000],[1,1000])):
        # Mirror tolerances not assigned a joint probability. Use stronger, larger interfering magnet.
        kw=dict(h=.045,face=f1,other=(1.02,.60,f2,1.3125),R=R,t=t,Br=B,screen=mu,shaft=shaft)
        v=sample('A05',kw,(.42,.60),(0,.10,.15))
        for row in v:row.update(face=f1,far_face=f2,R=R,t=t,Br=B,mu=mu,shaft=shaft)
        rows+=v
    dump('corners.csv',rows)
    for m,s in itertools.product([300,1000],[1,1000]):
        C=[r for r in rows if r['mu']==m and r['shaft']==s]
        print('trial',m,s,len(C),'pass30/pass45/pass1',*[sum(r[k]for r in C)for k in ('above30','in45to100','under1deg')],'minfield/T/err',
               min(r['min_mT']for r in C),max(r['screen_T']for r in C),max(r['total_bound_deg']for r in C),flush=True)
def mesh():
    rows=[]
    for h in [.08,.05,.035,.025,.016,.0125]:
        for k,opts in [('A05',dict(R=1,shaft=1)),('air',dict(t=.48,screen=1,shaft=1,bearing=1,pm_mu=1))]:
            v=sample(k,dict(opts,h=h),(.51,) if k=='A05'else(.48,))[0];v.update(h=h);rows.append(v)
            print(k,h,'near',v['near_min_mT'],'far',v['far_max_mT'],'T',v['screen_T'],flush=True)
    dump('mesh.csv',rows)
def ring():
    rows=[]
    for sh,hub,seat in itertools.product([1,1000],repeat=3):
        r,z,u=solve(shaft=sh,bearing=seat,ring=hub,h=.025)
        for rho,ap in itertools.product([1.32,1.475,1.57,1.68,1.85], [2.64,2.74,2.84]):
            a,b,g=values(r,z,u,rho,ap)
            rows.append(dict(shaft=sh,hub=hub,seat=seat,rho=rho,z=ap,radial=a,tangential=b,axial=g,
                             axial_tan_condition=max(abs(g),abs(b))/min(abs(g),abs(b))))
    dump('ring.csv',rows)
    for row in rows:
        if row['rho']==1.475 and row['z']==2.74:print(row)
def solo():
    rows=[]
    for name,rad,bore,t,z0,z1,ro,d in [('L1',1.72,1.995,.70,2.27,3.72,3.88,.32),('L5',1.34,.745,.58,1.25,2.69,2.53,.38)]:
        for shaft in [1,1000]:
            for bearing in [1,1000]:
                kw=dict(h=.025,R=rad,t=t,shaft=shaft,bearing=bearing,single=True,face=1.,rad_s=bore,rad_b=ro,z_b0=1.+z0,z_b1=1.+z1)
                v=sample(name,kw,(d-.1,d,d+.1),(0,.10))
                for row in v:row.update(shaft=shaft,bearing=bearing)
                print(name,shaft,bearing,'nominal',round(v[2]['near_min_mT'],3),'min',round(min(x['near_min_mT']for x in v),3))
                rows+=v
    dump('solo.csv',rows)
if __name__=='__main__':
    import sys
    for k in (sys.argv[1:]or ['compare','tolerance','mesh','ring','solo']):globals()[k]()
