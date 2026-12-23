from pathlib import Path
src=Path('build.py').read_text().replace("Path('family.inc').read_text()","Path('family.inc').read_text().split('int main(){')[0]+Path('chain.inc').read_text()")
src=src.replace('family.cc','chain.cc').replace('work/family','work/chain').replace("model+'.tmp'","model+'_chain.tmp'").replace("model+'.csv'","model+'_chain.csv'")
exec(src)
