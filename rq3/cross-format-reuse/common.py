import hashlib,io,zipfile,sqlite3
class Session:
 def __init__(self,path,reader):
  self.reader=reader; self.cache={}; self.data=None
  try:
   with open(path,'rb') as f: b=f.read(64*1024*1024+1)
   if len(b)<=64*1024*1024:self.data=b
  except OSError:pass
 def ask(self,kind,key,expected):
  if self.data is None:return 'UNKNOWN'
  k=(kind,key)
  if k not in self.cache:
   try:self.cache[k]=hashlib.sha256(self.data).hexdigest() if kind=='digest' else self.reader(self.data,key)
   except (ValueError,KeyError,RuntimeError,OSError,sqlite3.Error,zipfile.BadZipFile):self.cache[k]=None
  v=self.cache[k]
  return 'UNKNOWN' if v is None or expected is None else 'MATCH' if v==expected else 'DIFFER'
def zip_read(b,k):
 with zipfile.ZipFile(io.BytesIO(b)) as z:
  if z.namelist().count(k)!=1:return None
  i=z.getinfo(k)
  if i.file_size>1024*1024:return None
  return z.read(i).decode('utf8')
def sql_read(b,k):
 c=sqlite3.connect(':memory:')
 try:
  c.deserialize(b); c.execute('PRAGMA query_only=ON'); r=c.execute('SELECT value FROM evidence WHERE key=?',(k,)).fetchall();return r[0][0] if len(r)==1 else None
 finally:c.close()
