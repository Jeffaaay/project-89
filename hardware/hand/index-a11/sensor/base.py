from pathlib import Path
import os,sys,json,csv,itertools
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(ROOT/'r27deps'),str(ROOT/'A10')]
import full10 as f
import numpy as np

def init():
 state=f.init()[0]
 os.chdir(HERE)
 return state
def save(name,header,rows):
 with (HERE/(name+'.csv')).open('w',encoding='utf8',newline='')as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
