"""Sample solver trajectory at 240 Hz for 10x slow playback at 24 fps."""
from base8 import *
src=R8/'ctrl'/'tracePair.csv'
if not src.exists() and 'old' in sys.argv:src=R8/'ctrl'/'trace.csv'
tr=np.loadtxt(src,delimiter=',',skiprows=1)
time=np.arange(-21,151)/240.
v=np.array([np.interp(time,tr[:,0],col) for col in tr.T]).T
out=R8/'visual'
np.savetxt(out/'poses.csv',v,delimiter=',',header=src.read_text().splitlines()[0],comments='',fmt='%.10g')
z={}
for k in [2,3,4]:
 z['F%d_spiral'%k]=np.array([j7.spiral(k,np.rad2deg(t)).vertices for t in v[:,k+1]],dtype='float32')
np.savez_compressed(out/'rolling.npz',**z)
print(src.name,len(v),max(v[:,1]),max(v[:,2]))
