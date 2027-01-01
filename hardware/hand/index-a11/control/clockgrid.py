"""Supplementary equal-clock test. Same original ideal feedback, only C11 time expression."""
from rigid import *
def init_clock():
 sm.init(True)
 v=ct.CDLL(str(P/'clock11.dll')).launch
 v.argtypes=sm.go.argtypes;v.restype=None;sm.go=v
def evaluate(case):
 return sm.run(case)
if __name__=='__main__':
 jobs=[(*p,2.5,60,4)for p in product([.5,.8,3.,.6,.65,.7,.75],[-.13,.13],[20,60],[.66,.77],[0,1])]
 with Pool(int(os.getenv('P89_JOBS','3')),initializer=init_clock)as pp,(P/'clockgrid.csv').open('w',newline='')as fp:
  w=csv.writer(fp);w.writerow(sm.head)
  for r in pp.imap(evaluate,jobs):w.writerow(r);fp.flush()
