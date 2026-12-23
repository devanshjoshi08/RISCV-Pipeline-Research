#pragma once
// Separate speculative timeline for TAGE. All SC inputs, local histories
// and the random generator's active history remain on the native timeline.
namespace scope {
using archive::len;using archive::width;using archive::rot;using archive::D;
struct Symbol {unsigned token,path;};
inline Symbol encode(u64 pc,u64 target,bool y){
    auto v=pc>>2;unsigned a=(v^(v>>2)^(v>>4)^(target>>1)^y)&31;
    unsigned b=(v^(v>>2)^(target>>3))&((1u<<27)-1);
    return {archive::reverse(a),b};
}
struct Fold {
 int tail=0;unsigned path=0;
 archive::State f{};
 void push(Symbol x,array<u8,1024>&ring){
    for(int j=0;j<D;j++){
       unsigned out=ring[(tail+1024-len[j])&1023];
       for(int k=0;k<3;k++){
          auto &v=f[j][k];int w=width[k];v=rot(v,5,w)^x.token^rot(out,5*len[j],w);
       }
    }
    path=((path<<5)^x.path)&((1u<<27)-1);
    ring[(tail++)&1023]=x.token;
 }
};
struct Status{int seen[2]={-1,-1};uint16_t misses=0;};
struct Arm{
 bool live=false;
 u64 origin,join;int start;
 Fold before;
 Symbol actual,fixed;
};
inline const vector<Control>*stream;
inline unordered_map<u64,Status> state;
inline int mode=0,first=0,eligible=0;
inline Fold live;inline array<u8,1024> ring;
inline Arm arm;inline bool skip=false;
inline long triggers=0,hits=0,dropped=0,changes=0,strong=0,one=0,scope_len=0;
inline void observe(u64 uid,bool wrong){
 auto&b=state[stream->at(uid-1).pc];b.misses=uint16_t((b.misses<<1)+wrong);
}
inline void begin(const vector<Control>&trace,int mechanism,int cut){
 stream=&trace;mode=mechanism;first=cut;
}
inline u64 converge(const Status&s,u64 origin,int now){
 if(s.seen[0]<0||s.seen[1]<0)return 0;
 // These dynamic samples and at most 64 following macros are at least
 // 128 macros behind the current point. Each arm stops at recurrence or
 // a nonlocal transfer. A subsequent common control can be any type.
 u64 choices[2][8]{};int count[2]{};
 for(int b=0;b<2;b++){
   int i=s.seen[b];
   for(int k=i+1;k<=i+8&&k<int(stream->size());k++){
      auto &e=stream->at(k);
      if(e.n>stream->at(i).n+64||e.pc==origin)break;
      assert(e.n+128<=now);
      choices[b][count[b]++]=e.pc;
      if(e.type!=COND&&e.type!=JMP)break;
   }
 }
 int best=INT_MAX;u64 answer=0;
 for(int a=0;a<count[0];a++)for(int b=0;b<count[1];b++){
    if(choices[0][a]==choices[1][b]&&a+b<best){best=a+b;answer=choices[0][a];}
 }
 return answer;
}
inline void before(int idx,u64 pc){
 auto&e=stream->at(idx);skip=false;
 if(mode<=1)return;
 bool roi=e.n>=first;
 while(eligible<idx&&stream->at(eligible).n+192<=e.n){
    auto &old=stream->at(eligible);
    if(old.type==COND)state[old.pc].seen[old.taken]=eligible;
    eligible++;
 }
 if(arm.live){
    if(idx-arm.start>8||e.pc==arm.origin)arm.live=false;
    else if(e.pc==arm.join){
       if(roi){hits++;scope_len+=idx-arm.start;one+=idx==arm.start+1;}
       live=arm.before;
       if(mode==3)live.push(arm.fixed,ring);
       if(mode==4)live.push(arm.actual,ring);
       if(roi)dropped+=idx-arm.start-(mode==3||mode==4);
       arm.live=false;
    }else if(e.type!=COND&&e.type!=JMP)arm.live=false;
 }
 if(e.type!=COND)return;
 auto&s=state[e.pc];bool hard=__builtin_popcount(unsigned(s.misses))>=2;
 strong+=hard&&roi;
 if(mode==6){skip=hard;dropped+=roi&&skip;return;}
 if(arm.live||(mode==5&&!hard))return;
 u64 join=converge(s,e.pc,e.n);
 if(!join)return;
 triggers+=roi;
 arm={true,e.pc,join,idx,live,{},encode(pc,pc+4,false)};
}
inline void append(int idx,u64 pc,u64 target,bool taken){
 if(!mode)return;
 Symbol x=encode(pc,target,taken);
 if(arm.live&&idx==arm.start)arm.actual=x;
 if(!skip)live.push(x,ring);
}
inline void use(cbp_hist_t&h,int n){
 if(!mode)return;
 bool changed=h.phist!=live.path;
 if(mode!=7&&mode<9)h.phist=live.path;
 for(int j=0;j<D;j++){
    bool active=mode!=8;
    if(mode==9)active=j>=12&&j%4==0;
    if(mode==10)active=j%2==0;
    if(mode==11)active=j>=18;
    auto inject=[&](auto&v,int w){changed|=v.comp!=live.f[j][w];if(active)v.comp=live.f[j][w];};
    inject(h.ch_i[j+1],0);inject(h.ch_t[0][j+1],1);inject(h.ch_t[1][j+1],2);
 }
 if(mode==1)assert(!changed);
 changes+=changed&&n>=first;
}
}
