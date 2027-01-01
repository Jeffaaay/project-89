from board import *
from kiutils.board import Board as Reader
from PIL import Image,ImageDraw
import csv
tags=['M1','M3','M4','M5','T2','T3','T4','T5','BENCH']
def xy(x,y):return f'{100+x:.6f} {100-y:.6f}'
def write(b):
 nets=list(dict.fromkeys(p['n']for p in b.pads.values()))
 def nt(n):return 1+nets.index(n)
 a=['(kicad_pcb (version 20221018) (generator P89_A07)','(general (thickness %.3f))'%b.t,'(paper "A4")','(layers (0 "F.Cu" signal) (31 "B.Cu" signal) (34 "B.Paste" user "b.paste") (35 "F.Paste" user "f.paste") (36 "B.SilkS" user "b.silkscreen") (37 "F.SilkS" user "f.silkscreen") (38 "B.Mask" user "b.mask") (39 "F.Mask" user "f.mask") (44 "Edge.Cuts" user))','(setup (pad_to_mask_clearance 0.015))','(net 0 "")']
 a.extend(f'(net {nt(n)} "{n}")' for n in nets)
 for ref,value in b.parts.items():
  ps={k:p for k,p in b.pads.items() if k.split('.')[0]==ref}
  l=next(iter(ps.values()))['l']
  dx,dy=P([p['c'] for p in ps.values()]).mean(axis=0)
  a.extend([f'(footprint "P89:{value}" (layer "{l}.Cu") (at {xy(dx,dy)})',f'(fp_text reference "{ref}" (at 0 0) (layer "{l}.SilkS") hide (effects (font (size 0.6 0.6) (thickness 0.1))))',f'(fp_text value "{value}" (at 0 1) (layer "{l}.SilkS") hide (effects (font (size 0.6 0.6) (thickness 0.1))))'])
  for id,p in ps.items():
   pin=id.split('.')[1]; n=p['n'];x,y=p['c']
   land=f'"{l}.Cu" "{l}.Mask"'
   if not ref.split('_')[-1].startswith(('J','TH')):land+=f' "{l}.Paste"'
   if pin=='41' and ref.endswith('U1'):land='"F.Cu" "F.Mask"'
   if ref.endswith('TH1'):land=f'"{l}.Cu"'
   k,size,ext=p['k'],f"{p['wh'][0]} {p['wh'][1]}",''
   if p['cut']:
    k='custom';size='0.12 0.12'
    points=' '.join(f'(xy {u-x:.6f} {y-v:.6f})'for u,v in list(p['p'].exterior.coords)[:-1])
    ext=f'(options (clearance outline) (anchor circle)) (primitives (gr_poly (pts {points}) (width 0) (fill yes)))'
   a.append(f"""(pad "{pin}" smd {k} (at {x-dx:.6f} {dy-y:.6f} {p['ang']}) (size {size}) (layers {land}) (net {nt(n)} "{n}") {ext})""")
  if ref.endswith('U1') and b.name=='BENCH':
   for x,y in itertools.product([-1.25,0,1.25],[-2.025,-.675,.675,2.025]):
    a.append(f'(fp_rect (start {x-.525:.5f} {y-.575:.5f}) (end {x+.525:.5f} {y+.575:.5f}) (layer "F.Paste") (width 0) (fill solid))')
  a.append(')')
 for p in b.tracks:a.append(f"""(segment (start {xy(*p['a'])}) (end {xy(*p['b'])}) (width {p['w']}) (layer "{p['l']}.Cu") (net {nt(p['n'])}))""")
 for p in b.vias:a.append(f"""(via (at {xy(*p['c'])}) (size {b.via}) (drill {b.drill}) (layers "F.Cu" "B.Cu") (net {nt(p['n'])}))""")
 if b.name=='BENCH':
  c=list(b.outline.exterior.coords)
  for i,j in zip(c,c[1:]):a.append(f'(gr_line (start {xy(*i)}) (end {xy(*j)}) (layer "Edge.Cuts") (width 0.05))')
 else:
  m=specs()[b.name]
  for r in [m['outer_r'],m['hole_r']]:
   if r:a.append(f'(gr_circle (center 100 100) (end {100+r} 100) (layer "Edge.Cuts") (width 0.05) (fill none))')
 a.append(')')
 path=D/(b.name+'.kicad_pcb');path.write_text('\n'.join(a))
 d=Reader().from_file(str(path))
 assert len(d.footprints)==len(b.parts) and len(d.traceItems)==len(b.vias)+len(b.tracks) and sum(len(x.pads)for x in d.footprints)==len(b.pads)
 return d
