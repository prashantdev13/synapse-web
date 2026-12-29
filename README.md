# synapse-web

A self-contained Playwright + Python URL snapshot tool with batch execution, timeout guards, audit verification, and a local web dashboard.

## Quick Start
1. Start the local web app: `py server.py` -> open `http://127.0.0.1:8765`
2. Or run batch CLI: `py upgrade_agent.py --batch logs\batch_urls.txt`
3. Audit recent runs: `py clones\snapshot_worker\run_worker.py --tail 5`

## Notes
- Browser automation runs locally (`127.0.0.1`), so static hosts like GitHub Pages cannot execute Playwright directly.
- Logs live in `logs\last_browse.json` and `logs\history.jsonl`.
