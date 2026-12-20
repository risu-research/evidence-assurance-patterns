from demo_original import *
import itertools,csv
out=HERE
with tempfile.TemporaryDirectory() as td:
 d=pathlib.Path(td); repo=d/'repo';repo.mkdir();git(repo,'init','-q','--object-format=sha1','--initial-branch=main');git(repo,'config','core.filemode','true')
 old=b'return a - b\n'; good=b'return a + b\n'; bad=b'return a * b\n'
 f=repo/'calc.txt';f.write_bytes(old);git(repo,'add','calc.txt');git(repo,'commit','-qm','before');parent=git(repo,'rev-parse','HEAD')
 def plan(content):return dict(format='sha1',parent=parent,changes=[dict(path='calc.txt',before=dict(mode='100644',sha256=H(old)),after=dict(mode='100644',sha256=H(content)))])
 independent=plan(good)
 def commit(content,msg):
  f.write_bytes(content);git(repo,'add','calc.txt');tree=git(repo,'write-tree');return git(repo,'commit-tree',tree,'-p',parent,stdin=msg.encode())
 g=commit(good,'good');other=commit(good,'other');b=commit(bad,'bad');bo=commit(bad,'bad other')
 db=d/'copy.db';con=sqlite3.connect(db);con.execute('create table demo(n integer)');con.execute('insert into demo values(1)');con.commit();con.close();raw=db.read_bytes()
 with zipfile.ZipFile(d/'artifact.zip','w') as z:z.writestr('data.db',raw)
 ab=(d/'artifact.zip').read_bytes();v=d/'venv';call([sys.executable,'-m','venv',str(v)]);call([str(v/'bin/python'),'-m','pip','install','--no-index','--no-deps',str(HERE/WHEEL)])
 cli=v/'bin/risu-probe-evidence'; rows=[]; reports={}; components={}
 cases=[('normal',g,g,good,True,True),('wrong_change',b,b,bad,True,False),('other_commit',other,g,good,True,False),('missing_copy',g,g,good,False,False),('wrong_and_other',bo,b,bad,True,False),('wrong_and_missing',b,b,bad,False,False),('other_and_missing',other,g,good,False,False),('restored',g,g,good,True,True)]
 for name,selected,declared,content,present,expected in cases:
  if present:db.write_bytes(raw)
  elif db.exists():db.unlink()
  rp=write(d,'receipt.json',dict(id=303,size_in_bytes=len(ab),digest='sha256:'+H(ab),workflow_run=dict(id=202,repository_id=101,head_sha=declared)))
  for p1 in (0,1):
   pin=write(d,'plan.json',dict(schema='risu.task-plan.v1',git=independent if p1 else plan(content),artifacts=[dict(target=dict(repository_id=101,run_id=202,artifact_id=303),receipt_sha256=rp['sha256'],archive_sha256=H(ab),member_path='data.db')]))
   q=dict(schema='risu.task-request.v1',offline=True,plan=pin,repo='repo',commit=selected,bindings=[dict(slot=1,receipt_file='receipt.json',archive_file='artifact.zip',comparison_file='copy.db')]);r=subprocess.run([str(cli),'review'],cwd=d,input=E(q),capture_output=True,timeout=30);o=json.loads(r.stdout);c=o['current'];a=c['artifacts'][0];gg=c['git']['review']['verdict'];aa=a['artifact_verdict'];ll=a['declared_commit'];reports[f'{name}:{p1}']=o
   if name=='normal':components[p1]=aa
   for p2,p3 in itertools.product((0,1),repeat=2):
    used=aa if p3 else components[p1]; accepted=gg=='MATCH' and used=='MATCH' and (not p2 or ll=='MATCH');rows.append(dict(case=name,p1=p1,p2=p2,p3=p3,git=gg,artifact=aa,declared=ll,used_artifact=used,expected=expected,accepted=accepted))
 with (out/'results.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 (out/'reports.json').write_text(json.dumps(reports,indent=2));
 for cfg in itertools.product((0,1),repeat=3):
  rr=[r for r in rows if tuple(r[k] for k in ('p1','p2','p3'))==cfg];print(cfg,sum(r['accepted'] and not r['expected'] for r in rr),sum(not r['accepted'] and r['expected'] for r in rr),sum(r['accepted']==r['expected'] for r in rr))
