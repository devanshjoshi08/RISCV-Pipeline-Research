// Exploratory offline screen, not predictive results. Operands are observed after execution.
#include "trace.hh"
#include <algorithm>
#include <unordered_map>
#include <vector>
#include <iostream>
using namespace std;
struct Site {
    U vs[4]{}, ea=0;
    U oldreg[32]{};
    U oldok=0;
    int n=0;
};
struct Counts {
    int n=0,lv=0,str=0,last4=0,addr=0,alias=0,areg=0,other=0,v0=0,mem=0;
    int dyn=0,ae=0,ar=0,ar16=0,rr=0,val16=0,unique=0,uniqmiss=0;
};
int main(int argc,char**argv){
    assert(argc==4);
    Source f(argv[1]);Rec r;
    unordered_map<U,Site> sites;
    unordered_map<U,U> mav;
    U reg[32]{}, ok=0,seq=0,war=stoull(argv[3]);
    U recent[32]{};
    int idx=0,loads=0,all=0,uninit=0,gaps=0,known=0,noops=0;
    U expected=0;
    Counts c[4]{};
    while(f.read(r)){
        ++seq;
        if(expected&&expected!=r.pc){gaps++;ok=0;}
        expected=r.target;
        if(seq>war){
            all++;loads+=r.kind==1;
            if(!r.nout && !r.br() && r.kind!=2)noops++;
            bool miss=false;for(int i=0;i<r.nin;++i)if(r.in[i]<32 && !(ok>>r.in[i]&1))miss=true;
            uninit+=miss;
        }
        if(r.scalarload()){
            Site&s=sites[r.pc];
            U v=r.v[0].lo;
            bool ready=s.n>=4;
            if(seq>war&&ready){
                auto&x=c[__builtin_ctz(r.size)]; x.n++;known++;
                bool l=v==s.vs[0], st=v-s.vs[0]==s.vs[0]-s.vs[1], l4=find(s.vs,s.vs+4,v)!=s.vs+4;
                bool sameaddr=mav.count(r.ea)&&mav[r.ea]==v;
                bool ae=r.ea-s.ea==v-s.vs[0], ar=false,rr=false,ar16=false;
                for(int regid=0;regid<32;++regid)if(ok>>regid&1){
                    rr|=reg[regid]==v;
                    if(s.oldok>>regid&1 && reg[regid]-s.oldreg[regid]==v-s.vs[0]){
                        ar=true;
                        ar16|=v-reg[regid]<32768 || reg[regid]-v<=32768;
                    }
                }
                bool val16=find(recent,recent+32,v)!=recent+32;
                x.lv+=l;x.str+=st&&!l;x.last4+=l4&&!l&&!st;x.addr+=ae&&!st&&!l;
                x.areg+=ar&&!ae&&!st&&!l;x.alias+=rr&&!l&&!st&&!l4;x.mem+=sameaddr&&!l&&!st&&!l4;
                x.v0+=!v;
                if(!l4&&!st&&!sameaddr&&v){
                    x.dyn++;x.ae+=ae;x.ar+=ar;x.ar16+=ar16;x.rr+=rr;x.val16+=val16;
                    x.unique+=ar&&!val16&&!ae;
                    x.uniqmiss+=ar16&&!val16&&!ae;
                }
            }
            for(int j=3;j>0;--j)s.vs[j]=s.vs[j-1];
            s.vs[0]=v;s.n++;s.ea=r.ea;
            memcpy(s.oldreg,reg,sizeof reg);s.oldok=ok;
            mav[r.ea]=v;
        }
        for(int i=0;i<r.nout;i++)if(r.out[i]<32){
            int d=r.out[i];ok|=1ULL<<d;reg[d]=r.v[i].lo;recent[(idx++)%32]=reg[d];
        }
    }
    for(int j=0;j<4;j++){
        auto&x=c[j];
        cout<<argv[2]<<','<<seq<<','<<all<<','<<loads<<','<<known<<','<<sites.size()<<','<<gaps<<','<<uninit<<','<<noops<<','<<(1<<j)
            <<','<<x.n<<','<<x.lv<<','<<x.str<<','<<x.last4<<','<<x.addr<<','<<x.alias<<','<<x.areg<<','<<x.mem<<','<<x.v0
            <<','<<x.dyn<<','<<x.ae<<','<<x.ar<<','<<x.ar16<<','<<x.rr<<','<<x.val16<<','<<x.unique<<','<<x.uniqmiss<<'\n';
    }
}
