from base import *
import pickle
class Reader(pickle.Unpickler):
 def find_class(self,m,k):
  assert m.startswith("pyarrow.") or k in ["ArrowStringArray","DataFrame","BlockManager","_unpickle_block","slice","_new_Index","Index","RangeIndex","_reconstruct","ndarray","DatetimeIndex","_new_DatetimeIndex","__pyx_unpickle_NDArrayBacked","DatetimeArray","StringArray","StringDtype"] or (m,k) in [('numpy._core.numeric','_frombuffer'),('numpy._core.multiarray','scalar'),('numpy','dtype')],(m,k);return super().find_class(m,k)
F=Reader(open('../risk/data/results.pkl','rb')).load()
