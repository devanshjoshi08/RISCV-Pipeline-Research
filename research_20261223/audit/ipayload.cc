#include "../frontier/cut/model.hh"
#include <unordered_set>
#include <deque>
using namespace std;using namespace cut;
struct Item{int i,ready;U addr;unsigned method;};
struct Code{
 int prev=-10000000,lastPayload=-10000000;deque<Item> items;
};
struct ICache{
 struct Tag{U line=~U(0);int t=0;};array<array<Tag,8>,64> sets{};
 bool miss(U line,int i){
  auto&r=sets[line&63];Tag* victim=&r[0];
  for(auto &z:r){if(z.line==line){z.t=i;return false;}if(z.t<victim->t)victim=&z;}
  *victim={line,i};return true;
 }
};
struct Stats{
 long visits=0,miss=0,seen=0,broad=0,direct=0,relative=0,next=0,ready=0,timely=0,tDirect=0,tRelative=0,tNext=0;
 long timely128=0,tExact=0,tNewPage=0,tCold=0,lastTarget=0,near=0,temporal=0,tExtra=0,tExtraDirect=0,tExtraExact=0;
};
enum Group{ordinary,directTarget,indirectTarget,returns,groups};
int main(int argc,char**argv){
 assert(argc==3);int n=1800000,warm=600000;
 bool intel=string(argv[1]).ends_with(".zstprefix");
 Graph g(n,384,6,10,2);g.read(argv[1],intel,false);
 unordered_map<U,Code> code;
 for(int i=1;i<=n;i++)code.try_emplace(g.recs[i].pc>>6);
 unordered_set<U> pages;
 unordered_map<U,U> lastTarget,nextMiss,nextLine;
 U priorLine=~U(0),priorMiss=~U(0);
 unique_ptr<v2::Stream> x;unique_ptr<Source> a;
 if(intel)x=make_unique<v2::Stream>(argv[1]);else a=make_unique<Source>(argv[1]);
 ICache cache;Stats stats[groups]{};int kind=NONE;bool taken=false;
 long reads=0,cands[3]{},matched[3]{};
 for(int i=1;i<=n;i++){
  U pc=g.recs[i].pc,line=pc>>6;
  auto &u=code.at(line);bool miss=cache.miss(line,i);
  int group=!taken?ordinary:kind==RET?returns:(kind==IJMP||kind==ICALL)?indirectTarget:directTarget;
  U incoming=g.recs[i-1].pc;
  bool pcTarget=taken&&lastTarget.count(incoming)&&lastTarget.at(incoming)==pc;
  bool temporal=(nextMiss.count(priorMiss)&&nextMiss.at(priorMiss)==line)||(nextLine.count(priorLine)&&nextLine.at(priorLine)==line);
  auto recent=[&](U l){auto it=code.find(l);return it!=code.end()&&i-it->second.prev<256;};
  bool neighbor=recent(line-1)||recent(line+1);
  if(i>warm){
   auto&t=stats[group];t.visits++;
   if(miss){
    t.miss++;t.seen+=u.prev>0;t.broad+=i-u.lastPayload<=2048;
    bool raw[3]{},timed[3]{},ready=false,shortly=false,exact=false;
    for(auto&ev:u.items){
     if(i-ev.i>2048)continue;
     assert(ev.i>=u.prev&&ev.i<i);
     int lead=g.times[i].ren-4-ev.ready;
     raw[ev.method]=true;
     ready|=lead>=0;
     if(lead>=12){
      timed[ev.method]=true;shortly|=i-ev.i<=128;exact|=ev.addr==pc&&ev.method!=2;
     }
    }
    t.direct+=raw[0];t.relative+=raw[1];t.next+=raw[2];t.ready+=ready;
    t.tDirect+=timed[0];t.tRelative+=timed[1];t.tNext+=timed[2];
    bool ok=timed[0]||timed[1]||timed[2];
    t.timely+=ok;t.timely128+=shortly;t.tExact+=exact;t.tNewPage+=ok&&!pages.count(pc>>12);t.tCold+=ok&&u.prev<=0;
    t.lastTarget+=pcTarget;t.near+=neighbor;t.temporal+=temporal;
    bool extra=!pcTarget&&!neighbor&&!temporal;
    t.tExtra+=ok&&extra;t.tExtraDirect+=timed[0]&&extra;t.tExtraExact+=exact&&extra;
   }
  }
  u.prev=i;u.items.clear();
  if(taken)lastTarget[incoming]=pc;
  if(miss){if(i>1)nextMiss[priorMiss]=line;priorMiss=line;}
  if(line!=priorLine){if(i>1)nextLine[priorLine]=line;priorLine=line;}
  pages.insert(pc>>12);
  auto emit=[&](U target,unsigned method){
   if(i>warm)cands[method]++;
   auto it=code.find(target>>6);if(it==code.end())return;
   if(i>warm)matched[method]++;
   auto&v=it->second;v.lastPayload=i;
   while(!v.items.empty()&&v.items.front().i+2048<i)v.items.pop_front();
   v.items.push_back({i,g.times[i].done+1,target,method});
  };
  auto offer=[&](U val,U ea,int width){
    if(width==8||width==4){emit(val,0);emit(val+64,2);}
    if(width>=4){
     U off=U(int64_t(int32_t(val)));
     emit(pc+off,1);emit(ea+off,1);
    }
  };
  if(intel){
   auto &rec=x->next();assert(rec.pc()==pc);
   kind=(rec.bytes[121]&1)?rec.bytes[120]:NONE;
   taken=kind!=NONE&&(kind==COND||kind==OTHER?bool(rec.bytes[9]):true);
   if(rec.address(0)&&kind!=RET){
    reads+=i>warm;
    int w=rec.size(0);assert(w>=1&&w<=64);
    for(int j=0;j+4<=w;j+=8)offer(rec.read(128+j,min(8,w-j)),rec.address(0)+j,min(8,w-j));
   }
  }else{
   Rec rec;assert(a->read(rec)&&rec.pc==pc);
   static constexpr Type kinds[]={NONE,NONE,NONE,COND,JMP,IJMP,NONE,NONE,NONE,CALL,ICALL,RET};
   kind=kinds[rec.kind];taken=rec.taken;
   if(rec.kind==1){
    reads+=i>warm;
    int num=rec.nout-rec.upd;
    if(num>0){
     int width=rec.size/num;
     int offset=0;
     for(int j=0;j<rec.nout;j++){
      if(rec.upd&&rec.nin&&rec.out[j]==rec.in[0])continue;
      if(rec.out[j]<31&&(width==4||width==8))offer(width==4?U(uint32_t(rec.v[j].lo)):rec.v[j].lo,rec.ea+offset,width);
      offset+=width;
     }
    }
   }
  }
 }
 for(int k=0;k<groups;k++){
  auto&t=stats[k];cout<<argv[2]<<','<<intel<<','<<k;
  for(long v:{t.visits,t.miss,t.seen,t.broad,t.direct,t.relative,t.next,t.ready,t.timely,t.tDirect,t.tRelative,t.tNext,t.timely128,t.tExact,t.tNewPage,t.tCold,t.lastTarget,t.near,t.temporal,t.tExtra,t.tExtraDirect,t.tExtraExact,reads,cands[0],cands[1],cands[2],matched[0],matched[1],matched[2]})cout<<','<<v;
  cout<<'\n';
 }
}
