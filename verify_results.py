"""Recalculate paper results from selected original evidence; no network."""
import json,csv,hashlib,itertools,subprocess,sys,statistics
from collections import Counter
from pathlib import Path
root=Path(__file__).resolve().parent
def read(n): return json.loads((root/n).read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def check(x):
    if not x: raise AssertionError('source inconsistency')
out={}
# Verify the complete package inventory and original-file provenance.
manifest={}
for line in (root/'MANIFEST.sha256').read_text().splitlines():
    digest,name=line.split('  ',1)
    check(name not in manifest and not Path(name).is_absolute() and '..' not in Path(name).parts)
    manifest[name]=digest
actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p.name!='MANIFEST.sha256' and '__pycache__' not in p.parts}
check(actual==set(manifest))
for name,digest in manifest.items(): check(sha(root/name)==digest)
provenance=read('provenance/source_files.json')
check(len({x['path'] for x in provenance})==len(provenance))
for x in provenance: check(x['path'] in manifest and manifest[x['path']]==x['sha256'])
out['integrity']={'manifest_entries':len(manifest),'original_files':len(provenance)}
# RQ1: actual stored bytes, not archived pair summary.
pairs=[];runs=[]
for phase in ['dev','eval']:
    rr=[]
    for p in sorted((root/'rq1/execution-outcomes/evidence'/phase/'runs').iterdir()):
        rc=json.loads((p/'command.json').read_text())['rc']
        rr.append((p.name,rc,sha(p/'coverage.db')))
        runs.append(dict(phase=phase,run=p.name,rc=rc,sha256=rr[-1][2]))
    for a,b in itertools.combinations(rr,2):
        pairs.append(dict(phase=phase,a=a[0],b=b[0],same_bytes=a[2]==b[2],different_rc=a[1]!=b[1]))
check(len(runs)==7 and len(pairs)==9)
check(sum(p['same_bytes'] for p in pairs)==4 and sum(p['same_bytes'] and p['different_rc'] for p in pairs)==3)
out['rq1_pairs']={'runs':runs,'pairs':pairs}
raw=subprocess.check_output([sys.executable,'-B',str(root/'rq1/coverage-claims/audit.py')])
check(raw==(root/'rq1/coverage-claims/audit.json').read_bytes())
a=json.loads(raw)
check(a['counts']['commands']==14 and a['scores']['count']=={'correct':38,'wrong':3,'unknown':1} and a['scores']['exact']=={'correct':41,'unknown':1})
out['rq1_coverage']={'audit_byte_identical':True,'counts':a['counts'],'scores':a['scores'],'cases':a['cases']}
# RQ2: recompute decisions directly from archived component reports.
reports=read('rq2/reports.json')
rows=list(csv.DictReader((root/'rq2/results.csv').open()))
cases=['normal','wrong_change','other_commit','missing_copy','wrong_and_other','wrong_and_missing','other_and_missing','restored']
check(set(reports)=={f'{c}:{p}' for c in cases for p in [0,1]})
check(len(rows)==64 and {(x['case'],x['p1'],x['p2'],x['p3']) for x in rows}=={(c,*cfg) for c in cases for cfg in itertools.product('01',repeat=3)})
def comp(c,p):
    a=reports[f'{c}:{p}']['current']
    return a['git']['review']['verdict'],a['artifacts'][0]['artifact_verdict'],a['artifacts'][0]['declared_commit']
tab={}
for x in rows:
    c=x['case'];p,q,r=(int(x[k]) for k in ['p1','p2','p3'])
    g,a,d=comp(c,p);u=a if r else comp('normal',p)[1]
    ok=g=='MATCH' and u=='MATCH' and (not q or d=='MATCH')
    exp=c in ['normal','restored']
    check([g,a,d,u]==[x[k] for k in ['git','artifact','declared','used_artifact']])
    check(str(ok)==x['accepted'] and str(exp)==x['expected'])
    k=f'{p}{q}{r}';t=tab.setdefault(k,{'unsupported':0,'missed':0,'correct':0,'n':0})
    t['unsupported']+=int(ok and not exp);t['missed']+=int(exp and not ok);t['correct']+=int(ok==exp);t['n']+=1
check({k:v['unsupported'] for k,v in tab.items()}=={'000':6,'001':3,'010':3,'011':1,'100':3,'101':1,'110':1,'111':0})
check(all(v['missed']==0 and v['n']==8 for v in tab.values()))
out['rq2']={'reports':len(reports),'decisions':len(rows),'table':tab}
# RQ3: archived row-level records, no benchmark re-execution.
b=read('rq3/selective-inspection/results.json')
check(len(b)==651 and len({(x['case'],tuple(sorted(x['questions']))) for x in b})==651)
check(len(Counter(x['case'] for x in b))==21 and set(Counter(x['case'] for x in b).values())=={31})
check(all(x['actual']==x['expected'] and x['match'] and x['calls'] in [0,1] and x['lazy_bytes']==x['eager_bytes']*x['calls'] for x in b))
out['rq3_selective']={'queries':len(b),'calls':sum(x['calls'] for x in b),'eager_bytes':sum(x['eager_bytes'] for x in b),'lazy_bytes':sum(x['lazy_bytes'] for x in b)}
check(out['rq3_selective']['calls']==524)
a=read('rq3/snapshot-reuse/results.json');b=read('rq3/observation-reuse/results.json')
for x,y in zip(a['cases'],b['cases'],strict=True):
    check(x['case']==y['case'])
    for r,s in zip(x['rows'],y['rows'],strict=True):
        check(r['q']==s['q'] and all(v==r['out']['session'] for v in r['out'].values()) and all(v==r['out']['session'] for v in s['vals'].values()))
check(a['controls']=={'first':{'member':'MATCH'},'old_snapshot':{'member':'MATCH'},'new_session':{'archive':'DIFFER','member':'UNKNOWN'},'same_size_mtime':True})
n=sum(len(c['rows']) for c in a['cases']);check(n==96 and len(a['cases'])==12)
out['rq3_snapshot']={'queries':n,'b200_calls':sum(c['b200_calls'] for c in a['cases']),'session_calls':sum(c['session_calls'] for c in a['cases']),'b200_bytes':sum(c['size']*c['b200_calls'] for c in a['cases']),'source_bytes':sum(c['source_bytes'] for c in a['cases']),'controls':a['controls']}
out['rq3_split']={'queries':n,'hash_bytes':{k:sum(c['hash_bytes'][k] for c in b['cases']) for k in ['split','cached','b201']},'controls':b['controls']}
check([out['rq3_snapshot'][k] for k in ['b200_calls','session_calls','b200_bytes','source_bytes']]==[58,20,631926559,108952855])
check(out['rq3_split']['hash_bytes']=={'split':108952855,'cached':217905710,'b201':217905710})
b=read('rq3/cross-format-reuse/results.json'); counts=Counter(); times={}
for x in b:
    expected=[q[3] for q in x['queries']]
    check(all(v==expected for v in x['outputs'].values()))
    check(x['mutation']==['MATCH','DIFFER'] and x['malformed']=='UNKNOWN')
    counts[x['fmt']]+=len(expected)
    for k,v in x['times_ns'].items():
        check(len(v)==7 and all(isinstance(t,int) and t>0 for t in v))
        z=times.setdefault(x['fmt'],{});z[k]=z.get(k,0)+statistics.median(v)/1e6
check(counts=={'zip':192,'sqlite':192} and len(b)==8)
out['rq3_cross_format']={'queries':dict(counts),'controls':len(b)*3,'median_ms_sum':times}
print(json.dumps(out,indent=2,sort_keys=True))
