import duckdb
from pathlib import Path
db=duckdb.connect(config={'threads':1,'memory_limit':'480MB'})
for stem,req,task,pos,x,L,E in [('sage','prompt_id','task','token_pos','experts',40,256),('olmo','paragraph_idx','corpus','token_position','expert_indices',16,64)]:
 p=f"'work/{stem}.parquet'"
 pick=f'SELECT {task} as variant,{req} as id,{pos} as pos,layer,{x} as e FROM {p}'
 print(stem,db.sql(f'from ({pick}) select variant,count(distinct id),count(*),min(pos),max(pos),min(layer),max(layer),min(list_min(e)),max(list_max(e)) group by 1 order by 1').fetchall())
 check=db.sql(f'from ({pick}) select variant,id,count(distinct (pos,layer)),count(*),min(pos),max(pos),min(list_unique(e)),max(len(e)) group by 1,2 order by 1,2').fetchall()
 with open(f'{stem}.txt','w') as f:
  for a,b,c,d,m,n,s,q in check:
   assert s==8 and q==8 and c==d and d==L*(n-m+1),(stem,a,b,c,d,m,n,s,q)
   print(a,b,m,n-m+1,file=f)
 fi=db.execute(f'SELECT e FROM ({pick}) ORDER BY variant,id,pos,layer')
 with open(f'work/{stem}.ids','wb') as f:
  while (g:=fi.fetchmany(2048)): f.write(bytes(i for (r,)in g for i in r))
 assert Path(f'work/{stem}.ids').stat().st_size==8*sum(a[3]for a in check)
