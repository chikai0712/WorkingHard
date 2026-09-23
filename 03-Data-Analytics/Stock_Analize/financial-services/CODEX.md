# Codex Financial Services Guide

This repository contains reusable financial-analysis workflows adapted for Codex and Cursor. The source skills remain under `plugins/vertical-plugins/**/skills/` and are loaded as local reference material.

## Operating Rules

- Use the smallest relevant skill set for the requested workflow.
- Treat external data as time-stamped evidence. State the source, period, currency, unit, and whether a value is reported, calculated, or assumed.
- Reconcile totals and formulas before presenting a conclusion.
- Separate facts, calculations, assumptions, scenarios, and opinions.
- Flag missing, stale, conflicting, or inaccessible data instead of inventing values.
- Outputs are drafts for qualified human review. Never execute trades, post to a ledger, approve onboarding, or bind risk.
- Do not present a valuation, trade idea, or risk conclusion as investment, legal, tax, or accounting advice.
- Prefer local project data and configured MCP integrations. Credentials and paid provider access must be supplied by the user.

## Workflow Use

Use the local CLI to inspect available workflows or assemble a prompt bundle:

```bash
python3 codex_financial.py list
python3 codex_financial.py prompt dcf --input ./company-data
```

When a bundle is generated, read the included skill files and follow their workflow steps. The CLI does not call a model; Codex performs the analysis in the current session.

## Provider Boundary

The original Claude plugin manifests, Claude Managed Agent cookbooks, and Microsoft 365 installer are retained as reference material only. They are not required by Codex. MCP URLs under the original plugin directories are optional provider references and may require separate Cursor/Codex configuration and subscriptions.

## Output Standard

For every financial output include:

1. As-of date and data sources.
2. Key inputs and units.
3. Method and calculations.
4. Base, upside, and downside cases where relevant.
5. Risks, limitations, and invalidation conditions.
6. Human-review status.
