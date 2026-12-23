#include <algorithm>
#include <iostream>
#include <memory>
#include <sstream>
#include <bit>
#include "trace_reader.h"
#include "../../frontier/trace.hh"
using namespace std;
#define COUNTS(X) X(records) X(pieces) X(load) X(store) X(base) X(pairLoad) X(pairStore) X(crossLoad) X(crossStore) X(pairCross) X(simd) X(multiple) X(multipleLoad) X(high) X(omitted) X(dropReg) X(dropOutput) X(dropLoad) X(dropHigh) X(missing) X(fraction) X(missingBytes) X(self) X(selfMacro) X(selfLoad) X(selfVec) X(selfAlu) X(selfZero) X(stale) X(staleUnique) X(staleLoad) X(zero) X(zeroActual) X(zeroPiece) X(zeroMacro) X(zeroCC) X(diffVal) X(diffLow) X(known) X(knownDiff) X(knownLow) X(selfGprLoad) X(selfGprBase) X(selfVecLoad) X(selfCC) X(selfOther) X(dropVec) X(twoZero) X(malformed) X(staleBranches) X(staleStores) X(duplicate)
struct Totals{
#define F(x) U x=0;
    COUNTS(F)
#undef F
    void show(const char*name,int region){
        cout<<name<<","<<region;
#define F(x) cout<<","<<x;
    COUNTS(F)
#undef F
        cout<<"\n";
    }
};
int main(int argc,char**argv){
    assert(argc>=4);
    int total=atoi(argv[3]),warm=total/3,limit=argc>4?atoi(argv[4]):0,examples=0;
    string focus=getenv("FOCUS")?getenv("FOCUS"):"";
    Source input(argv[1]);Rec r;auto orig=cout.rdbuf();ostringstream chatter;cout.rdbuf(chatter.rdbuf());
    int gold[Regs]{},seen[Regs]{};Val prior[Regs]{},actual[Regs]{};bool fromLoad[Regs]{};
    Totals counters[2];
    {
        TraceReader ref(argv[1]);
        for(int i=1;i<=total;i++){
            assert(input.read(r));
            auto&v=counters[i>warm];v.records++;
            bool load=r.kind==1,st=r.kind==2;
            v.load+=load;v.store+=st;v.base+=r.upd;
            int number=load?r.nout-int(r.upd):st?int(r.nin)-1-int(r.offset):0;
            bool split=(load||st)&&((r.ea&63)+r.size>64);
            v.pairLoad+=load&&number>=2;v.pairStore+=st&&number>=2;
            v.crossLoad+=split&&load;v.crossStore+=split&&st;v.pairCross+=split&&load&&number>=2;
            int regs[Regs]{};bool self=false,stale=false,zero=false,gp=false,sv=false;U covered=0;int lanes=0,vec=0;
            int missingInputs[Regs]{};
            for(int k=0;k<r.nin;k++){
                int x=r.in[k];if(x==65)continue;
                if(gold[x]!=seen[x]){
                    v.stale++;stale=true;v.staleLoad+=fromLoad[x];
                    v.staleBranches+=r.br();v.staleStores+=st;
                    v.known+=seen[x]!=0;v.knownDiff+=seen[x]&&!(prior[x]==actual[x]);v.knownLow+=seen[x]&&prior[x].lo!=actual[x].lo;
                    v.diffVal+=!(prior[x]==actual[x]);v.diffLow+=prior[x].lo!=actual[x].lo;
                }
            }
            v.staleUnique+=stale;
            for(int k=0;k<r.nout;k++){
                int x=r.out[k];bool isVec=x>=32&&x<64;
                vec+=isVec;v.high+=isVec&&r.v[k].hi;
                for(int j=0;j<k;j++)v.duplicate+=x==r.out[j]&&x!=65;
            }
            v.simd+=vec>0;v.multiple+=vec>1;v.multipleLoad+=vec>1&&load;
            do{
                unique_ptr<db_t> p(ref.get_inst());assert(p&&p->pc==r.pc);
                v.pieces++;
                if(p->is_load||p->is_store){
                    assert(p->addr>=r.ea&&p->addr<=r.ea+r.size);
                    covered+=p->size;lanes++;
                }
                bool zeroPiece=false;
                for(auto* src:{&p->A,&p->B,&p->C})if(src->valid){
                    int x=src->log_reg;assert(x<Regs);missingInputs[x]++;
                    if(x==65)continue;
                    if(regs[x]){
                        v.self++;self=true;v.selfLoad+=load;v.selfVec+=x>=32&&x<64;
                        if(load&&x<32){gp=true;v.selfGprLoad++;v.selfGprBase+=src==&p->A;}
                        if(load&&x>=32&&x<64){sv=true;v.selfVecLoad++;}
                        v.selfCC+=x==64;v.selfOther+=!load&&x<32;
                        v.selfAlu+=r.kind==0||r.kind==6||r.kind==7;
                        v.selfZero+=p->A.valid&&p->A.log_reg==65;
                    }
                    if(src!=&p->A&&p->A.valid&&p->A.log_reg==65){
                        zero=true;zeroPiece=true;v.zero++;v.zeroActual+=seen[x]!=0||regs[x]!=0;v.zeroCC+=x==64;
                    }
                }
                v.zeroPiece+=zeroPiece;
                if(p->D.valid&&p->D.log_reg!=65){
                    int x=p->D.log_reg;assert(x<Regs);regs[x]++;
                }
                if(p->is_last_piece)break;
            }while(true);
            v.selfMacro+=self;v.zeroMacro+=zero;
            for(int k=0;k<r.nin;k++)if(!missingInputs[r.in[k]])v.omitted++;
            if(load||st){
                v.fraction+=r.size%lanes!=0;
                if(covered<r.size){v.missing++;v.missingBytes+=r.size-covered;}
            }
            bool drop=false;
            for(int k=0;k<r.nout;k++){
                int x=r.out[k];if(x==65)continue;
                gold[x]=i;fromLoad[x]=load;prior[x]=r.v[k];
                if(!regs[x]){v.dropOutput++;v.dropVec+=x>=32&&x<64;drop=true;}
                if(x>=32&&x<64&&r.v[k].hi!=0&&regs[x]<2)v.dropHigh++;
                if(regs[x]){seen[x]=i;actual[x]=r.v[k];}
            }
            v.twoZero+=drop&&vec==2&&lanes==2;v.malformed+=drop&&vec!=2;v.dropReg+=drop;v.dropLoad+=drop&&load;
            if(limit>0&&examples<limit&&(focus=="gpr"?gp:focus=="vec"?sv:focus=="drop"?drop:focus=="stale"?stale:focus=="base"?bool(r.upd)&&gp:drop||self||zero||stale)){
                cerr<<argv[2]<<" i="<<i<<" pc="<<hex<<r.pc<<dec<<" kind="<<int(r.kind)<<" size="<<int(r.size)<<" baseUpdate="<<int(r.upd)<<" ea="<<hex<<r.ea<<dec<<" drop="<<drop<<" self="<<self<<" zero="<<zero<<" stale="<<stale<<" inputs";
                for(int k=0;k<r.nin;k++)cerr<<" "<<int(r.in[k]);
                cerr<<" dest";
                for(int k=0;k<r.nout;k++)cerr<<" "<<int(r.out[k])<<"/"<<regs[r.out[k]]<<"(hi="<<(r.v[k].hi!=0)<<")";
                cerr<<"\n";examples++;
            }
        }
        assert(!input.read(r));unique_ptr<db_t> end(ref.get_inst());assert(!end);
    }
    cout.rdbuf(orig);
    cout<<"name,region";
#define F(x) cout<<"," #x;
    COUNTS(F)
#undef F
    cout<<"\n";counters[0].show(argv[2],0);counters[1].show(argv[2],1);
}
