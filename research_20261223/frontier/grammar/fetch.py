from pathlib import Path
import subprocess,hashlib
rev='9a94995b9279ae3af3aed4b2629172790b968d14'
archive=Path('work/schema.tar.gz')
def fetch():
 archive.parent.mkdir(exist_ok=True)
 if not archive.exists():
  subprocess.run(['curl','-fsSL','--max-time','90','--max-filesize','40000000','https://codeload.github.com/guidance-ai/jsonschemabench/tar.gz/'+rev,'-o',str(archive)],check=True)
 with archive.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='93392ae4b0ddd3459a7ce3369332ef7d0ea1efabda96b07d2accd8ff093fdb57'
if __name__=='__main__':fetch()
