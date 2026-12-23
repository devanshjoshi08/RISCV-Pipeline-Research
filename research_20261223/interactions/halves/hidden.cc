#include "hypothesis.hh"
#include <vector>
#include <map>
#include <unordered_map>
#include <iostream>
using namespace std;
struct Counts{
    U events=0,word=0,unaligned=0,overwritten=0,read=0,match=0,known=0,changed=0,rescue=0,newbad=0,slots=0;
    U prev=0,stride=0;
};
struct Cell{
    U value=0,replacement=0;
    bool known=false;
    SourceType hidden=NONE;
};
int main(int argc,char**argv){
    int placebo=argc>=5?atoi(argv[4]):0;
    Source in(argv[1]);Rec r;U reg[66]={},high[66]={},next=0;bool ok[66]={};ok[65]=true;
    int n=0,epoch=0;unordered_map<U,Cell> mem;
    Counts stats[4];
    while(in.read(r)){
        n++;if(r.pc!=next){fill_n(ok,65,false);mem.clear();epoch++;}
        next=r.br()?r.target:r.pc+4;
        auto h=infer(r,reg,ok,high);
        if(h.type!=NONE){
            auto&s=stats[h.type];s.events++;s.stride+=s.prev+64==h.ea;s.prev=h.ea;
            if(h.ea%8)s.unaligned++;
            else for(U x=0;x<h.bytes;x+=8){
                s.word++;auto&a=mem[h.ea+x+placebo*(h.type==SIMD?128:4096)];
                if(a.hidden)stats[a.hidden].overwritten++;
                a.hidden=h.type;a.replacement=x?h.hi:h.lo;
            }
        }
        if(r.kind==1||r.kind==2){
            bool load=r.kind==1;int base=-1;
            if(r.upd&&r.nin)for(int j=0;j<r.nout;j++)if(r.out[j]==r.in[0])base=j;
            int width=load?int(r.nout)-r.upd:int(r.nin)-1-r.offset;
            bool eligible=(!r.upd||base!=-1)&&!((U)r.ea%8)&&(width==1||width==2)&&r.size==8*width;
            U values[2]={};
            if(eligible&&load){
                int q=width;
                for(int j=0;j<r.nout;j++)if(j!=base){
                    eligible&=r.out[j]<31;values[--q]=r.v[j].lo;
                }
            }
            if(eligible&&!load)for(int j=0;j<width;j++){
                int x=r.in[r.nin-1-j];
                eligible&=(x<31||x==65)&&ok[x];values[j]=reg[x];
            }
            if(eligible){
                for(int j=0;j<width;j++){
                    auto&a=mem[r.ea+j*8];U v=values[j];
                    if(a.hidden){
                        auto&s=stats[a.hidden];
                        if(load){
                            s.read++;s.match+=v==a.replacement;s.known+=a.known;
                            s.changed+=a.known&&v!=a.value;
                            s.rescue+=a.known&&v!=a.value&&v==a.replacement;
                            s.newbad+=a.known&&v==a.value&&v!=a.replacement;
                        }else s.overwritten++;
                    }
                    a={v,0,true,NONE};
                }
            }else if(!load){
                for(U x=r.ea&~7ULL;x<r.ea+r.size;x+=8){
                    auto it=mem.find(x);
                    if(it!=mem.end()){if(it->second.hidden)stats[it->second.hidden].overwritten++;mem.erase(it);}
                }
            }
        }
        for(int j=0;j<r.nout;j++)if(r.out[j]!=65){int x=r.out[j];ok[x]=true;reg[x]=r.v[j].lo;high[x]=r.v[j].hi;}
    }
    assert(n==2400000);
    cout<<"name,hypothesis,shift,epochs,events,stride,words,unaligned,overwritten,subsequent_read,match,known_prior,changed,rescued,new_errors\n";
    for(int x=1;x<=3;x++){
        auto&s=stats[x];
        cout<<argv[2]<<","<<kinds[x]<<","<<placebo<<","<<epoch<<","<<s.events<<","<<s.stride<<","<<s.word<<","<<s.unaligned<<","<<s.overwritten<<","<<s.read<<","<<s.match<<","<<s.known<<","<<s.changed<<","<<s.rescue<<","<<s.newbad<<"\n";
    }
}
