import subprocess,os,hashlib
from pathlib import Path
work=Path('work');work.mkdir(exist_ok=True)
for ds,rev,file,stem,digest in [
 ('carlosfelipe/moe-anywhere-routing-traces','323f524347d1239825a03e267a2bcb1e026aa5d9','e1-sage-a1.5.parquet','sage','8c324acacbb2863bd89f57d5e21b0b870042dd21071ea32a51fb79c134c8ba27'),
 ('miguelbetances/moe-finance-specialization','9bbdd12571d410e7af45f9f77231d4282486fdef','routing_traces/routing_v1.parquet','olmo','c63d56354c8c710f497155578ef1f91a6829f0e8f4dda215b80ff6614ed48614')]:
 out=work/(stem+'.parquet')
 if not out.exists():subprocess.run(['curl','-fsSL','--retry','2','--max-time','90','--max-filesize','43000000','https://huggingface.co/datasets/'+ds+'/resolve/'+rev+'/'+file,'-o',str(out)],check=True)
 assert hashlib.sha256(out.read_bytes()).hexdigest()==digest
