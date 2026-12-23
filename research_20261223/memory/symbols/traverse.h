#pragma once
// Preselected PC instrumentation, exploratory upper screen only.
namespace walk {
using U=uint64_t;
static constexpr U top=0xfffff0d80000ULL;
static const unsigned lag=window_audit::env("W_LAG"),step=window_audit::env("W_STEP"),policy=window_audit::env("W_POLICY"),ways=window_audit::env("W_WAYS");
struct Map {
 struct Line{U key=0,val=0,n=0;};
 Line rows[64]{};
 static unsigned first(U a){
   auto x=(a>>3)^(a>>10)^(a>>17);return (x%(64/ways))*ways;
 }
 Line* find(U a){
    unsigned start=first(a);
    for(unsigned i=start;i<start+ways;i++)if(rows[i].n&&rows[i].key==a)return &rows[i];
    return nullptr;
 }
 void add(U key,U val,U n){
    auto* r=find(key);if(r&&r->n>=n)return;
    if(!r){
       auto i=first(key);r=&rows[i];
       for(unsigned j=i+1;j<i+ways;j++)if(rows[j].n<r->n)r=&rows[j];
    }
    *r={key,val,n};
 }
};
static Map links,ranks,slots;
static U regs[66]{},written[66]{},current=0,seed=0,base=0,seedtime=0;
static int branch=0;
static U nodes[64]{},timeSeen[64]{};
static int keys[64]{},actual[64]{};
enum Action:unsigned {LINK,RANK,SLOT,BASE,START,TRAVERSE};
struct Request {
 U t,n,addr,val,epoch;int slot;Action action;
 bool operator<(const Request& b)const{
    return t!=b.t?t>b.t:n!=b.n?n>b.n:action>b.action;
 }
};
static std::priority_queue<Request> q;
static U events=0,linksSent=0,epochs=0;
static void drain(U now){
 while(!q.empty()&&q.top().t<=now){
    auto v=q.top();q.pop();
    switch(v.action){
    case LINK:links.add(v.addr,v.val,v.n);break;
    case SLOT:slots.add(v.addr,v.val!=0,v.n);break;
    case BASE:base=v.val;break;
    case RANK:
       ranks.add(v.addr,v.val,v.n);
       if(v.epoch==current&&v.slot>=0&&v.slot<64)actual[v.slot]=int(v.val);
       break;
    case START:
       if(v.epoch==current){seed=v.val;seedtime=v.t;q.push({v.t+step,v.n,v.val,0,current,0,TRAVERSE});}
       break;
    case TRAVERSE:{
       if(v.epoch!=current||v.slot>=64)break;
       auto e=links.find(v.addr);
       if(!e)break;
       U ptr=e->val;
       nodes[v.slot]=ptr;timeSeen[v.slot]=v.t+step;
       auto k=ranks.find(ptr);
       keys[v.slot]=k&&k->val<32?int(k->val):-1;linksSent++;
       if(ptr!=seed)q.push({v.t+step,v.n,ptr,0,current,v.slot+1,TRAVERSE});
       break;
    }}
 }
}
static U attempted=0,correct=0,baseline=0,fix=0,harm=0,seen=0,projections=0,valid=0,late=0,actualReady=0,slotKnown=0;
static bool emit=false,answer=false;
static void before(db_t *a,U f,U done,int piece){
   U n=window_audit::macros+1;
   bool measured=n>400000;
   emit=false;
   if((a->pc&~U(65535))==top){
      auto p=a->pc&65535;
      if(p==0xf134&&a->is_store){
          epochs++;current=n;seed=0;branch=0;
          std::fill_n(nodes,64,0);std::fill_n(timeSeen,64,0);std::fill_n(actual,64,-1);std::fill_n(keys,64,-1);
      }
      if(a->is_load||a->is_store){
         // Trace D.value captures true program-order value. Visibility is delayed
         // to completion + lag under the native scheduler.
         int src=a->is_store?(a->C.valid?a->C.log_reg:a->B.log_reg):0;
         U value=a->is_store?(src==65?0:regs[src]):a->D.value;
         bool have=!a->is_store||src==65||written[src];
         auto push=[&](Action kind,U addr,int slot=-1){
             if(have){q.push({done+lag,n,addr,value,current,slot,kind});events++;}
         };
         if(a->size==8){
           if((p==0xf098||p==0xf2b0||p==0xf4b4)&&a->paired_gpr&&!piece)push(LINK,a->addr-24);
           if(p==0xf294||p==0xf100||p==0xf1f8||p==0xf16c)push(LINK,a->addr-24);
           if(p==0xf170||p==0xf1c8||p==0xf48c)push(RANK,a->addr-40,p==0xf170?branch:-1);
           if(p==0xf158||p==0xf1a4||p==0xf23c)push(SLOT,a->addr);
           if(p==0xf174)push(BASE,0);
           if(p==0xf134)push(START,0);
         }
      }
      if(p==0xf184&&is_cond_br(a->insn_class)){
         drain(f);
         seen+=measured;
         int j=branch++;
         if(j>=0&&j<64){
            bool avail=nodes[j]&&timeSeen[j]<=f;
            int k=avail?keys[j]:-1;
            if(measured){projections+=avail;valid+=k>=0;late+=!seed||f<seedtime;actualReady+=actual[j]>=0;}
            if(policy==5)k=actual[j];
            if(k>=0&&k<32){
              auto line=slots.find(base+8*k);
              if(line&&measured)slotKnown++;
              if(policy==1||policy==5){
                 if(line){emit=true;answer=!line->val;}
              }else if(policy==2||policy==3){
                 U mask=0;bool full=true;
                 for(int h=0;h<j;h++){
                    int m=actual[h];
                    if(m<0&&timeSeen[h]&&timeSeen[h]<=f)m=keys[h];
                    if(m<0||m>=32)full=false;else mask+=U(1)<<m;
                 }
                 emit=full||policy==3;answer=!(mask>>k&1);
              }
            }
         }
         if(policy==4){emit=true;answer=a->is_taken;}
         if(measured&&emit){attempted++;correct+=answer==a->is_taken;}
         if(!measured)emit=false;
      }
   }
   if(a->D.valid&&a->D.log_reg!=65){regs[a->D.log_reg]=a->D.value;written[a->D.log_reg]=n;}
}
static void after(db_t*a,bool original){
   if(window_audit::macros<400000||a->pc!=top+0xf184)return;
   bool waswrong=original!=a->is_taken;
   baseline+=waswrong;
   if(emit){fix+=waswrong&&answer==a->is_taken;harm+=!waswrong&&answer!=a->is_taken;}
}
static void report(){
  std::cout<<"WALK";
  for(U x:{epochs,events,linksSent,seen,projections,valid,late,actualReady,slotKnown,attempted,correct,baseline,fix,harm})std::cout<<" "<<x;
  std::cout<<std::endl;
}
}
