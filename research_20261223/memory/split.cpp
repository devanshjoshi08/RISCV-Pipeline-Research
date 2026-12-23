// CBP25 only. Detect false load-data / store-data -> base-register timing.
#include "writemodel.hh"
struct Mask {B usesBase=0,writesBase=0,storeData=0,update=0;};
struct Point {int done=0,val=0,base=0,earlyBase=0,addr=0,data=0,addrDone=0;};
struct Split {
 Graph&g;Replay&raw;int n,warm,ld=0,st=0,edge=0;
 vector<Mask> tags;vector<Point> end;
 Split(Graph&g,Replay&raw,string file):g(g),raw(raw),n(g.n),warm(raw.warm),tags(n+1),end(n+1){
     Source f(file.c_str());Rec r;int who[66]{},base[66]{};
     for(int i=1;i<=n;i++){
        auto& z=tags[i];auto&v=g.recs[i];
        if(!f.read(r))throw runtime_error("short CBP25");
        assert(v.pc==r.pc);
        int b=-1;
        if(r.upd){
           for(int j=0;j<r.nout;j++)if(r.out[j]<32&&find(r.in,r.in+r.nin,r.out[j])!=r.in+r.nin){
              assert(b<0);b=r.out[j];
           }
           assert(b>=0||r.kind==2);z.update=b>=0;
           if(i>warm&&b>=0){ld+=r.kind==1;st+=r.kind==2;}
        }
        int k=0;
        for(int j=0;j<r.nin;j++)if(int p=who[r.in[j]]){
            int reg=r.in[j];assert(v.producer[k]==p);
            if(base[reg]){z.usesBase|=1<<k;edge+=i>warm;}
            if(b==reg)z.writesBase|=1<<k;
            if(r.kind==2&&j>r.offset)z.storeData|=1<<k;
            k++;
        }
        assert(k==v.parents);
        for(int j=0;j<r.nout;j++){who[r.out[j]]=i;base[r.out[j]]=r.out[j]==b;}
     }
 }
 void run(string id,int split,int gated,int mode){
    int barrier=0,adv=0,adat=0,aadr=0,late=0,count=0;
    for(int i=1;i<=n;i++){
       auto&r=g.recs[i];auto&m=raw.m[i];auto&z=tags[i];auto&t=g.times[i];auto& e=end[i];
       if(g.recs[i-1].miss)barrier=i;
       int ren=g.times[i-1].ren;
       if(i>6)ren=max(ren,g.times[i-6].ren+1);
       if(i>384)ren=max(ren,g.times[i-384].ret+1);
       if(barrier==i)ren=max(ren,g.times[i-1].done+10);
       bool assist=i>warm&&mode>=2;
       int issue=ren+2,trigger=assist?g.times[i-384].ren:issue;
       if(assist&&gated)trigger=max(trigger,barrier==i?ren:g.times[barrier].ren);
       int calc=trigger;
       int reg=issue,shadow=trigger,data=trigger,addr=trigger,actualAddr=issue;
       for(int k=0;k<r.parents;k++){
          auto&p=end[r.producer[k]];bool used=split&&(z.usesBase>>k&1);
          int a=used?p.base:p.done,b=used?p.earlyBase:p.val;
          issue=max(issue,a);calc=max(calc,b);
          if(z.writesBase>>k&1){reg=max(reg,a);shadow=max(shadow,b);}
          if(z.storeData>>k&1)data=max(data,b);
          else {addr=max(addr,b);actualAddr=max(actualAddr,a);}
       }
       e.base=reg+1;e.earlyBase=shadow+1;e.data=data+1;e.addr=addr+1;e.addrDone=actualAddr+1;
       assert(calc<=issue);
       if(m.read){
          int done=max(issue+4,calc+r.lat),response=calc+r.lat;
          bool skip=mode&&r.fill&&r.fillDelay&&m.oldest>=r.fill&&(m.address&63)+m.read<=64;
          if(mode==0&&r.store)done=max(done,end[r.store].done+1);
          if(mode)for(int k=m.begin;k<m.limit;k++){
              int j=raw.producers[k];auto& p=end[j];done=max(done,p.done+1);
              int gate=p.val;
              if(mode==3||mode==7)gate=p.data;
              if(mode==4)gate=p.addr;
              if(mode==5)gate=0;
              if(mode==8)gate=min(p.addr,p.data);
              response=max(response,gate+1);
              if(assist&&p.val+1>calc+r.lat){
                late++;adat+=p.data>p.addr;aadr+=p.addr>p.data;adv+=gate<p.val;
              }
              count+=assist;
          }
          if(!skip)g.each_fill(r,[&](int p,int d){
              int alloc=d&&(mode==6||mode==7)?end[p].addrDone:end[p].done;
              done=max(done,alloc+d);
              response=max(response,d?alloc+d:end[p].val);
          });
          e.done=done;e.val=assist?min(done,response):done;
       }else{
          e.done=issue+r.lat;e.val=assist?min(e.done,calc+1):e.done;
       }
       int ret=max(g.times[i-1].ret,e.done);
       if(i>6)ret=max(ret,g.times[i-6].ret+1);
       t={ren,e.done,ret};
    }
    cout<<id<<","<<split<<","<<gated<<","<<mode<<","<<g.times[n].ret-g.times[warm].ret
        <<","<<ld<<","<<st<<","<<edge<<","<<count<<","<<late<<","<<adat<<","<<aadr<<","<<adv<<endl;
 }
};
int main(int argc,char**argv){
  assert(argc==5);int n=atoi(argv[3]),warm=atoi(argv[4]);assert(warm>384&&n>warm);
  Graph g(n,384,6,10,2);g.read(argv[1],false,false);
  Replay raw(g,warm);raw.ingest(argv[1]);Split p(g,raw,argv[1]);
  for(int s:{0,1})for(int gate:{0,1})for(int mode=0;mode<9;mode++)if(mode<3||s)p.run(argv[2],s,gate,mode);
}
