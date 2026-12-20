import json,sqlite3,zipfile,subprocess,time,pathlib,statistics
from common import Session,zip_read,sql_read
from baseline import Direct
P=pathlib.Path('fixtures');P.mkdir(exist_ok=True)
def fixture(fmt,n):
 p=P/f'{fmt}_{n}'
 if p.exists():p.unlink()
 v='value'+str(n)
 if fmt=='zip':
  with zipfile.ZipFile(p,'w') as z:z.writestr('target',v);z.writestr('padding','x'*n)
 else:
  with sqlite3.connect(p) as c:c.execute('CREATE TABLE evidence(key TEXT PRIMARY KEY,value TEXT)');c.executemany('INSERT INTO evidence VALUES (?,?)',[('target',v),('padding','x'*n)])
 return p,v
rows=[]
for fmt,reader in [('zip',zip_read),('sqlite',sql_read)]:
 p,v=fixture(fmt,3);assert Session(p,reader).ask('value','target',v)=='MATCH'
 for n in [17,4097,65539,1048579]:
  p,v=fixture(fmt,n); digest=subprocess.check_output(['sha256sum',str(p)],text=True).split()[0]
  qs=[('digest',None,digest,'MATCH'),('value','target',v,'MATCH'),('value','target','wrong','DIFFER'),('value','absent','x','UNKNOWN'),('digest',None,'0'*64,'DIFFER'),('value','target',None,'UNKNOWN')]*8
  times={k:[] for k in ['common','direct']}; outputs={}
  for rep in range(7):
   order=[('common',Session),('direct',Direct)];order=order if rep%2==0 else order[::-1]
   for name,cls in order:
    t=time.perf_counter_ns();s=cls(p,reader);out=[s.ask(*q[:3]) for q in qs];del s;times[name].append(time.perf_counter_ns()-t);outputs[name]=out
  s=Session(p,reader);p2,v2=fixture(fmt,n+1);p.write_bytes(p2.read_bytes());mutation=[s.ask('value','target',v),Session(p,reader).ask('value','target',v)]
  p.write_bytes(b'bad'); malformed=Session(p,reader).ask('value','target',v)
  rows.append(dict(fmt=fmt,n=n,queries=qs,outputs=outputs,times_ns=times,mutation=mutation,malformed=malformed))
pathlib.Path('results.json').write_text(json.dumps(rows,indent=2))
