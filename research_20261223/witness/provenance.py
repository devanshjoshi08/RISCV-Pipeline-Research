from build_ledger import D,W,root
from record import digest,read
import os,sys,subprocess
import collections,csv
def make(panel):
    items=read(D/(panel+'.csv'))
    exe=W/'provenance'
    subprocess.run([os.getenv('CXX','c++'),'-std=c++20','-Wall','-Wextra','-O3',D/'provenance.cc','-o',exe],check=True)
    with (D/(panel+'_uses.csv')).open('w')as f:
        print('trace,bank,gap,same,short,monotone,provider,writes,used,samepc,samebank,agree,correct,first_net,total,rawnet,tagenet,finalnet',file=f,flush=True)
        for r in items:
            n=r['trace'];a=W/(n+'.events');b=W/(n+'.hits')
            assert [digest(a),digest(b)]==[r['event_sha'],r['hit_sha']]
            subprocess.run([exe,a,b,n,r['skip']],check=True,stdout=f)
def report(panel):
    x=read(D/(panel+'_uses.csv'))
    labels=['gap','same','short','monotone','bank','provider']
    print('group, writes, coverage%, samePC%, bank%, original-label%, raw-dir-right%, net first-use pp, total hits, net raw, TAGE')
    def out(label,test):
        data=collections.Counter()
        for row in x:
            if test(row):data.update({k:int(v)for k,v in row.items()if k not in labels+['trace']})
        if not data['writes']:return
        print(label,data['writes'],round(100*data['used']/data['writes'],1),*[round(data[k]*100/max(data['used'],1),1)for k in ['samepc','samebank','agree','correct','first_net']],data['total'],data['rawnet'],data['tagenet'])
    for g in range(6):out('gap'+str(g),lambda r:int(r['gap'])==g)
    out('opp',lambda r:int(r['gap']))
    out('opp0',lambda r:int(r['gap'])and not int(r['same']))
    out('opp1',lambda r:int(r['gap'])and int(r['same']))
    out('no6',lambda r:int(r['gap'])and not int(r['short']))
    out('prefix',lambda r:int(r['gap'])and int(r['monotone']))
    for t in dict.fromkeys(r['trace']for r in x):out(t,lambda r:r['trace']==t and int(r['gap']))
if __name__=='__main__':
    panel=sys.argv[1]if len(sys.argv)>1 else'pilot'
    if '--report'not in sys.argv:make(panel)
    report(panel)
