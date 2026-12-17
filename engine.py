import os, json, time, re, urllib.request
from dataclasses import dataclass, asdict

@dataclass
class Reply:
    answer: str
    model: str
    tokens: int
    seconds: float
    cost: float

class Provider:
    def __init__(self, base=None):
        self.base = (base or os.getenv('LLM_BASE_URL', 'http://localhost:11434/v1')).rstrip('/')
    def ask(self, model, question):
        start = time.perf_counter()
        payload = dict(model=model, messages=[dict(role='system', content='Return only the final answer, without explanation.'), dict(role='user', content=question)], temperature=0, max_tokens=256)
        req = urllib.request.Request(self.base+'/chat/completions', json.dumps(payload).encode(), {'Content-Type':'application/json','Authorization':'Bearer '+os.getenv('LLM_API_KEY','local')})
        with urllib.request.urlopen(req, timeout=120) as response:
            data=json.load(response)
        usage=data.get('usage') or {}
        # Optional user-supplied prices per million tokens, keyed by model.
        prices=json.loads(os.getenv('LLM_PRICES','{}')).get(model)
        cost=None if prices is None or not usage else (usage.get('prompt_tokens',0)*prices[0]+usage.get('completion_tokens',0)*prices[1])/1e6
        return Reply(data['choices'][0]['message']['content'].strip(),model,usage.get('total_tokens',0),time.perf_counter()-start,cost)

class Mock:
    # Deterministic fixture, not a language model.
    def ask(self, model, question):
        from arithmetic import evaluate
        answer=str(evaluate(question,True)[0])
        if model=='small' and ('/' in question or '*' in question): answer='0'
        if model=='peer' and '/' in question: answer='0'
        return Reply(answer,model,0,0,None)

def complex_task(q):
    return len(q.split())>18 or bool(re.search(r'\b(prove|derive|compare|analyze)\b|[*/]',q,re.I))

def normalize(s):
    return ' '.join(s.strip().lower().split())

def verify(q, answer):
    from arithmetic import evaluate
    from fractions import Fraction
    try: expected=evaluate(q,True)[0]
    except (ValueError,SyntaxError,ZeroDivisionError,TypeError,RecursionError): return None
    try: return Fraction(answer.strip())==expected
    except (ValueError,ZeroDivisionError): return False

class Router:
    def __init__(self, provider, small='small', strong='strong', peer='peer'):
        self.provider=provider; self.small=small; self.strong=strong; self.peer=peer
    def run(self,q,policy='adaptive'):
        start=time.perf_counter(); calls=[]
        def ask(model):
            r=self.provider.ask(model,q); calls.append(r); return r.answer
        if policy=='strong': answer=ask(self.strong); reason='baseline'
        elif policy=='small': answer=ask(self.small); reason='baseline'
        elif policy=='adaptive':
            answer=ask(self.small); verdict=verify(q,answer)
            if verdict is True: reason='exact verification passed'
            elif verdict is False: answer=ask(self.strong); reason='verification failed; escalated'
            else:
                peer=ask(self.peer)
                if normalize(peer)==normalize(answer): reason='agreement (unverified)'
                else: answer=ask(self.strong); reason='disagreement; escalated'
        else: raise ValueError('Unknown policy')
        costs=[r.cost for r in calls]
        return dict(answer=answer, reason=reason, verified=verify(q,answer), calls=[asdict(r) for r in calls], tokens=sum(r.tokens for r in calls), cost=sum(costs) if all(c is not None for c in costs) else None, seconds=time.perf_counter()-start)
