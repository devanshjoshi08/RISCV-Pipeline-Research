from runskew import *
import gzip
if __name__=='__main__':
  path=pathlib.Path(__file__).resolve().parent
  n,warm,dest=sys.argv[1:4]
  filters=sys.argv[4:]
  with open(dest,'wb') as out,gzip.GzipFile(filename='',mode='wb',compresslevel=1,fileobj=out,mtime=0) as f:
    f.write(b'stage,trace,pc,key,width,length,seen,stores,late,possible,equations,scores\n')
    for case in allinputs(False):
      id,file=case.split('=')
      if file.endswith('.gz'):continue
      if filters and not any(x in id for x in filters):continue
      p=subprocess.Popen([str(path/'.build/budget'),file,id.replace(':',','),n,warm],stdout=subprocess.PIPE)
      for line in p.stdout:f.write(line)
      if p.wait():raise ValueError(id)
      f.flush()
