#!/usr/bin/env python3
"""Repeated cold-prefix HTTP timings against the currently running Maya service."""
import json
import random
import sys
import time
import urllib.request
from pathlib import Path

label = sys.argv[1]
base = 'http://127.0.0.1:8080'
words = ('river stone light copper field signal mountain paper window engine harbor '
         'winter fabric number garden silver bridge market gravel shoreline current').split()
rows = []
for seed in (11, 12, 13):
    rng = random.Random(seed)
    body = ' '.join(rng.choice(words) for _ in range(int(8192 * 1.35)))
    text = 'Read this list carefully.\n' + body + '\nWrite an analytical paragraph about the patterns you see.'
    payload = {'model': 'deepseek-v4.1-flash-1214', 'messages': [{'role': 'user', 'content': text}],
               'max_tokens': 256, 'temperature': 0, 'stream': False}
    req = urllib.request.Request(base + '/v1/chat/completions', data=json.dumps(payload).encode(),
                                 headers={'Content-Type': 'application/json'})
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=600) as response:
            data = json.load(response)
        row = {'seed': seed, 'wall_s': round(time.monotonic() - t0, 3), 'timings': data.get('timings'),
               'usage': data.get('usage'), 'finish_reason': data.get('choices', [{}])[0].get('finish_reason')}
    except Exception as exc:
        row = {'seed': seed, 'error': repr(exc)}
    rows.append(row)
    Path(__file__).with_name(label + '-timings.json').write_text(json.dumps(rows, indent=2) + '\n')
    print(json.dumps(row), flush=True)
    if 'error' in row or not row.get('timings'):
        sys.exit(1)
