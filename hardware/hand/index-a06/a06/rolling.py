"""A06 single-axis motion and material curvature, in mm. Prescribed geometry, no elasticity."""
from layout import *
def sweep(k):
    qmin,qmax=limits[k]; out=[]; strain=[]; gmin={}
    guides={n.split('_',1)[1]:(g,fm(m)) for n,(g,m,c) in objs.items() if n.startswith(f'J{k}_')}
    for q in range(qmin,qmax+1):
        p,u=shape(k,q); strip=mesh(k,q)
        F=framesA(np.eye(4)[k-2]*q)
        h=F[base[k]]; t=F[other[k]]
        v=strip.vertices.reshape(-1,4,3).mean(1)
        end=point(k,x1,endz); err=np.linalg.norm(h[:3,:3]@v[-1]+h[:3,3]-t[:3,:3]@end-t[:3,3])
        err=max(err,np.linalg.norm(v[0]-point(k,-x0,z0)))
        assert err<1e-6
        for j,tangent,g in [(0,v[0]-v[1],h),(-1,v[-1]-v[-2],t)]:
            assert np.linalg.norm(h[:3,:3]@tangent/np.linalg.norm(tangent)-g[:3,:3]@orient(k)[:,0])<1e-6
        a=phase(k,q)*pi/180; L=2*u-x0+pi*r+(psi+a)*R0+fixed+psi*r+x1-endx
        # Track material arclength, not the vertex indices which move with the bends.
        s=np.arange(.0005,L,.001); curve=np.zeros_like(s)
        U=u-x0; W=U+r*pi+u; B=W+R0*(psi+a)+fixed
        curve[(s>U)&(s<U+r*pi)]=-1/r
        curve[(s>W)&(s<W+R0*(psi+a))]=-1/R0
        curve[(s>B)&(s<B+r*psi)]=1/r
        strain.append(curve)
        path=sh.LineString(p); ds=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        seg=sh.linestrings(np.stack([p[:-1],p[1:]],axis=1))
        I,J=np.triu_indices(len(seg),1)
        # Nonlocal segment pairs. Bounding discs conservatively reject distant pairs.
        mid=(p[:-1]+p[1:])*.5; rad=np.diff(ds)*.5
        mask=(ds[J]-ds[I+1]>=6)&(np.linalg.norm(mid[J]-mid[I],axis=1)<6+rad[I]+rad[J])
        gapself=np.min(sh.distance(seg[I[mask]],seg[J[mask]]),initial=6.0)-th
        s0=obj(fm(strip)); tail=obj(fm(mesh_slice(strip)))
        for n,(g,bv) in guides.items():
            t=np.linalg.inv(h)@F[g]
            d=gap(tail if n.startswith(('tab','clamp')) else s0,obj(bv,t[:3,3],t[:3,:3]))
            gmin[n]=min(d,gmin.get(n,np.inf))
        out.append([q,L,path.length,L-path.length,err,gapself,u,B,int(path.is_simple and strip.is_volume)])
    data=np.asarray(out); strain=np.array(strain)
    print('worst self clearance at',data[np.argmin(data[:,5]),0],'degrees. Copper peak-to-peak (%) centered, eccentric',np.max(np.ptp(strain,axis=0))*np.array([.006,.016])*100)
    print(k,'samples',len(out),'bad',len(out)-sum(data[:,-1]),'min',data.min(0).round(6),'max',data.max(0).round(6))
    print('curvature range',np.max(np.ptp(strain,axis=0)),'reverse',np.sum((strain.min(0)<0)&(strain.max(0)>0)),'guides',dict((n,round(d,5))for n,d in gmin.items()))
def mesh_slice(m):
    v=m.vertices; c=v.reshape(-1,4,3).mean(1)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
    keep=np.repeat((s>=.25)&(s<=s[-1]-.25),4)
    return tm.Trimesh(v,m.faces[np.all(keep[m.faces],axis=1)],process=False)
if __name__=='__main__':
    for k in KS:roller(k);sweep(k)
