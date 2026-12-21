"""Use the same architectural checker for the new live-loop table."""
from pathlib import Path
src=Path(__file__).resolve().parents[2]/'e22/run.py'
s=src.read_text()
old="'wg':7}"
assert s.count(old)==1
s=s.replace(old,"'wg':7,'lp':8}")
exec(compile(s,str(src),'exec'),{'__file__':str(src),'__name__':'__main__'})
