# llm-token-cost

Estimate LLM API costs from token usage, for a single call or a CSV batch.
Useful when several bots/scripts share one API budget and you want a quick
per-task cost breakdown.

Prices are **parameters**, never hard-coded: pass your provider's current
per-million-token rates (e.g. from the Grok API pricing page). The example
rates below are placeholders for illustration, not official prices.

## Usage

Single call:

```bash
python3 llm_token_cost.py --input-tokens 12000 --output-tokens 800 \
    --input-price 3.0 --output-price 15.0
```

Batch (`label,input_tokens,output_tokens`):

```bash
python3 llm_token_cost.py --csv usage.example.csv \
    --input-price 3.0 --output-price 15.0
python3 llm_token_cost.py --csv usage.example.csv \
    --input-price 3.0 --output-price 15.0 --json
```
