from cofeed import *
def service(use):
 r=preset(use);stem='cofeed-integral' if use else 'cofeed'
 m=r[-1]['fixed']+r[-1]['moving']
 x=np.load('../shell7.npz')
 extra=[]
 for n,c,g,k in json.load(open('../shell7.json')):
  extra.append(n); Z[n]=x
 rows=[];hits=[]
 def runservice(band,path,label):
  current=set(m+extra);plan=[]
  for name in path:
   if name.startswith('case'):
    d=dict(moving=[name,name+'_land'],label=name,start=[0,0,16 if name.endswith('dorsal')else -16],id=-1,path='slide')
   elif name=='feed':
    d=dict(moving=['feed_motor','feed_signal'],label=name,start=[0,-16,0],id=-1,path='slide')
   else:d=next(z.copy()for z in r if z['moving'][0]==name and z['path']!='preformed')
   if name=='B0_palm' and label!='direct':d['moving']=d['moving']+['feed_motor','feed_signal']
   if name=='L3_shaftNew':d['moving']=d['moving']+[n for n in current if n.startswith(('case3_','case4_'))]
   if name=='L2_sleeve':assert d['moving'][0]=='L2_sleeve'
   assert current>=set(d['moving'])
   current-=set(d['moving']);d['fixed']=sorted(current)
   d['start']=(np.sign(d['start'])*max(18.,np.linalg.norm(d['start']))).tolist()
   plan.append(d)
  for testtype in (['direct'] if label=='direct' else ['extract','insert']):
   for d in (plan if testtype!='insert'else reversed(plan)):
    rein=testtype=='insert'
    contacts,count,num=test(d,.125 if rein else .1,rein)
    bad=[j for j in contacts if j[-1]in ('blocked','unresolved')]
    rows.append([band,testtype,d['label'],d['moving'][0],len(d['moving']),len(d['fixed']),num,len(bad)])
    hits.extend([[band,testtype]+x for x in contacts])
    if bad:print('block',band,testtype,d['label'],len(bad),bad[:2],flush=True)
 take=['case2_dorsal','case2_ventral']
 for band in ('B0_palm','B2_out'):
  runservice(band,[band],'direct')
  if band=='B2_out':seq=take+['P_L4_out',band]
  else:
   common=take+['P_L3_in','P_L2_out','L3_stop1','L3_keyshaft']
   parts=['X2_tail','L2_sleeve'] if use else ['PALM_302','X2_tail','T2_frame','T2_mag','MCP_stop1','L2_keyshaft']
   seq=common+parts+['L3_shaftNew',band]
  runservice(band,seq,'normal')
 dumpcsv(stem+'-service.csv','band trial label target moved remain poses fail',rows)
 dumpcsv(stem+'-service-pairs.csv','band trial id a b contacts minoff maxoff peak_mm3 pose flag',hits)
 print('held',len(rows)-2,'failed',sum(bool(r[-1])for r in rows if r[1]!='direct'),'poses',sum(r[-2]for r in rows if r[1]!='direct'))
if __name__=='__main__':service('--integral'in sys.argv)
