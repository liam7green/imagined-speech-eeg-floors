#!/bin/sh
# Modal spend for stage p0_step2 (today, UTC; includes partial current-hour data only when settled)
cd "$(dirname "$0")/../.." && .venv/bin/modal billing report --for today --tag-names stage --json 2>/dev/null | python3 -c "
import json,sys; d=json.load(sys.stdin); t=sum(float(r['cost']) for r in d if 'p0_step2' in (r.get('tags') or '')); print(f'p0_step2 spend today: \${t:.3f}')"
