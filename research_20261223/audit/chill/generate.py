from pathlib import Path
import csv,statistics,hashlib
base=Path('../../hinge')
code=(base/'mix.cc').read_text()
assert hashlib.sha256(code.encode()).hexdigest()=='ab17bb9513906199d9d51900642fe73ae64185a5271bf00a5dc74e941c1cc618'
def patch(a,b):
 global code
 assert code.count(a)==1,a
 code=code.replace(a,b)
names=['fixed','freeze','prior','oracleGrid','m6','m3','m1','p1','p3','p6']
# Nominal per-class delay from the PI's first pilot seed, pure workloads only.
rows=list(csv.DictReader(open(base/'mix79411.csv')))
lens=[24,44,56,112]
def nominal(n,k):
 return int(.5+statistics.median(float(z['wait'])for z in rows if z['pattern']==k and int(z['steps'])==n and z['tail']=='-1' and z['method']=='class'))
tab=[[nominal(n,p)for p in ('small','large')]for n in lens]
patch('12,24,36,44,56,80,112',','.join(map(str,lens)))
patch('tails[]={-1,16,36}','tails[]={-1}')
patch('"plainMonitor","sham"','"plainMonitor","sham",'+','.join('"'+k+'"' for k in names))
patch('struct Job{','constexpr int nominal[nl][2]={'+','.join('{%s,%s}'%tuple(pair)for pair in tab)+'};\nint chosen[nl][2];\nstruct Job{')
patch('int w[]={28,28};','''int w[]={28,28};
    int seen[2]={0,0},batch[2]={0,0};
    if constexpr(c==10){
        constexpr int delta[]={0,0,0,0,-6,-3,-1,1,3,6};
        for(int b=0;b<2;b++){
            w[b]=j.method==13?chosen[j.fn][b]:nominal[j.fn][b]+delta[j.method-10];
        }
    }
    if constexpr(c==11)for(int b=0;b<2;b++)w[b]=nominal[j.fn][b];''')
patch('unsigned index=(c==5||c==7)?e.kind:(c==9?(k&1):0);','''unsigned index=(c==5||c==7||c==10||c==11)?e.kind:(c==9?(k&1):0);
            if constexpr(c==12)index=events[k?k-1:0].kind;''')
patch('w[index]=clamp(delay+(hit?-1:5),1,160);','''if constexpr(c==11){
                if(k<warm){
                    if(k>=warm/2){batch[index]+=delay;seen[index]++;}
                    w[index]=clamp(delay+(hit?-1:5),1,160);
                    if(k==warm-1)for(int b=0;b<2;b++)if(seen[b])w[b]=(batch[b]+seen[b]/2)/seen[b];
                }
            }else if constexpr(c!=10)w[index]=clamp(delay+(hit?-1:5),1,160);''')
patch('assert(argc==3);','''assert(argc==3||argc==11);
    for(int j=0;j<nl;j++)for(int b=0;b<2;b++){
        int d=argc==11?atoi(argv[3+2*j+b]):nominal[j][b];
        assert(d>0&&d<160);chosen[j][b]=d;
    }''')
patch('vector<Traffic> pat[patterns];','''vector<array<vector<Traffic>,patterns>> traffic(trials);
    vector<array<array<Expected,nl>,patterns>> allgood(trials);
    for(unsigned trial=0;trial<trials;trial++){
    auto &pat=traffic[trial];''')
patch('Expected correct[patterns][nl];','auto &correct=allgood[trial];')
patch('vector<Job> jobs;','}\n    vector<Job> jobs;')
patch('if(tails[f%nt]!=-1&&c!=0&&c!=5)continue;','''if(argc==3){if(r>1||c<10||c==11||c==12||c==13)continue;}
                else if(r<2||c>=14||c==6||c==8)continue;''')
patch('calls[j.method](req,resp,pat[j.pat].data(),seq,correct[j.pat][j.fn/nt],j);','''calls[j.method>=13?10:j.method](req,resp,traffic[j.trial][j.pat].data(),seq,allgood[j.trial][j.pat][j.fn/nt],j);''')
Path('waiter.cc').write_text(code)
print(tab)
