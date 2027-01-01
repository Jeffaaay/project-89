from hardware import *
from hardware import meta as base
def make():
 src=cq.importers.importStep(str(BASE)).solids().vals()
 assert len(src)==len(base)
 S={n:(c,g,body,r) for (n,c,g,r,*_),body in zip(base,src)}
 assert max(abs(v-S[n][2].Volume())for n,c,g,r,k,v in base)<1.e-5
 build()
 S={n:v for n,v in S.items() if n not in omit};S.update(add)
 return S
def main():
 S=make()
 hits,touch,skip,nei=json.load(open('raw.json')); exact=[]
 for n,k in [pair[:2]for pair in hits]+skip:
  if n not in S or k not in S:continue
  a=S[n][2];b=S[k][2]
  obj=a.intersect(b);v=obj.Volume()
  exact.append((n,k,v))
  if v>.000001: print('hit',n,k,v,flush=True)
 print('exact',len(exact),max(x[-1] for x in exact),flush=True);json.dump(exact,open('actual.json','w'))
 if 'export' not in sys.argv:return
 A=cq.Assembly(name='A05')
 for n,(c,g,s,r)in S.items():
  A.add(s,name=n,color=cq.Color(*[int(paint[c][j:j+2],16)/255 for j in [0,2,4]]))
 A.export(str(P/'A05.step'))
 test=cq.importers.importStep(str(P/'A05.step')).solids().vals()
 print('readback',len(S),len(test),sum(o.isValid()for o in test),max(abs(o.Volume()-s[2].Volume())for o,s in zip(test,S.values())),flush=True)
if __name__=='__main__':main()
