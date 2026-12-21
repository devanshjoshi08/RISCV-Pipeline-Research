#include "../leverage/cone.hpp"
#include <unordered_map>
#include <deque>
struct Token {I load=0,gain=0;};
using Labels=std::array<Token,3>;
std::vector<Labels> tokens(1);
enum Policy {Terminal,Oldest,Longest,Plain,Merge,Quant,Perfect,Count};
using Choices=std::array<I,Count>;
struct Note {I ready;U pc;Choices labels;};
std::deque<Note> studying;
std::unordered_map<U,Choices> lastmiss;
static I service(I n){return v[n].e.ex()-v[n].e.issue();}
static Labels label(I n){
    auto &r=v[n];
    auto &e=r.e;
    Labels out{};
    I src=latest(n);
    // Score the latest input's token, with and without shared dynamic identity.
    for(I k=0;k<3;k++){
        Token t=tokens[src][k];
        I other=e.fetch()+10;
        bool skipped=false;
        for(I s:r.src){
            auto u=tokens[s][k];
            bool share=k&&t.load&&u.load==t.load;
            bool primary=!skipped&&s==src;
            skipped|=primary;
            I t0=v[s].e.ex();
            if(primary||share)t0-=u.gain;
            other=std::max(other,t0);
        }
        assert(e.avail()>=other);
        t.gain=e.avail()-other;
        if(e.load()&&service(n)>4&&service(n)-4>=t.gain)t={n,service(n)-4};
        if(k==2)t.gain=std::min(252u,t.gain&~3u);
        if(!t.gain)t.load=0;
        out[k]=t;
    }
    return out;
}
int main(){
    I last[256]{},arch=0;
    Event e;
    v.reserve(3600000);tokens.reserve(3600000);
    while(fread(&e,sizeof e,1,stdin)){
        I n=v.size();
        bool unknown=false;
        std::array<I,3> src{};
        for(I j=0;j<3;j++)if(e.reg(j)<65){
            src[j]=last[e.reg(j)];unknown|=!src[j];
        }
        v.push_back({e,src,unknown});
        if(e.reg(3)<65)last[e.reg(3)]=n;
        tokens.push_back(label(n));
        arch+=e.end();
        if(e.kind()!=3||!e.cost||e.ex()-e.fetch()<32)continue;
        while(!studying.empty()&&studying.front().ready<e.fetch()){
            auto &a=studying.front();lastmiss[a.pc]=a.labels;studying.pop_front();
        }
        Cone c(n);
        Choices earlier=lastmiss[e.pc],direct{},forecast{};
        std::vector<I> chain;
        for(I p=latest(n);p&&v[p].e.ex()>c.start;p=latest(p)){
            if(!v[p].e.load())continue;
            chain.push_back(p);
            for(int j=0;j<Count;j++)
                if(!forecast[j]&&earlier[j]&&v[earlier[j]].e.pc==v[p].e.pc)forecast[j]=p;
            if(!direct[Terminal])direct[Terminal]=p;
            direct[Oldest]=p;
            if(!direct[Longest]||service(p)>service(direct[Longest]))direct[Longest]=p;
        }
        for(I j=0;j<3;j++)direct[Plain+j]=tokens[n][j].load;
        I best=0;
        for(I p:c.candidate){
            I now=c.saving(Cone::SINGLE,p);
            if(now&&now>=best){direct[Perfect]=p;best=now;}
        }
        if(arch>400000){
            printf("%u,%u,%u",n-1,e.ex()-e.fetch(),I(chain.size()));
            for(int j=0;j<Count;j++){
                I score=direct[j]?c.saving(Cone::SINGLE,direct[j]):0;
                I future=forecast[j]?c.saving(Cone::SINGLE,forecast[j]):0;
                assert(score<=best&&future<=best);
                printf(",%u,%u,%u,%u,%u",score,earlier[j]!=0,forecast[j]!=0,future,
                       I(direct[j]&&forecast[j]==direct[j]));
            }
            for(auto u:tokens[n])printf(",%u",u.gain);
            printf("\n");
        }
        assert(studying.empty()||studying.back().ready<=e.ex());
        studying.push_back({e.ex(),e.pc,direct});
    }
    assert(feof(stdin)&&arch==2400000);
}
