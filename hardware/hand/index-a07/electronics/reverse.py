from board import *
from export import Reader,tags
import csv
from copy import deepcopy

def inspect(k):
 b=Board.load(k)
 path=D/(k+'.kicad_pcb')
 d=Reader().from_file(str(path))
 a=Board(k,b.outline,b.t,b.grid,b.gap,b.edge,b.via,b.drill)
 names={r.number:r.name for r in d.nets}
 for f in d.footprints:
  ref=f.graphicItems[0].text
  for pad in f.pads:
   code=ref+'.'+str(pad.number)
   x=f.position.X+pad.position.X-100;y=100-f.position.Y-pad.position.Y
   a.pad(code,pad.net.name,pad.layers[0][0],x,y,float(pad.size.X),float(pad.size.Y),pad.shape,ang=pad.position.angle or 0)
   if pad.shape=='custom':
    a.pads[code]['p']=Polygon([(x+u.X,y-u.Y)for u in pad.customPadPrimitives[0].coordinates])
   assert code in b.pads and b.pads[code]['n']==pad.net.name and a.pads[code]['p'].symmetric_difference(b.pads[code]['p']).area<.000005
 for q in d.traceItems:
  if hasattr(q,'width'):a.track(names[q.net],q.layer[0],(q.start.X-100,100-q.start.Y),(q.end.X-100,100-q.end.Y),q.width)
  else:
   assert q.drill==b.drill and q.size==b.via
   a.hole(names[q.net],(q.position.X-100,100-q.position.Y))
 c=a.check()
 assert not c['opens'] and not c['bad'] and c['edge_min'][0]>=a.edge
 keep=a.pads
 broken=deepcopy(a)
 bad=deepcopy(a)
 id1=next(n for n in a.pads if 'J1.1' in n)
 z=a.pads[id1]
 bad.pad('Injected.1','FAULT',z['l'],*z['c'],.05,.05)
 broken.tracks=[v for v in a.tracks if v['n']!=z['n']]
 t=bad.check();s=broken.check()
 assert t['bad'] and s['opens']
 return [k,len(a.pads),len(a.tracks),len(a.vias),c['clear_min'][0],c['edge_min'][0],len(t['bad']),len(s['opens']),len(s['opens'][z['n']])]
def netcheck():
 W=Board.load('BENCH');B={k:Board.load(k)for k in tags[:-1]}
 for t,b in B.items():
  if t[0]=='T':
   assert [b.pads['U1.'+a]['n']for a in ('A1','A2','B1','B2','C1','C2')]==['3V3',['GND','3V3','SDA','SCL'][int(t[1])-2],'NC_INT','GND','SDA','SCL']
   xy=b.pads['U1.A1']['c']
   assert xy[0]<0 and xy[1]<1.735
  else:
   assert [b.pads['U1.'+str(i)]['n']for i in [1,3,4,5,7,8,13]]==['SCLK','GND','GND','MISO','CS'+t[1],'MOSI','3V3']
  assert [b.pads['C1.'+str(i)]['n']for i in (1,2)]==['3V3','GND']
  for name,p in specs()[t]['pads'].items(): assert b.pads[name]['n']==p['net']
 def check(u,f,ns,prefix):
  for j,n in enumerate(ns,1): assert u.pads[prefix+f+'.'+str(j)]['n']==prefix+n
 for i in [1,3,4,5]:
  pre='A'+str(i)+'_'
  for k,ns in [('R1',['SW','FB']),('R2',['nFAULT','AVDD']),('R3',['SDO','3V3']),('R4',['OFF','AVDD']),('R5',['nSLEEP','GND']),('C1',['CPL','CPH']),('C2',['CP','VM']),('C3',['VM','GND']),('C4',['VM','GND']),('C5',['VM','GND']),('C6',['AVDD','GND']),('C7',['3V3','GND']),('C8',['FB','GND']),('D1',['VM','GND'])]:check(W,k,ns,pre)
  for j,n in enumerate('NC1 GND FB GND SW CPL CPH CP VM VM VM GND U U GND V V GND W W OFF nFAULT nSLEEP NC24 AVDD GND HA LA HB LB HC LC SDO SDI CLK nCS 3V3 SOC SOB SOA GND'.split(),1):assert W.pads[pre+'U1.'+str(j)]['n']==pre+n
 assert W.pads['E_J4.3']['n']=='E_VSENS_3V53'
 rows=[]
 for j,n in enumerate(mph(3)+S2+['CS1']+phases(1),1):
  if n[0]in 'UVW':target='A'+n[1]+'_J2.'+str('UVW'.index(n[0])+1);want='A'+n[1]+'_'+n[0]
  else:target='E_J2.5' if n=='CS1' else 'E_J1.'+str(j-9);want='E_'+('VSENS_3V53' if n=='3V3' else n)
  assert W.pads[target]['n']==want
  rows.append([j,n,target,want,*W.pads[target]['c']])
 with open(D/'wrist23.csv','w',newline='')as f:csv.writer(f).writerows([['pin','wrist_alias','BENCH_pad','bench_net','x_mm','y_mm']]+rows)
 return rows
if __name__=='__main__':
 print('wrist',len(netcheck()))
 rows=[inspect(k)for k in tags]
 with open('reverse.csv','w',newline='')as f:csv.writer(f).writerows([['file','pads','traces','vias','clear','edge','injected_short_pairs','injected_open_nets','injected_islands']]+rows)
 print(rows)
