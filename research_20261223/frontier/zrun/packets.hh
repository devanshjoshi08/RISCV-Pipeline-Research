#pragma once
struct Copy {U to,run,d;};
struct Window{
 U head,end;
 vector<Copy> items;
 Window(U h,U e):head(h),end(e){}
 void note(U x,U m,U d){items.push_back({x-head,m,d});}
};
vector<Window> stripe_log;
struct Group {
 U start,end,prefix,cursor;
 U overlap=0;
};
struct Slot {
 vector<U> queue;
 U read=0,head=0;
 U last=0,task=~0u;
};
struct Counter {
 U64 cycles=0,attempt=0,failed=0,critical=0,padded=0,scan=0,tagbits=0,ready=0,spent=0,holes=0;
};
Counter model(const Window& w,U shift,U lanes,U test_delay,U rule,U depth){
 const U P=1<<shift,cap=w.end-w.head,n=(cap+P-1)>>shift;
 const auto& jobs=w.items;
 vector<Group> g(n);
 vector<Slot> fleet(lanes);
 Counter stats;
 Bytes busy(cap);
 for(U i=0;i<n;i++)g[i]={i*P,min(cap,(i+1)*P),min(cap,(i+1)*P),~0u,false};
 for(U i=0;i<jobs.size();i++){
  auto e=jobs[i];fill_n(busy.data()+e.to,e.run,1);U own=e.to>>shift;
  if(g[own].cursor==~0u){g[own].prefix=e.to;g[own].cursor=i;fleet[own%lanes].queue.push_back(own);}
  for(U j=own+1;j<=(e.to+e.run-1)>>shift;j++){assert(!g[j].overlap);g[j].overlap=min(g[j].end,e.to+e.run);}
  stats.spent+=(e.run+15)/16;
 }
 stats.tagbits=n*(2*shift+2); // per packet prefix offset, complete, crossing bit
 stats.scan=(n*((P+191)/192)+lanes-1)/lanes;
 U done=0,t=0;
 while(done<jobs.size()){
  // Complete all finished reads first. Frontier values are public only
  // after data writes. A continuation covers every crossed packet.
  for(auto& f:fleet)if(f.task!=~0u&&f.last==t){
   U p=f.task;f.task=~0u;auto& a=g[p];auto e=jobs[a.cursor];done++;fill_n(busy.data()+e.to,e.run,0);
   for(U j=p+1;j<=(e.to+e.run-1)>>shift;j++){assert(g[j].overlap);g[j].overlap=false;}
   if(++a.cursor==jobs.size()||(jobs[a.cursor].to>>shift)!=p){
    a.prefix=a.end;assert(f.queue[f.read]==p);
    while(f.head<f.queue.size()&&g[f.queue[f.head]].prefix==g[f.queue[f.head]].end)f.head++;
    f.read=f.head;
   }else{
    a.prefix=jobs[a.cursor].to;

   }
  }
  if(done==jobs.size())break;
  for(auto& f:fleet){
   if(f.head==f.queue.size()||f.last>t)continue;
   U limit=min(U(f.queue.size()),f.head+depth);
   while(g[f.queue[f.read]].prefix==g[f.queue[f.read]].end)f.read=f.read+1==limit?f.head:f.read+1;
   U p=f.queue[f.read];auto& a=g[p];auto e=jobs[a.cursor];assert(e.to==a.prefix);
   bool wait=rule==0&&a.overlap;
   int x=int(e.to)-int(e.d),upto=x+int(min(e.run,e.d));
   if(rule&&a.overlap&&upto>int(a.start)&&x<int(a.overlap))wait=true;
   if(!wait&&upto>0){
    for(U j=U(max(x,0))>>shift;j<p&&int(j*P)<upto;j++){
     if((g[j].overlap&&x<int(g[j].overlap))||g[j].prefix<min(U(upto),g[j].end)){wait=true;break;}
    }
   }
   stats.attempt++;
   if(wait){
    stats.failed++;f.last=t+test_delay;
    f.read=f.read+1==limit?f.head:f.read+1;
   }else{
    for(int q=max(x,0);q<upto;q++)assert(!busy[q]);
    f.task=p;f.last=t+(e.run+15)/16;
   }
  }
  ++t;
  assert(t<5000000u);
 }
 stats.cycles=t;return stats;
}
