import sys
from pathlib import Path
V=Path(__file__).resolve().parent
P7=V.parents[1]/'A07'/'visual'
exec((P7/'studio.py').read_text(encoding='utf-8').replace('Z=Path(__file__).resolve().parent','Z=P7'))
Z=V
sc.cycles.samples=10
C8=col('Interface')
m=np.load(V/'cut.npz')
for tag in ['new','original']:
 for suffix,c in [('mid','lid'),('end','gear'),('cross','stop')]:
  n=tag+suffix;o=mesh(n,m[n+'v'],m[n+'f'],c,C8)
  if c=='stop':
   sh=mat[c].node_tree.nodes.get('Principled BSDF').inputs
   sh['Base Color'].default_value=(1,.003,.002,1)
   sh['Emission Color'].default_value=(.82,.002,.003,1)
   sh['Emission Strength'].default_value=.9
 for o in C8.objects:o.hide_render=not o.name.startswith(tag)
 snap(tag,(0,-1,0),(65,0,6.1),13,1220,720)
