from motion7 import *
ck,gr=model()
imported('sleeve7');ck=Scan()
col=json.load(open(orig/'new.json'))[2]
col.update({'skin':'B8C9D5','power':'D56C2E','adh':'12A4B6','stop':'F25636','metal':'ECB338','junction':'8947A6','clip':'8054A0','flex':'F4A32C','gear':'E69E28','frame':'26445B','lid':'648298','capIC':'E7CDAD','pcb':'006B5B','bush':'B2C6CE','plastic':'F6F8FC','dark':'142B40','case':'BBD6E6','button':'5D8297'})
Dg=D7/'visual';Dg.mkdir(exist_ok=True)
(Dg/'NOTICE.txt').write_text('Project 89  /  A07     Unverified engineering study.\nWUJI Hand 2.3 left, public reference geometry 21af8a041ede95e8e8c9993db85a2dd7c4646e72\nLin XC-T012CN003-06A and XCP-T014CN003-12A envelope references.\n\n'+(W/'LICENSE').read_text(encoding='utf-8'),encoding='utf-8')
def put(n,c,g,m):
 ck.t[n]=m;ck.gc[n]=g;ck.cc[n]=c;ck.rc[n]='fixed'
for j,s in enumerate(S):
 put('ref'+str(j),'rubber' if j==5 else 'plastic',min(j,4),s)
bench=json.load(open('electronics/bench_geometry.json'))
put('bench','pcb',0,box7(0,0,-.5,100,22,1))
for n,p in bench['parts'].items():put('bench_'+n,'dark' if 'U1' in n else 'metal' if 'J' in n else 'capIC',0,box7(*p['center'],*p['dims']))
for n in ck.t:
 if n.endswith('_C1'):ck.cc[n]='capIC'
 if n.startswith('X') and '_tail' in n:ck.cc[n]='power'
 if n.startswith('Cover'):ck.cc[n]='metal'
 if n.startswith('B') and ck.cc[n]=='clip':ck.cc[n]='junction'
 if ck.cc[n] not in col:print('needs material',n,ck.cc[n]);col[ck.cc[n]]='ACBFCF'
json.dump(col,open(Dg/'colors.json','w'))
save7(Dg/'assembly',ck.t,ck.gc,ck.cc,ck.rc)
d={}
for k in (2,3,4):
 pts=[]
 for frame in range(49):
  u=(1-math.cos(frame*math.pi/48))/2
  q=[26*u,16*math.sin(2*math.pi*u),62*u,34*u]
  pts.append(j7.spiral(k,q[k-2]).vertices)
 n='F%d_spiral'%k
 print(n,len(pts[0]),len(ck.t[n].vertices),np.max(abs(ck.t[n].vertices-pts[0])),flush=True)
 d[n]=np.array(pts,dtype='float32')
np.savez(Dg/'bands.npz',**d)
