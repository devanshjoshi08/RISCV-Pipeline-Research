// Standalone join of RV32 register values and the existing passive SoomRV ticks.
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <algorithm>
#include <deque>

using U=uint32_t;
struct Trace { U pc,ins,next,rd,value,flags; };
struct Time { U n,rn,ag,addr,sel,wb,ex,err,ret,ra,rb; };
struct Version { U kind,value,wb,rn,n,unique; };
struct Entry { U n,pc,ret,v[2],result,known; };
static Version regfile[32];
static Entry prior[16384];
static U text[16384];
static U filter[5][7]; // total, unknown, no unique late input, excluded writer, short lead, invariant, accepted
static U branch[3][4]; // all, wrong, late wrong x (total, accepted, unique, unique with lead)
static U alu(U fn,U a,U b) {
    U s=b&31;
    switch(fn) {
      case 0: return a&b;
      case 1: return a|b;
      case 2: return a<<s;
      case 3: return a>>s;
      case 4: return U(int32_t(a)>>s);
    }
    assert(false); return 0;
}
static U mask(U fn,U late,U other) {
    if(fn==0)return other;
    if(fn==1)return ~other;
    if(late)return 31;
    return fn==2 ? (~0u>>(other&31)) : (~0u<<(other&31));
}
static bool direction(U w,U a,U b) {
    switch((w>>12)&7){
      case 0:return a==b;
      case 1:return a!=b;
      case 4:return int32_t(a)<int32_t(b);
      case 5:return int32_t(a)>=int32_t(b);
      case 6:return a<b;
      case 7:return a>=b;
    }
    assert(false);return false;
}
int main(int argc,char **argv) {
    assert(argc==2);
    FILE* stream=fopen(argv[1],"rb");assert(stream);
    std::deque<Entry> inflight;
    U n=0,lastRN=0,lastRet=0;
    Trace e;
    while(fread(&e,sizeof(e),1,stdin)){
        n++;
        assert(e.pc<65536 && !(e.pc&3) && e.rd<32);
        U w=e.ins,pc=e.pc,op=w&127;
        U &word=text[pc/4];assert(!word||w==word);word=w;
        if(!e.rd&&op!=99)continue;
        Time t;
        assert(fread(&t,sizeof(t),1,stream)&&t.n==n&&t.rn&&t.rn<=t.ret);
        assert(t.rn>=lastRN&&t.ret>=lastRet);
        lastRN=t.rn;lastRet=t.ret;
        U rn=t.rn,a=(w>>15)&31,b=(w>>20)&31;
        Version v[2]={regfile[a],regfile[b]};
        bool known=(!a||v[0].n)&&(!b||v[1].n);
        if(op==99) {
            assert(!e.rd && t.ex>=rn && t.ex<t.ret);
            if(known)assert(direction(w,v[0].value,v[1].value)==bool(e.flags&2));
            bool accept=false,unique=false,lead=false;
            for(U k:{0u,1u}){
                if(!v[k].unique)continue; // 1 denotes eligible, 2 unique
                accept=true;
                if(v[k].unique==2) {
                    unique=true;
                    if(!known)continue;
                    U end=1+std::max({rn+1,v[k].rn+2,v[1-k].wb});
                    U normal=1+std::max({rn,v[k].wb,v[1-k].wb});
                    lead|=end+2<=std::min(t.ex,normal);
                }
            }
            for(U c=0;c<=t.err+U(t.err&&t.ex>=rn+8);c++){
                auto z=branch[c];z[0]++;z[1]+=accept;z[2]+=unique;z[3]+=lead;
            }
            continue;
        }
        assert(t.wb>=rn&&t.wb<=t.ret);
        U fn=5,sub=(w>>12)&7,type=w>>25;
        if(op==51 && !type)fn=sub==7?0:sub==6?1:sub==1?2:sub==5?3:5;
        if(op==51&&type==32&&sub==5)fn=4;
        U flag=0;
        if(fn<5) {
            assert(((w>>7)&31)==e.rd);
            auto tally=filter[fn];tally[0]++;
            while(!inflight.empty() && inflight.front().ret<rn) {
                auto q=inflight.front();inflight.pop_front();
                prior[q.pc/4]=q;
            }
            Entry current{n,pc,t.ret,{v[0].value,v[1].value},e.value,U(known)};
            inflight.push_back(current);
            if(known)assert(alu(fn,v[0].value,v[1].value)==e.value);
            if(!known)tally[1]++;
            else if((v[0].wb<rn)==(v[1].wb<rn))tally[2]++;
            else {
                U k=v[1].wb>=rn,kind=v[k].kind,x=v[k].value,other=v[1-k].value;
                if(kind!=19&&kind!=23&&kind!=51&&kind!=55)tally[3]++;
                else if(v[k].wb<rn+4)tally[4]++;
                else if((fn==0&&!other)||(fn==1&&!~other)||
                        (fn>=2&&k&&(!other||(fn==4&&!~other))))tally[5]++;
                else {
                    tally[6]++;flag=1;
                    auto old=prior[pc/4];
                    if(old.n)assert(old.ret<rn&&old.pc==pc);
                    U guess=old.v[k],m=mask(fn,k,other);
                    U recompute=k?alu(fn,other,guess):alu(fn,guess,other);
                    bool cert=!((guess^x)&m),hit=recompute==e.value;
                    assert((!cert||hit)&&((fn>=2&&k)||cert==hit));
                    if(old.known&&hit&&guess!=x&&old.result!=e.value)flag=2;
                    // Independent Python validation reads these fields from stdout.
                    U cols[]={n,pc,fn,k,v[k].wb-rn,x,other,e.value,old.known,guess,
                              old.result,recompute,m,flag};
                    assert(fwrite(cols,sizeof(cols),1,stdout)==1);
                }
            }
        }
        regfile[e.rd]={op,e.value,t.wb,rn,n,flag};
    }
    assert(feof(stdin)&&fgetc(stream)==EOF);
    fprintf(stderr,"%u\n",n);
    for(auto &row:filter){for(auto u:row)fprintf(stderr,"%u ",u);fprintf(stderr,"\n");}
    for(auto &row:branch){for(auto u:row)fprintf(stderr,"%u ",u);fprintf(stderr,"\n");}
}
