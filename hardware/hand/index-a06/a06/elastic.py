"""J4. Planar, uniform, initially straight Euler rod. No gravity, friction or stiffness variations.
Minimise integral curvature^2/2 for a single winding branch; compare with prescribed shape.
Units mm. U walls continue beyond their backstop. Circular smooth drum approximates CAD polygon.
"""
import casadi as ca
import numpy as np
from ribbon import *
back=-(7.45+R0*pi/2+r+.55)+.25
top=R0+.26
bottom=z0-.26
rad=R0-.21
buf=th/2.
def solve(q,n,wall=True,seed=None, *, extended=True, active=True):
    end=.45 if extended else -5.15
    p,u=shape(4,q)
    a=np.radians(q)
    L=2*u-x0+pi*r+(psi+a)*R0+fixed+psi*r+x1-endx
    ds=L/n
    s=np.linspace(0,L,n+1)
    knots=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    xy=np.array([np.interp(s,knots*L/knots[-1],v) for v in p.T])
    ang=np.unwrap(np.arctan2(*np.gradient(xy,axis=1)[::-1]))
    ang+=pi-ang[0]
    ideal=xy.copy()
    if seed is not None:
        prev=np.linspace(0,L,len(seed[0]))
        xy=np.array([np.interp(s,prev,v) for v in seed[:2]])
        ang=np.interp(s,prev,seed[2])
    o=ca.Opti()
    x,y,t=[o.variable(n+1) for _ in range(3)]
    for z,z0a in zip((x,y,t),(*xy,ang)):
        o.set_initial(z,z0a)
    for z,e0,e1 in [(x,p[0,0],p[-1,0]),(y,p[0,1],p[-1,1]),(t,pi,-a)]:
        o.subject_to(z[0]==e0)
        o.subject_to(z[-1]==e1)
    tm=(t[1:]+t[:-1])/2
    o.subject_to(ca.diff(x)==ds*ca.cos(tm))
    o.subject_to(ca.diff(y)==ds*ca.sin(tm))
    # Tangent half-spaces for backstop, two cheeks, and drum. The cheeks
    # have square ends plus a conservative 30 um margin at their corners.
    if wall:
        o.subject_to(x>=back+buf)
        # Separating axis against a padded solid right-angle corner.
        def avoid(f,g,f0,g0):
            if not active:
                w=o.variable(n)
                o.set_initial(w,np.where(f0[:-1]>g0[:-1],.999,.001))
                o.subject_to(o.bounded(0,w,1))
                o.subject_to(w*f[1:]+(1-w)*g[1:]>=buf)
                o.subject_to(w*f[:-1]+(1-w)*g[:-1]>=buf)
                return
            # Local active set, only use separating variables near the two edges.
            # Enforce a cap on Y over overlapping x, the other side must clear x.
            z=np.minimum(f0[1:],f0[:-1]); right=np.where(z>.34)[0]
            left=np.where(z<-.26)[0]; near=np.where((z>=-.26)&(z<=.34))[0]
            for dx in [0,1]:
                if len(right):o.subject_to(f[(right+dx).tolist()]>=buf)
                if len(left):o.subject_to(g[(left+dx).tolist()]>=buf)
            if len(near):
                w=o.variable(len(near))
                o.set_initial(w,np.where(z[near]>buf,.99,.01))
                o.subject_to(o.bounded(0,w,1))
                for dx in [0,1]:
                    idx=(near+dx).tolist()
                    o.subject_to(w*f[idx]+(1-w)*g[idx]>=buf)
        avoid(x+6.25,y-bottom,xy[0]+6.25,xy[1]-bottom)
        avoid(x-end,top-y,xy[0]-end,top-xy[1])
        # Padded by half-chord sag so each entire segment clears the drum.
        o.subject_to(x*x+y*y>=(rad+buf)**2+(ds/2)**2)
    o.minimize(ca.sumsqr(ca.diff(t))/(2*ds))
    o.solver('ipopt',{'print_time':False,'expand':True},{'tol':1e-8,'max_iter':550,'print_level':0,'sb':'yes','bound_relax_factor':0.})
    sol=o.solve()
    X,Y,T=map(sol.value,(x,y,t))
    return X,Y,T