def texture(b,l):
 art=D/'textures';art.mkdir(exist_ok=True)
 x0,y0,x1,y1=b.outline.bounds
 f=45 if b.name=='BENCH' else 165
 im=Image.new('RGBA',(round((x1-x0)*f),round((y1-y0)*f)),(0,0,0,0));dr=ImageDraw.Draw(im)
 def paint(shape,color):
  def seq(path):return [(round((x-x0)*f),round((y1-y)*f)) for x,y in path.coords]
  dr.polygon(seq(shape.exterior),fill=color)
  for ring in shape.interiors: dr.polygon(seq(ring),fill=(0,0,0,0))
 paint(b.outline,'#104d48')
 for p in b.tracks:
  if p['l']==l:paint(p['p'],'#4fa18b' if p['n'][0] not in 'UVW' else '#7bb995')
 for p in b.vias:paint(p['p'],'#70b8a3')
 for k,p in b.pads.items():
  if p['l']==l:paint(p['p'],'#efbf63'if not k.endswith('TH1.1')else '#5eaa93')
 for p in b.vias:paint(Point(*p['c']).buffer(b.drill/2),'#0e2328')
 im.save(art/(b.name+'_'+l+'.png'))
def cshape(b):
 out={}
 for ref,val in b.parts.items():
  k=ref.split('_')[-1]
  if k[0] not in 'RCUD':continue
  ps=[p for id,p in b.pads.items()if id.split('.')[0]==ref]
  xs=P([p['c']for p in ps]);x,y=xs.mean(axis=0)
  if k[0]=='U':w,h,z=5.1,7.1,1.08
  elif k[0]=='D':w,h,z=2.79,5.28,2.39
  else:
   w,h,z={'0402':(1.05,.55,.62),'0603':(1.68,.88,.98),'0805':(2.1,1.35,1.48),'1210':(3.4,2.7,2.8)}[val.split('_')[-1]]
   if np.ptp(xs[:,1])>np.ptp(xs[:,0]):w,h=h,w
  out[ref]=dict(center=[x,y,z/2],dims=[w,h,z],type=val)
 for a,c in itertools.combinations(out.keys(),2):
  p,q=out[a],out[c]
  sep=abs(P(p['center'])-P(q['center']))-(P(p['dims'])+P(q['dims']))/2
  if max(sep)<0:print('body overlap',a,c,sep)
 (D/'bench_geometry.json').write_text(json.dumps(dict(bounds=[-50,-11,-1,50,11,0],parts=out),indent=1))
def main():
 rows=[];landing=[];bom=[]
 for tag in tags:
  b=Board.load(tag);c=b.check();d=write(b)
  assert not c['bad'] and not c['opens'] and c['edge_min'][0]>=b.edge
  for l in 'FB':texture(b,l)
  if tag=='BENCH':cshape(b)
  for k,v in b.parts.items():bom.append([tag,k,v])
  for k,v in b.pads.items():landing.append([tag,k,v['n'],v['l'],*v['c'],*v['wh'],v['ang']])
  print(tag,c)
  rows.append([tag,len(b.parts),len(b.pads),len(b.tracks),len(b.vias),sum(n>1 for n in collections.Counter(p['n'] for p in b.pads.values()).values()),*c['clear_min'],*c['edge_min'],min(p['w']for p in b.tracks),len(d.graphicItems)])
 for name,data in [('drc',[['name','footprints','pads','segments','vias','active_nets','clear_mm','a','b','edge_mm','closest','mintrack_mm','edges_read']]+rows),('pinout',[['board','ref.pin','net','face','u_mm','v_mm','w_mm','h_mm','ccw_deg']]+landing),('bom',[['board','ref','spec']]+bom)]:
  with open(D/(name+'.csv'),'w',newline='')as f:csv.writer(f).writerows(data)
if __name__=='__main__':main()
