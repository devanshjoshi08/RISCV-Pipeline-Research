#define BOUNDED
#include "lazy.cpp"
#include <set>
struct Traffic{
 U lines=0,rounds=0,overshoot=0,spec=0,wanted=0,high=0,forced=0,peak=0;
};
using Node=pair<Key,Key>;
static Traffic schedule(const Transcript&t,size_t ef,int k,unsigned slots,bool deferred,bool prefetch,bool hiFirst){
   set<Key> exact,pending;
   set<Node> unknown;
   Traffic a;
   size_t cap=deferred?2*ef:~size_t(0);
   auto cutoff=[&](){return exact.size()<ef?inf:*exact.rbegin();};
   auto add=[&](Key key){
      if(key>cutoff())return;
      exact.insert(key);pending.insert(key);
      if(exact.size()>ef){auto p=*exact.rbegin();exact.erase(p);pending.erase(p);}
   };
   auto clean=[&](){while(!unknown.empty()&&unknown.rbegin()->first>cutoff())unknown.erase(prev(unknown.end()));};
   add(t.steps[0].current);
   for(auto& r:t.steps){
      ensure(!pending.empty()&&*pending.begin()==r.current,"order");pending.erase(r.current);
      size_t head=0;
      for(;;){
         Key limit=deferred&&!pending.empty()?*pending.begin():inf;
         size_t amount=r.discovered.size()-head;
         if(!amount&&(unknown.empty()||unknown.begin()->first>limit))break;
         vector<Key> finish;
         unsigned available=slots;
         size_t ask=hiFirst?min<size_t>({available,amount,cap-unknown.size()}):0;
         while(!unknown.empty()&&available>ask&&(unknown.begin()->first<=limit||unknown.size()+amount>cap)){
            auto item=unknown.begin();a.forced+=item->first>limit;
            finish.push_back(item->second);unknown.erase(item);
            available--;a.wanted++;
         }
         ask=min<size_t>({available,amount,cap-unknown.size()});
         available-=ask;
         unsigned pre=prefetch?min<size_t>(ask,available):0;
         a.spec+=pre;available-=pre;
         vector<Node> possible;
         for(size_t j=0;j<ask;j++){
             auto &p=r.discovered[head++];
             if(j<pre)finish.push_back(p.value);
             else possible.emplace_back(Key{p.bound[k],p.value.second},p.value);
         }
         a.high+=ask;
         for(auto p:finish)add(p);
         clean();
         for(auto p:possible)if(p.first<=cutoff())unknown.insert(p);
         ensure(unknown.size()<=cap,"queue overflow");
         a.peak=max<U>(a.peak,unknown.size());
         ensure(slots>available,"no progress");
         a.lines+=slots-available;a.rounds++;
      }
   }
   ensure(pending.empty()&&exact.size()==t.final.size()&&equal(exact.rbegin(),exact.rend(),t.final.begin()),"final");
   return a;
}
int main(int argc,char**argv){
 ensure(argc>=6,"n q m efc ef...");
 Index ix(atoi(argv[1]),atoi(argv[2]),atoi(argv[3]),atoi(argv[4]));
 Solver model(ix);
 cout<<"dim,n,ef,query,slots,mode,probe,highfirst,heads,lines,rounds,spec,forced,peak\n";
 int k=param("SCHEME",4);
 for(int i=5;i<argc;i++){
    int ef=atoi(argv[i]);int q=0;
    for(auto&row:ix.queries){
      auto t=model.exact(row,ef);
      for(int K:{2,4,8,12,16,24,32}){
        Traffic full;
        for(auto& r:t.steps){unsigned n=r.discovered.size();full.high+=n;full.lines+=2*n;full.rounds+=(2*n+K-1)/K;}
        cout<<dim<<","<<ix.cap<<","<<ef<<","<<q<<","<<K<<",0,0,0,"<<full.high<<","<<full.lines<<","<<full.rounds<<",0,0,0\n";
        for(int mode:{1,2})for(int pref:{0,1})for(int high:{0,1}){
           auto p=schedule(t,ef,k,K,mode==2,pref,high);
           ensure(p.high==full.high,"heads");
           cout<<dim<<","<<ix.cap<<","<<ef<<","<<q<<","<<K<<","<<mode<<","<<pref<<","<<high<<","<<p.high<<","<<p.lines<<","<<p.rounds<<","<<p.spec<<","<<p.forced<<","<<p.peak<<"\n";
        }
      }
      q++;
    }
    cout.flush();
 }
}
