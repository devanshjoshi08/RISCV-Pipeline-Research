"""Derive the preregistered 8-hot challenge from the fixed initial runner."""
from pathlib import Path
s=Path('out_gate.cc').read_text()
old='      sort(cold.begin(),cold.end(),'
assert s.count(old)==1
s=s.replace(old,'      for(int j:hot)factor[j]=1;\n'+old)
a=s.index('    {"act16g64b4plus"')
b=s.index(' };',a)
s=s[:a]+'''    {"power8g64b4",8,4,false,true,true},
    {"fit8g64b4",8,4,false,true,false},
    {"power8g64b4plus",8,4,true,false,true}
'''+s[b:]
Path('out_controls.cc').write_text(s)
