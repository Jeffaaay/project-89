"""Blender diagnostics. Build the cut surfaces from the frozen reference and link frames."""
import sys,os
from pathlib import Path
D=Path(__file__).resolve().parent
if 'bpy' not in sys.modules:
 sys.path.insert(0,str(D.parent))
 from close7 import *
 s=solid(S[3]);h=max(solid(S[4]).decompose(),key=lambda a:a.volume())
 d={}
 for deg in [0,-60]:
  M=frames([0,0,0,deg])[4]
  t=h.transform(M[:3]);tip=solid(S[5]).transform(M[:3])
  # retain the rear portion of the joint to show the actual interference
  A=rect(51,100,.01,18,-20,48)
  I=s^t
  for n,o in dict(mid=(s-t)^A,end=(t-s)^A,tip=tip^A,cross=I^A).items():
   if o.volume()<1e-4:continue
   k=asmesh(o);d[str(deg)+n+'v']=k.vertices;d[str(deg)+n+'f']=k.faces
 np.savez(Path(__file__).resolve().parent/'sections.npz',**d)
else:
 os.chdir(D);exec((D/'studio.py').read_text(encoding='utf8'))
 sc.cycles.samples=12
 a=np.load('sections.npz')
 H=col('Review')
 for deg in [0,-60]:
  for n,tone in [('mid','lid'),('end','gear'),('tip','frame'),('cross','stop')]:
   k=str(deg)+n
   if k+'v' not in a:continue
   m=mesh(k,a[k+'v'],a[k+'f'],tone,H)
   if n=='cross':
    m.data.materials[0].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.84,.004,.013,1)
  for o in H.objects:o.hide_render=not o.name.startswith(str(deg))
  snap('sec'+str(abs(deg)),(0,-1,0),(66.5,0,2.6),26,1050,831)
 a=np.load('assembly.npz')
 for o in H.objects:o.hide_render=True
 for n,c,g,r in json.load(open('assembly.json')):
  if n.startswith(('L5_board','L5_magNew','L5_ICNew','M5_C1','B3_out','F4_exit','X5_tail','X5_Mseat','L5_stator','L5_rotor','L5_rear','L5_barrel0')):
   m=mesh(n,a[n+'_v'],a[n+'_f'],c,H)
   if not n.startswith(('B3_','F4_')):m.location.x+=2.0
 snap('seat5',(-.46,1,.33),(49.8,1,.6),19.3,1440,705)
