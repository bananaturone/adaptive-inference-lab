# Adaptive Inference Lab V3

Research prototype: post-inference verification and disagreement-driven escalation.

## Quick start (Python 3.10+, no dependencies)

```powershell
python benchmark.py
python -m unittest discover -s tests -v
```

The included results use deterministic mock solvers, NOT actual LLMs. They test control flow only. V1 arithmetic evaluator is retained as an exact verifier for supported expressions.

## Live experiment

Use an OpenAI-compatible endpoint (for example a running local Ollama server with installed models). Set actual model identifiers:

```powershell
$env:LLM_BASE_URL = "http://localhost:11434/v1"
$env:SMALL_MODEL = "your-small-model"
$env:STRONG_MODEL = "your-strong-model"
$env:PEER_MODEL = "your-peer-model"
python benchmark.py --live --count 30 --out live-results.json
```

For authenticated endpoints set LLM_API_KEY in your environment; never commit it. Live requests may incur charges. Optional LLM_PRICES is a JSON mapping of model IDs to [input, output] prices per million tokens. Unknown costs are null. Missing usage is recorded as zero tokens, not proof of zero consumption.

## Methodology

Seeded arithmetic questions, same questions for small-only, strong-only and adaptive policies. Exact fractional answers are checked independently. Per-call latency, token usage and estimated price are recorded. V2 uses a deliberately simple complexity heuristic; V3 uses exact verification when available and peer agreement otherwise. Agreement is not calibrated confidence or proof of correctness. Strong-model output can still be wrong; final verification status is exposed. The benchmark covers arithmetic only, not general reasoning. Live provider integration has not been exercised here. No claims about real inference savings are made from mock results.

## V4: learned routing
Run `python experiment.py` to fit a regularized logistic regression from observed small-solver correctness on 300 training questions and evaluate on 200 disjoint questions. The learned probability determines whether to start with the small solver (with V3 verification) or strong solver. `policy.json` stores weights; `learned-results.json` records measured results. The threshold is configurable with `--threshold`. `--live` uses the existing endpoint settings and incurs model calls for training and evaluation. Live endpoints are not tested. Mock labels are deliberately simple, probabilities are not calibrated, and the training calls are excluded from evaluation call counts. No claim of real LLM savings is made. Existing V3 benchmark remains available. Run `python -m unittest discover -s tests -v`.
