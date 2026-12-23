#include "../../branches/timing.h"
#include "../../memory/cbp.h"
using namespace std;
constexpr int LIM=8;
enum Map{Retired,Phys,Archive,Renamed,Union};
struct Policy{
    const char* name;Map mode;int lead;
    bool pay=true,wide=false,decoded=false;
};
constexpr Policy policies[]={
    {"all",Archive,1,false,true},{"raw",Archive,1,false},{"phys0",Phys,1,false},
    {"phys",Phys,1},{"ret",Retired,1},{"maps",Union,1},{"rat",Renamed,1},
    {"pre",Phys,8},{"decode",Phys,1,true,false,true},{"late",Phys,-1},
};
struct Node{
    u32 fetch,done,ret,op;
    u8 nin;
    bool fast,wide;
    u32 src[8];
};
struct Out{u32 id,kill;};
struct Bucket{
    u64 cond=0,miss=0,cost=0,straight=0,compact=0,inblock=0,near=0,flag=0,pairs=0;
};
using Key=pair<int,int>;
static Bucket stats[size(policies)][LIM+2];
struct Cell{
    u32 seen[32],leaves[32];
    int n=0,l=0,maxdepth=0;
    bool straight=true,compact=true;
    const Policy* p;
    u32 at,entry,limit;
    const Node* v;
    const Out* o;
    static bool add(u32* seen,int& n,u32 k){
        if(n==32)return false;
        for(int i=0;i<n;i++)if(seen[i]==k)return true;
        seen[n++]=k;return true;
    }
    bool visit(u32 k,int depth){
        if(k==1)return true; // XZR
        if(k==0)return false;
        auto [id,kill]=o[k];auto& a=v[id];
        u32 cut=limit-(p->pay?depth:0);
        if(a.done<=cut){
            bool alive=!kill||v[kill].ret>cut;
            bool commit=alive&&a.ret<=cut;
            bool rename=!kill||v[kill].fetch+2>cut;
            if(p->mode==Archive||(p->mode==Phys&&alive)||(p->mode==Retired&&commit)||
               (p->mode==Renamed&&rename)||(p->mode==Union&&(commit||rename))){
                return add(leaves,l,k);
            }
        }
        if(depth==LIM||!(p->wide?a.wide:a.fast)||
           (p->decoded&&a.fetch+2>=cut)||!add(seen,n,id))return false;
        maxdepth=max(maxdepth,depth+1);
        straight&=entry<=id;
        compact&=at-id<=16;
        for(u32 t=0;t<a.nin;t++)if(!visit(a.src[t],depth+1))return false;
        return true;
    }
};
int main(int argc,char**argv){
    assert(argc==6);Reader rdr(argv[1],160u<<20);
    constexpr int N=2400000;
    vector<Node> v(N+1);
    vector<Out> o;o.reserve(N*2);o.resize(2);
    u32 current[66]={},exp=0,entry=1,redirect=0,ret=0;
    u64 cond=0,miss=0,cost=0,expected=0;
    current[65]=1;
    Inst a;Timed e;
    for(u32 i=1;i<=N;i++){
        assert(rdr.next(a));Node& b=v[i];
        if(a.pc!=expected){fill_n(current,65,0);entry=i;redirect=0;}
        expected=a.branch()?a.target:a.pc+4;
        b.nin=a.nin;b.op=a.type;
        b.fast=a.type==0;
        b.wide=b.fast||a.type==6||a.type==7||a.type==9||a.type==10;
        for(u32 j=0;j<a.nin;j++){
            b.src[j]=current[a.src[j]];
            if(a.src[j]>=32&&a.src[j]<64)b.fast=false;
        }
        b.fetch=UINT32_MAX;
        do{
            assert(fread(&e,sizeof(e),1,stdin)==1&&e.pc==a.pc&&e.x()>=e.f()&&e.f()>=exp);
            exp=e.f();
            b.fetch=min(b.fetch,e.f());b.done=max(b.done,e.x());
            assert(!e.miss()||e.end());
        }while(!e.end());
        ret=b.ret=max(ret,b.done);
        for(u32 j=0;j<a.nout;j++){
            auto r=a.dst[j];if(r==65)continue;
            if(r>=32&&r<64)b.fast=false;
            auto& last=current[r];if(last){assert(o[last].id!=i&&!o[last].kill);o[last].kill=i;}
            last=u32(o.size());o.push_back({i,0});
        }
        if(i>400000&&a.type==3){
            assert(a.taken==e.taken()&&e.f()==b.fetch&&a.nin>0&&e.kind()==3);
            cond++;miss+=e.miss();cost+=e.cost;
            for(u32 m=0;m<size(policies);m++){
                auto&p=policies[m];
                Cell c{.p=&p,.at=i,.entry=entry,.limit=b.fetch-p.lead,.v=v.data(),.o=o.data()};
                bool yes=true;
                for(int j=0;j<b.nin&&yes;j++)yes=c.visit(b.src[j],0);
                Bucket& z=stats[m][yes?c.maxdepth:LIM+1];
                z.cond++;
                if(e.miss()){
                    z.miss++;z.cost+=e.cost;
                    if(yes){
                        z.straight+=c.straight;
                        z.compact+=c.compact;
                        z.inblock+=c.straight&&c.compact;
                        z.near+=redirect&&i-redirect<=16;
                        z.flag+=a.src[0]==64;
                        z.pairs+=c.l<=2&&c.n<=4&&c.straight&&c.compact;
                    }
                }
            }
        }
        if(a.branch())entry=i+1;
        if(e.miss())redirect=i;
    }
    assert(!rdr.next(a)&&fgetc(stdin)==EOF&&feof(stdin)&&!ferror(stdin));
    assert(cond==strtoull(argv[3],nullptr,10)&&miss==strtoull(argv[4],nullptr,10)&&cost==strtoull(argv[5],nullptr,10));
    cout<<"name,policy,depth,cond,miss,cost,straight,compact,inblock,near,flag,small\n";
    for(u32 m=0;m<size(policies);m++)for(int d=0;d<=LIM+1;d++){
        auto&z=stats[m][d];
        if(z.cond)cout<<argv[2]<<","<<policies[m].name<<","<<d<<","<<z.cond<<","<<z.miss<<","<<z.cost
           <<","<<z.straight<<","<<z.compact<<","<<z.inblock<<","<<z.near<<","<<z.flag<<","<<z.pairs<<"\n";
    }
}
