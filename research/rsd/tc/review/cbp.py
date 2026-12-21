"""Check CBP traces, raw/instrumented equality and sensitivity to simulation drain."""
import csv, json, lzma, math, re, statistics, sys
from pathlib import Path

here=Path(__file__).resolve().parent
cbp=here.parent/'cbp'
windows={}
for rec in csv.DictReader((here/'windows.csv').open()):
    windows[rec['group']+'_'+rec['category']]={k:int(v) for k,v in rec.items() if k not in ('group','category')}
if not __debug__: raise SystemExit('assertions required')
assert len(windows)==12
assert all(r['test_stock_255']==r['test_n'] and r['first_255']<400000 and r['pcs_multitarget']==0 for r in windows.values())
print('first stock saturation instruction range',min(r['first_255'] for r in windows.values()),
      max(r['first_255'] for r in windows.values()))
for k in ('test_n','test_nt','test_stock_255','test_seen_255','test_unknown_nt','test_seen_nt_back',
          'p2_full','p2_marker','p2_age','p2_saturated','p12_full','p12_marker','p12_age','p12_saturated'):
    print(k,sum(r[k] for r in windows.values()))


def archived(filename):
    return json.loads(lzma.decompress((cbp/filename).read_bytes()))


def load(src):
    if src.endswith('.xz'):return archived(src)
    return {f.parent.name:f.read_text() for f in Path(src).glob('*/sim.log')}


def extract(log):
    def number(key):
        return int(re.search('^'+key+r'\s*=\s*(\d+)\s*$',log,re.M)[1])
    assert number('instructions')==2400000 and number('EPOCH COUNT')==7
    assert number('PERFECT_BRANCH_PRED')==0 and number('PERFECT_INDIRECT_PRED')==1
    direct=tuple(map(int,re.search(r'^CondDirect\s+(\d+)\s+(\d+)',log,re.M).groups()))
    ep=[line.split() for line in log.splitlines() if re.match(r'^\s*[0-6]\s+(?:400000|0)\s+',line)]
    assert len(ep)==7 and [int(line[0]) for line in ep]==list(range(7))
    assert [int(line[1]) for line in ep]==[400000]*6+[0]
    vec=[tuple(int(line[i]) for i in (2,4,5,10)) for line in ep]
    assert sum(y[0] for y in vec)==number('cycles')
    assert tuple(sum(y[i] for y in vec) for i in (1,2))==direct
    assert vec[6][1:]==(0,0,0)
    return vec


def review(logs,p,modes,causal=False):
    assert set(logs)=={w+'_'+str(m) for w in windows for m in modes}
    values={}
    for w,r in windows.items():
        for m in modes:
            log=logs[w+'_'+str(m)]
            ep=extract(log)
            assert ep[0][1]==r['warm_n'] and sum(y[1] for y in ep[1:])==r['test_n']
            if m!=-1:
                key='p'+str(p)+'_'
                mt,n,hit,use,changed,full=map(int,re.search(r'^TC ([0-9 ]+)$',log,re.M)[1].split())
                assert n==r['warm_n']+r['test_n'] and mt==m and 0<=use<=hit<=n
                assert full==r[key+'full']
                if m!=3:assert changed=={0:0,1:r[key+'changed'],2:r[key+'marker']}[m]
                if causal:
                    resets,sat,sites=map(int,re.search(r'^CAUSAL ([0-9 ]+)$',log,re.M)[1].split())
                    assert resets==r['warm_seen_nt_back']+r['test_seen_nt_back']
                    assert sat==r['warm_seen_255']+r['test_seen_255'] and sites==r['back_sites']
            values[w,m]=ep
        if -1 in modes:assert values[w,-1]==values[w,0]
    print('PASS',len(logs),'logs','P'+str(p),'causal' if causal else 'stock')
    return values


def compare(v,tag):
    def totals(ep):return (sum(y[0] for y in ep[1:]),sum(y[0] for y in ep[1:6]),sum(y[2] for y in ep[1:]))
    for m,base in [(1,0),(2,0),(1,2)]:
        pairs=[(totals(v[w,m]),totals(v[w,base])) for w in windows]
        def ratio(i):return [x[i]/y[i] for x,y in pairs]
        def pct(r):return (statistics.geometric_mean(r)-1)*100
        def count(i):return sum(x[i]-y[i] for x,y in pairs)
        primary=ratio(0)
        no_drain=ratio(1)
        flips=sum((x-1)*(y-1)<0 for x,y in zip(primary,no_drain))
        without=[pct(primary[:j]+primary[j+1:]) for j in range(12)]
        print('%s %d-vs-%d misses=%+d cycles=%+d geo=%+.6f%% no_drain=%+.6f%% flips=%d omit=[%+.6f%%,%+.6f%%]' %
              (tag,m,base,count(2),count(0),pct(primary),pct(no_drain),flips,min(without),max(without)))


stock=review(archived('logs.json.xz'),2,(-1,0,1,2,3))
compare(stock,'P2')
if len(sys.argv)>1:
    ext=review(load(sys.argv[1]),12,(1,2))
    compare(stock|ext,'P12')
if len(sys.argv)>2:
    alternative=review(load(sys.argv[2]),12,(0,1,2),True)
    compare(alternative,'P12-causal')
