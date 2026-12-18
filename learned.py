"""Regularized logistic router trained on observed small-model correctness."""
import math,re,json
from pathlib import Path
from engine import Router,verify,complex_task

def features(q):
    return [1.,min(len(q)/100,1),min(len(q.split())/30,1),*[float(op in q) for op in '+-*/'],float(complex_task(q)),min(len(re.findall(r'\d+',q))/10,1)]

class Policy:
    def __init__(self,weights=None): self.weights=weights if weights is not None else [0.]*len(features(""))
    def probability(self,q):
        z=sum(a*b for a,b in zip(self.weights,features(q))); return 1/(1+math.exp(-max(-40,min(40,z))))
    def fit(self,rows,epochs=400,lr=.5):
        if not rows: raise ValueError('empty training set')
        for _ in range(epochs):
            g=[0.]*len(features(""))
            for q,y in rows:
                e=self.probability(q)-y
                for i,x in enumerate(features(q)): g[i]+=e*x
            self.weights=[w-lr*(v/len(rows)+.001*w) for w,v in zip(self.weights,g)]
        return self
    def save(self,path): Path(path).write_text(json.dumps({'weights':self.weights},indent=2))
    @classmethod
    def load(cls,path): return cls(json.loads(Path(path).read_text())['weights'])

class LearnedRouter(Router):
    def __init__(self,provider,policy,threshold=.8,**kwargs):
        super().__init__(provider,**kwargs); self.policy=policy; self.threshold=threshold
    def run(self,q,policy='learned'):
        if policy!='learned': return super().run(q,policy)
        p=self.policy.probability(q)
        result=super().run(q,'adaptive' if p>=self.threshold else 'strong')
        return dict(result,small_success_probability=p,initial_route='small' if p>=self.threshold else 'strong')
