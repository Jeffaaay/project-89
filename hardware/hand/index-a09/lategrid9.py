"""Change only the advance from 6 to 4 ms in refine9.py, no substitutions in the scored runs."""
from pathlib import Path
src=Path(__file__).with_name('refine9.py').read_text()
src=src.replace('def task(a):','law=(*law[:13],.004,*law[14:])\ndef task(a):').replace("'refine.csv'","'lategrid.csv'")
exec(compile(src,'lategrid9.py','exec'))
