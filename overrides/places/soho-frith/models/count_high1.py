import sys, runpy, collections, traceback
sys.path.insert(0, '.')
import kit
tot = collections.Counter()
old = kit.Model.add
def add(self, n, t):
    import numpy as np
    st = [f for f in traceback.extract_stack()[:-1] if f.filename.endswith((sys.argv[1] + '.py', 'common.py'))]
    tot[" ".join(f"{f.filename[-9:]}:{f.lineno}" for f in st[-2:])] += len(np.asarray(t).reshape(-1, 3, 3))
    old(self, n, t)
kit.Model.add = add
kit.Model.save = lambda *a, **k: None
runpy.run_path(sys.argv[1] + '.py', run_name='__main__')
print(sys.argv[1], sum(tot.values()), tot.most_common(14))
