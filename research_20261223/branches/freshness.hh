// Diagnostic for training using the two former hit locations with an owner
// equality guard, but without checking for newly matching different entries.
namespace owner {
inline unsigned long evicted=0,priorlower=0,replaced=0,newtag=0,mainbank=0;
inline unsigned long more=0,prediction=0,confidence=0,authority=0,altdir=0,bindiff=0;
inline bool occupied(){
    auto&x=study::current;
    for(int k:{0,1})if(x.pos[k]!=~0u&&gtable[1][x.pos[k]].tag!=x.owner_tag[k])return false;
    return true;
}
inline void compare(){
    if(!retire||!watch)return;
    if(!occupied()){evicted++;return;}
    auto&x=study::current;
    if(study::both&&x.extra){priorlower++;return;}
    bool h=bool(ticket.bank[0]),a=bool(ticket.bank[1]);
    bool hh=HitBank!=int(ticket.bank[0])||(h&&HitAssoc!=int(ticket.slot[0]&1));
    bool ah=AltBank!=int(ticket.bank[1])||(a&&AltAssoc!=int(ticket.slot[1]&1));
    int base=BIM;
    int head=h?gtable[1][x.pos[0]].ctr:base;
    int alt=a?gtable[1][x.pos[1]].ctr:base;
    int hc=abs(2*head+1)>1?head:(abs(2*alt+1)>1?alt:base);
    bool mh=(abs(2*head+1)>>1)!=TAGECONF;
    bool mp=(head>=0)!=LongestMatchPred;
    bool ma=(alt>=0)!=alttaken,mc=(hc>=0)!=HCpred;
    bool low=!hh&&!ah&&mc;
    if(!hh&&!ah&&!low)assert(!mp&&!ma&&!mh&&!mc);
    replaced+=hh||ah||low;newtag+=hh||ah;mainbank+=hh;more+=low;
    prediction+=mp;confidence+=mh;authority+=mc;altdir+=ma;bindiff+=mp||ma||mc||mh;
}
inline void print(){
    for(auto x:{evicted,priorlower,replaced,newtag,mainbank,more,prediction,confidence,authority,altdir,bindiff})printf(",%lu",x);
}
}
