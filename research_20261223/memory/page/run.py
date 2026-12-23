from pathlib import Path
import sys,os,subprocess
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
from runskew import allinputs
def run(exe='alias'):
    home=os.getenv('HOMEBREW_PREFIX','/opt/homebrew')
    out=HERE/'.build'/('page'+exe)
    subprocess.run([os.getenv('CXX','c++'),'-O3','-std=c++20','-Wall','-Wextra','-Wpedantic','-I'+home+'/include','-L'+home+'/lib',HERE/'page'/(exe+'.cpp'),'-lzstd','-lz','-o',out],check=True)
    source=list(allinputs('--verify' in sys.argv));tag=os.getenv('PREFIXES','first,v2').split(',')
    inputs=[e for e in source if e.split(':')[0] in tag]
    subprocess.run([out,*sys.argv[1:4],*inputs],check=True)
if __name__=='__main__':run(os.getenv('SCREEN','alias'))
