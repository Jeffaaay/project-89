from bench import *

def force_on_half(r,z,u,z0):
    rr=np.geomspace(.0005,39.999,1600)
    s=RectBivariateSpline(r,z,u)
    g=s.ev(rr,z0,dy=1);a=s.ev(rr,z0,dx=1);b=s.ev(rr,z0)/rr
    return np.trapezoid((g*g-a*a-b*b)*rr,rr)*1.25
def install():
    rows=[]
    for name,opt in [('single_free',dict(single=True,R=1.,shaft=1,bearing=1,pm_mu=1)),
            ('A04',dict(t=.48,screen=1)),('A05',dict(R=1.,shaft=1)),
            ('off_nom',dict(R=1.02,shaft=1,t=.60,face=1.05,Br=1.3125)),
            ('steel',dict(R=1.)),('no_screen',dict(R=1.,shaft=1,screen=1))]:
        r,z,u,v,p,m=solve(h=.025,detail=True,**opt)
        for plane in [.29,.57,.77]:
            f0,f1=force_on_half(r,z,u+v,plane),force_on_half(r,z,u-v,plane)
            rows.append(dict(trial=name,checkplane=plane,axial0_N=f0,axial180_N=f1,mutual_peak_mNm=abs(m),
                bearing_land_nominal_MPa=max(abs(f0),abs(f1))/(np.pi*.745**2)))
            if plane==.57:print(name,'axial',f0,f1,'mutual',m)
            if name=='single_free':assert abs(f0)<.00015
    dump('attraction.csv',rows)
def channel(r,z,u,coord,t,axis):
    x,y=coord;p=np.hypot(x,y);e=np.array([x,y])/p;v=np.array([-e[1],e[0]])
    a,b,c=np.array([u.ev(p,t,dx=1),u.ev(p,t)/p,u.ev(p,t,dy=1)])*1000
    if axis<2:return e[axis]*e*a+v[axis]*v*b
    return c*e
def ringcal():
    rows=[]
    # Coordinates X (tangential chip axis), Y (radial), Z (normal). Both possible signs of die offsets checked.
    for sh,hub,seat in itertools.product([1,1000],repeat=3):
        r,z,u=solve(shaft=sh,bearing=seat,ring=hub,h=.025);u=RectBivariateSpline(r,z,u)
        for a,b,c,d in itertools.product([-1,1],repeat=4):
            Q=np.array([a*.338,1.735+b*.007])
            def matrix(delta,t):
                return np.array([channel(r,z,u,Q+delta+[c*.10,0],t,0),channel(r,z,u,Q+delta+[0,d*.099],t,1),channel(r,z,u,Q+delta,t,2)])
            base=matrix([0,0],2.74)
            inv=np.linalg.pinv(base)
            omega=np.deg2rad(np.arange(360))
            vector=np.array([np.cos(omega),np.sin(omega)])
            def angle(estimate):
                return np.degrees(np.max(abs(np.angle((estimate[0]+1j*estimate[1])*np.exp(-1j*omega)))))
            for lat,rad,gap in [(0,0,0),*itertools.product([-.05,.05],repeat=3)]:
                theta=matrix([lat,rad],2.74+gap)
                sv=np.linalg.svd(theta,compute_uv=False)
                est=inv@theta@vector
                ac=theta@vector
                rows.append(dict(shaft=sh,hub=hub,seat=seat,s1=a,s2=b,s3=c,s4=d,tan_error=lat,rad_error=rad,gap_error=gap,
                     mT_max=np.max(np.linalg.norm(theta,axis=1)),mT_min_sv=sv[-1],condition=sv[0]/sv[1],error_from_nominal_cal_deg=angle(est),
                     error_per_unit_idealcal_deg=angle(np.linalg.pinv(theta)@ac)))
    dump('ringcal.csv',rows)
    for u in [True,False]:
        L=[x for x in rows if u==(x['tan_error']==0)]
        print('Ring cal',u,len(L),'max field & min singular',max(x['mT_max']for x in L),min(x['mT_min_sv']for x in L),
              'nomcal and unitcal errors',max(x['error_from_nominal_cal_deg']for x in L),max(x['error_per_unit_idealcal_deg']for x in L))
def correction():
    B=list(csv.DictReader(open(D/'comparison.csv')));rows=[]
    for row in B:
        if row['offset']!='0': continue
        q=float(row['far_max_mT'])/float(row['near_min_mT'])
        a=np.linspace(0,2*np.pi,3600,endpoint=False)
        bias=lambda g,d:np.angle(1+g*np.exp(1j*d))
        for offset in [0.,10.,50.]:
            # First rotor fixed, second 19000rpm, asynchronous reports used to correct first.
            b=a+offset*1.e-6*(19000*2*np.pi/60)
            p1=bias(q,a);p2=b+bias(q,-b)
            for amp in [1.,.80,1.20]:
                x,y=p1,p2
                for k in range(16):
                    x,y=p1-bias(q*amp,y-x),p2-bias(q*amp,x-y)
                rows.append(dict(trial=row['trial'],skew_us=offset,gain_ratio=amp,rotor_peak_deg=np.degrees(abs(x).max()),joint_div52_deg=np.degrees(abs(x).max())/52))
    dump('gain.csv',rows)
    print('A05 correction',[(r['skew_us'],r['gain_ratio'],round(r['rotor_peak_deg'],4))for r in rows if r['trial']=='A05'])
def qualify():
    rows=[]
    for f1,f2,R,t,B in itertools.product([1.05,1.15],[1.05,1.15],[.98,1.02],[.56,.60],[1.1875,1.3125]):
        kw=dict(h=.045,face=f1,other=(1.02,.60,f2,1.3125),R=R,t=t,Br=B,screen=2000,shaft=1)
        v=sample('A05',kw,(.42,.60),(0,.10,.15))
        for row in v:
            row.update(face=f1,far_face=f2,R=R,t=t,Br=B,mu=2000,shaft=1)
            row.update(external_budget_for_one_deg_mT=row['near_min_mT']*np.sin(np.radians(1-row['elliptic_deg']))-row['far_max_mT'])
        rows+=v
    print('2000',len(rows),sum(r['under1deg']for r in rows),
          'min mT',min(r['min_mT']for r in rows),'worst',max(r['total_bound_deg']for r in rows),
          'min external margin',min(r['external_budget_for_one_deg_mT']for r in rows),'T',max(r['screen_T']for r in rows))
    dump('screen2k.csv',rows)
if __name__=='__main__':
    import sys
    for fn in sys.argv[1:]or ['install','correction','ringcal','qualify']:globals()[fn]()
