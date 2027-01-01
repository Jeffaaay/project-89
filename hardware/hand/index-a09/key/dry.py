from test9 import *
def dry(task):
 import strike as s
 from xml.etree import ElementTree as ET
 saved=s.model
 # Clearance and controller unchanged. Diagnostic dry friction acts only on the four output axes.
 def model(*a):
  m,text=saved(*a);root=ET.fromstring(text)
  for j in list(root.find('worldbody').iter('joint'))[:4]:j.set('frictionloss',str(.001*float(task[0][3:])))
  text=ET.tostring(root,encoding='unicode')
  m=s.mj.MjModel.from_xml_string(text)
  assert (m.dof_frictionloss[:4]>0.).all() and not m.dof_frictionloss[4:].any()
  return m,text
 c.model.cache_clear()
 s.model=model
 try:return run(task)
 finally:s.model=saved
if __name__=='__main__':
 jobs=[(n,8,f,b,t,e,g,l,5,law)for n in ['dry0.5','dry1','dry2','dry4']for f in [.5,.6,.7,.8]for b,t,e,g,l in trial(8)]
 with (D/'dry.csv').open('w',newline='')as f,Pool(4,initializer=init9)as pool:
  w=csv.writer(f);w.writerow(head)
  for row in pool.imap(dry,jobs):w.writerow(row);f.flush()
