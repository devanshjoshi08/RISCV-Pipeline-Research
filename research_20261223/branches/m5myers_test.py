from pathlib import Path
import random
sources=set()
for line in Path('m5corpus.txt').read_text().splitlines():
 if line.startswith('eligible'):break
 sources.update(Path(line.split()[0]).read_bytes().splitlines())
old=Path('m5response.corpus').read_bytes().splitlines()
avoid=set(old[:512])|set(Path('m5myers.patterns').read_bytes().splitlines())
eligible=sorted(row for row in sources-avoid if len(row)<128 and row.strip())
random.Random(7913).shuffle(eligible)
texts=eligible[:512]
patterns=[r for r in eligible[512:] if 18<=len(r)<=62][:8]
assert len(patterns)==8 and not set(texts+patterns)&avoid
Path('m5myers_test.corpus').write_bytes(b'\n'.join(texts+old[512:])+b'\n')
Path('m5myers_test.patterns').write_bytes(b'\n'.join(patterns)+b'\n')
s=Path('m5myers.cc').read_text().replace('711965','622521').replace('m5response.corpus','m5myers_test.corpus').replace('m5myers.patterns','m5myers_test.patterns')
Path('m5myers_test.cc').write_text(s)

