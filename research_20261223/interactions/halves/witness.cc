// Recover order from independently recorded scalar memory operations, never
// from the architectural simulator's decomposition into pieces.
#include "hypothesis.hh"
#include <vector>
#include <map>
#include <unordered_map>
#include <tuple>
#include <algorithm>
#include <iostream>
using namespace std;
using W=uint32_t;
struct M{
    U pc,ea,value[2]{};
    W i;
    int epoch;
    B size,payload=0;
    bool load,known=false,wb;
};
struct Count{
    U possible=0,covered=0,match[4]={},low=0,high=0,dual=0,dualRev=0,dualAsc=0,dualBad=0;
    U firstAsc=0,firstBad=0;
    void update(int bits,W id,int seen){
        possible++;if(!seen)return;
        covered++;match[bits]++;low+=seen&1;high+=(seen>>1)&1;
        if(seen==3){dual++;dualRev+=bits==2;dualAsc+=bits==1;dualBad+=!bits;}
        if(!firstAsc&&bits==1)firstAsc=id;
        if(!firstBad&&bits==0)firstBad=id;
    }
};
struct Entry{W read=0,write=0;};
inline bool gp(int x){return x<31||x==65;}
int main(int argc,char**argv){
    Source in(argv[1]);Rec r;
    vector<M> mem(1);mem.reserve(1200000);
    U reg[66]={},next=0,high[66]={};bool good[66]={};good[65]=true;
    W n=0;int epoch=0;
    bool enabled=getenv("INFER");
    while(in.read(r)){
        n++;
        if(r.pc!=next){epoch++;fill_n(good,65,false);}
        next=r.br()?r.target:r.pc+4;
        if(enabled){
            auto h=infer(r,reg,good,high);
            if(h.type!=NONE&&(h.type!=ZERO_PAGE||!getenv("NO_KERNEL")))for(U x=0;x<h.bytes;x+=8){
                M m{.pc=r.pc,.ea=h.ea+x,.i=n,.epoch=epoch,.size=8,.payload=1,.load=false,.known=true,.wb=false};
                m.value[0]=x?h.hi:h.lo;mem.push_back(m);
            }
        }
        if(r.kind==1||r.kind==2){
            M m{.pc=r.pc,.ea=r.ea,.i=n,.epoch=epoch,.size=r.size,.load=r.kind==1,.wb=bool(r.upd)};
            bool ok=true;int base=-1;
            if(r.upd){
                for(int j=0;j<r.nout;j++)if(r.out[j]<32&&r.nin&&r.out[j]==r.in[0]){ok&=base<0;base=j;}
                ok&=base>=0;
            }
            if(m.load){
                for(int j=0;j<r.nout;j++)if(j!=base){
                    ok&=r.out[j]<31;
                    if(m.payload<2)m.value[m.payload]=r.v[j].lo;
                    m.payload++;
                }
            }else{
                ok&=r.nout==r.upd;
                for(int j=1+r.offset;j<r.nin;j++){
                    int x=r.in[j];ok&=gp(x)&&good[x];
                    if(m.payload<2)m.value[m.payload]=reg[x];
                    m.payload++;
                }
            }
            m.known=ok&&(m.payload==1||m.payload==2)&&
                (m.size==4*m.payload||m.size==8*m.payload)&&!(m.ea%4);
            if(m.known&&m.size==4*m.payload)for(U&v:m.value)v&=UINT32_MAX;
            mem.push_back(m);
        }
        for(int j=0;j<r.nout;j++)if(r.out[j]!=65){
            good[r.out[j]]=true;reg[r.out[j]]=r.v[j].lo;high[r.out[j]]=r.v[j].hi;
        }
    }
    assert(n==2400000);
    using Key=tuple<string,int,bool,U>;
    map<Key,Count> totals;
    for(bool forward:{false,true}){
        unordered_map<U,Entry> index;int current=-1;
        for(W s=1;s<mem.size();s++){
            W i=forward?s:W(mem.size())-s;auto&m=mem[i];
            if(current!=m.epoch){current=m.epoch;index.clear();}
            if(m.known&&m.payload==2&&(!forward||m.load)){
                int width=m.size/2;
                for(bool write:{false,true}){
                    if(write&&!forward)continue;
                    int bits=3,seen=0;
                    for(int side=0;side<2;side++){
                        U address=m.ea+width*side;
                        auto get=[&](U v){auto it=index.find(v>>2);return it==index.end()?0u:(write?it->second.write:it->second.read);};
                        W q=get(address);
                        if(!q||(width==8&&get(address+4)!=q))continue;
                        auto&z=mem[q];
                        if(!z.known||z.payload!=1||z.size!=width||z.ea!=address)continue;
                        assert(z.load!=write&&z.epoch==current);
                        seen|=1<<side;
                        if(z.value[0]!=m.value[side])bits&=2;
                        if(z.value[0]!=m.value[1-side])bits&=1;
                    }
                    string label=forward?(write?"scalarStore_pairLoad":"scalarLoad_pairLoad"):(m.load?"pairLoad_scalarLoad":"pairStore_scalarLoad");
                    totals[{label,width,m.wb,0}].update(bits,m.i,seen);
                    if(seen)totals[{label,width,m.wb,m.pc}].update(bits,m.i,seen);
                }
            }
            if(!m.load||(m.known&&m.payload==1)){
                for(U x=(m.ea>>2);x<=((m.ea+m.size-1)>>2);x++){
                    auto&t=index[x];
                    if(!m.load)t={0,i};else t.read=i;
                }
            }
        }
    }
    cout<<"name,stream,width,writeback,pc,pairs,observed,bad,ascending,descending,tie,low,high,dual,dualDesc,dualAsc,dualBad,firstAsc,firstBad\n";
    if(totals.empty())totals[{"pairLoad_scalarLoad",8,false,0}]={};
    for(auto&[k,v]:totals){
        auto&[label,width,wb,pc]=k;if(pc&&!(v.match[0]||v.match[1]||getenv("SITES")))continue;
        cout<<argv[2]<<","<<label<<","<<width<<","<<wb<<","<<hex<<pc<<dec<<","<<v.possible<<","<<v.covered;
        for(U x:v.match)cout<<","<<x;
        cout<<","<<v.low<<","<<v.high<<","<<v.dual<<","<<v.dualRev<<","<<v.dualAsc<<","<<v.dualBad<<","<<v.firstAsc<<","<<v.firstBad<<"\n";
    }
}
