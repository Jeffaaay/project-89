from test9 import *
if __name__=='__main__':
 seq=[(*x,.0001,'timing',1.,0.) for x in jobs() if x[0]=='A09' and x[2]!=3.]
 with (D/'timing.csv').open('w',newline='') as out,Pool(4,initializer=init9) as pool:
  w=csv.writer(out);w.writerow('Hz F_N bias temp eff gap lat hit1 hit2 hit3 hit4 hit5 release1 release2 release3 release4 release5 shortest_ms longest_ms error_ms extra_after_release'.split())
  for row in pool.imap(run,seq):w.writerow(row);out.flush()
 rows=list(csv.DictReader(open(D/'timing.csv')))
 for h in [1,4,8]:
  r=[q for q in rows if float(q['Hz'])==h]
  print(h,len(r),min(float(q['shortest_ms'])for q in r),max(float(q['longest_ms'])for q in r),sum(int(q['extra_after_release'])for q in r),max(r,key=lambda q:float(q['error_ms'])))
