#include <cassert>
#include "../frontend/edges.h"
#include <zlib.h>
using namespace std;
struct Record{u64 pc;u8 branch,taken,d[2],s[4];u64 dst[2],src[4];};
static_assert(sizeof(Record)==64);
struct RAS{
 u64 stack[32]{};unsigned top=0;
 void call(u64 pc){stack[top++&31]=pc;}
 bool hit(u64 target){u64 pc=stack[--top&31];return pc&&target>pc&&target-pc<=15;}
};
static bool kernel(u64 x){return x>>63;}
using I=long long;
#define FIELDS(F) F(n) F(other) F(candidate) F(candidate_core) F(candidate_ext) F(candidate_read) F(verified) F(unique) F(mismatch) F(verified_core) F(verified_ext) F(known) F(known_verify) F(other_verify) F(rets) F(raw_err) F(core_err) F(ext_err) F(core_gain) F(core_hurt) F(user_err) F(near) F(single) F(stacker) F(missing_pc) F(redirect) F(candidate_diverse) F(core_indirect) F(exact) F(kernel_err)
struct Stats{
#define DECL(x) I x=0;
 FIELDS(DECL)
};
struct Write{u64 pc;u32 id;int kind,policy;bool read;};
struct Site{I count=0,watch=0,bad=0,proof=0;unordered_set<u64> targets;};
int main(int argc,char**argv){
 assert(argc==6);
 auto edges=read_edges(argv[1]);
 int count=atoi(argv[3]),start=count/3;gzFile fp=gzopen(argv[2],"rb");assert(fp);gzbuffer(fp,1<<20);
 Stats q;unordered_map<u64,Write> stores;unordered_map<u64,Site> calls;
 unordered_map<u64,unordered_set<u64>> ret_targets;
 unordered_map<u64,I> errors;
 RAS raw,core,ext;int late=-9999;
 u64 most_recent_call=0,second=0;
 u32 p=0;
 for(int i=0;i<count;i++){
    Record r;assert(gzread(fp,&r,sizeof(r))==sizeof(r));
    auto edge=p<edges.size()&&edges[p].id==u32(i)?&edges[p++]:nullptr;
    if(edge){assert(r.pc==edge->pc);if(edge->broken||kernel(r.pc)!=kernel(edge->next))late=i;}
    int kind=edge?edge->kind:NONE;
    bool ret=kind==RET,call=kind==CALL||kind==ICALL,roi=i>=start;
    bool candidate=edge&&!call&&!ret&&edge->taken;
    bool reads_sp=find(r.s,r.s+4,6)!=r.s+4;
    int policy=call?1:candidate&&reads_sp&&r.dst[0]&&r.branch?(kind==OTHER?2:3):0;
    bool signature=r.d[0]==26&&!r.d[1]&&r.s[0]==102&&r.s[1]==103&&r.s[2]==106&&r.s[3]==6;
    if(roi){
       q.n+=bool(edge);q.other+=kind==OTHER;
       q.candidate+=policy>=2;q.candidate_core+=policy==2;q.candidate_ext+=policy==3;
       q.exact+=policy==2&&signature;q.known+=call;q.core_indirect+=kind==ICALL;
    }
    if(call){raw.call(r.pc);core.call(r.pc);ext.call(r.pc);}
    if(policy>=2){
       if(policy==2)core.call(r.pc);
       ext.call(r.pc);
       auto&site=calls[r.pc];site.count+=roi;site.targets.insert(edge->next);
    }
    if(ret){
       auto dst=edge->next;bool a=raw.hit(dst),b=core.hit(dst),c=ext.hit(dst);
       ret_targets[r.pc].insert(dst);
       if(roi){
          q.rets++;q.raw_err+=!a;q.core_err+=!b;q.ext_err+=!c;
          q.core_gain+=!a&&b;q.core_hurt+=a&&!b;
          if(!b){
             q.user_err+=!kernel(r.pc);q.kernel_err+=kernel(r.pc);
             q.near+=i-late<512;errors[r.pc]++;
          }
       }
       for(auto addr:r.src){
          if(!addr)continue;
          auto find=stores.find(addr);
          if(find==stores.end())continue;
          auto&w=find->second;
          bool legal=dst>w.pc&&dst-w.pc<=15;
          if(w.policy>=2){
             if(roi){
                q.candidate_read++;q.verified+=legal;q.mismatch+=!legal;
                q.unique+=legal&&!w.read&&w.id>=u32(start);
                q.verified_core+=legal&&w.policy==2;q.verified_ext+=legal&&w.policy==3;
                auto&site=calls[w.pc];site.watch++;site.proof+=legal;site.bad+=!legal;
             }
          }else if(w.policy==1&&roi){
             q.known_verify+=legal;
             if(!b){
               q.stacker+=legal;
               // Stable nested call and short return to a distinct target.
               q.redirect+=!legal&&i-w.id<8;
             }
          }else if(roi){q.other_verify+=legal;q.missing_pc+=!b&&legal;}
          w.read=true;break;
       }
    }
    for(auto addr:r.dst)if(addr)stores[addr]={r.pc,u32(i),kind,policy,false};
 }
 assert(p==edges.size());gzclose(fp);
 for(auto item:errors)q.single+=item.second*(ret_targets[item.first].size()==1);
 FILE*out=fopen(argv[5],"a");assert(out);
 for(auto&[pc,s]:calls){
    if(s.targets.size()>1)q.candidate_diverse+=s.count;
    if(s.count)fprintf(out,"%s,0x%llx,%lld,%zu,%lld,%lld,%lld\n",argv[4],(unsigned long long)pc,s.count,s.targets.size(),s.watch,s.proof,s.bad);
 }
 fclose(out);
 cout<<"case";
#define LABEL(x) cout<<"," #x;
 FIELDS(LABEL)
 cout<<'\n'<<argv[4];
#define ITEM(x) cout<<","<<q.x;
 FIELDS(ITEM)
 cout<<'\n';
}
