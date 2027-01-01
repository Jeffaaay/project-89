from validate import *
def preset(use=False):
 if use:
  from integral import alter
  r=alter()
 else:
  full();r=steps()
 part={n:[n]for n in r[-1]['moving']+r[-1]['fixed']};out=[]
 def put(a,b,d,label,kind='slide'):
  moving=part.pop(b);fixed=part[a]
  if d is not None:
   d=np.sign(d);i=np.argmax(abs(d))
   l=max(np.max(bb(n)[:,i]*d[i])for n in fixed)-min(np.min(bb(n)[:,i]*d[i])for n in moving)
   start=(d*(math.ceil(max(.5,l+.5)*4)/4)).tolist()
  else:start=[0.,0.,0.]
  out.append(dict(id=len(out)+1,label=label,moving=moving,fixed=fixed,start=start,path=kind))
  part[a]=fixed+moving
 def copy(*ids):
  for x in ids:
   t=r[x-1];put(t['fixed'][0],t['moving'][0],t['start'] if t['path']!='preformed' else None,t['label'],t['path'])
 def seq(a,b):copy(*range(a,b+1))
 def form(a,*ln):
  for n in ln:put(a,n,None,'one flex assembly','preformed')
 m='L1_inputAxis';f='L3_shaftNew'
 Y=[0,1,0];yn=[0,-1,0];zn=[0,0,-1];zp=[0,0,1]
 seq(1,204 if use else 189)
 put('L3_keyshaft','L3_stop0',zp,'lateral outer collar')
 if use:seq(207,222);copy(224,226);seq(228,239);seq(251,253)
 else:seq(192,207);copy(209,211);seq(213,224);seq(250,252)
 form('B2_out','F4_spiral','B3_out')
 put(f,'B2_out',Y,'distal preform')
 put(f,'P_L4_out',Y,'distal retainer')
 form('B0_palm','F2_spiral','B1_roof','F3_spiral','B2_in')
 put(m,'B0_palm',yn,'proximal preform')
 put(m,f,zn,'finger to proximal preform')
 if use:seq(241,243)
 else:seq(226,242)
 put(m,'L3_keyshaft',zn,'lateral post through preform')
 if use:copy(245,246,255)
 else:copy(244,245,254)
 assert len(part)==1
 return out
if __name__=='__main__':
 r=preset()
 Path('sequence-cofeed.json').write_text(json.dumps(r,indent=1))
 for d in r:
  if d['id']<221 or d['path']=='preformed':continue
  hits,_,n=test(d,.25)
  print(d['id'],d['label'],[u for u in hits if u[-1]in ('blocked','unresolved')],flush=True)
