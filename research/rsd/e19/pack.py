"""Preserve just emitted observer records, in original order, with input-independent run names."""
import lzma,sys
from pathlib import Path
root=Path(sys.argv[1])
with lzma.open(sys.argv[2], 'xt', preset=1) as f:
    for mode in ('observations','hybrid','global'):
        dirs=sorted((root/mode).iterdir())
        assert len(dirs)==11
        for d in dirs:
            f.write(f'RUN {mode} {d.name}\n')
            with (d/'sim.log').open() as log:
                for line in log:
                    if line.startswith(('B18 ','T18 ','B19 ','T19 ','HYBRID_STATS ','RETIRE_STATS ','SERVICE_STATS ','Simulation result:','Elapsed cycles:')): f.write(line)
