#include "../../frontier/cut/model.hh"
#include "family.hh"
using namespace cut;
constexpr U site=0xfffff0d55ef8,endpc=0xfffff0e00000;
struct Writer {
    gzFile f;
    vector<B> buf;
    int emitted=0,warm=0;
    explicit Writer(const char*path):f(gzopen(path,"wb1")){assert(f);gzbuffer(f,1<<18);buf.reserve(1<<19);}
    template<class T>void field(T value){
        int n=buf.size();buf.resize(n+sizeof(value));memcpy(buf.data()+n,&value,sizeof(value));
    }
    void flush(){
        assert(gzwrite(f,buf.data(),buf.size())==int(buf.size()));buf.clear();
    }
    void put(const Rec&r,bool training){
        emitted++;warm+=training;
        field(r.pc);field(r.kind);
        if(r.kind==1||r.kind==2){field(r.ea);field(r.size);field(r.upd);if(r.kind==2)field(r.offset);}
        if(r.br()){field(r.taken);if(r.taken)field(r.target);}
        field(r.nin);for(int k=0;k<r.nin;k++)field(r.in[k]);
        field(r.nout);for(int k=0;k<r.nout;k++)field(r.out[k]);
        for(int k=0;k<r.nout;k++){field(r.v[k].lo);if(r.out[k]>=32&&r.out[k]<64)field(r.v[k].hi);}
        if(buf.size()>=(1<<18))flush();
    }
    void done(){if(!buf.empty())flush();assert(gzclose(f)==Z_OK);}
};
int main(int argc,char**argv){
    const int limit=2400000,w=400000;
    assert(argc==4);
    cout<<"mode,n,target,changed_flags,live_flags,branch,errors,first,firstbad,second,secondbad,cycles,l1,l2\n";
    { string mode=argv[3];
        bool original=mode=="baseline",split=mode=="left"||mode=="right",rev=mode=="right";
        Source source(argv[1]);Rec r;U value[66]={};bool valid[66]={};
        Writer sink(argv[2]);int target=0,nzAlter=0,nzLive=0;bool watch=false;
        auto translate=[&](U pc){return pc+(!original&&pc>=site&&pc<endpc?4:0);};
        for(int i=1;i<=limit;i++){
            assert(source.read(r));bool train=i<=w;
            if(watch){
                if(find(r.in,r.in+r.nin,64)!=r.in+r.nin){watch=false;nzLive++;}
                if(find(r.out,r.out+r.nout,64)!=r.out+r.nout)watch=false;
            }
            if(i>limit-2&&(r.pc==site-4||r.pc==site)){sink.put(r,train);continue;}
            if(r.pc!=site-4){
                assert(r.pc!=site&&r.pc!=site+4);
                r.pc=translate(r.pc);r.target=translate(r.target);
                sink.put(r,train);
                for(int k=0;k<r.nout;k++)if(r.out[k]!=65){value[r.out[k]]=r.v[k].lo;valid[r.out[k]]=true;}
                continue;
            }
            Rec mid,branch;assert(source.read(mid)&&source.read(branch));
            assert(i+2<=w||!train);i+=2;target+=!train;
            assert(mid.pc==site&&branch.pc==site+4&&branch.kind==3&&branch.nin==1&&branch.in[0]==64);
            assert(r.kind==0&&r.nin==2&&r.in[0]==5&&r.in[1]==7&&r.nout==1&&r.out[0]==64);
            assert(mid.kind==0&&mid.nin==3&&mid.in[0]==64&&mid.in[1]==5&&mid.in[2]==6&&mid.nout==1&&mid.out[0]==64);
            assert(valid[5]&&valid[6]&&valid[7]);
            fam::Rule rule{8,4,-1,false,false,false};
            int lo=rule.calc({value[5],value[7]}),hi=rule.calc({value[5],value[6]});
            assert(int(r.v[0].lo)==lo&&int(mid.v[0].lo)==(fam::test(8,lo)?hi:4));
            int left=rev?hi:lo,right=rev?lo:hi;
            bool taken1=fam::test(9,left),taken2=fam::test(9,right);
            assert((taken1||taken2)==branch.taken);
            branch.target=translate(branch.target);
            if(!split){
                sink.put(r,train);
                if(!original){Rec gap{};gap.pc=site;sink.put(gap,train);}
                mid.pc=translate(mid.pc);branch.pc=translate(branch.pc);
                sink.put(mid,train);sink.put(branch,train);
            }else{
                int outcome=taken1?left:right;
                if(outcome!=int(mid.v[0].lo)){nzAlter++;watch=true;}
                r.in[1]=rev?6:7;r.v[0].lo=left;sink.put(r,train);
                Rec early=branch;early.pc=site;early.taken=taken1;sink.put(early,train);
                if(!taken1){
                    r.pc=site+4;r.in[1]=rev?7:6;r.v[0].lo=right;sink.put(r,train);
                    branch.pc=site+8;branch.taken=taken2;sink.put(branch,train);
                }
            }
        }
        sink.done();
        int n=sink.emitted,warm=sink.warm;
        Graph g(n,384,6,10,2);g.read(argv[2],false,false);
        int branches=0,bad=0,first=0,ferr=0,second=0,serr=0;
        for(auto&e:g.events)if(e.i>warm){
            branches++;bad+=e.miss;
            if(e.pc==site){first++;ferr+=e.miss;}
            else if(e.pc==translate(site+4)){second++;serr+=e.miss;}
        }
        auto cycles=[&](int maxlat){
            vector<Time>ts(n+1);
            for(int i=1;i<=n;i++){
                auto&z=g.recs[i];auto a=z.lat;
                z.lat=min(maxlat,int(z.lat));
                ts[i]=g.step(i,ts);z.lat=a;
            }
            return ts[n].ret-ts[warm].ret;
        };
        int base=g.times[n].ret-g.times[warm].ret;
        if(original)assert(base==2394745&&n==limit&&w==warm);
        cout<<mode;
        for(auto x:{n-warm,target,nzAlter,nzLive,branches,bad,first,ferr,second,serr,base,cycles(4),cycles(13)})cout<<','<<x;
        cout<<'\n'<<flush;
    }
}
