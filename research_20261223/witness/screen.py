from build_ledger import D,W,root
from record import read,digest
import subprocess,csv,collections,os,sys
def run(panel):
    exe=W/'screen'
    subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-Wall','-Wextra','-O3',D/'screen.cc','-o',exe],check=True)
    with (D/(panel+'_cover.csv')).open('w')as f:
        print('trace,model,bits,writes,oracle,blocked,hits,other,events,n,tag_hits,trained,evicted',file=f,flush=True)
        for r in read(D/(panel+'.csv')):
            p=W/(r['trace']+'.events')
            assert digest(p)==r['event_sha']
            subprocess.run([exe,p,r['trace'],r['skip']],stdout=f,check=True)
def report(panel):
    data=read(D/(panel+'_cover.csv'))
    print('model bits hit/exact other/blocked precision recall trained%')
    for mode in dict.fromkeys(r['model']for r in data):
        a=[r for r in data if r['model']==mode]
        def s(k):return sum(int(r[k])for r in a)
        assert s('hits')+s('other')==s('blocked')
        print(mode,a[0]['bits'],s('hits'),s('oracle'),s('other'),s('blocked'),round(100*s('hits')/s('blocked'),1),round(100*s('hits')/s('oracle'),1),round(100*s('trained')/s('n'),1))
if __name__=='__main__':
    panel=sys.argv[1]if len(sys.argv)>1 else'pilot'
    if '--report'not in sys.argv:run(panel)
    report(panel)
