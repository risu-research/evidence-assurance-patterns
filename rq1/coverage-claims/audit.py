"""Independent schema-7 decoder. Does not import coverage, reviewer, adapter, or runner."""
from pathlib import Path
import sqlite3,json,collections,statistics,hashlib
P=Path(__file__).resolve().parent
C=collections.Counter();scores=collections.defaultdict(collections.Counter)
def decode(p):
    if not p.exists():return ['ABSENT'],['ABSENT']
    h=hashlib.sha256(p.read_bytes()).hexdigest()
    try:
        with sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as db:
            assert db.execute('pragma integrity_check').fetchall()==[('ok',)]
            assert db.execute('select version from coverage_schema').fetchall()==[(7,)]
            assert db.execute("select value from meta where key='has_arcs'").fetchall()==[('0',)]
            fs=dict(db.execute('select id,path from file'));cs=dict(db.execute('select id,context from context'));rows={f:collections.defaultdict(set) for f in fs.values()}
            for f,c,bits in db.execute('select file_id,context_id,numbits from line_bits'):
                for i,byte in enumerate(bits):
                    for j in range(8):
                        if byte & (1<<j):rows[fs[f]][i*8+j].add(cs[c])
            result=['PRESENT',[[f,[[n,sorted(c)] for n,c in sorted(lines.items())]] for f,lines in sorted(rows.items())]]
            count=['PRESENT',[[f,len(lines)] for f,lines in sorted(rows.items())]]
            C['valid_db_reads']+=1
    except sqlite3.DatabaseError:
        C['corrupt_db_reads']+=1;result=count=None
    assert hashlib.sha256(p.read_bytes()).hexdigest()==h
    return result,count

def states(p):
    a,b=decode(p/'.coverage');names=sorted(x.name for x in p.glob('.coverage.*') if x.is_file());x=[];y=[]
    for n in names:
        u,v=decode(p/n);x.append([n,u]);y.append([n,v])
    return ({'primary':a,'shard_names':names,'shard_semantic':None if any(v is None for n,v in x) else x},{'primary':b,'shard_names':names,'shard_semantic':None if any(v is None for n,v in y) else y})
def relation(a,b):return 'UNKNOWN' if a is None or b is None else 'UNCHANGED' if a==b else 'CHANGED'

def assess(got,truth):return 'unknown' if got=='UNKNOWN' else 'correct' if got==truth else 'wrong'

allrows=[]
for phase in ('dev','eval'):
    d=json.loads((P/f'{phase}.json').read_text());seeds={}
    for s in sorted((P/'evidence'/phase/'seeds').iterdir()):
        cmd=json.loads((s/'logs/command.json').read_text());assert cmd['rc']==0 and '1 passed' in (s/'logs/stdout.txt').read_text();v,_=decode(s/'.coverage');assert v and v[0]=='PRESENT' and v[1];seeds[s.name]=v;C['upstream_test_runs']+=1
    pairs={}
    for x in d['rows']:
        p=P/x['path'];cmd=json.loads((p/'logs/command.json').read_text());assert cmd['rc']==x['rc'];before,bc=states(p/'before');after,ac=states(p/'after');assert (before,bc,after,ac)==(x['before'],x['count_before'],x['after'],x['count_after'])
        expected_rc={'threshold':2,'missing':1,'corrupt':1}.get(x['case'],0);assert expected_rc==x['rc'];C['commands']+=1
        summary={'phase':phase,'case':x['case'],'rc':x['rc'],'relations':{},'count_errors':[]}
        for k in before:
            truth=relation(before[k],after[k]);c=relation(bc[k],ac[k]);rv=x['review'][k];cv=x['count_review'][k];assert rv['answers']['endpoint']['value']==truth;assert cv['answers']['endpoint']['value']==c
            for z in (rv,cv):
                assert z['answers']['exit_report']['value']==[x['rc']] and z['answers']['trace_activity']['value']=='UNKNOWN' and z['answers']['history_nonidentity']['value']=='UNKNOWN' and not z['retry'] and z['attribution']=='UNESTABLISHED' and z['completeness']=='UNESTABLISHED'
            for label,got in [('exact',truth),('count',c),('exit_only','UNKNOWN')]:scores[label][assess(got,truth)]+=1;scores[phase+':'+label][assess(got,truth)]+=1
            summary['relations'][k]=truth
            if c!='UNKNOWN' and c!=truth:summary['count_errors'].append(k)
        if x['case'] in ('keep','consume'):pairs[x['case']]=(before,after,x['rc'])
        if x['case']=='context':
            assert bc['primary']==ac['primary'] and before['primary']!=after['primary']
            assert [n for f,ls in before['primary'][1] for n,ctx in ls]==[n for f,ls in after['primary'][1] for n,ctx in ls]
        if x['case']=='erase':assert after['primary']==['ABSENT'] and before['shard_names']==after['shard_names']
        allrows.append(summary)
    k,c=pairs['keep'],pairs['consume'];assert k[0]==c[0] and k[1]['primary']==c[1]['primary'] and k[2]==c[2]==0 and k[1]['shard_names'] and not c[1]['shard_names'];C['keep_consume_pairs']+=1
    if phase=='eval':
        t=d['timing'];assert len(t)==30;timing={'pairs':len(t),'exact_ms':statistics.median(x['exact'] for x in t),'count_ms':statistics.median(x['count'] for x in t),'paired_delta_ms':statistics.median(x['exact']-x['count'] for x in t),'min_delta_ms':min(x['exact']-x['count'] for x in t),'max_delta_ms':max(x['exact']-x['count'] for x in t)}
print(json.dumps({'counts':dict(C),'scores':{k:dict(v) for k,v in scores.items()},'cases':allrows,'timing':timing},indent=2,sort_keys=True))
