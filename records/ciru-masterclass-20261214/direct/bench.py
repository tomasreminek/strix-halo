#!/usr/bin/env python3
"""Single-client wall time. Requires a dedicated, local Ciru Loom server."""
import json, time, urllib.request, os, random, re, pathlib, hashlib
base='http://127.0.0.1:18089/v1'
models=json.load(urllib.request.urlopen(base+'/models',timeout=10))['data']
model=models[0]['id'] if models else 'Qwen4-35B-A3B-Ciru-MASTERCLASS'
PROMPTS = [
    ("code",  "Implement a Python function `token_bucket(capacity, refill_per_sec)` with `allow(n)` method. Return only code."),
    ("prose", "Write a dense paragraph explaining why unified memory helps local LLM inference. Be concrete."),
    ("json",  "Output a JSON array of 8 EU countries with name, capital, population_millions fields. JSON only."),
]

def run(task,prompt,limit,trial,expected=None):
    body=dict(model=model,messages=[{'role':'user','content':prompt}],max_tokens=limit,temperature=0,enable_thinking=False,chat_template_kwargs={"enable_thinking":False})
    req=urllib.request.Request(base+'/chat/completions',json.dumps(body).encode(),{'Content-Type':'application/json'})
    t=time.perf_counter()
    with urllib.request.urlopen(req,timeout=240) as resp: result=json.loads(resp.read())
    dt=time.perf_counter()-t
    u=result['usage']; c=result['choices'][0]; m=c['message']; text=m.get('content') or ''; n=u['completion_tokens']
    row=dict(task=task,trial=trial,model=model,prompt_tokens=u['prompt_tokens'],completion_tokens=n,wall_seconds=dt,tok_s=n/dt,finish=c['finish_reason'],visible_chars=len(text.strip()),content_sha256=hashlib.sha256(text.encode()).hexdigest())
    if expected: row['needle_found']=expected in text; row['exact']=text.strip()==expected
    if task=='json':
        try:
            a=json.loads(text.strip().removeprefix('```json').removesuffix('```').strip()); row['schema_ok']=isinstance(a,list) and len(a)==8 and all({'name','capital','population_millions'}<=x.keys() for x in a)
        except (ValueError,TypeError,AttributeError): row['schema_ok']=False
    with open('trials.jsonl','a') as f: print(json.dumps(row),file=f)
    print(task,trial,u['prompt_tokens'],n,round(dt,3),round(n/dt,2),row['finish'],row['visible_chars'],row.get('schema_ok',row.get('needle_found')),flush=True)
    assert n>0 and (text.strip() or m.get('reasoning_content') or m.get('reasoning'))
    return row
if __name__=='__main__':
    if pathlib.Path('trials.jsonl').exists(): raise SystemExit('Use a clean output directory')
    run('warmup','Warm up. Say hello in one short sentence.',48,0)
    for name,p in PROMPTS:
        for trial in range(1,4):run(name,p,512,trial)
    for size,seed in [(65536,911),(131072,1507)]:
        rng=random.Random(seed); key='ALPHA-'+str(rng.randrange(100000,1000000)); prefix=f'Archive {seed}. Read records and return the priority value only.\n'
        def block(n):return ''.join(' normal entry valid for review in section '+str(rng.randrange(100,999))+'.\n' for _ in range(n))
        n=size//13+3
        prompt=prefix+block(n//3)+'\nPRIORITY VALUE: '+key+'\n'+block(n-n//3)+'\nWhat was the PRIORITY VALUE? Output only that value.'
        run('context-'+str(size),prompt,256,1,key)