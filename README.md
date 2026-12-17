# Adaptive Inference Lab

A dependency-free experiment in precision-aware computational routing. This is an offline proxy for model routing, not an LLM benchmark.

## Run

Python 3.10+; no dependencies or API keys.

```sh
python benchmark.py
python -m unittest discover -s tests -v
```

## Method

Compare binary64 arithmetic, exact rational arithmetic, and a router that uses a conservative magnitude bound to certify integer-only expressions before escalating to exact arithmetic. Seeded synthetic tasks include small integers, rational division and large integers. Ground truth is constructed independently using integer and Fraction arithmetic. Accuracy uses exact equality, not approximate tolerance.

`proxy_work` assigns one unit per visited AST node for float arithmetic and four for rational arithmetic. This is an illustrative assumption, not measured FLOPs, token usage or monetary cost; it excludes routing overhead. Wall-clock measurements include routing overhead and vary by machine. The adaptive implementation performs a float attempt before escalation, so it may be slower than always-exact evaluation. No claim about real LLM performance is supported.

## Next experiments

Replace arithmetic solvers with actual model adapters; use held-out tasks, measured token costs, repeated seeds and calibrated confidence thresholds. Compare routing against fixed-budget baselines.
