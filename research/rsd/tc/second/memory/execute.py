"""Use the established RV32 launcher and integrity checks with one extra plusarg."""
from pathlib import Path
import os

src=Path(__file__).resolve().parents[3]/'e22/run.py'
s=src.read_text()
anchor="'+HBITS=10',"
assert s.count(anchor)==1
confirm=int(os.environ['CONFIRM'])
assert confirm in (0,1)
s=s.replace(anchor,anchor+f"'+CONFIRM={confirm}',")
exec(compile(s,str(src),'exec'),{'__file__':str(src),'__name__':'__main__'})
