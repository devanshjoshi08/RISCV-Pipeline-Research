#pragma once
// Independent cache allocation and forward timing replay over Frontier's register/redirect graph.
// 0 demand-load only, 1 instantaneous store install, 2 asynchronous write allocate.
// 3 same as 2 with exact last writers; 4 additionally allows exact full coverage during RFO.
#include "../frontier/cut/model.hh"
using namespace cut;
struct Rows {
 struct Tag {U line=~U(0);int stamp=0,src=0;};
 vector<array<Tag,8>> ways;
 Rows(int kb):ways(2*kb){}
 int hit(U line,int n){
   auto& row=ways[line&(ways.size()-1)];
   for(auto& t:row)if(t.line==line){t.stamp=n;return t.src;}
   return -1;
 }
 void install(U line,int n,int src){
    auto& row=ways[line&(ways.size()-1)];
    auto& t=*min_element(row.begin(),row.end(),[](auto& a,auto& b){return a.stamp<b.stamp;});
    t={line,n,src};
 }
};
struct Replay{
 struct Mem{
    U address=0,store_addr=0;
    int latest=0,begin=0,limit=0,oldest=0,fill=0,store_fill=0;
    B read=0,write=0,service=0,store_service=0;
    bool skip=false;
 };
 Graph& g;int n,warm;
 vector<Time> t;
 vector<int> resp,producers;
 vector<Mem> m;
 Replay(Graph&g,int warm):g(g),n(g.n),warm(warm),t(n+1),resp(2*(n+1)),m(n+1){}
 void ingest(string file){
    unordered_map<U,int> stored;
    unordered_map<U,array<int,64>> writer;
    auto visit=[&](int i,U ld,int w,U st,int s){
        if(!ld&&!st)return;
        
        auto& x=m[i];x.address=ld?ld:st;x.store_addr=st;
        x.read=ld?w:0;x.write=st?s:0;
        if(ld){
           U line=ld>>6;x.latest=stored[line];assert(x.latest==g.recs[i].store);
           x.begin=producers.size();x.oldest=i;
           int prev=0;
           for(int j=0;j<w;j++){
             auto it=writer.find((ld+j)>>6);
             int p=it==writer.end()?0:it->second[(ld+j)&63];
             x.oldest=min(x.oldest,p);
             if(p&&p!=prev)producers.push_back(p);
             prev=p;
           }
           x.limit=producers.size();
        }
        if(st){
           stored[st>>6]=i;
           for(int j=0;j<s;j++)writer[(st+j)>>6][(st+j)&63]=i;
        }
    };
    if(file.ends_with(".gz")){
       Source f(file.c_str());Rec r;
       for(int i=1;i<=n;i++){
          if(!f.read(r))throw runtime_error("short cbp");
          assert(g.recs[i].pc==r.pc);
          visit(i,r.kind==1?r.ea:0,r.size,r.kind==2?r.ea:0,r.size);
       }
    }else{
       v2::Stream f(file.c_str());
       for(int i=1;i<=n;i++){
          auto&r=f.next();assert(g.recs[i].pc==r.pc()&&!r.address(1)&&!r.address(5));
          visit(i,r.address(0),r.size(0),r.address(4),r.size(4));
       }
    }
 }
 void model(string id,int mode){
    Rows a(32),b(512),c(8192);
    int l1=0,l2=0,dram=0,stmiss=0,stdeep=0,from_write=0,canforward=0,no_overlap=0,split=0;
    for(int i=1;i<=n;i++){
       auto& x=m[i];if(!x.read&&(!x.write||!mode))continue;
       auto access=[&](U address,bool store,B& service,int& origin){
          U line=address>>6;int src=store&&mode==1?0:2*i+int(store);
          int response=a.hit(line,i);service=4;
          if(response<0){
             a.install(line,i,src);service=13;
             response=b.hit(line,i);
             if(response<0){
                b.install(line,i,src);service=42;
                response=c.hit(line,i);
                if(response<0){c.install(line,i,src);service=170;}
             }
          }
          origin=max(response,0);
       };
       if(x.read)access(x.address,false,x.service,x.fill);
       if(x.write&&mode&&(!x.read||(x.address>>6)!=(x.store_addr>>6)))access(x.store_addr,true,x.store_service,x.store_fill);
       if(!mode){assert(x.service==g.recs[i].lat&&x.fill==2*g.recs[i].fill);}
       bool from=x.read&&(x.fill&1);
       x.skip=from&&x.oldest>=x.fill/2&&((x.address&63)+x.read<=64);
       if(i<=warm)continue;
       if(x.read){
          l1+=x.service>4;l2+=x.service>13;dram+=x.service>42;from_write+=from;canforward+=x.skip;
          no_overlap+=x.latest&&x.begin==x.limit;split+=(x.address&63)+x.read>64;
       }
       stmiss+=x.store_service>4;stdeep+=x.store_service>42;
    }
    int schedule[4]{},held=0,helddeep=0,chain=0;
    for(int policy=0;policy<4;policy++){
       int gate=0;
       for(int i=1;i<=n;i++){
          auto& r=g.recs[i];auto& x=m[i];
          int ren=t[i-1].ren;
          if(i>6)ren=max(ren,t[i-6].ren+1);
          if(i>384)ren=max(ren,t[i-384].ret+1);
          if(g.recs[i-1].miss){ren=max(ren,t[i-1].done+10);gate=i;}
          int issue=ren+2;
          for(int j=0;j<r.parents;j++)issue=max(issue,t[r.producer[j]].done);
          int done=issue+(x.read?x.service:r.lat);
          if(x.read){
             if(i>warm&&policy&&x.service>4){
                 int start=0;
                 if(policy==2)start=t[i-384].ren;
                 if(policy==3)start=max(t[i-1024].ren,gate==i?ren:t[gate].ren);
                 done=max(issue+4,start+x.service);
             }
             if(mode>=3){
                for(int q=x.begin;q<x.limit;q++)done=max(done,t[producers[q]].done+1);
             }else if(x.latest)done=max(done,t[x.latest].done+1);
             if(x.fill&&!(mode==4&&x.skip)){
                if(!policy&&i>warm&&resp[x.fill]>done&&(x.fill&1)){
                   held++;helddeep+=m[x.fill/2].store_service>42;
                }
                done=max(done,resp[x.fill]);
             }
             resp[2*i]=done;
          }
          if(mode>=2&&x.write&&x.store_service>4){
             int request=done-int(!x.read)+x.store_service;
             if(!policy&&i>warm&&resp[x.store_fill]>request)chain++;
             resp[2*i+1]=max(request,resp[x.store_fill]);
          }
          int ret=max(t[i-1].ret,done);
          if(i>6)ret=max(ret,t[i-6].ret+1);
          t[i]={ren,done,ret};
          if(!mode&&!policy)assert(ren==g.times[i].ren&&done==g.times[i].done&&ret==g.times[i].ret);
       }
       schedule[policy]=t[n].ret-t[warm].ret;
    }
    for(int k=1;k<4;k++)assert(schedule[k]>=schedule[1]&&schedule[k]<=schedule[0]);
    cout<<id<<","<<mode<<","<<l1<<","<<l2<<","<<dram<<","<<stmiss<<","<<stdeep<<","<<from_write<<","<<canforward<<","<<no_overlap
      <<","<<split<<","<<held<<","<<helddeep<<","<<chain;
    for(int d:schedule)cout<<","<<d;
    cout<<endl;
 }
};
