import argparse,json,random,os
from pathlib import Path
from engine import Router,Mock,Provider,verify

def main():
    a=argparse.ArgumentParser(); a.add_argument('--live',action='store_true'); a.add_argument('--count',type=int,default=30); a.add_argument('--seed',type=int,default=42); a.add_argument('--out',default='results.json'); args=a.parse_args()
    if args.count<1: a.error('count must be positive')
    rng=random.Random(args.seed)
    questions=[f'{rng.randint(1,99)} {rng.choice(["+","-","*","/"])} {rng.randint(1,99)}' for _ in range(args.count)]
    router=Router(Provider() if args.live else Mock(),os.getenv('SMALL_MODEL','small') if args.live else 'small',os.getenv('STRONG_MODEL','strong') if args.live else 'strong',os.getenv('PEER_MODEL','peer') if args.live else 'peer')
    results={}
    for policy in ['small','strong','adaptive']:
        rows=[dict(question=q,**router.run(q,policy)) for q in questions]
        results[policy]=dict(accuracy=sum(r['verified'] is True for r in rows)/len(rows),calls=sum(len(r['calls']) for r in rows),tokens=sum(r['tokens'] for r in rows),seconds=sum(r['seconds'] for r in rows),cost=sum(r['cost'] for r in rows) if all(r['cost'] is not None for r in rows) else None,rows=rows)
    report=dict(mode='live' if args.live else 'mock fixture',seed=args.seed,results=results)
    Path(args.out).write_text(json.dumps(report,indent=2)); print(json.dumps({k:{x:y for x,y in v.items() if x!='rows'} for k,v in results.items()},indent=2))
if __name__=='__main__': main()
