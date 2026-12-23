#include "../cut/model.hh"
using namespace cut;
struct LoadInfo{
    U addr=0,data=0;
    B w=0;
    bool valid=false;
    bool fits()const{return w&&w<=8&&(addr>>3)==((addr+w-1)>>3);}
};
template<int ways> struct Small{
    vector<array<pair<U,int>,ways>>buf;
    explicit Small(int sz):buf(sz/ways){}
    bool touch(U id,int i){
        auto&b=buf[id%buf.size()];
        auto*p=&b[0];
        for(auto&e:b){
            if(e.second&&e.first==id){e.second=i;return true;}
            if(e.second<p->second)p=&e;
        }
        *p=make_pair(id,i);return false;
    }
};
struct Features{
    B line=0,word=0,link=0,raw=0,direct=0,shortfit=0,ldalu=0,alu=0;
};
enum Mode{HIT,ANYHIT,BASE,RAW,SHORT,LINK,COLD,ALU,LALU,COMBO,LINE1,LINE2,LINE4,WORD1,WORD2,WORD4,PTR1,PTR2,PTR4,PLUS,REAL,LAST};
const char*names[]={"hit","anyhit","base","raw","short","link","cold","alu","ldalu","combo","line1","line2","line4","word1","word2","word4","ptr1","ptr2","ptr4","plus","real"};
int main(int argc,char**argv){
    if(argc==1){cout<<"name,n,mode,offered,moved,cycles,saved\n";return 0;}
    assert(argc==5);int n=atoi(argv[4]),warm=n/3;
    bool x86=atoi(argv[3])!=0;
    Graph g(n,getenv("ROB")?atoi(getenv("ROB")):384,6,10,2);
    g.read(argv[1],x86,bool(getenv("FLAT")));
    vector<LoadInfo>src(n+1);
    vector<Features>flags(n+1);
    unique_ptr<Source>arm;
    unique_ptr<v2::Stream>intel;
    if(x86)intel=make_unique<v2::Stream>(argv[1]);else arm=make_unique<Source>(argv[1]);
    Small<4>line[]{Small<4>(16),Small<4>(32),Small<4>(64)};
    Small<4>word[]{Small<4>(64),Small<4>(128),Small<4>(256)};
    unordered_map<U,U>prev;
    for(int i=1;i<=n;++i){
        auto&r=g.recs[i];auto&s=src[i];auto&f=flags[i];
        if(x86){
            const auto&v=intel->next();assert(r.pc==v.pc());
            int w=v.size(0);
            s.valid=!v.bytes[8]&&v.address(0)&&!v.address(1)&&!v.address(4)&&!v.address(5)
                &&(w==1||w==2||w==4||w==8)&&!v.bytes[119]
                &&v.bytes[10]&&v.bytes[10]!=25&&v.bytes[10]!=26&&!v.bytes[11];
            s.addr=v.address(0);s.w=w;if(s.valid)s.data=v.data(0);
        }else{
            Rec a;if(!arm->read(a))throw runtime_error("short record");assert(r.pc==a.pc);
            if(a.kind==1){
                s.addr=a.ea;s.w=a.size;s.valid=a.scalarload();
                if(s.valid)s.data=a.v[0].lo;
            }
        }
        if(r.lat<4)continue;
        for(int b=0;b<3;++b){
            f.line|=line[b].touch(s.addr>>6,i)<<b;
            if(s.fits())f.word|=word[b].touch(s.addr>>3,i)<<b;
        }
        for(int k=0;k<r.parents;++k){
            int p=r.producer[k];auto&z=g.recs[p];auto&a=src[p];
            int bit=1<<k;
            if(z.lat==1){
                f.alu|=bit;
                for(int m=0;m<z.parents;++m)if(g.recs[z.producer[m]].lat==4)f.ldalu|=bit;
            }
            if(z.lat!=4)continue;
            f.raw|=bit;
            if(!a.valid||a.w!=8||!a.fits())continue;
            U diff=s.addr-a.data;
            if(!(diff<=4095||diff>=U(-4096)))continue;
            f.direct|=bit;
            if(diff<2048)f.shortfit|=bit;
            auto pos=prev.find(a.addr);
            if(pos!=prev.end()&&pos->second==a.data)f.link|=bit;
            prev[a.addr]=a.data;
        }
    }
    vector<Time>t=g.times;int early=getenv("EARLY")?atoi(getenv("EARLY")):1;
    int advantage=getenv("L0")?atoi(getenv("L0")):1;
    for(int mode=0;mode<LAST;++mode){
        int offered=0,moved=0;
        for(int i=warm+1;i<=n;++i){
            auto&r=g.recs[i];auto&f=flags[i];
            t[i]=g.step(i,t);
            if(r.lat<4)continue;
            bool l1=r.lat==4;
            bool faster=mode==HIT?l1:mode==ANYHIT;
            if(mode>=LINE1&&mode<=LINE4)faster=l1&&(f.line>>(mode-LINE1)&1);
            if(mode>=WORD1&&mode<=WORD4)faster=l1&&(f.word>>(mode-WORD1)&1);
            if(mode==PLUS||mode==REAL)faster=l1&&(f.word>>1&1);
            int lat=r.lat-(faster?advantage:0);
            int done=t[i].ren+2+lat;bool offer=faster;
            for(int k=0;k<r.parents;++k){
                int p=r.producer[k];
                int bit=1<<k;
                bool d=mode==BASE?f.direct&bit:mode==RAW?f.raw&bit:mode==SHORT?f.shortfit&bit:mode==LINK?f.link&bit:
                    mode==COLD?(f.direct&~f.link)&bit:mode==ALU?f.alu&bit:mode==LALU?f.ldalu&bit:mode==COMBO?(f.raw|f.alu)&bit:
                    mode==PLUS?f.direct&bit:mode==REAL?(f.direct&bit)&&!(flags[p].word>>1&1):false;
                if(mode>=PTR1&&mode<=PTR4)d=(f.direct&bit)&&(flags[p].word>>(mode-PTR1)&1);
                offer|=d;
                done=max(done,t[p].done+lat-(d?((f.alu&bit)?1:early):0));
            }
            if(r.store)done=max(done,t[r.store].done+1);
            g.each_fill(r,[&](int p,int delay){done=max(done,t[p].done+delay);});
            if(done<t[i].done){
                moved++;t[i].done=done;t[i].ret=max(done,max(t[i-1].ret,t[i-g.width].ret+1));
            }
            offered+=offer;
        }
        cout<<argv[2]<<','<<n-warm<<','<<names[mode]<<','<<offered<<','<<moved<<','<<g.times[n].ret-g.times[warm].ret<<','<<g.times[n].ret-t[n].ret<<'\n';
    }
}
