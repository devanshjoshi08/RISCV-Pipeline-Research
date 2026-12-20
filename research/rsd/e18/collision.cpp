// Sequential diagnostics, with a pending queue of exactly D branch intervals.
#include <cassert>
#include <cstdint>
#include <vector>
#include <fstream>
#include <iostream>
#include <string>
struct Branch {uint32_t pc,insns; uint8_t y;};
using U=uint32_t;
using B=uint8_t;
void sat(B &v,bool y) {if(y) v+=v<3; else v-=v>0;}
void run(std::string name,const std::vector<Branch>& rows,unsigned mask,unsigned delay) {
    std::vector<B> local(16384,2),choice(16384,1),global((mask&2)?1<<24:1024,2);
    U misses=0, missL=0,missG=0,h=0,wrongChanged=0,disagree=0;
    struct Request {U l,g,c; bool lp,gp,y;};
    std::vector<Request> pending;
    unsigned head=0;
    for (auto &r:rows) {
        U w=r.pc>>2;
        U l=(mask&1)?w:(w&511);
        U g=(mask&2)?(w*1024+h):((w&1023)^h);
        U c=(mask&4)?w:(w&511);
        if(mask==8)c=(w^(w>>9))&511;
        bool a=local[l]>=2,b=global[g]>=2;
        bool dir=choice[c]>=2?b:a;
        misses+=dir!=r.y;missL+=a!=r.y;missG+=b!=r.y;
        disagree+=a!=b;
        h=((h<<1)+r.y)&1023;
        pending.push_back({l,g,c,a,b,bool(r.y)});
        if(pending.size()-head>delay) {
            auto q=pending[head++];
            if(q.lp!=q.gp){
                wrongChanged+=q.lp!=(local[q.l]>=2)||q.gp!=(global[q.g]>=2);
                sat(choice[q.c],q.gp==q.y);
            }
            sat(local[q.l],q.y);sat(global[q.g],q.y);
        }
    }
    std::cout<<name<<","<<mask<<","<<delay<<","<<rows.size()<<","<<misses<<","<<missL<<","<<missG<<","<<disagree<<","<<wrongChanged<<"\n";
}
int main(int argc,char** argv){
    std::cout<<"program,removed,delay,branches,chosen_miss,pc_miss,global_miss,disagreements,stale_serviced_votes\n";
    for(int i=1;i<argc;i++){
        std::ifstream f(argv[i],std::ios::binary);
        std::vector<Branch> rows;
        Branch b{};
        while(f.read((char*)&b,9)){assert(b.pc<65536 && !(b.pc&3) && b.y<2); rows.push_back(b);}
        assert(f.eof() && !rows.empty() && f.gcount()==0);
        std::string p(argv[i]);p=p.substr(p.rfind('/')+1);p.resize(p.size()-3);
        for(auto delay:{0,1,3,6}) for(unsigned mask=0;mask<9;mask++)run(p,rows,mask,delay);
    }
}
