from gearsearch import *
if __name__=='__main__':
 p=[list(map(float,row)) for row in csv.reader(open(D/'gears2_params.csv'))]
 cfg=[('low',.5,-.2,.795,0),('high',.8,-.2,.645,1),('low',.8,.2,.645,0),('high',.5,.2,.795,1)]
 batch('gears3',[(i,m,f,h,b,60,e,l,3,p[i],None)for i,h in product([7,1,12,2],[1,4])for m,f,b,e,l in cfg])
 for r in csv.DictReader(open('gears3.csv')):print(*[r[i] for i in ('policy','hz','case','F_N','passes','min_mm','max_mm','return_mm','bottom_ms','peak_N')])
