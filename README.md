# CodeRelay Preview

Public, estimate-only preview for coding API cache-cost scenarios.

## Explicit scope

- Uses bundled pricing data for a deterministic estimate.
- Accepts only four bounded numeric usage fields.
- Does not call an upstream model.
- Does not accept source code, request logs, API keys, or IDE configs.
- Does not expose checkout, webhook, wallet, trial-key, MCP, Treg, or relay routes.
- Does not process payments or issue API keys.

The result is an estimate, not a live quote or a guarantee of savings.

## Local run

```sh
PYTHONPATH=src python3 -m coderelay.preview
```

The Render Blueprint deploys the same estimate-only service on the platform-provided `PORT`.
