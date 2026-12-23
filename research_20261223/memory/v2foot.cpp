// Logical byte demand in a cache-line residency (no timing claims).
// Count completed measured residencies separately from right-censored tails.
#include "v2reader.h"
#include <bit>
#include <memory>
#include <unordered_map>
#include <iostream>
using namespace std;
struct Version {
    u64 known=0;
    u8 value[64]{};
};
struct Span {
    u64 tag=~0ULL,read=0,write=0,need=0,known=0,changed=0,ever_changed=0;
    bool first_store=false;
    int begin=0,last=0;
    u8 original[64]{};
};
u64 spread(u64 x,int width){
   u64 g=0;
   for(int p=0;p<64;p+=width){
      u64 bits=width==64?~0ULL:(((1ULL<<width)-1)<<p);
      if(x&bits)g|=bits;
   }
   return g;
}
struct Report{
#define FS(F) F(lines) F(trigger_load) F(trigger_store) F(hasread) F(dirty) F(whole_write) F(whole_nofetch) F(no_read) F(no_prior_read) F(touch) F(read) F(need) F(nonmerge) F(write) F(write_all) F(own) F(own_after_ld) F(own_after_st) F(own_dirty_full) F(no_prior_read_but_read) F(known_original) F(known_bytes) F(changed) F(written_bytes) F(need_bytes) F(restore_bytes) F(silent_bytes) F(silent_lines) F(restore_lines) F(restore_sector) F(silent_sector) F(value_gaps) F(first_touch_load_holes)
#define D(k) long long k=0;
   FS(D)
   static void header(){
      cout<<"trace,kb,sector,open";
#define H(k) cout<<"," #k;
      FS(H)
      cout<<"\n";
   }
   void emit(string name,int kb,int sector,int tail)const{
      cout<<name<<","<<kb<<","<<sector<<","<<tail;
#define P(k) cout<<","<<k;
      FS(P)
      cout<<endl;
   }
   void close(const Span& a,int width,bool values){
       lines++;trigger_load+=!a.first_store;trigger_store+=a.first_store;
       hasread+=!!a.read;dirty+=!!a.write;
       whole_write+=a.write==~0ULL;whole_nofetch+=a.write==~0ULL&&!a.need;
       no_read+=!a.read;no_prior_read+=!a.need;
       u64 r=spread(a.read,width),n=spread(a.need,width),w=spread(a.write,width);
       u64 partial=w&spread(~a.write,width),full=w&~partial;
       auto units=[&](u64 mask){return popcount(mask)/width;};
       touch+=units(r|w);read+=units(r);need+=units(n);nonmerge+=units(n|partial);
       write+=units(w);write_all+=units(full);
       own+=units(r&~n);own_after_ld+=a.first_store?0:units(r&~n);
       own_after_st+=a.first_store?units(r&~n):0;
       own_dirty_full+=units(r&~n&full);no_prior_read_but_read+=!n&&r;
       written_bytes+=popcount(a.write);need_bytes+=popcount(a.need);
       first_touch_load_holes+=!a.first_store&&r!=~0ULL;
       if(values){
          known_original+=a.write&&!(a.write&~a.known);
          known_bytes+=popcount(a.write&a.known);
          changed+=popcount(a.changed);
          restore_bytes+=popcount(a.ever_changed&~a.changed);
          silent_bytes+=popcount((a.known&a.write)&~a.ever_changed);
          bool silent=a.write&&!(a.write&~a.known)&&!a.changed;
          silent_lines+=silent;restore_lines+=silent&&a.ever_changed;
          u64 changed_w=spread((a.write&~a.known)|a.changed,width);
          u64 was_changed=spread(a.ever_changed,width);
          silent_sector+=units(w&~changed_w);restore_sector+=units(w&~changed_w&was_changed);
       }
   }
};
struct Track {
    int kb,ways,sets,skip;
    bool values;
    vector<Span> lines;
    unordered_map<u64,Version> past;
    Report out[2][4]{};
    Track(int size,int w,int skip,bool values):kb(size),ways(w),sets(size*1024/64/w),skip(skip),values(values),lines(sets*ways){}
    void close(const Span& a,int tail){
       if(a.begin<=skip)return;
       for(int j=0;j<4;j++)out[tail][j].close(a,8<<j,values);
    }
    void access(int n,u64 ea,int bytes,bool st,const u8* val){
       while(bytes){
          int off=ea&63,len=min(bytes,64-off);u64 tag=ea>>6;
          u64 mask=len==64?~0ULL:(((1ULL<<len)-1)<<off);
          int base=(tag%sets)*ways,v=base;
          for(int j=base;j<base+ways;j++){
             if(lines[j].tag==tag){v=j;break;}
             if(lines[j].last<lines[v].last)v=j;
          }
          auto& l=lines[v];
          if(l.tag!=tag){
             close(l,0);l={};l.tag=tag;l.begin=n;l.first_store=st;
          }
          l.last=n;
          if(values){
             auto& old=past[tag];
             for(int j=0;j<len;j++){
                int b=off+j;u64 bit=1ULL<<b;
                if(!(l.write&bit)&&!(l.known&bit)&&((old.known&bit)||!st)){
                   l.original[b]=(old.known&bit)?old.value[b]:val[j];l.known|=bit;
                }
                if(!st&&(old.known&bit)&&old.value[b]!=val[j]){
                   for(int h=0;h<4;h++)out[0][h].value_gaps++;
                   l.known&=~bit;
                }
                if(st&&(l.known&bit)){
                   if(l.original[b]==val[j])l.changed&=~bit;
                   else {l.changed|=bit;l.ever_changed|=bit;}
                }
                old.known|=bit;old.value[b]=val[j];
             }
             val+=len;
          }
          if(st)l.write|=mask;
          else {l.need|=mask&~l.write;l.read|=mask;}
          ea+=len;bytes-=len;
       }
    }
};
int main(int argc,char**argv)try{
    require(argc>=4,"v2foot SKIP END id=trace ...");
    int skip=stoi(argv[1]),end=stoi(argv[2]);Report::header();
    for(int i=3;i<argc;i++){
       string arg=argv[i];size_t pos=arg.find('=');string file=arg.substr(pos+1);
       bool arm=file.ends_with(".gz");
       Track t1(48,12,skip,!arm),t2(256,8,skip,!arm);
       auto touch=[&](int n,u64 ea,int width,bool st,const u8* val){
          require(width>=1&&width<=64,"unsupported size");
          t1.access(n,ea,width,st,val);t2.access(n,ea,width,st,val);
       };
       if(arm){
          Reader reader(file);Inst a;
          for(int n=1;n<=end;n++){
             require(reader.next(a),"short cbp");if(a.load()||a.store())touch(n,a.ea,a.size,a.store(),nullptr);
          }
       }else{
          V2Reader reader(file);
          int got=reader.scan(end,[&](int n,const V2& a){
             require(!a.ld[1]&&!a.sto[1],"multiple ops");
             if(a.ld[0])touch(n,a.ld[0],a.lsize[0],false,a.lval[0]);
             if(a.sto[0])touch(n,a.sto[0],a.ssize[0],true,a.sval[0]);
          });
          require(got==end,"short v2");
       }
       for(auto* t:{&t1,&t2}){
          for(auto& x:t->lines)t->close(x,1);
          for(int tail=0;tail<2;tail++)for(int j=0;j<4;j++)t->out[tail][j].emit(arg.substr(0,pos),t->kb,8<<j,tail);
       }
    }
    return 0;
}catch(exception&e){cerr<<e.what()<<endl;return 1;}
