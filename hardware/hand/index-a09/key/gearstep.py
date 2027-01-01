from gearstress import *
if __name__=='__main__':
 jobs=[(m,.5,b,t,e,l,dt,0.,False)for dt,m,b,t,e,l in product([.00005,.000025,.0000025],['low','high'],[-.13,.13],[20,60],[.66,.77],[0,1])]
 with Pool(4,initializer=k.init9)as pp, open('gear_step.csv','w',newline='')as fp:
  w=csv.writer(fp);w.writerow(['step_s','key_up_mm',*head])
  for row in pp.imap(rerun,jobs):w.writerow(row);fp.flush()
 data=list(csv.DictReader(open('gear_step.csv')))
 tab=[]
 for dt in dict.fromkeys(r['step_s'] for r in data):
  g=[r for r in data if r['step_s']==dt]
  extend(tab,8,dt,g)
  print(dt,*list(tab[-1].values())[:23])
 out('steps',tab[1::2])
