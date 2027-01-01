"""Frozen stage 2 candidate 7 and A09 on the same split-lash plant."""
from gearsearch import *
best=(-.5875836156206206,2.,-.7276596452156081,.3429642195161432,.075610926726833,.25702584950253365,11.093654355965555,.0869020279776305,.04,1.9,-.5,.1132134323241189,33.01076906733215,.006,.35,1.1,.018,0.)
loads=[.5,.6,.65,.7,.75,.8,3.]
if __name__=='__main__':
 p=[tuple(map(float,row)) for row in csv.reader(open(D/'gears2_params.csv'))]
 assert best==p[7]
 batch('gear_best_examples',[('best',m,.8,8,-.16,60,.65,1,5,best,'gear_best'+('' if m=='mid' else '_'+m)+'.csv')for m in ('mid','low','high')])
 batch('gear_midgrid',[('best','mid',f,8,b,60,e,l,5,best,None)for f,b,e,l in product(loads,[-.16,.16],[.65,.78],[0,1])])
 batch('gear_hold',[(name,m,f,h,b,t,e,l,5,v,None) for h,(name,v),f,m,b,t,e,l in product((8,4,1),[('best',best),('orig',law)],loads,('low','high'),(-.13,.13),(20,60),(.66,.77),(0,1))])
