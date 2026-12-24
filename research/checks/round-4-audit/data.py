import numpy as np,pickle
class Safe(pickle.Unpickler):
 def find_class(self,m,k):
  if m.startswith('numpy') and k in ('_frombuffer','dtype','_reconstruct','ndarray','scalar'):return super().find_class(m,k)
  raise ValueError(m,k)
a=Safe(open('../neural/out/prep-real.pkl','rb')).load()
if __name__=='__main__':
 def desc(a):
  if isinstance(a,dict):return list(a)[:20]
  if isinstance(a,(list,tuple)):return len(a),type(a[0])
  return getattr(a,'shape',type(a))
 print(desc(a));print([(k,desc(v)) for k,v in (a.items() if isinstance(a,dict) else enumerate(a))][:16])
