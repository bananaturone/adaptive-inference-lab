import argparse,json,random,os
from pathlib import Path
from engine import Mock,Provider,verify
from learned import Policy,LearnedRouter

def questions(seed,n):
    r=random.Random(seed); out=set()
    while len(out)<n: out.add(f'{r.randint(1,999)} {r.choice("+-*/")} {r.randint(1,999)}')
    return sorted(out)

def main():
    p=argparse.ArgumentParser(); p.add_argument('--live',action='store_true'); p.add_argument('--train-count',type=int,default=300); p.add_argument('--count',type=int,default=200); p.add_argument('--seed',type=int,default=42); p.add_argument('--threshold',type=float,default=.8); p.add_argument('--out',default='learned-results.json'); a=p.parse_args()
    if not 0<a.train_count<=10000 or not 0<a.count<=10000 or not 0<=a.threshold<=1: p.error('invalid settings')
    provider=Provider() if a.live else Mock(); names={k:os.getenv(k.upper()+'_MODEL',k) if a.live else k for k in ('small','strong','peer')}
    train=questions(a.seed,a.train_count); test=[q for q in questions(a.seed+1,a.count+a.train_count) if q not in set(train)][:a.count]
    rows=[(q,int(verify(q,provider.ask(names['small'],q).answer) is True)) for q in train]; model=Policy().fit(rows); model.save('policy.json'); router=LearnedRouter(provider,model,a.threshold,**names)
    results={}
    for policy in ('small','strong','adaptive','learned'):
        data=[router.run(q,policy) for q in test]; results[policy]={'accuracy':sum(r['verified'] is True for r in data)/len(data),'calls':sum(len(r['calls']) for r in data),'small_calls':sum(c['model']==names['small'] for r in data for c in r['calls']),'strong_calls':sum(c['model']==names['strong'] for r in data for c in r['calls']),'seconds':sum(r['seconds'] for r in data),'cost':sum(r['cost'] for r in data) if all(r['cost'] is not None for r in data) else None}
    report=dict(mode='live' if a.live else 'mock',settings=vars(a),train_count=len(train),test_count=len(test),results=results); Path(a.out).write_text(json.dumps(report,indent=2)); print(json.dumps(report,indent=2))
if __name__=='__main__': main()
