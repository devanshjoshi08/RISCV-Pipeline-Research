"""Reuses source-locked full.py with only arm list and width/checkpoint changes."""
from pathlib import Path
import hashlib
raw=Path(__file__).with_name('full.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='c258d6805d6a4844f4e725cbfbb024d0abf6894df47dc3be4023849c4456fc31'
s=raw.decode()
def patch(a,b,n=1):
    global s
    assert s.count(a)==n
    s=s.replace(a,b)
patch("batch=min(b,T-t)", """batch=min(b,T-t)
        # Once under 32 rows leave all remaining steps on the GPU.
        if mode.startswith('guard'):
            batch=(T-t) if T-t<=32 else min(b,T-t-32)""")
patch("elif mode=='adaptive':width=32 if m>64 else 16", """elif mode.startswith('guard'):
                width=size(m) if m<=32 else int(mode[5:])""")
patch("mode=='keep'", "mode.startswith('guard')",2)
patch("a[0]=='keep'", "a[0].startswith('guard')")
patch("state,log,h=links[16][1]", "state,log,h=links[w][1]")
patch("arms=[('dense',8),('dense',32),('sparse',1),('sparse',8),('keep',8),('adaptive',8)]",
   "arms=[('dense',32),('sparse',1),('guard16',1),('guard32',1),('guard32',3)]")
exec(compile(s,__file__, 'exec'))
