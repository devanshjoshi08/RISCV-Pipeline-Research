from pathlib import Path
src=Path('build.py').read_text().replace("Path('family.inc').read_text()","Path('family.inc').read_text().split('int main(){')[0]+Path('generate.inc').read_text()")
src=src.replace('family.cc','generate.cc').replace('work/family','work/generate').replace("model+'.tmp'","model+'_generate.tmp'").replace("model+'.csv'","model+'_generate.csv'")
exec(src)
