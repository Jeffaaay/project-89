from gearsearch import *
if __name__=='__main__':
 p=[list(map(float,row)) for row in csv.reader(open(D/'gears1_params.csv'))]
 pp=[p[i] for i in (1,66,194,178,18,26)]
 for j in (1,66):
  for s,dm in product([.006,.007,.008],[-.003,.002]):
   v=p[j].copy();v[13]=s;v[0]+=dm
   pp.append(v)
 cfg=list(product(['low','high'],[.5,.8],[-.2,.2],[.645,.795],[0,1]))
 sweep('gears2',pp,cfg)
