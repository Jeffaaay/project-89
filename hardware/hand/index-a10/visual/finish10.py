"""Build M5 inspection texture and end-contact cutaways from the same copper as in the overlay sweep."""
from pathlib import Path
import sys,numpy as np,os
V=Path(__file__).resolve().parent
s=V.parent/'seat'
sys.path.insert(0,str(V.parents[1]/'A07/electronics'))
import board
from PIL import Image,ImageDraw
from shapely.geometry import Point
board.D=s
b=board.Board.load('M5')
src=(V.parents[1]/'A07/electronics/export.py').read_text()
D=V
exec(src[src.index('def texture('):src.index('def cshape(')])
texture(b,'B')
import manifold3d as md
a=np.load(s/'tip10.npz')
j={}
for n in [x[:-2]for x in a if x.endswith('_v')]:
 u=md.Manifold(md.Mesh64(np.asarray(a[n+'_v'],float),np.asarray(a[n+'_f'],'uint64')))
 cut=md.Manifold.cube((.10,6.,6.)).translate((48.620,0,0))
 part=(u^cut).to_mesh64()
 j[n+'_v']=part.vert_properties[:,:3];j[n+'_f']=part.tri_verts
np.savez_compressed(V/'metal.npz',**j)
