"""Sensitivity to integral-stock density. Same A08 moving boundary, group 0 is excluded."""
from pathlib import Path
import csv,json
P=Path(__file__).resolve().parent
def read(n):
 with open(P/n,encoding='utf-8-sig')as f:return list(csv.DictReader(f))
body=json.load(open(P/'stages.json'))[-1]
keep=set(body['moving']+body['fixed'])
parts=read('../A07/mass7.csv')
base={r['name']:float(r['g'])for r in parts if r['name']in keep and int(r['group'])}
assert set(base).issubset(keep)
shell=sum(float(r['mass_mg'])*.001 for r in read('../A08/weight.csv'))
rib=sum(float(r['delta_mass_mg'])*.001 for r in read('anchor/material.csv'))
stock=read('stock.csv')
assert len(stock)==5
oldnames=[n for r in stock[1:]for n in (r['body'],r['same_stock']) if n!='L2_sleeve']
carry=sum(m for n,m in base.items() if n not in oldnames)
fill=3.141592653589793*(.955**2-.94**2)*1.01*1.25/1000
with open(P/'weight.csv','w',newline='')as f:
 w=csv.writer(f);w.writerow('case A08_g keep_g skin_g stock_g bond_g A09_g'.split())
 for tag,rho in [('light',[2.70]*4),('shaft_steel',[7.8,2.7,7.8,7.8]),('dense',[7.8]*4)]:
  m=sum(float(q['mm3'])*r*.001 for r,q in zip(rho,stock[1:]))
  v=[tag,sum(base.values())+shell,carry,shell+rib,m,fill,carry+shell+rib+m+fill]
  w.writerow(v);print(*v)
