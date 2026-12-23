#include "score.hh"
#include <chrono>
static constexpr int FULL=0,NORM=1,HALF=2,HEAD=3,ORDER=4,LATE=5;
struct Entry{K tag;U carry;bool operator>(const Entry&o)const{return tag>o.tag;}};
struct Run{K hash=0;U pops=0,reads=0,tails=0,batches=0,maxQ=0;};
template<class T,class Cmp=greater<T>>
struct Heap:vector<T>{
 Cmp cmp{};
 inline void add(T x){this->push_back(x);push_heap(this->begin(),this->end(),cmp);}
 inline T take(){pop_heap(this->begin(),this->end(),cmp);T x=this->back();this->pop_back();return x;}
 inline T first()const{return this->front();}
};
template<int N>static inline void fetch(const B*p){
 for(int offset=0;offset<N;offset+=128)__builtin_prefetch(p+offset,0,3);
}
template<int D>
struct Engine{
 using Data=Corpus<D>;using Q=typename Data::Q;
 const Data&db;
 Heap<K> todo;Heap<K,less<K>>top;
 Heap<Entry> lower;
 vector<U> used;U epoch=0;
 explicit Engine(const Data&v):db(v),used(v.n){
   todo.reserve(v.n);top.reserve(129);lower.reserve(280);
 }
 template<int mode,bool pf,bool checkPath>
 __attribute__((noinline)) Run query(const Q&q,U level){
   Run out;U ef=EF[level];
   todo.clear();top.clear();lower.clear();epoch++;
   K cutoff=INF;
   auto offer=[&](K k){
      if(k>=cutoff)return;
      todo.add(k);
      if(top.size()==ef)top.take();
      top.add(k);if(top.size()==ef)cutoff=top.first();
   };
   auto refine=[&](Entry e){
      U id=U(e.tag);
      U score=db.refine(q,id,e.carry);
      if constexpr(checkPath)check(key(score,id)>=e.tag,"invalid lower bound");
      out.tails++;offer(key(score,id));
   };
   auto drain=[&](K limit){
      Entry buf[8];int n=0;
      while(n<8&&!lower.empty()&&lower.first().tag<=limit){
         Entry e=lower.take();buf[n++]=e;
         if constexpr(pf)fetch<D/2>(db.tail[U(e.tag)].data());
      }
      out.batches++;
      for(int i=0;i<n;i++)refine(buf[i]);
   };
   auto enqueue=[&](Entry e){
      if(lower.size()>=2*ef){
         auto p=remove_if(lower.begin(),lower.end(),[&](Entry x){return x.tag>cutoff;});
         if(p!=lower.end()){lower.erase(p,lower.end());make_heap(lower.begin(),lower.end(),greater<Entry>());}
         else drain(INF);
      }
      if(e.tag<cutoff)lower.add(e);
   };
   U root=q.root;
   if constexpr(mode>=HEAD){
      auto p=db.coarse(q,root);offer(key(db.refine(q,root,p.carry),root));
   }else if constexpr(mode==NORM)offer(key(db.normed(q,root),root));
   else offer(key(db.exact(q,root),root));
   used[root]=epoch;
   while(true){
      K next=todo.empty()?INF:todo.first();
      if constexpr(mode==LATE){
          if(!lower.empty()&&lower.first().tag<=min(next,cutoff)){
             drain(min(next,cutoff));continue;
          }
      }
      if(next>cutoff||todo.empty())break;
      todo.take();
      if constexpr(checkPath){
         auto&ord=q.truth[level].pop;
         check(out.pops<ord.size()&&ord[out.pops]==next,"expansion differs");
      }
      out.pops++;out.hash=out.hash*1895609ull+next;
      const auto&list=db.adj[U(next)];
      U ids[24],n=0;
      for(U j=0;j<list.n;j++){
         U id=list.id[j];
         if(used[id]==epoch)continue;
         used[id]=epoch;ids[n++]=id;
         if constexpr(pf){
            if constexpr(mode>=HEAD)fetch<D/2>(db.large(id));
            else if constexpr(mode==HALF)fetch<D/2>(db.full[id].data());
            else fetch<D>(db.full[id].data());
         }
      }
      out.reads+=n;
      Entry group[24];U count=0;
      for(U j=0;j<n;j++){
         U id=ids[j];
         if constexpr(mode==FULL)offer(key(db.exact(q,id),id));
         else if constexpr(mode==NORM)offer(key(db.normed(q,id),id));
         else if constexpr(mode==HALF){
            auto x=db.full[id].data();auto v=q.v.data();
            U part=Data::template partial<D/2>(v,x);
            if(key(part,id)<cutoff){
               out.tails++;
               U score=part+Data::template partial<D/2>(v+D/2,x+D/2);
               offer(key(score,id));
            }
         }else{
            auto p=db.coarse(q,id);Entry e{key(p.bound,id),p.carry};
            if(e.tag>=cutoff)continue;
            if constexpr(mode==LATE){enqueue(e);out.maxQ=max(out.maxQ,U(lower.size()));}
            else {
               if constexpr(pf)fetch<D/2>(db.tail[id].data());
               if constexpr(mode==HEAD)group[count++]=e;
               else {
                  U at=count++;while(at&&group[at-1]>e){group[at]=group[at-1];at--;}
                  group[at]=e;
               }
            }
         }
      }
      if constexpr(mode==HEAD||mode==ORDER){
         for(U i=0;i<count;i++)if(group[i].tag<cutoff)refine(group[i]);
      }
   }
   if constexpr(checkPath){
      check(out.pops==q.truth[level].pop.size(),"pop count");
      for(K k:q.truth[level].best)check(!top.empty()&&top.take()==k,"beam mismatch");
      check(top.empty(),"beam size");
   }else out.hash=out.hash*33193+top.first();
   return out;
 }
 template<int mode,bool pf,bool test>
 Run run(const vector<U>&indices,U level){
    Run z;
    for(auto i:indices){
       Run r=query<mode,pf,test>(db.qs[i],level);
       z.pops+=r.pops;z.reads+=r.reads;z.tails+=r.tails;z.hash+=r.hash;
       z.batches+=r.batches;z.maxQ=max(z.maxQ,r.maxQ);
    }
    return z;
 }
 template<bool test> Run variant(U arm,const vector<U>&indices,U level){
  #define RUN(M) case M:return run<M,false,test>(indices,level);case M+6:return run<M,true,test>(indices,level);
   switch(arm){RUN(FULL) RUN(NORM) RUN(HALF) RUN(HEAD) RUN(ORDER) RUN(LATE)}
   throw runtime_error("arm");
  #undef RUN
 }
};
template<int D>static void model(U rounds){
 Corpus<D>db;db.verify();Engine<D>search(db);
 vector<U>qs(db.nq);iota(qs.begin(),qs.end(),0);
 for(U l=0;l<3;l++)for(U a=0;a<12;a++)search.template variant<true>(a,qs,l);
 fprintf(stderr,"passed queries=%u mode checks=12 x 3\n",db.nq);
 mt19937 g(10191+D);array<U,12> arms;iota(arms.begin(),arms.end(),0);
 array<U,3> levels={0,1,2};using clock=chrono::steady_clock;
 printf("dim,rep,order,ef,mode,pf,nq,ns,pops,reads,tails,waves,peak,digest\n");
 for(U r=0;r<rounds;r++){
    shuffle(levels.begin(),levels.end(),g);
    for(auto l:levels){
       shuffle(qs.begin(),qs.end(),g);shuffle(arms.begin(),arms.end(),g);
       K hash=0;U order=0;
       for(U a:arms){
          auto start=clock::now();Run z=search.template variant<false>(a,qs,l);
          auto dt=chrono::duration_cast<chrono::nanoseconds>(clock::now()-start).count();
          if(order)check(hash==z.hash,"timed query mismatch");
          hash=z.hash;
          printf("%d,%u,%u,%u,%u,%u,%u,%lld,%u,%u,%u,%u,%u,%llu\n",D,r,order++,EF[l],a%6,a/6,db.nq,(long long)dt,z.pops,z.reads,z.tails,z.batches,z.maxQ,(unsigned long long)z.hash);
       }
       fflush(stdout);
    }
 }
}
int main(int argc,char**argv){
 check(argc==3,"usage: search dim reps");
 if(atoi(argv[1])==128)model<128>(atoi(argv[2]));else model<784>(atoi(argv[2]));
}
