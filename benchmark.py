import argparse, json, random, time
from fractions import Fraction
from pathlib import Path
from router import solve

def run(seed=42, count=300):
    rng = random.Random(seed)
    tasks=[]
    for i in range(count):
        a,b,c = [rng.randint(1,1000) for _ in range(3)]
        if i%3==0: tasks.append((f'({a}+{b})*{c}', Fraction((a+b)*c)))
        elif i%3==1: tasks.append((f'({a}+{b})/{c}', Fraction(a+b,c)))
        else: tasks.append((f'({10**16+a}+{b})-{c}', Fraction(10**16+a+b-c)))
    results={}
    for policy in ('fast','exact','adaptive'):
        correct=work=0; routes={}; start=time.perf_counter()
        for expression, expected in tasks:
            result=solve(expression,policy)
            correct += Fraction(result.answer)==expected
            work += result.work
            routes[result.route]=routes.get(result.route,0)+1
        results[policy]={'accuracy':correct/count,'proxy_work':work,'elapsed_ms':(time.perf_counter()-start)*1000,'routes':routes}
    return {'seed':seed,'count':count,'results':results}

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--seed',type=int,default=42); p.add_argument('--count',type=int,default=300); p.add_argument('--out',default='results.json'); a=p.parse_args()
    if a.count<1: p.error('count must be positive')
    result=run(a.seed,a.count); Path(a.out).write_text(json.dumps(result,indent=2)); print(json.dumps(result,indent=2))
