// Offline fallback causes when two latest ready SQ IDs per 8B offset fail.
// Input time order from memory/v2events. Age is position among all stores.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <vector>
#include <map>
using namespace std;
using U=uint64_t;
using Id=unsigned;
struct E{Id id,ready,retire,data,size,wr;U addr,pc;};
static_assert(sizeof(E)==40);
struct Counts{
#define FIELDS(F) F(loads) F(fail) F(fragments) F(slow) F(partial) F(noOlder) F(alias) F(behind) F(twoYounger) F(lateOld) F(firstPrior) F(apAll) F(apPrefix) F(apPred) F(apPow2) F(apShort) F(ap1) F(k3) F(k4) F(k8) F(k16) F(samePC) F(sameAddr) F(sameWithin) F(hot) F(youngDist) F(maxYounger) F(dropped) F(olderThanBound)
#define DEF(a) long a=0;
FIELDS(DEF)
static void header(){
 cout<<"trace,pc,tail";
#define PRINT(a) cout<<"," #a;
FIELDS(PRINT)
cout<<'\n';}
void report(string name,U pc,int tail){
 cout<<name<<",0x"<<hex<<pc<<dec<<","<<tail;
#define SHOW(a) cout<<","<<a;
FIELDS(SHOW)
cout<<'\n';}
};
int main(int argc,char**argv){
    assert(argc==4);Id warm=atoi(argv[2]),tail=atoi(argv[3]);vector<E>ops,st(1);
    E s;
    while(fread(&s,1,sizeof s,stdin)==sizeof s){ops.push_back(s);if(s.wr)st.push_back(s);}
    sort(st.begin(),st.end(),[](auto a,auto b){return a.id<b.id;});
    vector<Id> pos(st.back().id+1);
    for(Id i=1;i<st.size();i++)pos[st[i].id]=i;
    auto t=[&](Id n)->Id{return (lower_bound(st.begin(),st.end(),n,[](auto x,Id id){return x.id<id;})-st.begin())-1;};
    map<U,Counts> tally;
    array<vector<Id>,512> rows;
    Id f=0;
    for(auto&e:ops){
        while(f+1<st.size()&&st[f+1].retire+tail<e.ready)f++;
        if(!e.wr&&e.id<=warm)continue;
        bool bad=false;
        auto&z=tally[e.pc];auto&g=tally[0];
        Id age=e.wr?pos[e.id]:t(e.id);
        for(U b=e.addr;b<e.addr+e.size;){
            U en=min(e.addr+e.size,(b/8+1)*8);
            auto&q=rows[(b/8)%512];while(!q.empty()&&q.back()<=f)q.pop_back();
            if(e.wr){q.insert(lower_bound(q.begin(),q.end(),age,greater<>()),age);b=en;continue;}
            g.fragments++;z.fragments++;
            Id n=q.size(),j=0;while(j<n&&q[j]>age)j++;
            Id h=j;while(h<n&&(st[q[h]].addr>=en||st[q[h]].addr+st[q[h]].size<=b))h++;
            bool match=h<n,part=match&&(st[q[h]].addr>b||st[q[h]].addr+st[q[h]].size<en);
            if((h<2&&!part)||(n<=2&&!part)){b=en;continue;}
            bad=true;
            int d=n>=2?int(q[0]-q[1]):0;
            bool ap=true,prefix=true,pc=true,addr=true;
            for(Id i=1;i<n;i++){
                if(q[i-1]-q[i]!=unsigned(d)){ap=false;if(i<=h)prefix=false;}
                pc&=st[q[i]].pc==st[q[0]].pc;
                addr&=st[q[i]].addr==st[q[0]].addr;
            }
            int pred=(n&&d)?int(q[0])-max(0,(int(q[0])-int(age)+d-1)/d)*d:0;
            for(auto*a:{&g,&z}){
                a->slow++;a->partial+=part;
                if(part)continue;
                a->noOlder+=j==n;a->alias+=j<n&&!match;a->behind+=match;
                a->twoYounger+=j>=2;a->lateOld+=j==0;a->firstPrior+=match&&h==j;
                a->samePC+=pc;a->sameAddr+=addr;a->sameWithin+=match&&st[q[h]].pc==st[q[0]].pc;
                a->hot+=n>5;a->youngDist+=j;a->maxYounger=max<long>(a->maxYounger,j);
                a->apAll+=ap;a->apPrefix+=match&&prefix;a->apPred+=match&&pred==int(q[h]);
                a->apPow2+=match&&prefix&&!(d&(d-1));a->apShort+=match&&prefix&&d<=8;
                a->ap1+=match&&prefix&&d==1;a->k3+=n<=3||h<3;a->k4+=n<=4||h<4;
                a->k8+=n<=8||h<8;a->k16+=n<=16||h<16;a->dropped+=q[2]-f;a->olderThanBound+=q[2]<=age;
            }
            b=en;
        }
        if(!e.wr){z.loads++;g.loads++;z.fail+=bad;g.fail+=bad;}
    }
    if(string(argv[1])=="header")Counts::header();
    else for(auto&[pc,c]:tally)if(!pc||c.slow>=75)c.report(argv[1],pc,tail);
}
