#include "../memory/writemodel.hh"
struct Pattern{
 U delta=0,seenFirst=0,same=0;
 int count=0,span=0;
 unsigned options=~0u,config=0,visits=0;
 bool varied=false,stable=true;
 void add(unsigned shape,int count,U x,U y,U result){
    if(visits&&shape!=config)stable=false;
    if(visits++==0){config=shape;delta=result-x;seenFirst=x;same=y;}
    varied|=x!=seenFirst||y!=same;
    unsigned possible=0;
    if(count==1){
     if(result==x)possible|=1;
     auto small=[](U d){return d<=4095||(!(d&4095)&&(d>>12)<=4095);};
     if(result-x==delta&&(small(delta)||small(-delta)))possible|=2;
     for(int k=1;k<=12;k++)if(result==(x&(~U(0)<<k)))possible|=1u<<(k+1);
     int pos=14;
     for(int k:{8,16,32,48,56}){if(result==(x&((U(1)<<k)-1)))possible|=1u<<pos;pos++;}
     for(int k=1;k<=4;k++)if(result==(x<<k))possible|=1u<<(18+k);
    }else if(count==2){
     for(int k=0;k<=4;k++){
      if(result==x+(y<<k))possible|=1u<<(23+k);
      if(k>0&&result==y+(x<<k))possible|=1u<<(27+k);
     }
    }
    options&=possible;
 }
 int category()const{
    if(!stable||!varied||visits<4)return 6;
    if(options&1)return 1;
    if(options&2)return 2;
    if(options&((1u<<19)-1))return 3;
    if(options&((1u<<23)-1))return 4;
    if(options)return 5;
    return 6;
 }
};
struct Mask{B base=0,storedata=0,load=0,primary=0;bool alu=false;B category=0;};
struct Entry{int ren=0,ret=0,done=0,base=0,early=0,in=0,quick=0;bool fresh=false;};
int main(int argc,char**argv){
  assert(argc==3);int n=1800000,warm=600000;
  Graph g(n,384,6,10,2);g.read(argv[1],false,false);
  Replay raw(g,warm);raw.ingest(argv[1]);Source f(argv[1]);
  vector<Mask> tag(n+1);unordered_map<U,Pattern> table;
  int who[Regs]{};U value[Regs]{};bool base[Regs]{},loaded[Regs]{};
  for(int i=1;i<=n;i++){
    auto&r=g.recs[i];auto&m=tag[i];Rec a;assert(f.read(a)&&r.pc==a.pc);
    int k=0,b=-1;
    if(a.upd)for(int j=0;j<a.nout;j++)if(a.out[j]<32&&find(a.in,a.in+a.nin,a.out[j])!=a.in+a.nin){assert(b<0);b=a.out[j];}
    for(int j=0;j<a.nin;j++){
      int q=a.in[j],p=who[q];if(!p)continue;
      assert(p==r.producer[k]);m.base|=base[q]<<k;m.load|=loaded[q]<<k;
      m.primary|=(j==0)<<k;m.storedata|=(a.kind==2&&j>a.offset)<<k;
      k++;
    }
    assert(k==r.parents);
    m.alu=a.kind==0&&a.nout==1&&a.out[0]<31;
    if(m.alu&&a.nin>=1&&a.nin<=2){
      bool valid=true;unsigned key=a.nin;U v[2]{};
      for(int j=0;j<a.nin;j++){
       int s=a.in[j];valid&=s<32&&who[s];key=(key<<8)|s;v[j]=value[s];
      }
      if(valid)table[r.pc].add(key,a.nin,v[0],v[1],a.v[0].lo);
    }
    for(int j=0;j<a.nout;j++){
      int q=a.out[j];who[q]=i;value[q]=a.v[j].lo;base[q]=q==b;
      loaded[q]=a.kind==1&&q<31&&!base[q];
    }
  }
  for(int i=1;i<=n;i++)if(tag[i].alu)tag[i].category=table[g.recs[i].pc].category();
  vector<Entry> end(n+1);
  for(int mode=0;mode<=11;mode++){
   long total=0,improved=0,baseFast=0,absorbed=0,eligible=0,cats[7]{};
   for(int i=1;i<=n;i++){
    auto&r=g.recs[i];auto&m=tag[i];auto&v=raw.m[i];auto&t=end[i];
    int ren=end[i-1].ren;
    if(i>6)ren=max(ren,end[i-6].ren+1);
    if(i>384)ren=max(ren,end[i-384].ret+1);
    if(g.recs[i-1].miss)ren=max(ren,end[i-1].done+10);
    int issue=ren+2,addr=issue,quick=issue,normal=issue;bool fast=false,fold=false;
    bool action=i>warm&&v.read;
    for(int k=0;k<r.parents;k++){
     int p=r.producer[k];auto&z=end[p];auto&q=tag[p];
     int time=mode&&(m.base>>k&1)?z.base:z.done;
     normal=max(normal,time);
     bool hit=(m.load>>k&1)&&z.fresh;
     quick=max(quick,time-int(hit));
     if(action&&mode>=2&&hit&&(mode>=3||(m.primary>>k&1))){time--;fast=true;}
     if(action&&q.alu){
      if(q.load){
       cats[q.category]++;eligible++;
      }
      bool accept=mode>=4&&((mode==4&&q.category<=2)||(mode==5&&q.category<=4)||(mode==6&&q.category<=5)||mode>=7);
      if(mode==10)accept=q.category<=5;
      if(mode==11)accept=q.category<=2;
      if(accept&&(q.load||mode==8)){
       time=mode>=9?z.quick:z.in;fold=true;
      }
     }
     issue=max(issue,time);
     if(!(m.storedata>>k&1))addr=max(addr,time);
    }
    t.ren=ren;t.base=addr+1;t.in=issue;t.quick=quick;
    int done=issue+r.lat;bool forwarded=false;
    if(v.read&&mode){
     for(int j=v.begin;j<v.limit;j++){
      int p=raw.producers[j];done=max(done,end[p].done+1);
      forwarded|=end[p].ret>=ren;
     }
    }else if(v.read&&r.store)done=max(done,end[r.store].done+1);
    g.each_fill(r,[&](int p,int d){done=max(done,end[p].done+d);});
    t.done=done;t.fresh=v.read&&!forwarded&&r.lat==4&&done==issue+4;
    int ret=max(end[i-1].ret,done);
    if(i>6)ret=max(ret,end[i-6].ret+1);
    t.ret=ret;
    if(!mode)assert(t.ret==g.times[i].ret&&t.done==g.times[i].done);
    if(action){
     total++;improved+=issue<normal;baseFast+=fast;absorbed+=fold;
    }
   }
   cout<<argv[2]<<','<<mode<<','<<end[n].ret-end[warm].ret<<','<<total<<','<<improved<<','<<baseFast<<','<<absorbed<<','<<eligible;
   for(int k=1;k<=6;k++)cout<<','<<cats[k];
   cout<<'\n';
  }
}
