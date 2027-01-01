from pathlib import Path
import json
for use in (False,True):
 p=Path(__file__).resolve().parent
 name='sequence-cofeed'+('-integral'if use else '')
 raw=json.load(open(p/(name+'.json')))
 begin=next(d for d in raw if d['label']=='join driving arm to barrel')
 group=begin['fixed']
 close=next(d for d in raw if d['label']=='distal preform')
 install=next(d for d in raw if d['label']=='proximal preform')
 out=[]
 for d in raw:
  if begin['id']<=d['id']<=close['id']:
   held=list(set(group)&set(d['fixed']+d['moving']))
   if held:d['jig_offset']={'names':sorted(held),'mm':[.040,0,0]}
  if d['id']>=install['id']:
   for x in ('moving','fixed'):
    if 'B0_palm'in d[x]:d[x]=d[x]+['feed_signal','feed_motor']
  out.append(d)
  if d['id']==close['id']:
   out.append(dict(id=d['id']+.5,label='close M5 pad and arm from jig offset',moving=group,fixed=[n for n in d['fixed']+d['moving'] if n not in group],start=[.040,0,0],path='slide'))
 (p/(name+'-staged.json')).write_text(json.dumps(out,indent=1))
