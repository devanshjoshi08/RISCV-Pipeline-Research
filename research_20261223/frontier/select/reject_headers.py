from pathlib import Path
import mpp_headers
for model in ('smol','qwen'):
 for w in (2,4):
  src=Path('../../audit',f'reject_{model}_late_{w}.tree')
  out=Path('cache',f'{model}.reject{w}.tree')
  if not out.exists():out.symlink_to(src.resolve())
  assert src.samefile(out)
s=Path('mpp.hh').read_text().replace('256','384')
for d in [Path('cache'),Path('cache/qbuild')]:
 (d/'rejectcore.hh').write_text(s)
