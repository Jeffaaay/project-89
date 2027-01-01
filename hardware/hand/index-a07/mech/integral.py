from validate import *
from exact import read,cq
def solids():
 ss=read()
 rod=cq.Solid.makeCylinder(.94,10.,(-14.5,-7.8,-1.2),(0,1,0))
 cap=ss['L2_keyshaft'].cut(rod)
 pieces={'L2_keyshaft':rod,'L2_sleeve':cap}
 z={};mds=[]
 for n,s in pieces.items():
  assert s.isValid()
  v,f=s.tessellate(.0001,.035)
  z[n+'_v']=np.array([a.toTuple()for a in v]);z[n+'_f']=np.array(f)
  mds.append([n,'shaft',1,'joint',1,s.Volume()])
 np.savez('integral.npz',**z);Path('integral.json').write_text(json.dumps(mds,indent=1))
 a=cq.Assembly(name='Integral_pair')
 err=[]
 for pair in [('L1_output','PALM_301'),('L2_keyshaft','MCP_303'),('L2_sleeve','ARM2_elbow')]:
  x,y=[pieces.get(n,ss.get(n))for n in pair];out=x.fuse(y).clean()
  assert out.isValid() and len(out.Solids())==1
  a.add(out,name='_'.join(pair))
  err.append([*pair,x.Volume(),y.Volume(),out.Volume(),(x.Area()+y.Area()-out.Area())*.5])
 a.export('integral.step')
 shapes=cq.importers.importStep('integral.step').solids().vals()
 assert len(shapes)==3 and all(s.isValid()for s in shapes)
 print('volume difference',sum(s.Volume()for s in shapes)-sum(ss[n].Volume()for n in ['L1_output','PALM_301','L2_keyshaft','MCP_303','ARM2_elbow']),flush=True)
 dumpcsv('integral-parts.csv','partA partB A_mm3 B_mm3 fused_mm3 footprint_mm2',err)
def alter():
 full();z=np.load('integral.npz')
 r=steps()
 # In this revision just the oversized boss is separated. Three original CAD pairs become one-piece stock.
 for n in ['L2_sleeve','L2_keyshaft']:
  Z[n]=z;M.pop(n,None)
 bb.cache_clear();BV.cache_clear();V.cache_clear();obj.cache_clear()
 current={n:[n]for n in r[-1]['moving']+r[-1]['fixed']+['L2_sleeve']};out=[]
 def place(a,b,d,label,kind='slide'):
  moving=current.pop(b);fixed=current[a]
  if d is not None:
   d=np.array(d);i=np.argmax(abs(d));d=np.sign(d)
   l=max(np.max(bb(n)[:,i]*d[i])for n in fixed)-min(np.min(bb(n)[:,i]*d[i])for n in moving)
   start=(d*(math.ceil(max(.5,l+.5)*4)/4)).tolist()
  else:start=[0.,0.,0.]
  out.append(dict(id=len(out)+1,label=label,moving=moving,fixed=fixed,start=start,path=kind))
  current[a]=fixed+moving
 def copy(x):
  t=r[x-1]
  place(t['fixed'][0],t['moving'][0],t['start']if t['path']!='preformed'else None,t['label'],t['path'])
 def fuse(a,b):place(a,b,None,'single stock','preformed')
 def seq(lo,hi):
  for x in range(lo,hi+1):copy(x)
 X=[1,0,0];Y=[0,1,0];yn=[0,-1,0];zn=[0,0,-1];zp=[0,0,1]
 main='L1_inputAxis'
 assert r[34]['label']=='install palm axle' and r[241]['label']=='join rockers to axle ends' and r[187]['label']=='MCP outer collar'
 seq(1,34)
 fuse('PALM_301','L1_output');fuse('MCP_303','L2_keyshaft');fuse('L2_sleeve','ARM2_elbow')
 seq(238,241)
 place('L1_wheel','PALM_302',Y,'install integral shafts as four-bar')
 copy(36)
 seq(230,234)
 place('L1_wheel','T2_frame',yn,'thread sensor carrier on bare spindle')
 copy(228)
 place('MCP_stop1','T2_mag',Y,'prebond magnet to ring')
 place('L1_wheel','MCP_stop1',yn,'MCP ring with magnet')
 seq(37,41)
 place(main,'MCP_rail',yn,'rail over bare spindle')
 place(main,'MCP_stop0',yn,'root outside retainer')
 seq(43,187)
 place('L2_sleeve','L3_keyshaft',zn,'seat lateral axle head')
 place('L2_sleeve','L3_stop0',zp,'lateral outer collar')
 seq(192,225)
 place(main,'L2_sleeve',yn,'integral sleeve and elbow onto spindle')
 seq(236,237)
 seq(243,len(r))
 assert len(current)==1 and len(out)+1==len(current[main])
 return out
if __name__=='__main__':
 if '--cad' in sys.argv:solids()
 r=alter();Path('sequence-integral.json').write_text(json.dumps(r,indent=1))
 run(r,.25,'integral-select',False)
 run(r,.10,'integral-held',True)
