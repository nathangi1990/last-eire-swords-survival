"""Review-only rotation retargeting using rest-world orientation deltas."""
import math
def mul(a,b):
 x,y,z,w=a;X,Y,Z,W=b
 return (w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z)
def unit(q):
 n=math.sqrt(sum(x*x for x in q))
 if n<1e-10:raise ValueError('zero quaternion')
 return tuple(x/n for x in q)
def inv(q):
 x,y,z,w=unit(q);return (-x,-y,-z,w)
def rest_world(nodes):
 parents={c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
 cache={}
 def get(i):
  if i not in cache:
   n=nodes[i]
   if 'matrix' in n:raise ValueError('matrix node requires decomposition')
   q=unit(n.get('rotation',[0,0,0,1]))
   cache[i]=unit(mul(get(parents[i]),q)) if i in parents else q
  return cache[i]
 return get
def corrected(sample,source_local,target_local,source_world,target_world):
 # Express source local rest delta in target rest-bone coordinates.
 delta=mul(inv(source_local),unit(sample))
 basis=mul(inv(target_world),source_world)
 return unit(mul(target_local,mul(mul(basis,delta),inv(basis))))
if __name__=='__main__':
 q=(0,0,0,1);r=unit((.2,.3,.1,.9))
 assert all(abs(a-b)<1e-7 for a,b in zip(corrected(r,q,q,q,q),r))
 assert all(abs(a-b)<1e-7 for a,b in zip(corrected(r,r,q,r,q),q))
 print('Rotation identity and rest-pose invariants passed')
