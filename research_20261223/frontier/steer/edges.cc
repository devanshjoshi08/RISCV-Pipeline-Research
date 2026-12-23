#include "../cut/model.hh"
using namespace cut;
struct Desc{
    U pc=0;
    int parent[4]{};
    B src[4]{},dst[2]{},kind=0,branch=0,size=0,n=0;
    bool write=false,constant=false;
    bool input(int x)const{return find(src,src+4,x)!=src+4;}
    bool output(int x)const{return dst[0]==x||dst[1]==x;}
    bool implicit()const{return input(6)&&output(6)&&(branch||size||write);}
    bool alu()const{return output(25)||write||kind>0;}
    string text()const{
        char b[128];snprintf(b,sizeof(b),"%llx-%d.%d.%d.%d-%d.%d-w%d_b%d_s%d_k%d",static_cast<unsigned long long>(pc),src[0],src[1],src[2],src[3],dst[0],dst[1],write,branch,size,kind);return b;
    }
};
struct Last{U ea=0;int run=0;};
enum Mode{RAW,SP,GPRS,FLAG,PARTIAL,VEC,RIP,CONST,BR,ST,OP,CMP,REST,ALLSP,CHAIN,CHAINRAW,SAFESPLIT,LOOSESPLIT,LAST};
const char*names[]={"raw","rsp","gpr","flags","part","vec","rip","const","branch","rmw","op","cmp","rest","allsp","chain","chainraw","safe","loose"};
int main(int argc,char**argv){
    if(argc==1){cout<<"name,n,mode,offered,moved,cycles,saved\n";return 0;}
    assert(argc==5&&atoi(argv[3])==512);int n=atoi(argv[4]),warm=n/3;
    Graph g(n,getenv("ROB")?atoi(getenv("ROB")):384,6,10,2);
    g.read(argv[1],true,bool(getenv("FLAT")));
    vector<Desc>v(n+1);
    vector<int>sp(n+1);
    v2::Stream stream(argv[1]);int last[256]{};
    unordered_map<U,Last>prev;
    unordered_map<U,pair<int,pair<int,int>>>top;
    for(int i=1;i<=n;++i){
        auto&d=v[i];auto&r=g.recs[i];
        auto&w=stream.next();auto*b=w.bytes;
        d.pc=w.pc();d.kind=b[119];d.branch=b[8]?b[120]+1:0;d.size=w.size(0);d.write=w.address(4)!=0;
        if(w.address(0)){
            auto&p=prev[d.pc];
            d.constant=p.run>=8&&p.ea==w.address(0);
            p.run=p.ea==w.address(0)?p.run+1:1;p.ea=w.address(0);
        }
        for(int k=12;k<16;++k)if(b[k]){
            int a=b[k];d.src[k-12]=a;
            if(a!=26&&last[a]){
                int l=last[a];assert(r.producer[d.n]==l);d.parent[d.n++]=a;
                if(i>warm&&r.lat>=4&&g.recs[l].lat==4&&g.times[l].done>g.times[i].ren+2&&g.times[i].done==g.times[l].done+r.lat){
                    U key=scramble(v[l].pc)^d.pc^U(a);
                    auto&e=top[key];++e.first;e.second={i,d.n-1};
                }
            }
        }
        sp[i]=d.input(6)?last[6]:0;
        for(int k=10;k<12;++k)if(b[k]){last[b[k]]=i;d.dst[k-10]=b[k];}
        if(d.implicit())sp[i]=sp[sp[i]];else sp[i]=i;
        assert(r.parents==d.n);
    }
    vector<Time>t=g.times;
    for(int mode=0;mode<LAST;++mode){
        int moved=0,offered=0;
        for(int i=warm+1;i<=n;++i){
            auto&d=v[i];auto&r=g.recs[i];t[i]=g.step(i,t);
            if(r.lat<4&&mode<ALLSP)continue;
            bool offer=false;
            int done=t[i].ren+2+r.lat;
            for(int k=0;k<r.parents;++k){
                int p=r.producer[k],reg=d.parent[k];
                bool e=r.lat>=4&&g.recs[p].lat==4;
                bool spreg=reg==6;
                if((mode==ALLSP||mode==CHAIN||mode==CHAINRAW||mode==SAFESPLIT||mode==LOOSESPLIT)&&spreg){
                    int a=mode==ALLSP?0:sp[p];offer|=a!=p;p=a;
                }
                bool flag=reg==25;
                bool v=reg>56;
                bool part=reg>26&&reg<=56;
                bool combo=d.alu()&&!d.branch;
                bool hot=mode==RAW?true:mode==SP?spreg:mode==GPRS?(reg>=3&&reg<=18&&!spreg):mode==FLAG?flag:mode==PARTIAL?part:
                    mode==VEC?v:mode==RIP?d.input(26):mode==CONST?d.constant:mode==BR?d.branch:mode==ST?d.write:
                    mode==OP?combo:mode==CMP?d.output(25)&&!d.write:mode==REST?!combo&&!spreg&&!d.branch:mode==CHAINRAW?!spreg:false;
                int lat=r.lat;
                if(e&&hot){offer=true;--lat;}
                bool safe=flag||v||(d.input(26)&&!spreg);
                bool likely=safe||d.constant||((d.input(6)||d.n>=3)&&!spreg&&combo);
                if(r.lat>=4&&((mode==SAFESPLIT&&safe)||(mode==LOOSESPLIT&&likely))){lat=1;offer=true;}
                done=max(done,t[p].done+lat);
            }
            if(r.store)done=max(done,t[r.store].done+1);
            g.each_fill(r,[&](int p,int delay){done=max(done,t[p].done+delay);});
            assert(done<=t[i].done);
            if(done<t[i].done){
                moved++;t[i].done=done;t[i].ret=max(done,max(t[i-1].ret,t[i-g.width].ret+1));
            }
            offered+=offer;
        }
        cout<<argv[2]<<','<<n-warm<<','<<names[mode]<<','<<offered<<','<<moved<<','<<g.times[n].ret-g.times[warm].ret<<','<<g.times[n].ret-t[n].ret<<'\n';
    }
    vector<pair<int,pair<int,int>>>u;
    for(auto&[id,x]:top)u.push_back(x);sort(u.rbegin(),u.rend());
    for(int idx=0;idx<min(20,int(u.size()));++idx){
        auto [i,k]=u[idx].second;int p=g.recs[i].producer[k];
        cerr<<argv[2]<<','<<u[idx].first<<','<<v[i].parent[k]<<','<<v[p].text()<<','<<v[i].text()<<'\n';
    }
}
