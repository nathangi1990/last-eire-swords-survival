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
def local_rotation(n):
 if 'matrix' not in n:return unit(n.get('rotation',[0,0,0,1]))
 m=n['matrix'];cols=[m[i:i+3] for i in (0,4,8)]
 cols=[unit(c) for c in cols]
 a,d,g=cols[0];b,e,h=cols[1];c,f,i=cols[2]
 det=a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)
 if det<0.999 or det>1.001 or max(abs(sum(x*y for x,y in zip(cols[j],cols[k]))) for j,k in ((0,1),(0,2),(1,2)))>1e-4:raise ValueError('reflected or sheared rest matrix')
 t=a+e+i
 if t>0:
  s=math.sqrt(t+1)*2;q=((h-f)/s,(c-g)/s,(d-b)/s,s/4)
 elif a>e and a>i:
  s=math.sqrt(1+a-e-i)*2;q=(s/4,(b+d)/s,(c+g)/s,(h-f)/s)
 elif e>i:
  s=math.sqrt(1+e-a-i)*2;q=((b+d)/s,s/4,(f+h)/s,(c-g)/s)
 else:
  s=math.sqrt(1+i-a-e)*2;q=((c+g)/s,(f+h)/s,s/4,(d-b)/s)
 return unit(q)
def rest_world(nodes):
 parents={c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
 cache={}
 def get(i):
  if i not in cache:
   n=nodes[i]
   q=local_rotation(n)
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
 assert all(abs(a-b)<1e-7 for a,b in zip(local_rotation({'matrix':[0,2,0,0,-3,0,0,0,0,0,4,0,1,2,3,1]}),(0,0,math.sqrt(.5),math.sqrt(.5))))
 print('Rotation identity and rest-pose invariants passed')
