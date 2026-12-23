#pragma once
// This file is included after the reference. MINHIST=6, low bank 2 is enabled.
// Only two six-bit suffixes are consumed by the short recovery.
namespace brief {
struct Suffix {unsigned char dir,path;};
struct Stats {int match=0,write=0,busy=0,avoid=0,total=0;};
inline Stats stats;
template<class B> Suffix capture(B&bp){
    static_assert(MINHIST==6&&LOGG==11&&TBITS==10&&NBANKLOW==10);
    auto& h=bp.active_hist;
    assert(!NOSKIP[1]&&NOSKIP[2]&&m[1]==6&&m[2]==6);
    unsigned dir=h.ch_i[1].comp;
    assert(dir<64&&dir==h.ch_t[0][1].comp&&dir==h.ch_t[1][1].comp);
    return {(u8)dir,(u8)(h.phist&63)};
}
struct Address {unsigned tag,idx;};
inline Address locate(u64 pc,Suffix s){
    unsigned tag=(pc^s.dir^(s.dir<<1))&1023;
    unsigned row=((pc^(pc>>11)^s.dir^(s.path<<1))&2047)^tag;
    return {tag,row+2048*unsigned((pc^s.path)%10)};
}
template<class B> void check(B&bp,u64 pc,Suffix s){
    auto a=locate(pc,s);auto&h=bp.active_hist;
    unsigned y=0;
    for(unsigned i=0;i<6;i++)y|=(unsigned(h.ghist[(h.ptghist+i)&(HISTBUFFERLENGTH-1)])<<i);
    assert(y==s.dir);
    bp.Tagepred(pc,h);
    assert(bp.GTAG[2]==a.tag&&bp.GI[2]==int(a.idx));
}
template<class B> void repair(B&bp,u64 pc,Suffix s,int mode,bool roi){
    // 0 one bank. 1 same plus increment base. 2 require weak victim.
    // 3 ignore path and direction (negative control). 4 base force word only.
    // 5 increment tag if matched only. 6 initialize base to weak T on a negative.
    Stats ignored;auto&z=roi?stats:ignored;z.total++;
    if(mode==1||mode==4||mode==6){
        bp.BI=(pc^(pc>>2))&((1<<LOGB)-1);bool positive=bp.getbim();
        if(mode==4){btable[bp.BI].pred=1;return;}
        if(mode==6&&!positive){
           btable[bp.BI].pred=1;btable[bp.BI>>HYSTSHIFT].hyst=0;return;
        }
        bp.baseupdate(true);if(mode==6)return;
    }
    if(mode==3)s={0,0};
    auto a=locate(pc,s);auto&v=gtable[2][a.idx];
    if(v.tag==a.tag){bp.ctrupdate(v.ctr,true,CWIDTH);z.match++;return;}
    if(mode==5||v.u){z.busy++;return;}
    if(mode==2&&abs(2*v.ctr+1)>3){z.avoid++;return;}
    v.tag=a.tag;v.ctr=0;v.u=0;z.write++;
}
}
