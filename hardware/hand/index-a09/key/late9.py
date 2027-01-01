"""A09 secondary test, 4 ms advance. Keep the frozen 6 ms policy as the main evidence."""
from pathlib import Path
import os
D9=Path(__file__).resolve().parent
os.chdir(D9)
src=(D9/'leadverify.py').read_text().split('def cases():')[0]
exec(compile(src.replace('if advance==5','if advance==4'),'single','exec'))
def configs():
 # Predeclared before running. One step beyond the failed 5 ms check.
 for tag,bb,ee in [('primary4',(-.13,.13),(.66,.77)),('separate4',(-.11,.11),(.675,.76))]:
  yield from product((tag,),(4,),('low','high'),(.5,.8),bb,(20,60),ee,(0,1))
if __name__=='__main__':
 with open(D9/'late.csv','w',newline='')as f,Pool(4,initializer=k.init9)as pp:
  w=csv.writer(f);w.writerow(['grid','advance_ms','step_s','key_up_mm',*head])
  for trial,details in pp.imap(row,configs()):w.writerow(trial);f.flush()
