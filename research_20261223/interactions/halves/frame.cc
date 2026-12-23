// AAPCS64 check independent of scalar data observations. Only linked,
// aligned frames with a recent call, explicit FP update and matching return.
#include "../../frontier/trace.hh"
#include <algorithm>
#include <iostream>
#include <unordered_map>
using namespace std;
struct Frame{
    U ea=0,fp=0,lr=0;
    int i=0;
    bool desc=false,installed=false,linked=false;
};
struct Count{
    U pushed=0,restored=0,call=0,installed=0,popped=0,closed=0,linked=0,unlinked=0;
};
int main(int argc,char**argv){
    Source src(argv[1]);Rec r;
    int i=0,call=-1000,lastPop=-1000;
    U reg[66]={},expected=0,target=0;
    bool ok[66]={};
    Frame pop{};
    bool popDesc=false;
    unordered_map<U,Frame> active;
    Count c[2][2]={};
    while(src.read(r)){
        i++;
        if(r.pc!=expected){
            active.clear();fill_n(ok,66,false);
            call=lastPop=-1000;
        }
        expected=r.br()?r.target:r.pc+4;
        if(r.kind==9||r.kind==10){call=i;target=r.pc+4;}
        if(r.kind==2){
            for(U a=r.ea&~15ULL;a<r.ea+r.size;a+=16)active.erase(a);
            int n=1+r.offset;
            if(r.size==16&&r.nin==n+2&&!(r.ea&15)&&r.in[0]==31&&
              ((r.in[n]==29&&r.in[n+1]==30)||(r.in[n]==30&&r.in[n+1]==29))){
                bool descending=r.in[n]==30;
                c[descending][0].pushed++;
                if(i-call<=24&&ok[29]&&ok[30]&&reg[30]==target&&reg[29]>r.ea&&reg[29]-r.ea<=1u<<20&&!(reg[29]&15)){
                    c[descending][0].call++;
                    auto t=active.find(reg[29]);
                    bool linked=t!=active.end()&&t->second.installed;
                    active[r.ea]={r.ea,reg[29],reg[30],i,descending,false,linked};
                }
            }
        }
        if(r.kind==1&&r.size==16&&r.nout==2+r.upd&&!(r.ea&15)&&r.nin&&r.in[0]==31){
            int fp=-1,lr=-1;
            for(int j=0;j<r.nout;j++){
                if(r.out[j]==29)fp=j;
                if(r.out[j]==30)lr=j;
            }
            if(fp>=0&&lr>=0){
                bool desc=lr<fp;
                c[0][desc].restored++;
                auto pos=active.find(r.ea);
                if(pos!=active.end()){
                    auto f=pos->second;active.erase(pos);
                    if(f.installed&&r.v[fp].lo==f.fp&&r.v[lr].lo==f.lr){
                        pop=f;lastPop=i;popDesc=desc;c[f.desc][desc].popped++;
                    }
                }
            }
        }
        if(r.kind==11&&i-lastPop<=16&&r.target==pop.lr&&ok[29]&&ok[30]&&reg[29]==pop.fp&&reg[30]==pop.lr){
            Count& x=c[pop.desc][popDesc];
            x.closed++;x.linked+=pop.linked;x.unlinked+=!pop.linked;lastPop=-1000;
        }
        for(int j=0;j<r.nout;j++){
            int k=r.out[j];reg[k]=r.v[j].lo;ok[k]=true;
            if(r.kind==0&&k==29&&r.nin==1&&r.in[0]==31){
                auto pos=active.find(reg[k]);
                if(pos!=active.end()&&!pos->second.installed&&i-pos->second.i<=8){
                    pos->second.installed=true;c[pos->second.desc][0].installed++;
                }
            }
        }
    }
    assert(i==2400000);
    cout<<"name,stp_desc,ldp_desc,stp,ldp,after_call,frame,match,closed,parent,unlinked\n";
    for(int j=0;j<2;j++)for(int k=0;k<2;k++){
        auto&x=c[j][k];
        cout<<argv[2]<<","<<j<<","<<k<<","<<x.pushed<<","<<x.restored<<","<<x.call<<","<<x.installed<<","<<x.popped<<","<<x.closed<<","<<x.linked<<","<<x.unlinked<<"\n";
    }
}
