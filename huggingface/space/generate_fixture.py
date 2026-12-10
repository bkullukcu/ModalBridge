"""Deterministic synthetic example adapted from ModalBridge examples/make_readme_figures.py."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
rng=np.random.default_rng(13)
q,_=np.linalg.qr(rng.normal(size=(14,5))+1j*rng.normal(size=(14,5)))
a=q[:,:4]; b=np.column_stack([a[:,1],a[:,0],a[:,3],q[:,4]])
b=(b+.018*(rng.normal(size=b.shape)+1j*rng.normal(size=b.shape)))*np.exp(.65j)
f=np.array([42.,73.,116.,155.]); g=np.array([74.2,42.8,157.5,210.]); ids=[f'p{i:02d}_z' for i in range(14)]
# Candidate rows deliberately shuffled, with physical IDs carried along.
perm=np.array([8,2,13,0,6,11,4,9,1,12,5,7,3,10])
def pack(h): return np.stack((h.real,h.imag),axis=-1).tolist()
def result(indices, minmac, maxshift, fw, uc, am):
    x=a[indices];y=b[indices];mac=np.clip(abs(x.conj().T@y)**2/(np.sum(abs(x)**2,axis=0)[:,None]*np.sum(abs(y)**2,axis=0)),0,1)
    delta=abs(f[:,None]-g[None,:])/f[:,None];cost=1-mac+fw*delta;valid=(mac>=minmac)&(delta<=maxshift)
    c=np.full((4,8),1e6); c[:,:4]=np.where(valid,cost,1e6); c[np.arange(4),4+np.arange(4)]=uc
    rows,cols=linear_sum_assignment(c);pairs=[]
    for i,j in zip(rows,cols):
        if j>=4 or not valid[i,j] or cost[i,j]>=uc: pairs.append(dict(reference=int(i),candidate=None,status='unmatched',mac=None,cost=uc,margin=None))
        else:
            margin=float(np.min(np.r_[cost[i,valid[i]&(np.arange(4)!=j)],uc])-cost[i,j]);pairs.append(dict(reference=int(i),candidate=int(j),status='ambiguous' if margin<am else 'matched',mac=float(mac[i,j]),cost=float(cost[i,j]),margin=margin))
    return dict(mac=mac.tolist(),pairs=pairs)
checks=[]
for n in (3,6,10,14):
    for p in ((.6,.2,.2,.6,.05),(.95,.01,.2,.6,.05),(.1,2.,0.,.9,.2),(.6,.2,.2,.01,.05)):
        checks.append(dict(n=n,p=p,expected=result(np.arange(n),*p)))
fixture=dict(reference=dict(frequencies=f.tolist(),ids=ids,shapes=pack(a)),candidate=dict(frequencies=g.tolist(),ids=[ids[i] for i in perm],shapes=pack(b[perm])))
root=Path(__file__).parent
(root/'data.js').write_text('const FIXTURE = '+json.dumps(fixture,separators=(',',':'))+';\nif(typeof module!=="undefined") module.exports=FIXTURE;\n')
(root/'reference_checks.json').write_text(json.dumps(checks,indent=2)+'\n')
print(result(np.arange(14),.6,.2,.2,.6,.05))
