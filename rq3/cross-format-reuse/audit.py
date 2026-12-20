import json,statistics,pathlib
r=json.loads(pathlib.Path('results.json').read_text()); counts={};times={}
for x in r:
 expected=[q[3] for q in x['queries']];assert all(v==expected for v in x['outputs'].values());assert x['mutation']==['MATCH','DIFFER'];assert x['malformed']=='UNKNOWN';f=x['fmt'];counts[f]=counts.get(f,0)+len(expected);times.setdefault(f,[]).append({k:statistics.median(v)/1e6 for k,v in x['times_ns'].items()})
s={'queries':counts,'controls':len(r)*3,'median_ms_sum':{f:{k:sum(x[k] for x in a) for k in a[0]} for f,a in times.items()}};print(json.dumps(s,indent=2));pathlib.Path('summary.json').write_text(json.dumps(s,indent=2))
