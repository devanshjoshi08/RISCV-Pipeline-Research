// Streaming dependency reconstruction on the unchanged RV32IM timing and retire pair.
#include <array>
#include <algorithm>
#include <deque>
#include <cstdio>
#include <cstdint>
#include <cassert>
using U=uint32_t;
using I=int32_t;
struct E {U pc,ins,next,rd,val,flags;};
struct T {U n,rn,ag,addr,sel,wb,ex,err,ret,a,b;};
struct V {U n,pc,rd,val,wb,rn,ins,ag,baseWB;};
struct In {V a,b;};
static In ring[33];
static V reg[32];
static U words[16384];
static bool arithmetic(U ins) {
    U op=ins&127;
    return op==19 || op==23 || op==55 || (op==51 && (ins>>25==0||ins>>25==32));
}
static U eval(U w,U pc,U a,U b){
    U op=w&127,fn=(w>>12)&7;
    if(op==55)return w&~4095u;
    if(op==23)return pc+(w&~4095u);
    if(op==19)b=U(I(w)>>20);
    switch(fn){
        case 0:return op==51&&(w>>30&1)?a-b:a+b;
        case 1:return a<<(b&31);
        case 2:return I(a)<I(b);
        case 3:return a<b;
        case 4:return a^b;
        case 5:return w>>30&1?U(I(a)>>(b&31)):a>>(b&31);
        case 6:return a|b;
        case 7:return a&b;
    }
    assert(false);return 0;
}
static bool direction(U ins,U a,U b){
    switch((ins>>12)&7){
        case 0:return a==b;
        case 1:return a!=b;
        case 4:return I(a)<I(b);
        case 5:return I(a)>=I(b);
        case 6:return a<b;
        case 7:return a>=b;
    }
    assert(false);return false;
}
// Node IDs 1..4, distinct external versions 5..10, zero ID is x0.
using Sig=std::array<U,32>;
struct Slice{
    Sig key{};
    V op[4]{},edge[6]{};
    U cnt=0,num=0,edgeWB=0,edgeLoad=0,hidden=0;
    U launch=0;
    U id(V v){
        if(!v.rd)return 0;
        for(U i=0;i<cnt;i++)if(v.n==op[i].n)return 1+i;
        for(U i=0;i<num;i++)if(v.n==edge[i].n&&v.rd==edge[i].rd)return 5+i;
        assert(num<6);
        edge[num]=v;
        key[16+2*num]=v.rd;
        key[17+2*num]=v.pc+1;
        edgeWB=std::max(edgeWB,v.wb);
        if((v.ins&127)==3)edgeLoad=std::max(edgeLoad,v.wb);
        hidden+=reg[v.rd].n!=v.n;
        return 5+num++;
    }
    Slice(In root,U n,U rn){
        V todo[10]={root.a,root.b};U len=2;
        // Newest first. Every dependency of an included node is older.
        for(;cnt<4;cnt++){
            V v{};
            for(U j=0;j<len;j++){
                V x=todo[j];
                if(x.n>v.n&&n-x.n<=32&&arithmetic(x.ins)&&(cnt==0||x.n<op[cnt-1].n))v=x;
            }
            if(!v.n)break;
            op[cnt]=v;
            auto in=ring[v.n%33];
            assert(eval(v.ins,v.pc,in.a.val,in.b.val)==v.val);
            todo[len++]=in.a;
            todo[len++]=in.b;
        }
        launch=cnt?op[cnt-1].rn:rn;
        key[0]=id(root.a);
        key[1]=id(root.b);
        for(U j=0;j<cnt;j++){
            auto q=ring[op[j].n%33];
            key[2+j*3]=op[j].pc+1;
            key[3+j*3]=id(q.a);
            key[4+j*3]=id(q.b);
            assert((!key[3+j*3]||key[3+j*3]>j+1)&&(!key[4+j*3]||key[4+j*3]>j+1));
        }
        key[28]=cnt;key[29]=num;
    }
    U result(U rn,bool fixed=false,U substitute=6,U when=0) const{
        U t[11]{};t[0]=rn+1;
        for(U j=0;j<num;j++)t[5+j]=fixed?rn+1:std::max(rn+1,j==substitute?when:edge[j].wb);
        for(U j=cnt;j>0;j--){
            const auto a=key[3+(j-1)*3],b=key[4+(j-1)*3];
            t[j]=std::max(t[a],t[b])+1;
        }
        return std::max(t[key[0]],t[key[1]])+1;
    }
};
struct Hist{Sig last{},older{};};
static Hist table[16384];
struct Pending{U pc,ret;Sig sig;};
int main(int argc,char**argv){
    assert(argc==3);
    FILE* ticks=fopen(argv[1],"rb"),*miss=fopen(argv[2],"r");assert(ticks&&miss);
    std::deque<Pending> pending;
    for(U i=0;i<32;i++)reg[i].rd=i;
    E e;U n=0,cond=0,wrong=0,ord=0,mpc=0,mret=0,direct=0,attempt=0,match=0,late=0,recognized=0;
    U lastRN=0,lastRet=0,wait=0,noData=0;
    auto step=[&](){return fscanf(miss,"%u %u %u",&ord,&mpc,&mret);};int ix=step();
    while(fread(&e,sizeof(e),1,stdin)){
        n++;
        assert(e.pc%4==0&&e.pc<65536&&e.rd<32);
        auto& w=words[e.pc/4];assert(!w||w==e.ins);w=e.ins;
        U op=w&127;V a=reg[(w>>15)&31],b=reg[(w>>20)&31];
        T t{};
        if(e.rd||op==99){
            assert(fread(&t,sizeof(t),1,ticks)==1&&t.n==n&&t.rn&&t.ret>=t.rn);
            assert(lastRN<=t.rn&&lastRet<=t.ret);lastRN=t.rn;lastRet=t.ret;
        }
        bool err=ix==3&&n==ord+1;
        if(err){assert(op==99&&mpc==e.pc&&mret==t.ret);wrong++;ix=step();}
        if(op==99){
            assert(!e.rd&&err==t.err&&t.ex<t.ret&&t.ex>=t.rn+3);
            assert(direction(w,a.val,b.val)==bool(e.flags&2));
            cond++;
            auto load=[](V u){return (u.ins&127)==3;};
            bool d32=(load(a)&&n-a.n<=32)||(load(b)&&n-b.n<=32);
            bool ld=load(a)||load(b);
            direct+=d32;
            const U wb=std::max(a.wb,b.wb),ready=std::max(t.rn,wb);
            assert(ready<=t.ex);
            U ticksLate=t.ex-t.rn;
            late+=ticksLate>=8;
            U floor=std::max({t.rn+3,a.wb+load(a),b.wb+load(b)});
            assert(floor<=t.ex);
            wait+=t.ex-floor;noData+=ready-t.rn;
            while(!pending.empty()&&pending.front().ret<t.rn){
                auto& p=pending.front();auto& h=table[p.pc/4];
                h.older=h.last;h.last=p.sig;pending.pop_front();
            }
            Slice s({a,b},n,t.rn);
            auto& h=table[e.pc/4];
            bool learned=h.last==h.older&&h.last[28]&&h.last[29]<=3;
            bool repeats=learned&&h.last==s.key;
            attempt+=learned;match+=repeats;
            recognized+=repeats&&!ld;
            bool fresh=(arithmetic(a.ins)&&a.wb>t.rn)||(arithmetic(b.ins)&&b.wb>t.rn);
            if(err){
                U lateN=0,lateL=0,idx=6;
                for(U j=0;j<s.num;j++)if(s.edge[j].wb>t.rn){
                    lateN++;
                    if((s.edge[j].ins&127)==3){lateL++;idx=j;}
                }
                V loadV{};
                if(lateN==1&&lateL==1)loadV=s.edge[idx];
                else idx=6;
                auto advance=[&](U from){
                    if(idx==6)return s.result(t.rn);
                    U advanceAG=std::max(from+1,loadV.baseWB)+1;
                    U advanceWB=std::min(loadV.wb,advanceAG+(loadV.wb-loadV.ag));
                    return s.result(t.rn,false,idx,advanceWB);
                };
                printf("%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,",
                    n,e.pc,t.rn,t.ex,t.ret,wb,ld,d32,t.a&&t.b,floor,s.cnt,s.num,
                    s.result(t.rn,true)-t.rn-2,s.edgeWB,s.edgeLoad,s.hidden,learned,repeats,fresh,
                    s.result(t.rn),s.launch,s.result(s.launch));
                printf("%u,%u,%u,%u,%u,%u,%u,%u\n",lateN,lateL,loadV.rn,loadV.baseWB,loadV.ag,
                    advance(t.rn),advance(loadV.rn),s.result(t.rn,false,idx,t.rn));

            }
            pending.push_back({e.pc,t.ret,s.key});
        }
        if(e.rd){
            assert(t.wb>=t.rn&&t.wb<=t.ret);
            if(op==19)b=reg[0];
            if(op==23||op==55)a=b=reg[0];
            if(arithmetic(w))assert(eval(w,e.pc,a.val,b.val)==e.val);
            ring[n%33]={a,b};
            if(op==3)assert(t.ag>t.rn&&t.sel>=t.ag&&t.sel+1==t.wb);
            reg[e.rd]={n,e.pc,e.rd,e.val,t.wb,t.rn,w,t.ag,a.wb};
        }
    }
    assert(feof(stdin)&&fgetc(ticks)==EOF&&ix==EOF);
    fprintf(stderr,"%u %u %u %u %u %u %u %u %u %u\n",n,cond,wrong,direct,attempt,match,late,recognized,wait,noData);
}
