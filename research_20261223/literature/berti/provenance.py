"""Read the two official DPC3 archives in memory, hash, and index candidate checks.

No supplied code is executed. Use the source hash alongside the hosting
program's distinction between submitted and later updated versions.
"""
from hashlib import sha256
from io import BytesIO
import csv, sys, tarfile
from urllib.request import urlopen

keys={
    'submitted':'96b5a7ad5053340d0229da101ea14dd5f61e96450a5f1d7409ae7d1376667eb3',
    'final':'ab0ff980e6e0f251fce7bccf811cd324d15b989bb368d6a7a8847af58b1be4ca',
}
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow(['archive','archive_sha256','file','file_sha256','loop','test_i','test_j','page_asserts'])
for key,digest in keys.items():
    url=f'https://dpc3.compas.cs.stonybrook.edu/src/berti_{key}_version.tar'
    with urlopen(url,timeout=20)as f: data=f.read(150_000)
    assert sha256(data).hexdigest()==digest
    with tarfile.open(fileobj=BytesIO(data))as arc:
        for m in arc:
            if not m.isfile(): continue
            raw=arc.extractfile(m).read()
            src=raw.decode('latin-1').splitlines()
            z=next((i for i,l in enumerate(src)if 'zig zag of all' in l),None)
            def loc(needle):
                return ' '.join(str(i+1)for i in range(z,min(len(src),z+42))if needle in src[i])if z is not None else ''
            w.writerow([url,digest,m.name,sha256(raw).hexdigest(),loc('|| j >= 0'),loc('<< i)'),loc('<< j)'),loc('assert(pf_page_addr == page_addr)')])
