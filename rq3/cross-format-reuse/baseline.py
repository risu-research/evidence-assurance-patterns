import hashlib,functools
from common import zip_read,sql_read
class Direct:
 def __init__(self,path,reader):
  self.reader=reader;self.data=None
  try:
   with open(path,'rb') as f:b=f.read(64*1024*1024+1)
   if len(b)<=64*1024*1024:self.data=b
  except OSError:pass
  self.digest=functools.lru_cache(None)(lambda:hashlib.sha256(self.data).hexdigest())
  self.lookup=functools.lru_cache(None)(lambda k:self.reader(self.data,k))
 def ask(self,kind,key,expected):
  if self.data is None or expected is None:return 'UNKNOWN'
  try:v=self.digest() if kind=='digest' else self.lookup(key)
  except Exception:v=None
  return 'UNKNOWN' if v is None else 'MATCH' if v==expected else 'DIFFER'
